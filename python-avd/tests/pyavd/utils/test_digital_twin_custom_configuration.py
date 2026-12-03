# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

from copy import deepcopy
from typing import Any

import pytest

from pyavd import validate_inputs
from pyavd._errors import AristaAvdInvalidInputsError
from pyavd._utils.digital_twin_custom_configuration import merge_act_custom_configuration, validate_act_topology

NODE_TYPES = [
    ("veos", "veos"),
    ("cloudeos", "cloudeos"),
    ("cvp", "cvp"),
    ("generic", "generic"),
    ("third_party", "third-party"),
    ("tools_server", "tools-server"),
    ("dmf", "dmf"),
    ("third-party", "third-party"),
    ("tools-server", "tools-server"),
    ("future_node_type", "future-node-type"),
]


@pytest.mark.parametrize(("input_key", "output_key"), NODE_TYPES)
@pytest.mark.parametrize("native_section", [None, {}, {"username": "native-user", "password": "native-password", "native_only": True}])
def test_merge_root_node_type(input_key: str, output_key: str, native_section: dict[str, Any] | None) -> None:
    """Merge each supported root section while preserving native nodes, links, and unmodified fields."""
    topology = {
        "nodes": [{"leaf1": {"node_type": "veos", "version": "4.33.1.1F"}}],
        output_key: deepcopy(native_section),
        "links": [{"connection": ["leaf1:Ethernet1", "leaf2:Ethernet1"]}],
    }
    custom_section = {"username": "custom-user", "password": "custom-password", "version": "custom-version", "extra": {"enabled": False}}
    custom_configuration = {input_key: custom_section}
    original_topology = deepcopy(topology)
    original_custom_configuration = deepcopy(custom_configuration)

    result = merge_act_custom_configuration(topology, custom_configuration)

    expected_section = {**(native_section or {}), **custom_section}
    assert result == {**topology, output_key: expected_section}
    assert topology == original_topology
    assert custom_configuration == original_custom_configuration


@pytest.mark.parametrize(("input_key", "output_key"), NODE_TYPES)
def test_insert_root_node_type_without_settings(input_key: str, output_key: str) -> None:
    """Insert defaults even when no native node uses the type and no custom settings are supplied."""
    topology = {"nodes": [{"leaf1": {"node_type": "veos"}}]}
    custom_section = {"username": "custom-user", "password": "custom-password", "extra": {"values": ["second", "first", "second"]}}
    custom_configuration = {input_key: custom_section}

    result = merge_act_custom_configuration(topology, custom_configuration)

    assert result == {"nodes": topology["nodes"], output_key: custom_section}
    result[output_key]["extra"]["values"].append("result-only")
    assert custom_section["extra"]["values"] == ["second", "first", "second"]
    assert output_key not in topology


@pytest.mark.parametrize(("input_key", "output_key"), NODE_TYPES)
def test_merge_root_node_type_nested_values(input_key: str, output_key: str) -> None:
    """Preserve unknown keys, false, zero, and ordered lists while ignoring empty overrides."""
    native_section = {
        "username": "native-user",
        "password": "native-password",
        "enabled": True,
        "count": 10,
        "extra": {"keep": "native", "override": "native", "values": ["native-second", "shared", "native-first"]},
        "type_conflict": {"native": True},
        "scalar_to_mapping": "native",
        "replace_with_null": "native",
    }
    custom_section = {
        "username": "custom-user",
        "password": "custom-password",
        "enabled": False,
        "count": 0,
        "extra": {"override": "custom", "values": ["custom-second", "shared", "custom-first"]},
        "type_conflict": "custom",
        "scalar_to_mapping": {"custom": True},
        "replace_with_null": None,
        "empty_string": "",
        "empty_list": [],
        "empty_mapping": {},
        "null_value": None,
    }
    original_native_section = deepcopy(native_section)
    original_custom_section = deepcopy(custom_section)

    result = merge_act_custom_configuration({output_key: native_section}, {input_key: custom_section})

    assert result[output_key] == {
        "username": "custom-user",
        "password": "custom-password",
        "enabled": False,
        "count": 0,
        "extra": {
            "keep": "native",
            "override": "custom",
            "values": ["native-second", "shared", "native-first", "custom-second", "shared", "custom-first"],
        },
        "type_conflict": "custom",
        "scalar_to_mapping": {"custom": True},
        "replace_with_null": "native",
    }
    assert native_section == original_native_section
    assert custom_section == original_custom_section
    result[output_key]["extra"]["values"].append("result-only")
    assert native_section == original_native_section
    assert custom_section == original_custom_section


@pytest.mark.parametrize(("input_key", "output_key"), NODE_TYPES)
@pytest.mark.parametrize("custom_section", [None, {}, "", [], {"nested": [None, "", [], {}]}])
@pytest.mark.parametrize("native_present", [False, True])
def test_empty_root_node_type_does_not_clear_or_insert_defaults(
    input_key: str, output_key: str, custom_section: dict[str, Any] | list | str | None, native_present: bool
) -> None:
    topology = {"nodes": [{"leaf1": {"node_type": "veos"}}]}
    if native_present:
        topology[output_key] = {"username": "native-user", "password": "native-password"}
    original_topology = deepcopy(topology)

    result = merge_act_custom_configuration(topology, {input_key: custom_section})

    assert result == original_topology
    assert topology == original_topology


@pytest.mark.parametrize("custom_configuration", [None, {}, {"settings": None}, {"settings": {}}])
def test_empty_custom_configuration_still_orders_topology(custom_configuration: dict[str, Any] | None) -> None:
    topology = {
        "veos": {"username": "native-user", "password": "native-password"},
        "future-root": {"nested_key": True},
        "links": [],
        "tools-server": {"username": "tools-user", "password": "tools-password"},
        "settings": {"native_setting": False},
        "nodes": [],
    }
    original_topology = deepcopy(topology)

    result = merge_act_custom_configuration(topology, custom_configuration)

    assert result == {
        "settings": topology["settings"],
        "nodes": [],
        "tools-server": topology["tools-server"],
        "veos": topology["veos"],
        "links": [],
        "future-root": {"nested_key": True},
    }
    assert list(result) == ["settings", "nodes", "tools-server", "veos", "links", "future-root"]
    assert topology == original_topology


@pytest.mark.parametrize("custom_settings", [None, {}, {"legacy_eos_versioning": False}])
def test_merge_multiple_root_node_types_and_settings(custom_settings: dict[str, Any] | None) -> None:
    """Combine settings and multiple defaults, translating only the root section names."""
    topology = {
        "nodes": [{"leaf1": {"node_type": "veos"}}],
        "veos": {"username": "native-user", "password": "native-password"},
        "links": [{"connection": ["leaf1:Ethernet1", "leaf2:Ethernet1"]}],
    }
    custom_configuration = {
        "tools_server": {"username": "tools-user", "password": "tools-password", "extra_key": {"nested_key": True}},
        "veos": {"username": "custom-user", "password": "custom-password"},
        "third_party": {"username": "third-party-user", "password": "third-party-password"},
        "dmf": {"password": "dmf-password"},
        "settings": custom_settings,
        "nodes": {"veos": [{"name": "custom-node"}]},
        "links": [{"connection": ["custom-node:Ethernet1", "leaf1:Ethernet2"]}],
        "future_node_type": {"username": "future-user", "password": "future-password"},
    }
    original_topology = deepcopy(topology)
    original_custom_configuration = deepcopy(custom_configuration)

    result = merge_act_custom_configuration(topology, custom_configuration)

    expected = {
        **topology,
        "nodes": [*topology["nodes"], {"custom-node": {"node_type": "veos"}}],
        "links": [*topology["links"], *custom_configuration["links"]],
        "veos": {"username": "custom-user", "password": "custom-password"},
        "tools-server": {"username": "tools-user", "password": "tools-password", "extra_key": {"nested_key": True}},
        "third-party": {"username": "third-party-user", "password": "third-party-password"},
        "dmf": {"password": "dmf-password"},
        "future-node-type": {"username": "future-user", "password": "future-password"},
    }
    expected_order = ["nodes", "third-party", "tools-server", "veos", "links", "dmf", "future-node-type"]
    if custom_settings:
        expected["settings"] = custom_settings
        expected_order.insert(0, "settings")
    assert result == expected
    assert list(result) == expected_order
    assert topology == original_topology
    assert custom_configuration == original_custom_configuration


def test_root_node_type_override_preserves_existing_settings_and_other_types() -> None:
    topology = {
        "nodes": [],
        "settings": {"native_option": True},
        "veos": {"username": "native-user", "password": "native-password"},
        "cvp": {"username": "cvp-user", "password": "cvp-password"},
    }

    result = merge_act_custom_configuration(topology, {"veos": {"username": "custom-user", "password": "custom-password"}})

    assert result == {
        "nodes": [],
        "settings": {"native_option": True},
        "veos": {"username": "custom-user", "password": "custom-password"},
        "cvp": {"username": "cvp-user", "password": "cvp-password"},
    }
    assert list(result) == ["settings", "nodes", "cvp", "veos"]


def test_merge_orders_root_keys_and_preserves_nested_key_order() -> None:
    topology = {
        "nodes": [{"leaf1": {"node_type": "veos"}}],
        "veos": {"username": "native-user", "password": "native-password", "extra": {"first": "native", "second": "native"}},
        "links": [],
    }
    custom_configuration = {
        "dmf": {"password": "dmf-password"},
        "veos": {"password": "custom-password", "new_key": True, "username": "custom-user", "extra": {"fourth": 4, "first": "custom", "third": 3}},
        "tools_server": {"username": "tools-user", "password": "tools-password"},
    }

    result = merge_act_custom_configuration(topology, custom_configuration)

    assert list(result) == ["nodes", "tools-server", "veos", "links", "dmf"]
    assert list(result["veos"]) == ["username", "password", "extra", "new_key"]
    assert list(result["veos"]["extra"]) == ["first", "second", "fourth", "third"]
    assert result["veos"]["extra"] == {"first": "custom", "second": "native", "fourth": 4, "third": 3}


def test_merge_preserves_false_and_zero_in_undeclared_root_keys() -> None:
    topology = {"nodes": [], "future-flag": True, "future-count": 1}

    result = merge_act_custom_configuration(topology, {"future_flag": False, "future_count": 0, "future_list": [], "future_string": ""})

    assert result == {"nodes": [], "future-flag": False, "future-count": 0}
    assert list(result) == ["nodes", "future-flag", "future-count"]


@pytest.mark.parametrize("root_key", ["settings", "veos"])
def test_merge_strips_nested_empty_custom_values(root_key: str) -> None:
    topology = {
        root_key: {
            "keep_null": "native",
            "keep_string": "native",
            "keep_list": ["native-second", "native-first"],
            "keep_mapping": {"native_key": True},
        }
    }
    custom_configuration = {
        root_key: {
            "keep_null": None,
            "keep_string": "",
            "keep_list": [None, "", [], {}, {"empty_key": None}],
            "keep_mapping": {"empty_key": None},
            "empty_branch": {"nested": {"empty_values": [None, "", {}, []]}},
            "extra_setting": {
                "enabled": False,
                "count": 0,
                "empty_string": "",
                "null_value": None,
                "empty_list": [],
                "empty_mapping": {},
                "values": [None, "", {}, [], False, 0, "second", "first", "second", {"empty_key": None}, {"nested_key": False, "empty_key": ""}],
            },
        }
    }
    original_topology = deepcopy(topology)
    original_custom_configuration = deepcopy(custom_configuration)

    result = merge_act_custom_configuration(topology, custom_configuration)

    assert result == {
        root_key: {
            **topology[root_key],
            "extra_setting": {"enabled": False, "count": 0, "values": [False, 0, "second", "first", "second", {"nested_key": False}]},
        }
    }
    assert topology == original_topology
    assert custom_configuration == original_custom_configuration


def test_merge_orders_all_known_sections_before_unknown_sections() -> None:
    topology = {
        "links": [],
        "veos": {"username": "native-user", "password": "native-password"},
        "native-extension": {"nested_key": True},
        "nodes": [{"leaf1": {"node_type": "veos"}}],
    }
    custom_configuration = {
        "custom_extension": {"nested_key": False},
        "dmf": {"password": "dmf-password"},
        "tools_server": {"username": "tools-user", "password": "tools-password"},
        "generic": {"username": "linux-user", "password": "linux-password"},
        "cvp": {"username": "cvp-user", "password": "cvp-password"},
        "cloudeos": {"username": "cloud-user", "password": "cloud-password"},
        "third_party": {"username": "vendor-user", "password": "vendor-password"},
        "settings": {"extra_setting": True},
    }

    result = merge_act_custom_configuration(topology, custom_configuration)

    assert list(result) == [
        "settings",
        "nodes",
        "cloudeos",
        "cvp",
        "generic",
        "third-party",
        "tools-server",
        "veos",
        "links",
        "native-extension",
        "custom-extension",
        "dmf",
    ]
    assert result["native-extension"] == {"nested_key": True}
    assert result["custom-extension"] == {"nested_key": False}
    assert result["settings"] == {"extra_setting": True}


@pytest.mark.parametrize(
    ("output_key", "custom_key"),
    [
        ("third-party", "third_party"),
        ("third-party", "third-party"),
        ("future-node-type", "future_node_type"),
        ("future-node-type", "future-node-type"),
    ],
)
def test_merge_normalizes_custom_root_keys_before_merging(output_key: str, custom_key: str) -> None:
    topology = {output_key: {"native_only": True, "nested_key": "native"}}
    custom_configuration = {custom_key: {"custom_only": False, "nested_key": "custom"}}
    original_topology = deepcopy(topology)
    original_custom_configuration = deepcopy(custom_configuration)

    result = merge_act_custom_configuration(topology, custom_configuration)

    assert result == {output_key: {"native_only": True, "nested_key": "custom", "custom_only": False}}
    assert topology == original_topology
    assert custom_configuration == original_custom_configuration


@pytest.mark.parametrize(
    ("first_key", "second_key"),
    [
        ("third_party", "third-party"),
        ("third-party", "third_party"),
        ("tools_server", "tools-server"),
        ("tools-server", "tools_server"),
        ("future_node_type", "future-node-type"),
        ("future-node-type", "future_node_type"),
    ],
)
def test_colliding_custom_root_keys_raise(first_key: str, second_key: str) -> None:
    """Report ambiguous root sections before either definition can be lost."""
    topology = {"nodes": [{"leaf1": {"node_type": "veos"}}]}
    custom_configuration = {
        first_key: {"username": "first-user", "password": "first-password"},
        second_key: {"username": "second-user", "password": "second-password"},
    }
    original_topology = deepcopy(topology)
    original_custom_configuration = deepcopy(custom_configuration)

    with pytest.raises(AristaAvdInvalidInputsError) as exc_info:
        merge_act_custom_configuration(topology, custom_configuration)

    assert str(exc_info.value) == (
        f"'digital_twin_act_custom_configuration' contains both '{first_key}' and '{second_key}', "
        f"which normalize to '{first_key.replace('_', '-')}'. Define the section once."
    )
    assert topology == original_topology
    assert custom_configuration == original_custom_configuration


@pytest.mark.parametrize(("empty_key", "custom_key"), [("tools_server", "tools-server"), ("tools-server", "tools_server")])
@pytest.mark.parametrize("empty_section", [None, {}, {"nested": None}])
def test_empty_custom_root_alias_does_not_conflict(empty_key: str, custom_key: str, empty_section: dict[str, Any] | None) -> None:
    topology = {"tools-server": {"username": "native-user", "password": "native-password", "version": "native-version"}}
    custom_section = {"username": "custom-user", "password": "custom-password"}

    result = merge_act_custom_configuration(topology, {empty_key: empty_section, custom_key: custom_section})

    assert result == {"tools-server": {**custom_section, "version": "native-version"}}


@pytest.mark.parametrize(("input_key", "output_key"), NODE_TYPES)
def test_append_custom_nodes_by_type(input_key: str, output_key: str) -> None:
    topology = {
        "nodes": [{"native-leaf": {"node_type": "veos", "version": "native-version"}}],
        "links": [{"connection": ["native-leaf:Ethernet1", "other-leaf:Ethernet1"]}],
    }
    custom_configuration = {
        "nodes": {
            input_key: [
                {
                    "name": "custom_node.2",
                    "ip_addr": "192.0.2.2/32",
                    "extra_setting": {"enabled": False, "count": 0, "empty_list": [], "empty_mapping": {}, "values": ["second", "first", "second"]},
                },
                {"name": "custom-node-1", "ip_addr": "192.0.2.1/32", "empty_value": None},
            ]
        }
    }
    original_topology = deepcopy(topology)
    original_custom_configuration = deepcopy(custom_configuration)

    result = merge_act_custom_configuration(topology, custom_configuration)

    assert result == {
        **topology,
        "nodes": [
            *topology["nodes"],
            {
                "custom_node.2": {
                    "node_type": output_key,
                    "ip_addr": "192.0.2.2/32",
                    "extra_setting": {"enabled": False, "count": 0, "values": ["second", "first", "second"]},
                }
            },
            {"custom-node-1": {"node_type": output_key, "ip_addr": "192.0.2.1/32"}},
        ],
    }
    result["nodes"][1]["custom_node.2"]["extra_setting"]["values"].append("result-only")
    assert topology == original_topology
    assert custom_configuration == original_custom_configuration


@pytest.mark.parametrize("topology", [{}, {"nodes": None}, {"nodes": []}])
def test_custom_nodes_without_native_nodes(topology: dict[str, Any]) -> None:
    result = merge_act_custom_configuration(topology, {"nodes": {"cvp": [{"name": "cvp1", "ip_addr": "192.0.2.10/32"}]}})

    assert result == {"nodes": [{"cvp1": {"node_type": "cvp", "ip_addr": "192.0.2.10/32"}}]}


@pytest.mark.parametrize("node_type", ["veos", "cloudeos"])
def test_custom_nodes_override_existing_nodes_by_name(node_type: str) -> None:
    topology = {
        "nodes": [
            {
                "leaf2": {
                    "node_type": "veos",
                    "version": "native-version",
                    "ip_addr": "192.0.2.2/32",
                    "ports": ["Ethernet3", "Ethernet1"],
                    "extra": {"keep": "native", "override": "native"},
                }
            },
            {"leaf1": {"node_type": "veos", "version": "untouched-version"}},
        ]
    }
    custom_configuration = {
        "nodes": {
            node_type: [
                {"name": "new-leaf", "version": "new-version"},
                {
                    "name": "leaf2",
                    "version": "custom-version",
                    "ports": ["Ethernet2", "Ethernet1"],
                    "extra": {"override": "custom", "enabled": False},
                },
            ]
        }
    }
    original_topology = deepcopy(topology)
    original_custom_configuration = deepcopy(custom_configuration)

    result = merge_act_custom_configuration(topology, custom_configuration)

    assert result["nodes"] == [
        {
            "leaf2": {
                "node_type": node_type,
                "version": "custom-version",
                "ip_addr": "192.0.2.2/32",
                "ports": ["Ethernet3", "Ethernet1", "Ethernet2", "Ethernet1"],
                "extra": {"keep": "native", "override": "custom", "enabled": False},
            }
        },
        topology["nodes"][1],
        {"new-leaf": {"node_type": node_type, "version": "new-version"}},
    ]
    result["nodes"][0]["leaf2"]["ports"].append("Ethernet4")
    result["nodes"][0]["leaf2"]["extra"]["keep"] = "result-only"
    assert topology == original_topology
    assert custom_configuration == original_custom_configuration


def test_custom_node_groups_preserve_input_order_and_define_node_type() -> None:
    custom_configuration = {
        "nodes": {
            "tools_server": [{"name": "tools2"}, {"name": "tools1"}],
            "cvp": [{"name": "cvp1"}],
            "third_party": [{"name": "vendor1", "node_type": "veos"}],
        }
    }

    result = merge_act_custom_configuration({}, custom_configuration)

    assert result["nodes"] == [
        {"tools2": {"node_type": "tools-server"}},
        {"tools1": {"node_type": "tools-server"}},
        {"cvp1": {"node_type": "cvp"}},
        {"vendor1": {"node_type": "third-party"}},
    ]


@pytest.mark.parametrize("custom_nodes", [None, {}, {"veos": []}, {"veos": None}])
def test_empty_custom_nodes_preserve_native_topology(custom_nodes: dict[str, Any] | None) -> None:
    topology = {"nodes": [{"leaf1": {"node_type": "veos", "version": "native-version"}}]}
    original_topology = deepcopy(topology)

    result = merge_act_custom_configuration(topology, {"nodes": custom_nodes})

    assert result == original_topology
    assert topology == original_topology


@pytest.mark.parametrize("second_type", ["veos", "tools_server"])
def test_duplicate_custom_node_names_raise(second_type: str) -> None:
    nodes = {"veos": [{"name": "duplicate-node", "version": "first"}]}
    nodes.setdefault(second_type, []).append({"name": "duplicate-node", "version": "second"})

    with pytest.raises(AristaAvdInvalidInputsError, match="Custom ACT node 'duplicate-node' is defined more than once"):
        merge_act_custom_configuration({}, {"nodes": nodes})


@pytest.mark.parametrize("node_definitions", ["invalid", {"name": "node1"}, [{"version": "missing-name"}], [{"name": 42}], ["invalid-node"]])
def test_unknown_node_types_require_named_node_lists(node_definitions: Any) -> None:
    with pytest.raises(AristaAvdInvalidInputsError, match=r"digital_twin_act_custom_configuration\.nodes\.future_node_type"):
        merge_act_custom_configuration({}, {"nodes": {"future_node_type": node_definitions}})


@pytest.mark.parametrize(
    "topology",
    [
        {},
        {"links": None},
        {"links": []},
        {"links": [{"connection": ["leaf2:Ethernet1", "leaf1:Ethernet1"]}, {"connection": ["leaf1:Ethernet2", "leaf2:Ethernet2"]}]},
    ],
)
def test_append_custom_links_preserves_order_duplicates_and_extra_fields(topology: dict[str, Any]) -> None:
    custom_configuration = {
        "links": [
            {"connection": ["leaf2:Ethernet1", "leaf1:Ethernet1"]},
            {
                "connection": ["leaf1:Ethernet4", "tools1:eth2"],
                "extra_setting": {"enabled": False, "count": 0, "nested_key": "custom-value", "values": ["second", "first", "second"]},
                "empty_string": "",
                "null_value": None,
                "empty_list": [],
                "empty_mapping": {},
            },
            {"connection": ["leaf2:Ethernet1", "leaf1:Ethernet1"]},
        ]
    }
    original_topology = deepcopy(topology)
    original_custom_configuration = deepcopy(custom_configuration)

    result = merge_act_custom_configuration(topology, custom_configuration)

    assert result == {
        "links": [
            *(topology.get("links") or []),
            {"connection": ["leaf2:Ethernet1", "leaf1:Ethernet1"]},
            {
                "connection": ["leaf1:Ethernet4", "tools1:eth2"],
                "extra_setting": {"enabled": False, "count": 0, "nested_key": "custom-value", "values": ["second", "first", "second"]},
            },
            {"connection": ["leaf2:Ethernet1", "leaf1:Ethernet1"]},
        ]
    }
    result["links"][0]["connection"].append("result-only")
    result["links"][-2]["extra_setting"]["values"].append("result-only")
    assert topology == original_topology
    assert custom_configuration == original_custom_configuration


@pytest.mark.parametrize("custom_configuration", [None, {}, {"links": None}, {"links": []}])
def test_empty_custom_links_preserve_native_topology(custom_configuration: dict[str, Any] | None) -> None:
    topology = {"nodes": [{"leaf1": {"node_type": "veos"}}], "links": [{"connection": ["leaf1:Ethernet1", "leaf2:Ethernet1"]}]}
    original_topology = deepcopy(topology)

    result = merge_act_custom_configuration(topology, custom_configuration)

    assert result == original_topology
    assert topology == original_topology


@pytest.mark.parametrize(
    "custom_configuration",
    [
        {"veos": {"password": "custom-password"}},
        {"nodes": {"tools_server": [{"name": "tools1", "version": "ubuntu-2204-lts"}]}},
        {"nodes": {"dmf": [{"name": "dmf1", "fabric": {"filter": "filter1"}}]}},
        {"links": [{"description": "incomplete custom link"}]},
    ],
)
def test_custom_act_inputs_allow_partial_overrides(custom_configuration: dict[str, Any]) -> None:
    """Input validation postpones missing-field checks until after the merge."""
    result = validate_inputs({"fabric_name": "FABRIC", "digital_twin_act_custom_configuration": custom_configuration})

    assert not result.validation_result.violations
    assert result.validated_data is not None
    assert result.validated_data["digital_twin_act_custom_configuration"] == custom_configuration


@pytest.mark.parametrize(
    ("custom_configuration", "field"),
    [
        ({"veos": {"username": "root", "password": "password"}}, "username"),
        ({"nodes": {"tools_server": [{"name": "tools1", "ip_addr": "invalid"}]}}, "ip_addr"),
        ({"links": [{"connection": ["one", "two", "three"]}]}, "connection"),
    ],
)
def test_relaxed_act_inputs_still_validate_supplied_values(custom_configuration: dict[str, Any], field: str) -> None:
    """Supplied values must satisfy their constraints even when required fields are skipped."""
    result = validate_inputs({"fabric_name": "FABRIC", "digital_twin_act_custom_configuration": custom_configuration})

    assert result.validated_data is None
    assert any(field in violation.path for violation in result.validation_result.violations)


def test_validate_merged_act_topology_accepts_partial_overrides_and_additional_fields() -> None:
    """Native values complete partial overrides, and validation leaves additional ACT fields untouched."""
    topology = {
        "veos": {"username": "arista", "password": "native-password"},
        "tools-server": {"username": "arista", "password": "tools-password"},
        "nodes": [
            {"leaf1": {"node_type": "veos", "version": "4.34.1F"}},
            {"tools1": {"node_type": "tools-server", "ip_addr": "192.0.2.10/24"}},
            {
                "dmf1": {
                    "node_type": "dmf",
                    "ip_addr": "192.0.2.20/24",
                    "fabric": {"core": "core1", "filter": "old-filter", "delivery": "delivery1"},
                }
            },
        ],
    }
    custom_configuration = {
        "veos": {"password": "custom-password"},
        "nodes": {
            "tools_server": [{"name": "tools1", "version": "ubuntu-2204-lts", "extra": {"enabled": False, "count": 0}}],
            "dmf": [{"name": "dmf1", "fabric": {"filter": "filter1"}}],
            "future_node_type": [{"name": "future1", "extra": "value"}],
        },
        "settings": {"future_setting": ["second", "first"]},
        "future_section": {"enabled": False},
    }
    result = merge_act_custom_configuration(topology, custom_configuration)
    original_result = deepcopy(result)

    validate_act_topology(result)

    # Assert that validation does not mutate result
    assert result == original_result
    assert result["veos"] == {"username": "arista", "password": "custom-password"}
    assert result["nodes"][1]["tools1"] == {
        "node_type": "tools-server",
        "ip_addr": "192.0.2.10/24",
        "version": "ubuntu-2204-lts",
        "extra": {"enabled": False, "count": 0},
    }
    assert result["nodes"][2]["dmf1"]["fabric"] == {"core": "core1", "filter": "filter1", "delivery": "delivery1"}
    assert result["nodes"][3] == {"future1": {"node_type": "future-node-type", "extra": "value"}}
    assert result["settings"] == {"future_setting": ["second", "first"]}
    assert result["future-section"] == {"enabled": False}


@pytest.mark.parametrize(
    ("topology", "field"),
    [
        ({"veos": {"password": "password"}}, "username"),
        ({"tools-server": {"username": "arista"}}, "password"),
        ({"veos": {"username": "root", "password": "password"}}, "username"),
        ({"nodes": [{"tools1": {"node_type": "tools-server"}}]}, "ip_addr"),
        ({"nodes": [{"tools1": {"node_type": "tools-server", "ip_addr": "invalid"}}]}, "ip_addr"),
        ({"nodes": [{"dmf1": {"node_type": "dmf", "ip_addr": "192.0.2.20/24", "fabric": {"core": "core1"}}}]}, "filter"),
        ({"links": [{"description": "missing connection"}]}, "connection"),
        ({"links": [{"connection": ["one", "two", "three"]}]}, "connection"),
    ],
)
def test_validate_act_topology_rejects_invalid_merged_data(topology: dict[str, Any], field: str) -> None:
    """The merged topology must contain required fields and valid values."""
    with pytest.raises(AristaAvdInvalidInputsError, match=rf"(?s)Invalid ACT topology.*{field}"):
        validate_act_topology(topology)


@pytest.mark.parametrize("node_type", [None, "", 42])
def test_validate_act_topology_requires_node_type_for_schema_selection(node_type: Any) -> None:
    """A node needs a type so validation can select its schema."""
    with pytest.raises(AristaAvdInvalidInputsError, match=r"Node 'leaf1'.*node_type"):
        validate_act_topology({"nodes": [{"leaf1": {"node_type": node_type}}]})


def test_changing_node_type_enforces_required_fields_of_the_merged_type() -> None:
    """Changing a node to tools-server makes its management address mandatory."""
    topology = {"nodes": [{"node1": {"node_type": "veos"}}]}
    custom_configuration = {"nodes": {"tools_server": [{"name": "node1"}]}}
    result = merge_act_custom_configuration(topology, custom_configuration)

    with pytest.raises(AristaAvdInvalidInputsError, match=r"(?s)Invalid ACT topology.*ip_addr"):
        validate_act_topology(result)
