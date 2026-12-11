# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
"""
Testing get_avd_facts and get_device_structured_config for the variations of supported inputs.

Only covering variants not already handled in e2e-test-avd,
and just testing that we don't raise.
"""

from copy import deepcopy

import pytest

from pyavd import get_avd_facts, get_device_structured_config
from pyavd._eos_designs.eos_designs_facts.schema import EosDesignsFacts
from pyavd._eos_designs.shared_utils import SharedUtils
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


@pytest.mark.parametrize("mlag_source", ["nodes", "group_nodes", "group", "defaults", "implicit"])
def test_shared_node_group_uses_each_members_mlag_configuration(mlag_source: str) -> None:
    """Select MLAG peers using each member's inputs, including settings inherited from host variables."""
    hostnames = ["leaf1", "leaf2", "leaf3", "leaf4"]
    base_inputs = {
        "fabric_name": "FABRIC",
        "type": "l2leaf",
        "avd_design_future": {"allow_mlag_in_shared_node_groups": True},
        "l2leaf": {
            "defaults": {
                "platform": "vEOS-LAB",
                "uplink_interfaces": [],
                "uplink_switches": [],
                "mlag_interfaces": ["Ethernet50", "Ethernet51"],
                "mlag_peer_ipv4_pool": "10.255.251.0/24",
            },
            "node_groups": [{"group": "SHARED", "nodes": [{"name": name, "id": index} for index, name in enumerate(hostnames, start=1)]}],
        },
    }
    all_inputs = {}
    for hostname in hostnames:
        inputs = deepcopy(base_inputs)
        enabled = hostname in hostnames[:2]
        node_type = inputs["l2leaf"]
        node_group = node_type["node_groups"][0]
        match mlag_source:
            case "nodes":
                node_type["nodes"] = [{"name": hostname, "mlag": enabled}]
            case "group_nodes":
                next(node for node in node_group["nodes"] if node["name"] == hostname)["mlag"] = enabled
            case "group":
                node_group["mlag"] = enabled
            case "defaults":
                node_type["defaults"]["mlag"] = enabled
            case "implicit":
                if not enabled:
                    node_type["defaults"]["mlag"] = False
        all_inputs[hostname] = inputs

    facts = get_avd_facts(all_inputs=all_inputs)

    for hostname, peer in zip(hostnames, ["leaf2", "leaf1", None, None], strict=True):
        assert facts[hostname].mlag_enabled is (peer is not None)
        assert facts[hostname].mlag_peer == peer
        structured_config = get_device_structured_config(hostname, all_inputs[hostname], facts)
        assert bool(structured_config.mlag_configuration) is (peer is not None)


@pytest.mark.parametrize("allow_shared_groups", [False, True])
@pytest.mark.parametrize("member_count", [1, 2, 3])
def test_node_group_mlag_member_count(member_count: int, allow_shared_groups: bool) -> None:
    """Keep singleton groups standalone, preserve pairs, and validate larger groups with MLAG omitted."""
    hostnames = [f"leaf{index}" for index in range(1, member_count + 1)]
    inputs = {
        "fabric_name": "FABRIC",
        "type": "l2leaf",
        "avd_design_future": {"allow_mlag_in_shared_node_groups": allow_shared_groups},
        "l2leaf": {
            "defaults": {
                "mlag_interfaces": ["Ethernet50", "Ethernet51"],
                "mlag_peer_ipv4_pool": "10.255.251.0/24",
            },
            "node_groups": [{"group": "GROUP", "nodes": [{"name": name, "id": index} for index, name in enumerate(hostnames, start=1)]}],
        },
    }
    all_inputs = {hostname: deepcopy(inputs) for hostname in hostnames}

    if allow_shared_groups and member_count > 2:
        with pytest.raises(AristaAvdInvalidInputsError, match="has 3 nodes with 'mlag: true'"):
            get_avd_facts(all_inputs=all_inputs)
        return

    facts = get_avd_facts(all_inputs=all_inputs)

    for hostname in hostnames:
        peer = next(name for name in hostnames if name != hostname) if member_count == 2 else None
        assert facts[hostname].mlag_peer == peer
        structured_config = get_device_structured_config(hostname, deepcopy(inputs), facts)
        assert bool(structured_config.mlag_configuration) is (peer is not None)


@pytest.mark.parametrize("wan_ha_enabled", [None, False, True])
@pytest.mark.parametrize("member_count", [1, 2, 3])
def test_wan_ha_keeps_two_member_node_group_contract(member_count: int, wan_ha_enabled: bool | None) -> None:
    """The shared MLAG option must not change WAN HA peer selection when MLAG is omitted."""
    hostnames = [f"wan{index}" for index in range(1, member_count + 1)]
    inputs = {
        "fabric_name": "FABRIC",
        "type": "wan_router",
        "wan_mode": "cv-pathfinder",
        "avd_design_future": {"allow_mlag_in_shared_node_groups": True},
        "wan_router": {"node_groups": [{"group": "WAN", "nodes": [{"name": hostname} for hostname in hostnames]}]},
    }
    if wan_ha_enabled is not None:
        inputs["wan_router"]["node_groups"][0]["wan_ha"] = {"enabled": wan_ha_enabled}
    peer_facts = {hostname: EosDesignsFacts(mlag_enabled=True) for hostname in hostnames}
    for index, hostname in enumerate(hostnames):
        shared_utils = SharedUtils(hostname=hostname, hostvars={}, inputs=AVDDesign._from_dict(deepcopy(inputs)), templar=None, peer_facts=peer_facts)
        enabled = member_count == 2 and wan_ha_enabled is True
        peer = next(name for name in hostnames if name != hostname) if member_count == 2 else None
        assert shared_utils.wan_ha is enabled
        assert shared_utils.node_group_is_primary_and_peer_hostname == ((index == 0, peer) if peer else None)
        assert shared_utils.wan_ha_peer == (peer if enabled else None)
        assert shared_utils.mlag is False


@pytest.mark.parametrize("member_count", [2, 3])
@pytest.mark.parametrize("reverse_input_order", [False, True])
@pytest.mark.parametrize("peer_options", [(True, False), (False, True), (True, True), (False, False)])
def test_shared_node_group_requires_option_on_both_mlag_peers(member_count: int, reverse_input_order: bool, peer_options: tuple[bool, bool]) -> None:
    """Reject mixed options on a shared MLAG pair while preserving legacy pairs and standalone nodes."""
    hostnames = [f"leaf{index}" for index in range(1, member_count + 1)]
    inputs = {
        "fabric_name": "FABRIC",
        "type": "l2leaf",
        "l2leaf": {
            "defaults": {
                "mlag_interfaces": ["Ethernet50", "Ethernet51"],
                "mlag_peer_ipv4_pool": "10.255.251.0/24",
            },
            "node_groups": [{"group": "SHARED", "nodes": [{"name": name, "id": index, "mlag": index <= 2} for index, name in enumerate(hostnames, start=1)]}],
        },
    }
    all_inputs = {}
    for hostname, allow_shared_groups in zip(hostnames, [*peer_options, False][:member_count], strict=True):
        host_inputs = deepcopy(inputs)
        host_inputs["avd_design_future"] = {"allow_mlag_in_shared_node_groups": allow_shared_groups}
        all_inputs[hostname] = host_inputs
    if reverse_input_order:
        all_inputs = dict(reversed(all_inputs.items()))

    if member_count > 2 and peer_options[0] != peer_options[1]:
        with pytest.raises(AristaAvdInvalidInputsError, match="allow_mlag_in_shared_node_groups") as error:
            get_avd_facts(all_inputs=all_inputs)
        disabled_peer = "leaf1" if not peer_options[0] else "leaf2"
        assert f"disabled on '{disabled_peer}'" in str(error.value)
        return

    facts = get_avd_facts(all_inputs=all_inputs)
    mlag_enabled = member_count == 2 or all(peer_options)
    for index, hostname in enumerate(hostnames):
        peer = hostnames[not index] if mlag_enabled and index < 2 else None
        assert facts[hostname].mlag_peer == peer
        structured_config = get_device_structured_config(hostname, all_inputs[hostname], facts)
        assert bool(structured_config.mlag_configuration) is (peer is not None)
