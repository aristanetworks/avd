# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
"""SVI OSPF settings must follow the VRF's `ospf.nodes` filter, like the OSPF process itself does."""

from typing import Any

import pytest

from pyavd import get_avd_facts, get_device_structured_config
from pyavd._errors import AristaAvdHostInvalidInputsError


def _inputs(ospf_nodes: list[str], *, default_vrf_with_underlay: bool = False) -> dict:
    inputs = {
        "fabric_name": "FABRIC",
        "type": "l3leaf",
        "l3leaf": {
            "defaults": {"loopback_ipv4_pool": "198.51.100.0/24", "vtep_loopback_ipv4_pool": "203.0.113.0/24", "bgp_as": "65001"},
            "nodes": [{"name": "testhost1", "id": 1}],
        },
        "network_services_l3": True,
        "tenants": [
            {
                "name": "Tenant_A",
                "mac_vrf_vni_base": 10000,
                "vrfs": [
                    {
                        "name": "VRF_A",
                        "vrf_id": 10,
                        "ospf": {"enabled": True, "nodes": ospf_nodes, "process_id": 200},
                        "svis": [
                            {
                                "id": 100,
                                "name": "Vlan100",
                                "enabled": True,
                                "nodes": [{"node": "testhost1", "ip_address": "192.0.2.1/24"}],
                                "ospf": {"enabled": True, "area": "0.0.0.1"},
                            },
                        ],
                    },
                ],
            },
        ],
    }
    if default_vrf_with_underlay:
        # The default VRF shares the underlay OSPF process, so the process exists on testhost1 whatever `ospf.nodes` says.
        inputs["underlay_routing_protocol"] = "ospf"
        inputs["underlay_ospf_process_id"] = 200
        vrf = inputs["tenants"][0]["vrfs"][0]
        vrf["name"] = "default"
    return inputs


def _vlan100(ospf_nodes: list[str], *, default_vrf_with_underlay: bool = False) -> tuple[Any, Any]:
    inputs = _inputs(ospf_nodes, default_vrf_with_underlay=default_vrf_with_underlay)
    facts = get_avd_facts(all_inputs={"testhost1": inputs}, all_hostvars=None)
    config = get_device_structured_config("testhost1", inputs, facts)
    return config, next(i for i in config.vlan_interfaces if i.name == "Vlan100")


def test_svi_ospf_skipped_when_host_not_in_vrf_ospf_nodes() -> None:
    config, svi = _vlan100(["other_host"])
    assert not config.router_ospf.process_ids
    assert svi.ospf_area is None


def test_svi_ospf_applied_when_host_in_vrf_ospf_nodes() -> None:
    config, svi = _vlan100(["testhost1"])
    assert [p.id for p in config.router_ospf.process_ids] == [200]
    assert svi.ospf_area == "0.0.0.1"


def test_svi_ospf_kept_when_default_vrf_shares_underlay_process() -> None:
    config, svi = _vlan100(["other_host"], default_vrf_with_underlay=True)
    assert [p.id for p in config.router_ospf.process_ids] == [200]
    assert svi.ospf_area == "0.0.0.1"


def test_svi_ospf_without_vrf_ospf_raises_with_host() -> None:
    inputs = _inputs(["testhost1"])
    inputs["tenants"][0]["vrfs"][0]["ospf"]["enabled"] = False
    with pytest.raises(AristaAvdHostInvalidInputsError, match="OSPF is enabled on SVI 'Vlan100' but not under") as exc_info:
        get_device_structured_config("testhost1", inputs, get_avd_facts(all_inputs={"testhost1": inputs}, all_hostvars=None))
    assert exc_info.value.host == "testhost1"
