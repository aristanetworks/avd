# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

from copy import deepcopy
from typing import TYPE_CHECKING

import pytest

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
from pyavd._errors import AristaAvdInvalidInputsError
from pyavd._schema.future_settings import FUTURE_SETTINGS, get_future_defaults, with_future_settings
from pyavd._schema.store import create_store
from pyavd.api.schemas import AVDDesign, EOSConfig

if TYPE_CHECKING:
    from collections.abc import Callable

    from pyavd.api.validation import ValidatedDataResult

RELEASES = ("6.1", "6.2", "6.3", "6.4", "6.5", "6.6")
NAMESPACES = ((AVDDesign, "avd_design_future", "eos_designs"), (EOSConfig, "eos_config_future", "eos_cli_config_gen"))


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
    assert actual == expected
    assert all("default" not in field for field in model._fields[future_key]["type"]._fields.values())


@pytest.mark.parametrize(("model", "future_key", "schema_name"), NAMESPACES)
@pytest.mark.parametrize("version", [None, *RELEASES])
def test_version_defaults(model: type[AVDDesign | EOSConfig], future_key: str, schema_name: str, version: str | None) -> None:
    """Challenge every cumulative boundary against release information in the schema."""
    inputs = {} if version is None else {future_key: {"opt_in_through": version}}
    original = deepcopy(inputs)
    loaded = model._from_dict(inputs)
    if model is EOSConfig:
        assert loaded._as_dict() == inputs
        settings = with_future_settings(loaded._as_dict(), future_key).get(future_key, {})
    else:
        settings = loaded.avd_design_future._as_dict()
    for name, schema in create_store()[schema_name]["keys"][future_key]["keys"].items():
        if name == "opt_in_through":
            continue
        introduced = schema["description"].splitlines()[0].removeprefix("Available from AVD ").removesuffix(".")
        expected = version is not None and tuple(map(int, introduced.split(".")[:2])) <= tuple(map(int, version.split(".")))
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
        "avd_design_future": {"opt_in_through": "6.2", "accept_dhcp_default_route_for_mgmt_ip_dhcp": False, "allow_recursive_profile_inheritance": True},
        "eos_config_future": {"opt_in_through": "6.4", "render_spanning_tree_portfast_edge": False, "new_bgp_peer_group_cli_order": True},
    }
    original = deepcopy(inputs)
    loaded = AVDDesign._from_dict(inputs)
    assert loaded.avd_design_future.accept_dhcp_default_route_for_mgmt_ip_dhcp is False
    assert loaded.avd_design_future.allow_recursive_profile_inheritance is True
    assert loaded.avd_design_future.configure_inband_mgmt_ipv6_vrf is True
    assert not loaded.avd_design_future.accept_ra_default_route_for_ipv6_mgmt_ip_auto_config
    # AVD Design carries rendering settings without resolving them.
    assert loaded.eos_config_future._as_dict() == inputs["eos_config_future"]
    rendering = EOSConfig._from_dict({"eos_config_future": loaded.eos_config_future._as_dict()})
    assert rendering.eos_config_future._as_dict() == inputs["eos_config_future"]
    resolved = with_future_settings(rendering._as_dict(), "eos_config_future")["eos_config_future"]
    assert resolved["render_spanning_tree_portfast_edge"] is False
    assert resolved["new_bgp_peer_group_cli_order"] is True
    assert resolved["only_render_separator_with_boot_secret_key"] is True
    assert inputs == original


@pytest.mark.parametrize(("model", "future_key", "schema_name"), NAMESPACES)
@pytest.mark.parametrize("override", [False, None])
def test_all_explicit_opt_outs(model: type[AVDDesign | EOSConfig], future_key: str, schema_name: str, override: bool | None) -> None:
    """Every individual flag must be able to override the highest selector."""
    flags = create_store()[schema_name]["keys"][future_key]["keys"]
    inputs = {future_key: {name: override for name in flags if name != "opt_in_through"} | {"opt_in_through": "6.6"}}
    loaded = model._from_dict(inputs)
    assert getattr(loaded, future_key)._as_dict() == inputs[future_key]
    assert with_future_settings(loaded._as_dict(), future_key)[future_key] == inputs[future_key]


@pytest.mark.parametrize(("model", "future_key", "_schema_name"), NAMESPACES)
def test_model_constructor_does_not_modify_supplied_settings(model: type[AVDDesign | EOSConfig], future_key: str, _schema_name: str) -> None:
    settings = model._fields[future_key]["type"](opt_in_through="6.6")
    original = settings._as_dict()
    loaded = model(**{future_key: settings})
    assert settings._as_dict() == original == {"opt_in_through": "6.6"}
    if model is AVDDesign:
        assert len(loaded.avd_design_future._as_dict()) > 1
    else:
        assert loaded.eos_config_future._as_dict() == original
    assert getattr(model._from_dict(loaded._as_dict()), future_key) == getattr(loaded, future_key)


@pytest.mark.parametrize("as_model", [False, True])
@pytest.mark.parametrize(("version", "override", "expected_edge"), [(None, None, False), ("6.2", None, False), ("6.3", None, True), ("6.6", False, False)])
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
    inputs = {"hostname": "test", "eos_config_future": {"opt_in_through": "6.3"}, "monitor_layer1": {"enabled": False, "logging_mac_fault": True}}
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
@pytest.mark.parametrize("version", [*RELEASES, "6.0", "6.7", "6.10", "6.5.0", "invalid", "", "6.5\n"])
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
        assert "6.1" in diagnostics
        assert "6.6" in diagnostics


@pytest.mark.parametrize("future_key", ["avd_design_future", "eos_config_future"])
@pytest.mark.parametrize("version", ["6.0", "6.7", "6.5.0", "invalid", "", "6.5\n", 6.5, []])
def test_invalid_version_without_validation(future_key: str, version: object) -> None:
    with pytest.raises(AristaAvdInvalidInputsError, match=rf"{future_key}\.opt_in_through.*6\.1.*6\.6"):
        get_future_defaults(version, future_key)


@pytest.mark.parametrize("renderer", [get_device_config, get_device_doc])
@pytest.mark.parametrize("as_model", [False, True])
def test_rendering_invalid_selector_diagnostic(renderer: Callable, as_model: bool) -> None:
    inputs = {"hostname": "test", "eos_config_future": {"opt_in_through": "6.7"}}
    data = EOSConfig._from_dict(inputs) if as_model else inputs
    with pytest.raises(AristaAvdInvalidInputsError, match=r"eos_config_future\.opt_in_through.*6\.1.*6\.6.*6\.7"):
        renderer(data)


@pytest.mark.parametrize(
    ("future_key", "version", "expected_dhcp"), [("avd_design_future", "6.1", False), ("avd_design_future", "6.2", True), ("eos_config_future", "6.6", False)]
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
def test_design_to_config_propagation(as_model: bool, future_key: str) -> None:
    inputs = {
        "fabric_name": "FABRIC",
        "devices": [{"name": "testhost1", "type": "l2leaf"}],
        future_key: {"opt_in_through": "6.3"},
    }
    if future_key == "eos_config_future":
        inputs[future_key]["new_ip_radius_cli_order"] = False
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
        assert config.eos_config_future.opt_in_through == "6.3"
        assert config.eos_config_future.new_ip_radius_cli_order is False
        assert config.eos_config_future._as_dict() == inputs[future_key]
        rendering = EOSConfig._from_dict(config._as_dict())
        assert rendering.eos_config_future._as_dict() == inputs[future_key]
        resolved = with_future_settings(rendering._as_dict(), future_key)[future_key]
        assert resolved["render_spanning_tree_portfast_edge"] is True
        assert not resolved.get("new_bgp_peer_group_cli_order")
    # Render after a serialization boundary to exercise a separate rendering stage.
    assert "hostname testhost1" in get_device_config(config._as_dict())


@pytest.mark.parametrize("as_model", [False, True])
@pytest.mark.parametrize("settings", [None, {}, {"opt_in_through": None}, {"opt_in_through": "6.6", "render_spanning_tree_portfast_edge": None}])
def test_explicit_null_does_not_enable_flag(as_model: bool, settings: dict | None) -> None:
    inputs = {"hostname": "test", "eos_config_future": settings, "ethernet_interfaces": [{"name": "Ethernet1", "spanning_tree_portfast": "edge"}]}
    data = EOSConfig._from_dict(inputs) if as_model else inputs
    assert "   spanning-tree portfast\n" in get_device_config(data)
