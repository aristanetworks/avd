# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
"""
Testing get_avd_facts and get_device_structured_config for the variations of supported inputs.

Covering API input variants and validation behavior not already handled in e2e-test-avd.
"""

import pytest

from pyavd import get_avd_facts, get_device_structured_config, validate_inputs
from pyavd._errors import AristaAvdHostInvalidInputsError
from pyavd._utils.undefined import Undefined, UndefinedType
from pyavd.api.schemas import AVDDesign

INPUTS = {
    "testhost1": {"fabric_name": "FABRIC", "devices": [{"name": "testhost1", "type": "l2leaf"}]},
}


def test_get_avd_facts_get_device_structured_config_dicts() -> None:
    avd_facts = get_avd_facts(all_inputs=INPUTS, all_hostvars=None)
    assert len(avd_facts) == len(INPUTS)

    for hostname, hostvars in INPUTS.items():
        structured_config = get_device_structured_config(hostname, hostvars, avd_facts, hostvars=None)
        assert structured_config.hostname == hostname


def test_get_avd_facts_get_device_structured_config_models() -> None:
    models = {name: AVDDesign._load(hostvars) for name, hostvars in INPUTS.items()}
    avd_facts = get_avd_facts(all_inputs=models, all_hostvars=INPUTS)
    assert len(avd_facts) == len(INPUTS)

    for hostname, model in models.items():
        structured_config = get_device_structured_config(hostname, model, avd_facts, hostvars=INPUTS[hostname])
        assert structured_config.hostname == hostname


def test_get_device_structured_config_resolves_dns_profiles() -> None:
    inputs = {
        "fabric_name": "FABRIC",
        "devices": [{"name": "testhost1", "type": "l2leaf", "dns_settings_profile": "testhost1_dns_profile"}],
        "dns_settings": {"servers": [{"ip_address": "192.0.2.53", "vrf": "default", "priority": 1}]},
        "dns_settings_profiles": [
            {
                "profile": "testhost1_dns_profile",
                "domain": "testhost1.example.com",
                "domain_list": ["testhost1.example.com"],
            },
        ],
    }
    avd_facts = get_avd_facts(all_inputs={"testhost1": inputs}, all_hostvars=None)

    structured_config = get_device_structured_config("testhost1", inputs, avd_facts)

    assert structured_config.dns_domain == "testhost1.example.com"
    assert list(structured_config.domain_list) == ["testhost1.example.com"]


@pytest.mark.parametrize(
    ("parent_selector", "child_selector", "parent_first", "expected_host"),
    [
        pytest.param("use_mgmt_ip", Undefined, False, "192.0.2.10", id="inherit-parent-selector"),
        pytest.param("use_mgmt_ip", Undefined, True, "192.0.2.10", id="inherit-parent-selector-parent-first"),
        pytest.param("use_mgmt_ip", "use_ansible_host", False, None, id="child-inventory-override"),
        pytest.param("use_mgmt_ip", "use_inband_mgmt_ip", False, "192.0.2.20", id="child-management-override"),
        pytest.param("use_mgmt_ip", None, False, None, id="child-null-inventory-fallback"),
        pytest.param(Undefined, Undefined, False, None, id="inventory-fallback-after-inheritance"),
    ],
)
def test_get_device_structured_config_resolves_anta_host_after_validation(
    parent_selector: str | UndefinedType, child_selector: str | UndefinedType | None, parent_first: bool, expected_host: str | None
) -> None:
    """Preserve omitted address selectors through validation and apply the fallback after profile inheritance."""
    parent_profile = {"name": "parent"}
    child_profile = {"name": "child", "parent_profile": "parent"}
    if parent_selector is not Undefined:
        parent_profile["anta_host"] = parent_selector
    if child_selector is not Undefined:
        child_profile["anta_host"] = child_selector
    inputs = {
        "fabric_name": "FABRIC",
        "devices": [
            {"name": "testhost1", "type": "l2leaf", "id": 1, "mgmt_ip": "192.0.2.10/24", "inband_mgmt_ip": "192.0.2.20/24", "validation_profile": "child"}
        ],
        "validation_profiles": [parent_profile, child_profile] if parent_first else [child_profile, parent_profile],
    }
    validated = validate_inputs(inputs)
    assert validated.validation_result.violations == []
    assert validated.validated_data is not None
    model = AVDDesign._from_dict(validated.validated_data)
    if child_selector is Undefined:
        validated_child_profile = next(profile for profile in validated.validated_data["validation_profiles"] if profile["name"] == "child")
        assert "anta_host" not in validated_child_profile
        assert "anta_host" not in model.validation_profiles["child"]._dump()

    facts = get_avd_facts({"testhost1": model})
    structured_config = get_device_structured_config("testhost1", model, facts)

    assert structured_config.metadata.anta_host == expected_host


@pytest.mark.parametrize(
    ("environment", "selector", "management_method", "expected_host"),
    [
        pytest.param("act", "use_mgmt_ip", "oob", "198.51.100.10", id="act-oob-override"),
        pytest.param("act", "use_inband_mgmt_ip", "inband", "192.0.2.20", id="act-inband-ignores-twin-ip"),
        pytest.param("act", "use_default_mgmt_method_ip", "oob", "198.51.100.10", id="act-default-oob-override"),
        pytest.param("act", "use_default_mgmt_method_ip", "inband", "192.0.2.20", id="act-default-inband-ignores-twin-ip"),
        pytest.param("containerlab", "use_mgmt_ip", "oob", "192.0.2.10", id="containerlab-oob-ignores-twin-ip"),
        pytest.param("containerlab", "use_inband_mgmt_ip", "inband", "192.0.2.20", id="containerlab-inband-ignores-twin-ip"),
        pytest.param("act", "use_default_mgmt_method_ip", "none", None, id="act-no-default-management-method"),
        pytest.param("containerlab", "use_default_mgmt_method_ip", "none", None, id="containerlab-no-default-management-method"),
    ],
)
def test_get_device_structured_config_preserves_anta_host_management_source(
    environment: str, selector: str, management_method: str, expected_host: str | None
) -> None:
    """Apply ACT management overrides only when selecting an out-of-band address."""
    inputs = {
        "fabric_name": "FABRIC",
        "default_mgmt_method": management_method,
        "management_eapi": {"enabled": False},
        "digital_twin": {"environment": environment, "fabric": {}},
        "devices": [
            {
                "name": "testhost1",
                "type": "l2leaf",
                "id": 1,
                "platform": "vEOS-lab",
                "mgmt_ip": "192.0.2.10/24",
                "inband_mgmt_ip": "192.0.2.20/24",
                "digital_twin": {"mgmt_ip": "198.51.100.10/24"},
                "validation_profile": "management",
            }
        ],
        "validation_profiles": [{"name": "management", "anta_host": selector}],
    }
    validated = validate_inputs(inputs)
    assert validated.validation_result.violations == []
    assert validated.validated_data is not None
    facts = get_avd_facts({"testhost1": validated.validated_data}, digital_twin=True)

    if management_method == "none":
        with pytest.raises(AristaAvdHostInvalidInputsError, match="'default_mgmt_method' is set to 'none'"):
            get_device_structured_config("testhost1", validated.validated_data, facts, digital_twin=True)
        return

    structured_config = get_device_structured_config("testhost1", validated.validated_data, facts, digital_twin=True)

    assert structured_config.metadata.anta_host == expected_host
