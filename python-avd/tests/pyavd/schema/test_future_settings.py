# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

from copy import deepcopy
from typing import TYPE_CHECKING

import pytest

import pyavd
from pyavd import (
    ConfigRenderConfiguration,
    DocRenderConfiguration,
    get_avd_facts,
    get_device_config,
    get_device_doc,
    get_device_structured_config,
    validate_inputs,
    validate_structured_config,
)
from pyavd._eos_designs.shared_utils.future_settings import resolve_design_future_flags
from pyavd._errors import AristaAvdInvalidInputsError
from pyavd._schema.store import create_store
from pyavd._utils.future_settings import FUTURE_SETTINGS, resolve_future_flags
from pyavd.api.schemas import AVDDesign, EOSConfig

if TYPE_CHECKING:
    from collections.abc import Callable

    from pyavd.api.validation import ValidatedDataResult

RELEASES = ("6.1.0", "6.2.0", "6.3.0", "6.4.0", "6.5.0", "6.6.0")
NAMESPACES = ((AVDDesign, "avd_design_future", "eos_designs"), (EOSConfig, "eos_config_future", "eos_cli_config_gen"))


@pytest.mark.parametrize(("schema_name", "future_key"), [("eos_designs", "avd_design_future"), ("eos_cli_config_gen", "eos_config_future")])
def test_future_selectors_include_current_minor_release(schema_name: str, future_key: str) -> None:
    """Require both selectors to support the current minor release, including development releases."""
    current_minor = ".".join((*pyavd.__version__.split(".")[:2], "0"))
    valid_values = create_store()[schema_name]["keys"][future_key]["keys"]["opt_in_through"]["valid_values"]
    assert current_minor in valid_values, (
        f"Add {current_minor!r} to '{future_key}.opt_in_through' valid_values in the '{schema_name}' schema for AVD {pyavd.__version__}."
    )


@pytest.mark.parametrize(("model", "future_key", "schema_name"), NAMESPACES)
def test_future_settings_match_schema(model: type[AVDDesign | EOSConfig], future_key: str, schema_name: str) -> None:
    """Require every flag to be registered at its documented release, without schema defaults."""
    flags = create_store()[schema_name]["keys"][future_key]["keys"]
    assert flags["opt_in_through"]["valid_values"] == list(RELEASES)
    expected = {}
    for name, schema in flags.items():
        assert "default" not in schema
        if name == "opt_in_through":
            continue
        assert schema["type"] == "bool"
        version = schema["description"].splitlines()[0].removeprefix("Available from AVD ").removesuffix(".")
        expected[name] = tuple(int(part) for part in version.split("."))
    actual = {name: since for since, names in FUTURE_SETTINGS[future_key].items() for name in names}
    assert len(actual) == sum(len(names) for names in FUTURE_SETTINGS[future_key].values())
    assert actual == expected
    assert all("default" not in field for field in model._fields[future_key]["type"]._fields.values())


@pytest.mark.parametrize(("model", "future_key", "schema_name"), NAMESPACES)
@pytest.mark.parametrize("version", [None, *RELEASES])
@pytest.mark.parametrize("null_flags", [False, True])
def test_version_defaults(model: type[AVDDesign | EOSConfig], future_key: str, schema_name: str, version: str | None, null_flags: bool) -> None:
    """Challenge every cumulative boundary against release information in the schema."""
    inputs = {} if version is None else {future_key: {"opt_in_through": version}}
    if null_flags:
        flags = create_store()[schema_name]["keys"][future_key]["keys"]
        inputs.setdefault(future_key, {}).update({name: None for name in flags if name != "opt_in_through"})
    original = deepcopy(inputs)
    loaded = model._from_dict(inputs)
    if model is EOSConfig:
        assert loaded._as_dict() == inputs
        settings = resolve_future_flags(loaded.eos_config_future._as_dict(), future_key)
    else:
        assert loaded.avd_design_future._as_dict() == inputs.get(future_key, {})
        settings = resolve_design_future_flags(loaded).avd_design_future._as_dict()
    for name, schema in create_store()[schema_name]["keys"][future_key]["keys"].items():
        if name == "opt_in_through":
            continue
        introduced = schema["description"].splitlines()[0].removeprefix("Available from AVD ").removesuffix(".")
        expected = version is not None and tuple(map(int, introduced.split("."))) <= tuple(map(int, version.split(".")))
        assert bool(settings.get(name)) is expected
    assert inputs == original


@pytest.mark.parametrize("version", RELEASES)
@pytest.mark.parametrize("future_key", ["avd_design_future", "eos_config_future"])
def test_namespaces_are_independent(version: str, future_key: str) -> None:
    other_key = "eos_config_future" if future_key == "avd_design_future" else "avd_design_future"
    loaded = AVDDesign._from_dict({future_key: {"opt_in_through": version}})
    assert getattr(loaded, other_key)._as_dict() == {}
    assert getattr(loaded, future_key).opt_in_through == version


def test_different_namespace_versions_and_overrides() -> None:
    inputs = {
        "avd_design_future": {"opt_in_through": "6.2.0", "accept_dhcp_default_route_for_mgmt_ip_dhcp": False, "allow_recursive_profile_inheritance": True},
        "eos_config_future": {"opt_in_through": "6.4.0", "render_spanning_tree_portfast_edge": False, "new_bgp_peer_group_cli_order": True},
    }
    original = deepcopy(inputs)
    loaded = AVDDesign._from_dict(inputs)
    assert loaded.avd_design_future._as_dict() == inputs["avd_design_future"]
    prepared = resolve_design_future_flags(loaded)
    assert prepared.avd_design_future.accept_dhcp_default_route_for_mgmt_ip_dhcp is False
    assert prepared.avd_design_future.allow_recursive_profile_inheritance is True
    assert prepared.avd_design_future.configure_inband_mgmt_ipv6_vrf is True
    assert not prepared.avd_design_future.accept_ra_default_route_for_ipv6_mgmt_ip_auto_config
    # AVD Design carries rendering settings without resolving them.
    assert loaded.eos_config_future._as_dict() == inputs["eos_config_future"]
    rendering = EOSConfig._from_dict({"eos_config_future": loaded.eos_config_future._as_dict()})
    assert rendering.eos_config_future._as_dict() == inputs["eos_config_future"]
    resolved = resolve_future_flags(rendering.eos_config_future._as_dict(), "eos_config_future")
    assert resolved["render_spanning_tree_portfast_edge"] is False
    assert resolved["new_bgp_peer_group_cli_order"] is True
    assert resolved["only_render_separator_with_boot_secret_key"] is True
    assert inputs == original


@pytest.mark.parametrize(("model", "future_key", "schema_name"), NAMESPACES)
def test_all_explicit_opt_outs(model: type[AVDDesign | EOSConfig], future_key: str, schema_name: str) -> None:
    """Every individual flag must be able to override the highest selector."""
    flags = create_store()[schema_name]["keys"][future_key]["keys"]
    inputs = {future_key: {name: False for name in flags if name != "opt_in_through"} | {"opt_in_through": RELEASES[-1]}}
    loaded = model._from_dict(inputs)
    assert getattr(loaded, future_key)._as_dict() == inputs[future_key]
    if model is AVDDesign:
        assert resolve_design_future_flags(loaded).avd_design_future._as_dict() == inputs[future_key]
    else:
        assert resolve_future_flags(loaded.eos_config_future._as_dict(), future_key) == inputs[future_key]


@pytest.mark.parametrize(("model", "future_key", "_schema_name"), NAMESPACES)
@pytest.mark.parametrize("read_unset_flag", [False, True])
def test_model_constructor_does_not_modify_supplied_settings(
    model: type[AVDDesign | EOSConfig], future_key: str, _schema_name: str, read_unset_flag: bool
) -> None:
    settings = model._fields[future_key]["type"](opt_in_through="6.6.0")
    flag = "accept_dhcp_default_route_for_mgmt_ip_dhcp" if model is AVDDesign else "render_spanning_tree_portfast_edge"
    if read_unset_flag:
        assert getattr(settings, flag) is None
    original = settings._as_dict()
    loaded = model(**{future_key: settings})
    assert settings._as_dict() == original
    if model is AVDDesign:
        assert loaded.avd_design_future._as_dict() == original
        prepared = resolve_design_future_flags(loaded)
        assert getattr(prepared.avd_design_future, flag) is True
        assert loaded.avd_design_future._as_dict() == original
    else:
        assert loaded.eos_config_future._as_dict() == original
        assert resolve_future_flags(loaded.eos_config_future._as_dict(), future_key)[flag] is True
    assert getattr(model._from_dict(loaded._as_dict()), future_key) == getattr(loaded, future_key)


def test_design_resolution_preserves_private_settings() -> None:
    inputs = AVDDesign._from_dict({"avd_design_future": {"opt_in_through": "6.6.0", "_note": {"owner": "original"}}})
    before = inputs._as_dict()
    prepared = resolve_design_future_flags(inputs)
    assert prepared.avd_design_future._as_dict()["_note"] == {"owner": "original"}
    prepared.avd_design_future._custom_data["_note"]["owner"] = "prepared"
    assert inputs._as_dict() == before


def test_design_selector_is_resolved_before_facts_for_each_build() -> None:
    inputs = AVDDesign._from_dict(
        {
            "fabric_name": "FABRIC",
            "type": "l3leaf",
            "l3leaf": {
                "nodes": [
                    {
                        "name": "testhost1",
                        "id": 1,
                        "bgp_as": "65000",
                        "loopback_ipv4_pool": "192.168.99.0/24",
                        "vtep_loopback_ipv4_pool": "192.168.199.0/24",
                        "uplink_type": "port-channel",
                    }
                ]
            },
            "avd_design_future": {"opt_in_through": "6.2.0"},
        }
    )
    # The future check raises in facts generation, before structured configuration is built.
    with pytest.raises(AristaAvdInvalidInputsError, match="'underlay_router: true' is not supported with 'uplink_type: port-channel'"):
        get_avd_facts({"testhost1": inputs})
    assert inputs.avd_design_future._as_dict() == {"opt_in_through": "6.2.0"}
    inputs.avd_design_future.opt_in_through = "6.1.0"
    assert "testhost1" in get_avd_facts({"testhost1": inputs})
    assert inputs.avd_design_future._as_dict() == {"opt_in_through": "6.1.0"}


def test_design_selector_is_resolved_with_precomputed_facts_for_each_build() -> None:
    inputs = AVDDesign._from_dict(
        {
            "fabric_name": "FABRIC",
            "devices": [{"name": "testhost1", "type": "l2leaf", "mgmt_ip": "dhcp"}],
            "avd_design_future": {"opt_in_through": "6.1.0"},
        }
    )
    facts = get_avd_facts({"testhost1": inputs})
    for version, expected_dhcp in [("6.2.0", True), ("6.1.0", False), ("6.2.0", True)]:
        inputs.avd_design_future.opt_in_through = version
        config = get_device_structured_config("testhost1", inputs, facts)
        assert bool(config.management_interfaces["Management1"].dhcp_client_accept_default_route) is expected_dhcp
        assert inputs.avd_design_future._as_dict() == {"opt_in_through": version}


@pytest.mark.parametrize("as_model", [False, True])
@pytest.mark.parametrize(
    ("version", "override", "expected_edge"), [(None, None, False), ("6.2.0", None, False), ("6.3.0", None, True), ("6.6.0", False, False)]
)
def test_config_rendering(as_model: bool, version: str | None, override: bool | None, expected_edge: bool) -> None:
    inputs = {"hostname": "test", "ethernet_interfaces": [{"name": "Ethernet1", "spanning_tree_portfast": "edge"}]}
    if version is not None:
        inputs["eos_config_future"] = {"opt_in_through": version}
    if override is not None:
        inputs.setdefault("eos_config_future", {})["render_spanning_tree_portfast_edge"] = override
    original = deepcopy(inputs)
    data = EOSConfig._from_dict(inputs) if as_model else inputs
    output = get_device_config(data, configuration=ConfigRenderConfiguration(hide_passwords=True))
    command = "   spanning-tree portfast edge\n" if expected_edge else "   spanning-tree portfast\n"
    assert command in output
    assert inputs == original


@pytest.mark.parametrize("as_model", [False, True])
@pytest.mark.parametrize("override", [None, False])
def test_documentation_rendering(as_model: bool, override: bool | None) -> None:
    inputs = {"hostname": "test", "eos_config_future": {"opt_in_through": "6.3.0"}, "monitor_layer1": {"enabled": False, "logging_mac_fault": True}}
    if override is not None:
        inputs["eos_config_future"]["render_monitor_layer1_without_enabled"] = override
    original = deepcopy(inputs)
    data = EOSConfig._from_dict(inputs) if as_model else inputs
    output = get_device_doc(data, configuration=DocRenderConfiguration(hide_passwords=True))
    assert ("monitor layer1" in output) is (override is None)
    assert inputs == original


@pytest.mark.parametrize(
    ("validator", "future_key"),
    [(validate_inputs, "avd_design_future"), (validate_inputs, "eos_config_future"), (validate_structured_config, "eos_config_future")],
)
@pytest.mark.parametrize("version", [*RELEASES, "6.0.0", "6.7.0", "6.10.0", "6.5", "6.5.1", "6.5.0.dev0", "invalid", "", "6.5.0\n"])
def test_version_validation(validator: Callable[..., ValidatedDataResult], future_key: str, version: str) -> None:
    inputs = {future_key: {"opt_in_through": version}}
    if validator is validate_inputs:
        inputs["fabric_name"] = "FABRIC"
    result = validator(inputs)
    assert (result.validated_data is not None) is (version in RELEASES)
    if version not in RELEASES:
        diagnostics = "\n".join(f"{'.'.join(map(str, error.path))}: {error.message}" for error in result.validation_result.violations)
        assert future_key in diagnostics
        assert "opt_in_through" in diagnostics
        assert "6.1.0" in diagnostics
        assert RELEASES[-1] in diagnostics


@pytest.mark.parametrize(
    ("future_key", "version", "expected_dhcp"),
    [("avd_design_future", "6.1.0", False), ("avd_design_future", "6.2.0", True), ("eos_config_future", "6.6.0", False)],
)
def test_design_behavior_and_rendering_selector_are_independent(future_key: str, version: str, expected_dhcp: bool) -> None:
    inputs = {
        "fabric_name": "FABRIC",
        "devices": [{"name": "testhost1", "type": "l2leaf", "mgmt_ip": "dhcp"}],
        future_key: {"opt_in_through": version},
    }
    facts = get_avd_facts({"testhost1": inputs})
    config = get_device_structured_config("testhost1", inputs, facts)
    assert bool(config.management_interfaces["Management1"].dhcp_client_accept_default_route) is expected_dhcp


@pytest.mark.parametrize("as_model", [False, True])
@pytest.mark.parametrize("future_key", ["avd_design_future", "eos_config_future"])
@pytest.mark.parametrize("override", [False, None])
def test_design_to_config_propagation(as_model: bool, future_key: str, override: bool | None) -> None:
    inputs = {
        "fabric_name": "FABRIC",
        "devices": [{"name": "testhost1", "type": "l2leaf"}],
        future_key: {"opt_in_through": "6.3.0"},
        "custom_structured_configuration_ethernet_interfaces": [{"name": "Ethernet1", "spanning_tree_portfast": "edge"}],
    }
    if future_key == "eos_config_future":
        inputs[future_key]["render_spanning_tree_portfast_edge"] = override
    result = validate_inputs(inputs)
    assert result.validated_data is not None
    assert not result.validation_result.ignored_eos_config_keys
    data = AVDDesign._from_dict(result.validated_data) if as_model else result.validated_data
    facts = get_avd_facts({"testhost1": data})
    config = get_device_structured_config("testhost1", data, facts)
    assert "avd_design_future" not in config._as_dict()
    assert "avd_version" not in config._as_dict()
    if future_key == "avd_design_future":
        assert config.eos_config_future._as_dict() == {}
    else:
        assert config.eos_config_future.opt_in_through == "6.3.0"
        expected_settings = {key: value for key, value in inputs[future_key].items() if value is not None}
        assert config.eos_config_future._as_dict() == expected_settings
        rendering = EOSConfig._from_dict(config._as_dict())
        assert rendering.eos_config_future._as_dict() == expected_settings
        resolved = resolve_future_flags(rendering.eos_config_future._as_dict(), future_key)
        assert resolved["render_spanning_tree_portfast_edge"] is (override is None)
        assert not resolved.get("new_bgp_peer_group_cli_order")
    # Render after a serialization boundary to exercise a separate rendering stage.
    assert "hostname testhost1" in get_device_config(config._as_dict())
    assert ("   spanning-tree portfast edge\n" in get_device_config(config)) is (future_key == "eos_config_future" and override is None)


def test_eos_config_future_override_does_not_mutate_design_inputs() -> None:
    """Merging custom EOS Config settings must preserve the input model's nested custom data."""
    inputs = AVDDesign._from_dict(
        {
            "fabric_name": "FABRIC",
            "devices": [{"name": "testhost1", "type": "l2leaf"}],
            "eos_config_future": {"opt_in_through": "6.3.0", "_note": {"original": True}},
            "custom_structured_configuration_eos_config_future": {"_note": {"added": True}},
        }
    )
    facts = get_avd_facts({"testhost1": inputs})
    config = get_device_structured_config("testhost1", inputs, facts)

    assert config.eos_config_future._as_dict() == {"opt_in_through": "6.3.0", "_note": {"original": True, "added": True}}
    assert inputs.eos_config_future._as_dict() == {"opt_in_through": "6.3.0", "_note": {"original": True}}


@pytest.mark.parametrize("as_model", [False, True])
@pytest.mark.parametrize(
    ("settings", "expected_edge"),
    [
        (None, False),
        ({}, False),
        ({"opt_in_through": None}, False),
        ({"opt_in_through": "6.6.0", "render_spanning_tree_portfast_edge": None}, True),
        ({"opt_in_through": "6.2.0", "render_spanning_tree_portfast_edge": None}, False),
    ],
)
def test_null_settings_follow_selector(as_model: bool, settings: dict | None, expected_edge: bool) -> None:
    inputs = {"hostname": "test", "eos_config_future": settings, "ethernet_interfaces": [{"name": "Ethernet1", "spanning_tree_portfast": "edge"}]}
    data = EOSConfig._from_dict(inputs) if as_model else inputs
    command = "   spanning-tree portfast edge\n" if expected_edge else "   spanning-tree portfast\n"
    assert command in get_device_config(data)


@pytest.mark.parametrize("renderer", [get_device_config, get_device_doc])
def test_reading_unset_flag_does_not_change_rendering(renderer: Callable[..., str]) -> None:
    inputs = {
        "hostname": "test",
        "ethernet_interfaces": [{"name": "Ethernet1", "spanning_tree_portfast": "edge"}],
        "monitor_layer1": {"enabled": False, "logging_mac_fault": True},
        "eos_config_future": {"opt_in_through": "6.3.0"},
    }
    model = EOSConfig._from_dict(inputs)
    expected = renderer(model)
    assert "spanning-tree portfast edge" in expected
    assert "monitor layer1" in expected
    assert model.eos_config_future.render_spanning_tree_portfast_edge is None
    assert model.eos_config_future.render_monitor_layer1_without_enabled is None
    before_render = model._as_dict()
    assert renderer(model) == expected
    assert model._as_dict() == before_render
