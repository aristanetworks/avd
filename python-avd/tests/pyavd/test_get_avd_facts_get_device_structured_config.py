# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
"""
Testing get_avd_facts and get_device_structured_config for the variations of supported inputs.

Only covering variants not already handled in e2e-test-avd,
and just testing that we don't raise.
"""

import pytest

from pyavd import get_avd_facts, get_device_structured_config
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


@pytest.mark.parametrize("override_node_settings", [False, True])
def test_get_device_structured_config_resolves_spanning_tree_profiles(override_node_settings: bool) -> None:
    device = {"name": "testhost1", "type": "l2leaf", "spanning_tree_settings_profile": "access"}
    if override_node_settings:
        device.update(
            spanning_tree_mode="mstp",
            spanning_tree_priority=0,
            spanning_tree_port_id_allocation_port_channel_range={"minimum": 301, "maximum": 1301},
        )
    inputs = {
        "fabric_name": "FABRIC",
        "devices": [device],
        "spanning_tree_settings": {"mode": "rstp", "priority": 32768, "loop_guard_default": True, "edge_port_bpduguard_default": True},
        "spanning_tree_settings_profiles": [
            {
                "profile": "campus",
                "mode": "rapid-pvst",
                "priority": 8192,
                "port_id_allocation_port_channel_range": {"minimum": 201, "maximum": 1201},
            },
            {"profile": "access", "parent_profile": "campus", "priority": 16384, "edge_port_bpduguard_default": False},
        ],
    }
    avd_facts = get_avd_facts(all_inputs={"testhost1": inputs}, all_hostvars=None)

    spanning_tree = get_device_structured_config("testhost1", inputs, avd_facts).spanning_tree

    assert spanning_tree.loop_guard_default is True
    assert spanning_tree.edge_port.bpduguard_default is None
    if override_node_settings:
        assert spanning_tree.mode == "mstp"
        assert spanning_tree.mst_instances._dump() == [{"id": "0", "priority": 0}]
        assert not spanning_tree.rapid_pvst_instances
        assert spanning_tree.port_id_allocation_port_channel_range._dump() == {"minimum": 301, "maximum": 1301}
    else:
        assert spanning_tree.mode == "rapid-pvst"
        assert spanning_tree.rapid_pvst_instances._dump() == [{"id": "1-4094", "priority": 16384}]
        assert not spanning_tree.mst_instances
        assert spanning_tree.port_id_allocation_port_channel_range._dump() == {"minimum": 201, "maximum": 1201}
