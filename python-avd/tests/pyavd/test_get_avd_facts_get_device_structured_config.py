# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
"""
Testing get_avd_facts and get_device_structured_config for the variations of supported inputs.

Covering variants and failure diagnostics not already handled in e2e-test-avd.
"""

import pytest

from pyavd import get_avd_facts, get_device_config, get_device_structured_config, validate_inputs
from pyavd._errors import AristaAvdInvalidInputsError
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


@pytest.mark.parametrize("pool", [None, "192.0.2.0/24"])
@pytest.mark.parametrize("address", [None, "198.51.100.1"])
@pytest.mark.parametrize("l3_bgp", [False, True])
def test_non_underlay_node_connected_route_filter(pool: str | None, address: str | None, *, l3_bgp: bool) -> None:
    inputs = {
        "fabric_name": "FABRIC",
        "type": "device",
        "overlay_routing_protocol": "ebgp",
        "underlay_filter_redistribute_connected": True,
        "node_type_keys": [{"key": "device", "type": "device", "underlay_router": False}],
        "device": {
            "nodes": [
                {
                    "name": "device1",
                    "id": 1,
                    "bgp_as": 65000,
                    "loopback_ipv4_pool": pool,
                    "loopback_ipv4_address": address,
                    "l3_interfaces": [{"name": "Ethernet1", "ip_address": "192.0.2.0/31", "peer_ip": "192.0.2.1", "bgp": {"peer_as": 65001}}] if l3_bgp else [],
                }
            ]
        },
    }
    validated = validate_inputs(inputs)
    assert validated.validated_data is not None
    facts = get_avd_facts({"device1": validated.validated_data})
    # Explicit loopback input does not create a router ID on non-underlay nodes.
    assert facts["device1"].router_id is None

    if l3_bgp and pool is None:
        with pytest.raises(AristaAvdInvalidInputsError) as exc_info:
            get_device_structured_config("device1", validated.validated_data, facts)
        expected_message = "Cannot build 'PL-LOOPBACKS-EVPN-OVERLAY': 'loopback_ipv4_pool' is required because no effective router ID is available."
        assert str(exc_info.value) == expected_message
        return

    structured_config = get_device_structured_config("device1", validated.validated_data, facts)
    config = get_device_config(structured_config)
    assert "None/32" not in config
    if l3_bgp:
        assert "seq 10 permit 192.0.2.0/24 eq 32" in config
        assert "match ip address prefix-list PL-LOOPBACKS-EVPN-OVERLAY" in config
    else:
        assert "PL-LOOPBACKS-EVPN-OVERLAY" not in config
