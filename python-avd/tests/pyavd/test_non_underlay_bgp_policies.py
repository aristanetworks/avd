# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
"""Reproduce BGP policies generated for nodes whose BGP process is disabled."""

import pytest

from pyavd import get_avd_facts, get_device_config, get_device_structured_config, validate_inputs


def render_config(interface_kind: str, address_family: str, overlay_protocol: str, *, underlay_router: bool) -> str:
    peer = "192.0.2.1" if address_family == "ipv4" else "2001:db8:1::1"
    interface = {
        "name": "Ethernet1" if interface_kind == "l3_interfaces" else "Port-Channel1",
        "bgp": {"peer_as": 65001, f"{address_family}_prefix_list_out": "L3-PEER-PREFIXES"},
    }
    if address_family == "ipv4":
        interface.update(ip_address="192.0.2.0/31", peer_ip=peer)
    else:
        interface.update(ipv6_addresses=["2001:db8:1::/127"], peer_ipv6=peer)
    if interface_kind == "l3_port_channels":
        interface["member_interfaces"] = [{"name": "Ethernet1"}]

    inputs = {
        "fabric_name": "FABRIC",
        "type": "device",
        "overlay_routing_protocol": overlay_protocol,
        "underlay_filter_redistribute_connected": True,
        "node_type_keys": [{"key": "device", "type": "device", "underlay_router": underlay_router}],
        f"{address_family}_prefix_list_catalog": [
            {
                "name": "L3-PEER-PREFIXES",
                "sequence_numbers": [{"sequence": 10, "action": "permit 0.0.0.0/0 le 32" if address_family == "ipv4" else "permit ::/0 le 128"}],
            }
        ],
        "device": {
            "nodes": [
                {
                    "name": "device1",
                    "id": 1,
                    "bgp_as": 65000,
                    # Keep a pool so this reproduces on devel independently of PR #7314.
                    "loopback_ipv4_pool": "203.0.113.0/24",
                    interface_kind: [interface],
                }
            ]
        },
    }
    validated = validate_inputs(inputs)
    assert validated.validated_data is not None
    facts = get_avd_facts({"device1": validated.validated_data})
    if not underlay_router:
        assert facts["device1"].router_id is None
        assert facts["device1"].bgp_as is None
    structured_config = get_device_structured_config("device1", validated.validated_data, facts)
    return get_device_config(structured_config)


@pytest.mark.parametrize("interface_kind", ["l3_interfaces", "l3_port_channels"])
@pytest.mark.parametrize("address_family", ["ipv4", "ipv6"])
@pytest.mark.parametrize("overlay_protocol", ["none", "ebgp"])
def test_non_underlay_node_does_not_generate_bgp_policies(interface_kind: str, address_family: str, overlay_protocol: str) -> None:
    config = render_config(interface_kind, address_family, overlay_protocol, underlay_router=False)

    assert "router bgp" not in config
    assert "L3-PEER-PREFIXES" not in config, "BGP-only prefix list was rendered even though no BGP process was generated."
    assert "RM-BGP-" not in config
    assert "PL-LOOPBACKS-EVPN-OVERLAY" not in config
    assert "RM-CONN-2-BGP" not in config


@pytest.mark.parametrize("interface_kind", ["l3_interfaces", "l3_port_channels"])
@pytest.mark.parametrize("address_family", ["ipv4", "ipv6"])
@pytest.mark.parametrize("overlay_protocol", ["none", "ebgp"])
def test_underlay_node_keeps_l3_bgp_peering_and_policies(interface_kind: str, address_family: str, overlay_protocol: str) -> None:
    config = render_config(interface_kind, address_family, overlay_protocol, underlay_router=True)
    peer = "192.0.2.1" if address_family == "ipv4" else "2001:db8:1::1"

    assert "router bgp 65000" in config
    assert f"neighbor {peer} remote-as 65001" in config
    assert "L3-PEER-PREFIXES" in config
    assert "RM-BGP-" in config
