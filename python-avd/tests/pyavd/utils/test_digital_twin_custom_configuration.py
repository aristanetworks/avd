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

NODE_TYPE_KEY_CASES = [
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


@pytest.mark.parametrize(("input_key", "output_key"), NODE_TYPE_KEY_CASES)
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


@pytest.mark.parametrize(("input_key", "output_key"), NODE_TYPE_KEY_CASES)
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


@pytest.mark.parametrize(("input_key", "output_key"), NODE_TYPE_KEY_CASES)
def test_merge_root_node_type_nested_values(input_key: str, output_key: str) -> None:
    """Preserve extra fields and list order while allowing null overrides to clear native values."""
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
    }
    assert native_section == original_native_section
    assert custom_section == original_custom_section
    result[output_key]["extra"]["values"].append("result-only")
    assert native_section == original_native_section
    assert custom_section == original_custom_section


@pytest.mark.parametrize(("input_key", "output_key"), NODE_TYPE_KEY_CASES)
@pytest.mark.parametrize("custom_section", [None, {}, "", [], {"nested": [None, "", [], {}]}])
@pytest.mark.parametrize("native_present", [False, True])
def test_empty_root_node_type_values_are_cleaned_after_merging(
    input_key: str, output_key: str, custom_section: dict[str, Any] | list | str | None, native_present: bool
) -> None:
    """Null overrides clear defaults, while empty dictionaries leave existing fields intact."""
    topology = {"nodes": [{"leaf1": {"node_type": "veos"}}]}
    if native_present:
        topology[output_key] = {"username": "native-user", "password": "native-password"}
    original_topology = deepcopy(topology)

    result = merge_act_custom_configuration(topology, {input_key: custom_section})

    expected = deepcopy(original_topology)
    if custom_section is None or isinstance(custom_section, (str, list)):
        expected.pop(output_key, None)
    assert result == expected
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

    expected = {
        "tools-server": topology["tools-server"],
        "veos": topology["veos"],
        "future-root": {"nested_key": True},
    }
    if custom_configuration != {"settings": None}:
        expected = {"settings": topology["settings"], **expected}
    assert result == expected
    assert list(result) == list(expected)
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
        "settings": {"native_option": True},
        "veos": {"username": "custom-user", "password": "custom-password"},
        "cvp": {"username": "cvp-user", "password": "cvp-password"},
    }
    assert list(result) == ["settings", "cvp", "veos"]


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

    assert list(result) == ["nodes", "tools-server", "veos", "dmf"]
    assert list(result["veos"]) == ["username", "password", "extra", "new_key"]
    assert list(result["veos"]["extra"]) == ["first", "second", "fourth", "third"]
    assert result["veos"]["extra"] == {"first": "custom", "second": "native", "fourth": 4, "third": 3}


def test_merge_preserves_false_and_zero_in_undeclared_root_keys() -> None:
    topology = {"nodes": [], "future-flag": True, "future-count": 1}

    result = merge_act_custom_configuration(topology, {"future_flag": False, "future_count": 0, "future_list": [], "future_string": ""})

    assert result == {"future-flag": False, "future-count": 0}
    assert list(result) == ["future-flag", "future-count"]


@pytest.mark.parametrize("root_key", ["settings", "veos"])
def test_merge_strips_nested_empty_values_after_overrides(root_key: str) -> None:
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
            "keep_list": topology[root_key]["keep_list"],
            "keep_mapping": topology[root_key]["keep_mapping"],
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
def test_empty_custom_root_alias_conflicts(empty_key: str, custom_key: str, empty_section: dict[str, Any] | None) -> None:
    """Aliases remain ambiguous when one of the values would clear a section."""
    topology = {"tools-server": {"username": "native-user", "password": "native-password", "version": "native-version"}}
    custom_section = {"username": "custom-user", "password": "custom-password"}

    with pytest.raises(AristaAvdInvalidInputsError, match="which normalize to 'tools-server'"):
        merge_act_custom_configuration(topology, {empty_key: empty_section, custom_key: custom_section})


@pytest.mark.parametrize(("input_key", "output_key"), NODE_TYPE_KEY_CASES)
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


@pytest.mark.parametrize(("input_key", "output_key"), NODE_TYPE_KEY_CASES)
@pytest.mark.parametrize("native_node_type", ["veos", "future-node-type"])
def test_custom_nodes_override_existing_nodes_by_name(input_key: str, output_key: str, native_node_type: str) -> None:
    topology = {
        "nodes": [
            {
                "leaf2": {
                    "node_type": native_node_type,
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
            input_key: [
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
                "node_type": output_key,
                "version": "custom-version",
                "ip_addr": "192.0.2.2/32",
                "ports": ["Ethernet3", "Ethernet1", "Ethernet2", "Ethernet1"],
                "extra": {"keep": "native", "override": "custom", "enabled": False},
            }
        },
        topology["nodes"][1],
        {"new-leaf": {"node_type": output_key, "version": "new-version"}},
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
def test_empty_custom_nodes_clear_only_null_sections(custom_nodes: dict[str, Any] | None) -> None:
    """Null clears all nodes or one type, while empty lists and dictionaries merge without clearing."""
    topology = {"nodes": [{"leaf1": {"node_type": "veos", "version": "native-version"}}]}
    original_topology = deepcopy(topology)

    result = merge_act_custom_configuration(topology, {"nodes": custom_nodes})

    clears_nodes = custom_nodes is None or ("veos" in custom_nodes and custom_nodes["veos"] is None)
    assert result == ({} if clears_nodes else original_topology)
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
def test_empty_custom_links_clear_only_null_sections(custom_configuration: dict[str, Any] | None) -> None:
    """Null removes native links, while an omitted field or an empty list leaves them intact."""
    topology = {"nodes": [{"leaf1": {"node_type": "veos"}}], "links": [{"connection": ["leaf1:Ethernet1", "leaf2:Ethernet1"]}]}
    original_topology = deepcopy(topology)

    result = merge_act_custom_configuration(topology, custom_configuration)

    expected = {"nodes": topology["nodes"]} if custom_configuration == {"links": None} else original_topology
    assert result == expected
    assert topology == original_topology


@pytest.mark.parametrize(
    "custom_configuration",
    [
        {"veos": {"password": "custom-password"}},
        {"nodes": {"tools_server": [{"name": "tools1", "version": "ubuntu-2204-lts"}]}},
        {"nodes": {"dmf": [{"name": "dmf1", "fabric": {"filter": "filter1"}}]}},
        {"links": [{"description": "incomplete custom link"}]},
        {"links": None},
        {"nodes": None},
        {"nodes": {"veos": None}},
        {"nodes": {"veos": [{"name": "leaf1", "ports": None}]}},
        {"veos": {"password": None}},
        {"settings": {"legacy_eos_versioning": None}},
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
        ({"links": []}, "links"),
        ({"nodes": {"veos": []}}, "veos"),
        ({"veos": {"password": ""}}, "password"),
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


@pytest.mark.parametrize(
    ("native_value", "custom_value", "expected_value"),
    [
        (["native"], [], ["native"]),
        ({"native": True}, {}, {"native": True}),
        (["native"], None, None),
        ({"native": True}, None, None),
    ],
)
def test_null_clears_collections_while_empty_containers_merge(native_value: Any, custom_value: Any, expected_value: Any) -> None:
    """Null is the clearing operation for both lists and dictionaries."""
    topology = {"settings": {"keep": True, "option": native_value}}
    custom_configuration = {"settings": {"option": custom_value}}
    original_topology = deepcopy(topology)
    original_custom_configuration = deepcopy(custom_configuration)

    result = merge_act_custom_configuration(topology, custom_configuration)

    expected_settings = {"keep": True} if expected_value is None else {"keep": True, "option": expected_value}
    assert result == {"settings": expected_settings}
    assert topology == original_topology
    assert custom_configuration == original_custom_configuration


@pytest.mark.parametrize("node_type", ["veos", "future_node_type"])
def test_null_clears_native_node_attributes(node_type: str) -> None:
    """Clearing works for known and future node types without discarding false or zero."""
    topology = {
        "nodes": [
            {
                "leaf1": {
                    "node_type": node_type.replace("_", "-"),
                    "version": "native-version",
                    "ports": ["Ethernet1"],
                    "extra": {"remove": {"native": True}, "enabled": True, "count": 1},
                }
            }
        ]
    }
    custom_configuration = {"nodes": {node_type: [{"name": "leaf1", "ports": None, "extra": {"remove": None, "enabled": False, "count": 0}}]}}
    original_topology = deepcopy(topology)
    original_custom_configuration = deepcopy(custom_configuration)

    result = merge_act_custom_configuration(topology, custom_configuration)

    assert result == {"nodes": [{"leaf1": {"node_type": node_type.replace("_", "-"), "version": "native-version", "extra": {"enabled": False, "count": 0}}}]}
    assert topology == original_topology
    assert custom_configuration == original_custom_configuration


def test_merge_preserves_node_order_across_types() -> None:
    """Grouping nodes for schema merging must not change their global output order."""
    topology = {
        "nodes": [
            {"leaf2": {"node_type": "veos", "version": "native-version"}},
            {"cloud1": {"node_type": "cloudeos", "version": "native-version"}},
            {"leaf1": {"node_type": "veos", "version": "native-version"}},
        ]
    }
    custom_configuration = {
        "nodes": {
            "cvp": [{"name": "cvp1"}],
            "veos": [{"name": "leaf3"}, {"name": "cloud1", "version": "custom-version"}],
            "future_node_type": [{"name": "future1"}],
        }
    }

    result = merge_act_custom_configuration(topology, custom_configuration)

    assert result["nodes"] == [
        topology["nodes"][0],
        {"cloud1": {"node_type": "veos", "version": "custom-version"}},
        topology["nodes"][2],
        {"cvp1": {"node_type": "cvp"}},
        {"leaf3": {"node_type": "veos"}},
        {"future1": {"node_type": "future-node-type"}},
    ]


@pytest.mark.parametrize("node_type", ["veos", "future_node_type"])
def test_null_node_group_preserves_other_types(node_type: str) -> None:
    """A null node group removes that type while keeping the remaining nodes in order."""
    topology = {
        "nodes": [
            {"leaf1": {"node_type": node_type.replace("_", "-")}},
            {"cvp1": {"node_type": "cvp"}},
            {"leaf2": {"node_type": node_type.replace("_", "-")}},
            {"cloud1": {"node_type": "cloudeos"}},
        ],
        "veos": {"username": "arista", "password": "password"},
    }

    result = merge_act_custom_configuration(topology, {"nodes": {node_type: None}})

    assert result == {"nodes": [topology["nodes"][1], topology["nodes"][3]], "veos": topology["veos"]}


def test_null_node_group_allows_an_explicit_type_override() -> None:
    """A node explicitly moved to another type survives clearing its former group."""
    topology = {"nodes": [{"leaf1": {"node_type": "veos", "version": "native-version"}}, {"leaf2": {"node_type": "veos"}}]}
    custom_configuration = {"nodes": {"veos": None, "cloudeos": [{"name": "leaf1"}]}}

    result = merge_act_custom_configuration(topology, custom_configuration)

    assert result == {"nodes": [{"leaf1": {"node_type": "cloudeos", "version": "native-version"}}]}


@pytest.mark.parametrize("node_definitions", [None, [], [{"name": "tools1"}]])
@pytest.mark.parametrize(
    ("first_node_type", "second_node_type"),
    [
        ("tools_server", "tools-server"),
        ("tools-server", "tools_server"),
        ("super_servers", "super-servers"),
        ("super-servers", "super_servers"),
    ],
)
def test_custom_node_type_aliases_raise(first_node_type: str, second_node_type: str, node_definitions: list[dict[str, str]] | None) -> None:
    """Report both original spellings when known or future node types share a normalized name."""
    with pytest.raises(AristaAvdInvalidInputsError) as exc_info:
        merge_act_custom_configuration({}, {"nodes": {first_node_type: node_definitions, second_node_type: [{"name": "tools2"}]}})

    assert str(exc_info.value) == (
        f"Node types '{first_node_type}' and '{second_node_type}' both normalize to "
        f"'{first_node_type.replace('-', '_')}' under 'digital_twin_act_custom_configuration.nodes'. Define the section once."
    )


@pytest.mark.parametrize(
    ("topology", "custom_configuration", "field"),
    [
        ({"veos": {"username": "arista", "password": "password"}}, {"veos": {"password": None}}, "password"),
        (
            {"nodes": [{"tools1": {"node_type": "tools-server", "ip_addr": "192.0.2.10/24"}}]},
            {"nodes": {"tools_server": [{"name": "tools1", "ip_addr": None}]}},
            "ip_addr",
        ),
        (
            {"nodes": [{"dmf1": {"node_type": "dmf", "ip_addr": "192.0.2.20/24", "fabric": {"core": "core1", "filter": "filter1", "delivery": "delivery1"}}}]},
            {"nodes": {"dmf": [{"name": "dmf1", "fabric": {"filter": None}}]}},
            "filter",
        ),
    ],
)
def test_clearing_required_fields_fails_final_validation(topology: dict[str, Any], custom_configuration: dict[str, Any], field: str) -> None:
    """Partial inputs may clear a field, but retained sections must still satisfy required-key checks."""
    input_validation_result = validate_inputs({"fabric_name": "FABRIC", "digital_twin_act_custom_configuration": custom_configuration})
    assert not input_validation_result.validation_result.violations

    result = merge_act_custom_configuration(topology, custom_configuration)

    with pytest.raises(AristaAvdInvalidInputsError, match=rf"(?s)Invalid ACT topology.*{field}"):
        validate_act_topology(result)
