# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

from ipaddress import IPv4Interface
from types import SimpleNamespace
from typing import Any, Literal

import pytest

from pyavd._eos_cli_config_gen.schema import EosCliConfigGen
from pyavd._eos_designs.schema import EosDesigns
from pyavd._eos_designs.structured_config.core_interfaces_and_l3_edge.ethernet_interfaces import EthernetInterfacesMixin
from pyavd._eos_designs.structured_config.core_interfaces_and_l3_edge.static_routes import StaticRoutesMixin
from pyavd._eos_designs.structured_config.core_interfaces_and_l3_edge.tunnel_interfaces import TunnelInterfacesMixin
from pyavd._eos_designs.structured_config.core_interfaces_and_l3_edge.utils import UtilsMixin
from pyavd._eos_designs.structured_config.parent_interfaces import ParentInterfacesTracker
from pyavd._errors import AristaAvdInvalidInputsError
from pyavd._utils.undefined import Undefined, UndefinedType


class _StubTunnelHelper(EthernetInterfacesMixin, TunnelInterfacesMixin, StaticRoutesMixin, UtilsMixin):
    """Minimal harness to exercise core_interfaces_and_l3_edge tunnel mixins without full fabric setup."""

    def __init__(
        self,
        data_dict: dict[str, Any],
        hostname: str = "node1",
        data_model: Literal["core_interfaces", "l3_edge"] = "core_interfaces",
        p2p_uplinks_mtu: int = 1600,
        validate_state_result: bool | UndefinedType = Undefined,
        all_fabric_devices: set[str] | None = None,
    ) -> None:
        self.data_model = data_model
        self.inputs = EosDesigns()
        self.inputs_data = EosDesigns.CoreInterfaces._from_dict(data_dict) if data_model == "core_interfaces" else EosDesigns.L3Edge._from_dict(data_dict)
        self.shared_utils = SimpleNamespace(
            hostname=hostname,
            underlay_sr=False,
            underlay_ipv6=False,
            underlay_ospf=False,
            underlay_isis=False,
            underlay_ldp=False,
            mpls_lsr=False,
            p2p_uplinks_mtu=p2p_uplinks_mtu,
            all_fabric_devices=all_fabric_devices if all_fabric_devices is not None else {"node1", "node2"},
            get_peer_facts=lambda *_args, **_kwargs: None,
            get_asn=lambda asn: asn,
            get_interface_mtu=lambda _intf, mtu: mtu,
            interface_descriptions=SimpleNamespace(
                underlay_ethernet_interface=lambda data: f"P2P_LINK_TO_{data.peer.upper()}_{data.peer_interface}",
            ),
        )
        self.structured_config_utils = SimpleNamespace(
            get_interface_speed=lambda speed: speed,
            get_interface_validate_state=lambda **_kwargs: validate_state_result,
            parent_interfaces_tracker=ParentInterfacesTracker(),
        )
        self.custom_structured_configs = SimpleNamespace(
            nested=EosCliConfigGen(),
            list_merge_strategy="append_rp",
        )
        self.structured_config = EosCliConfigGen()


@pytest.mark.parametrize(
    ("cidr", "expected_ip", "expected_prefixlen"),
    [
        ("10.0.0.0/31", "10.0.0.0", 31),
        ("192.168.1.1/30", "192.168.1.1", 30),
        ("172.16.0.10/24", "172.16.0.10", 24),
    ],
)
def test_parse_ipv4_interface_valid(cidr: str, expected_ip: str, expected_prefixlen: int) -> None:
    """Valid IPv4 CIDRs parse to IPv4Interface."""
    iface = UtilsMixin._parse_ipv4_interface(cidr)
    assert isinstance(iface, IPv4Interface)
    assert str(iface.ip) == expected_ip
    assert iface.network.prefixlen == expected_prefixlen


@pytest.mark.parametrize(
    ("cidr", "match"),
    [
        ("10.0.0.1", "must include a subnet mask"),
        ("not-an-ip/31", "Invalid tunnel source IP"),
        ("999.0.0.1/31", "Invalid tunnel source IP"),
        ("10.0.0.1/33", "Invalid tunnel source IP"),
        ("2001:db8::1/127", "must be an IPv4 address with mask"),
        ("2001:db8::/31", "must be an IPv4 address with mask"),
    ],
)
def test_parse_ipv4_interface_invalid(cidr: str, match: str) -> None:
    """Invalid, maskless, or IPv6 strings raise AristaAvdInvalidInputsError."""
    with pytest.raises(AristaAvdInvalidInputsError, match=match):
        UtilsMixin._parse_ipv4_interface(cidr)


@pytest.mark.parametrize(
    ("source_ip", "expected_peer"),
    [
        ("10.0.0.0/31", "10.0.0.1"),
        ("10.0.0.1/31", "10.0.0.0"),
        ("192.168.0.254/31", "192.168.0.255"),
        ("192.168.0.255/31", "192.168.0.254"),
        ("10.0.0.1/30", "10.0.0.2"),
        ("10.0.0.2/30", "10.0.0.1"),
        ("172.16.10.5/30", "172.16.10.6"),
        ("172.16.10.6/30", "172.16.10.5"),
        (IPv4Interface("10.0.0.0/31"), "10.0.0.1"),
        (IPv4Interface("10.0.0.1/30"), "10.0.0.2"),
    ],
)
def test_get_crypto_peer_ip_valid(source_ip: IPv4Interface | str, expected_peer: str) -> None:
    """Derives the other host IP in /30 and /31 subnets from str or IPv4Interface."""
    assert UtilsMixin._get_crypto_peer_ip(source_ip) == expected_peer


@pytest.mark.parametrize(
    ("source_ip_cidr", "match"),
    [
        ("10.0.0.0/30", "not a usable host address in a /30 subnet"),
        ("10.0.0.3/30", "not a usable host address in a /30 subnet"),
        ("10.0.0.1/29", "Only /30 and /31 subnets are supported"),
        ("10.0.0.1/24", "Only /30 and /31 subnets are supported"),
        ("10.0.0.1/32", "Only /30 and /31 subnets are supported"),
        ("10.0.0.1", "must include a subnet mask"),
        ("2001:db8::/31", "must be an IPv4 address with mask"),
        ("2001:db8::1/127", "must be an IPv4 address with mask"),
        ("invalid/31", "Invalid tunnel source IP"),
    ],
)
def test_get_crypto_peer_ip_invalid(source_ip_cidr: str, match: str) -> None:
    """Rejects non-host /30 addresses, unsupported masks, IPv6, and malformed CIDRs."""
    with pytest.raises(AristaAvdInvalidInputsError, match=match):
        UtilsMixin._get_crypto_peer_ip(source_ip_cidr)


def test_resolve_tunnel_source_ips_from_pool_31_and_30() -> None:
    """Resolves /31 and /30 tunnel source IPs from p2p_links_ip_pools."""
    helper = _StubTunnelHelper(
        {
            "p2p_links_ip_pools": [
                {"name": "pool_31", "ipv4_pool": "172.24.0.0/24"},
                {"name": "pool_30", "ipv4_pool": "172.25.0.0/24", "prefix_size": 30},
            ],
            "p2p_links": [
                {
                    "id": 2,
                    "nodes": ["node1", "node2"],
                    "interfaces": ["Tunnel1", "Tunnel1"],
                    "tunnel": {"mode": "gre", "source_interfaces": ["Ethernet1/1", "Ethernet1/1"], "source_ip_pool": "pool_31"},
                },
                {
                    "id": 1,
                    "nodes": ["node1", "node2"],
                    "interfaces": ["Tunnel2", "Tunnel2"],
                    "tunnel": {"mode": "gre", "source_interfaces": ["ethernet2", "Ethernet2"], "source_ip_pool": "pool_30"},
                },
            ],
        }
    )
    links = helper._filtered_p2p_links
    assert len(links) == 2

    link1, data1 = links[0]
    assert list(link1.tunnel.source_ips) == ["172.24.0.2/31", "172.24.0.3/31"]
    assert data1["source_ip"] == "172.24.0.2/31"
    assert data1["peer_source_ip"] == "172.24.0.3"
    assert data1["crypto_peer_ip"] is None

    link2, data2 = links[1]
    assert list(link2.tunnel.source_ips) == ["172.25.0.1/30", "172.25.0.2/30"]
    assert data2["source_ip"] == "172.25.0.1/30"
    assert data2["peer_source_ip"] == "172.25.0.2"
    assert data2["crypto_peer_ip"] is None


def test_tunnel_inherits_profile_with_port_channel_settings_and_overrides_pool() -> None:
    """Profile with port_channel.channel_id_algorithm and source_ip_pool works with tunnel links."""
    helper = _StubTunnelHelper(
        {
            "p2p_links_ip_pools": [{"name": "pool_31", "ipv4_pool": "172.24.0.0/24"}],
            "p2p_links_profiles": [
                {
                    "name": "isis_bb_profile",
                    "port_channel": {"channel_id_algorithm": "p2p_link_id"},
                    "tunnel": {"mode": "gre", "source_ip_pool": "pool_31"},
                }
            ],
            "p2p_links": [
                {
                    "profile": "isis_bb_profile",
                    "nodes": ["node1", "node2"],
                    "interfaces": ["Tunnel10", "Tunnel10"],
                    "tunnel": {
                        "source_interfaces": ["Ethernet10", "Ethernet10"],
                        "source_ips": ["192.168.0.0/31", "192.168.1.0/31"],
                    },
                }
            ],
        }
    )
    links = helper._filtered_p2p_links
    assert len(links) == 1
    _link, data = links[0]
    assert data["source_ip"] == "192.168.0.0/31"
    assert data["peer_source_ip"] == "192.168.1.0"
    assert data["crypto_peer_ip"] == "192.168.0.1"


@pytest.mark.parametrize(
    ("core_interfaces_dict", "match"),
    [
        (
            {
                "p2p_links_ip_pools": [{"name": "pool_31", "ipv4_pool": "172.24.0.0/24"}],
                "p2p_links": [
                    {
                        "nodes": ["node1", "node2"],
                        "interfaces": ["Tunnel1", "Tunnel1"],
                        "tunnel": {"mode": "gre", "source_interfaces": ["Ethernet1", "Ethernet1"], "source_ip_pool": "pool_31"},
                    }
                ],
            },
            r"'id' \(>= 1\) must be set",
        ),
        (
            {
                "p2p_links_ip_pools": [{"name": "pool_31", "ipv4_pool": "172.24.0.0/24"}],
                "p2p_links": [
                    {
                        "id": 0,
                        "nodes": ["node1", "node2"],
                        "interfaces": ["Tunnel1", "Tunnel1"],
                        "tunnel": {"mode": "gre", "source_interfaces": ["Ethernet1", "Ethernet1"], "source_ip_pool": "pool_31"},
                    }
                ],
            },
            r"'id' \(>= 1\) must be set",
        ),
        (
            {
                "p2p_links": [
                    {
                        "id": 1,
                        "nodes": ["node1", "node2"],
                        "interfaces": ["Tunnel1", "Tunnel1"],
                        "tunnel": {"mode": "gre", "source_interfaces": ["Ethernet1", "Ethernet1"], "source_ip_pool": "missing_pool"},
                    }
                ],
            },
            "does not exist in 'core_interfaces.p2p_links_ip_pools'",
        ),
        (
            {
                "p2p_links_ip_pools": [{"name": "v6_only", "ipv6_pool": "2001:db8::/64"}],
                "p2p_links": [
                    {
                        "id": 1,
                        "nodes": ["node1", "node2"],
                        "interfaces": ["Tunnel1", "Tunnel1"],
                        "tunnel": {"mode": "gre", "source_interfaces": ["Ethernet1", "Ethernet1"], "source_ip_pool": "v6_only"},
                    }
                ],
            },
            "must define 'ipv4_pool'",
        ),
        (
            {
                "p2p_links": [
                    {
                        "nodes": ["node1", "node2"],
                        "interfaces": ["Tunnel1", "Tunnel1"],
                        "tunnel": {"source_interfaces": ["Ethernet1", "Ethernet1"], "source_ips": ["192.168.0.0/31", "192.168.1.0/31"]},
                    }
                ],
            },
            "must have 'mode' set",
        ),
        (
            {
                "p2p_links": [
                    {
                        "nodes": ["node1", "node2"],
                        "interfaces": ["Tunnel1", "Tunnel1"],
                        "tunnel": {
                            "mode": "gre",
                            "ipsec_profile": "MY-IPSEC",
                            "source_interfaces": ["Ethernet1", "Ethernet1"],
                            "source_ips": ["192.168.0.0/31", "192.168.1.0/31"],
                        },
                    }
                ],
            },
            "'tunnel.ipsec_profile' is only supported when 'tunnel.mode' is 'ipsec'",
        ),
        (
            {
                "p2p_links": [
                    {
                        "nodes": ["node1", "node2"],
                        "tunnel": {"mode": "gre", "source_interfaces": ["Ethernet1", "Ethernet1"], "source_ips": ["192.168.0.0/31", "192.168.1.0/31"]},
                    }
                ],
            },
            "must have 'interfaces' set for tunnel links",
        ),
        (
            {
                "p2p_links": [
                    {
                        "nodes": ["node1", "node2"],
                        "interfaces": ["Tunnel1", "Tunnel1"],
                        "tunnel": {"mode": "gre", "source_ips": ["192.168.0.0/31", "192.168.1.0/31"]},
                    }
                ],
            },
            "must have 'source_interfaces' set",
        ),
        (
            {
                "p2p_links": [
                    {
                        "nodes": ["node1", "node2"],
                        "interfaces": ["Tunnel1", "Tunnel1"],
                        "tunnel": {"mode": "gre", "source_interfaces": ["Loopback0", "Ethernet1"], "source_ips": ["192.168.0.0/31", "192.168.1.0/31"]},
                    }
                ],
            },
            "Invalid tunnel source interface 'Loopback0'",
        ),
        (
            {
                "p2p_links": [
                    {
                        "nodes": ["node1", "node2"],
                        "interfaces": ["Tunnel1", "Tunnel1"],
                        "tunnel": {"mode": "gre", "source_interfaces": ["Ethernet50", "Ethernet50.10"], "source_ips": ["192.168.0.0/31", "192.168.1.0/31"]},
                    }
                ],
            },
            r"Invalid tunnel source interface 'Ethernet50\.10'",
        ),
        (
            {
                "p2p_links": [
                    {
                        "nodes": ["node1", "node2"],
                        "interfaces": ["Tunnel1", "Tunnel1"],
                        "tunnel": {"mode": "gre", "source_interfaces": ["Ethernet1", "Ethernet1"]},
                    }
                ],
            },
            "must have either 'source_ips' or 'source_ip_pool'",
        ),
        (
            {
                "p2p_links": [
                    {
                        "nodes": ["node1", "node2"],
                        "interfaces": ["Tunnel1", "Tunnel1"],
                        "port_channel": {
                            "mode": "active",
                            "nodes_child_interfaces": [
                                {"node": "node1", "interfaces": ["Ethernet1"]},
                                {"node": "node2", "interfaces": ["Ethernet1"]},
                            ],
                        },
                        "tunnel": {"mode": "gre", "source_interfaces": ["Ethernet1", "Ethernet1"], "source_ips": ["192.168.0.0/31", "192.168.1.0/31"]},
                    }
                ],
            },
            "'tunnel' is not supported .* when 'port_channel' is configured",
        ),
        (
            {
                "p2p_links": [
                    {
                        "nodes": ["node1", "node2"],
                        "interfaces": ["Tunnel1", "Tunnel1"],
                        "tunnel": {"mode": "gre", "source_interfaces": ["Ethernet1", "Ethernet1"], "source_ips": ["192.168.0.0/31", "192.168.0.0/31"]},
                    }
                ],
            },
            "must be distinct",
        ),
        (
            {
                "p2p_links": [
                    {
                        "nodes": ["node1", "node2"],
                        "interfaces": ["Tunnel1", "Tunnel1"],
                        "tunnel": {"mode": "gre", "source_interfaces": ["Ethernet1", "Ethernet1"], "source_ips": ["10.0.0.0/30", "10.0.0.1/30"]},
                    }
                ],
            },
            "not a usable host address in a /30 subnet",
        ),
        (
            {
                "p2p_links": [
                    {
                        "nodes": ["node1", "node2"],
                        "interfaces": ["Tunnel1", "Tunnel1"],
                        "tunnel": {"mode": "gre", "source_interfaces": ["Ethernet1", "Ethernet1"], "source_ips": ["10.0.0.1/30", "10.0.0.3/30"]},
                    }
                ],
            },
            "not a usable host address in a /30 subnet",
        ),
    ],
)
def test_tunnel_validation_errors(core_interfaces_dict: dict[str, Any], match: str) -> None:
    """Invalid tunnel p2p_link configurations raise clear AristaAvdInvalidInputsError messages."""
    helper = _StubTunnelHelper(core_interfaces_dict)
    with pytest.raises(AristaAvdInvalidInputsError, match=match):
        _ = helper._filtered_p2p_links


def test_static_routes_generated_only_for_remote_tunnel_endpoints() -> None:
    """Static route is generated with valid single-token name for remote endpoints and omitted for same-subnet source IPs."""
    helper = _StubTunnelHelper(
        {
            "p2p_links_ip_pools": [{"name": "pool_31", "ipv4_pool": "172.24.0.0/24"}],
            "p2p_links": [
                {
                    "nodes": ["node1", "node2"],
                    "interfaces": ["Tunnel100", "Tunnel100"],
                    "tunnel": {
                        "mode": "gre",
                        "source_interfaces": ["Ethernet50", "Ethernet50"],
                        "source_ips": ["192.168.0.0/31", "192.168.1.0/31"],
                    },
                },
                {
                    "id": 1,
                    "nodes": ["node1", "node2"],
                    "interfaces": ["Tunnel101", "Tunnel101"],
                    "tunnel": {
                        "mode": "gre",
                        "source_interfaces": ["Ethernet51", "Ethernet51"],
                        "source_ip_pool": "pool_31",
                    },
                },
                {
                    "nodes": ["node1", "node2"],
                    "interfaces": ["Ethernet1", "Ethernet1"],
                    "ip": ["10.1.0.0/31", "10.1.0.1/31"],
                },
            ],
        }
    )
    helper.static_routes()
    routes = list(helper.structured_config.static_routes)
    assert len(routes) == 1
    assert routes[0].prefix == "192.168.1.0/32"
    assert routes[0].next_hop == "192.168.0.1"
    assert routes[0].name == "TUNNEL_ENDPOINT_node2"
    assert " " not in routes[0].name


def test_shared_source_interface_matching_ip_succeeds() -> None:
    """Multiple tunnels to different peers can share one physical source interface when source_ip matches."""
    helper = _StubTunnelHelper(
        {
            "p2p_links": [
                {
                    "nodes": ["node1", "node2"],
                    "interfaces": ["Tunnel100", "Tunnel100"],
                    "tunnel": {
                        "mode": "gre",
                        "source_interfaces": ["Ethernet50", "Ethernet50"],
                        "source_ips": ["192.168.0.0/31", "192.168.1.0/31"],
                    },
                },
                {
                    "nodes": ["node1", "node3"],
                    "interfaces": ["Tunnel101", "Tunnel101"],
                    "tunnel": {
                        "mode": "gre",
                        "source_interfaces": ["Ethernet50", "Ethernet50"],
                        "source_ips": ["192.168.0.0/31", "192.168.2.0/31"],
                    },
                },
            ],
        }
    )
    helper.ethernet_interfaces()
    helper.tunnel_interfaces()
    helper.static_routes()

    eths = list(helper.structured_config.ethernet_interfaces)
    assert len(eths) == 1
    assert eths[0].name == "Ethernet50"
    assert eths[0].ip_address == "192.168.0.0/31"
    assert len(list(helper.structured_config.tunnel_interfaces)) == 2
    assert len(list(helper.structured_config.static_routes)) == 2


def test_shared_source_interface_conflicting_ip_raises() -> None:
    """Sharing a physical source interface with a different source IP raises AristaAvdInvalidInputsError."""
    helper = _StubTunnelHelper(
        {
            "p2p_links": [
                {
                    "nodes": ["node1", "node2"],
                    "interfaces": ["Tunnel100", "Tunnel100"],
                    "tunnel": {
                        "mode": "gre",
                        "source_interfaces": ["Ethernet50", "Ethernet50"],
                        "source_ips": ["192.168.0.0/31", "192.168.1.0/31"],
                    },
                },
                {
                    "nodes": ["node1", "node3"],
                    "interfaces": ["Tunnel101", "Tunnel101"],
                    "tunnel": {
                        "mode": "gre",
                        "source_interfaces": ["Ethernet50", "Ethernet50"],
                        "source_ips": ["192.168.10.0/31", "192.168.2.0/31"],
                    },
                },
            ],
        }
    )
    with pytest.raises(AristaAvdInvalidInputsError, match=r"Conflicting tunnel source IP '192\.168\.10\.0/31' for shared source interface 'Ethernet50'"):
        helper.ethernet_interfaces()


def test_ethernet_source_interface_mtu_and_metadata_crypto_vs_direct() -> None:
    """Source Ethernet gets p2p_uplinks_mtu; crypto links disable validate_state without peer metadata, direct links mirror validate_state."""
    helper = _StubTunnelHelper(
        {
            "p2p_links_ip_pools": [{"name": "pool_31", "ipv4_pool": "172.24.0.0/24"}],
            "p2p_links": [
                {
                    "nodes": ["node1", "node2"],
                    "interfaces": ["Tunnel100", "Tunnel100"],
                    "speed": "forced 10000full",
                    "mtu": 1400,
                    "tunnel": {
                        "mode": "gre",
                        "source_interfaces": ["Ethernet50", "Ethernet50"],
                        "source_ips": ["192.168.0.0/31", "192.168.1.0/31"],
                    },
                },
                {
                    "id": 1,
                    "nodes": ["node1", "node2"],
                    "interfaces": ["Tunnel101", "Tunnel101"],
                    "tunnel": {
                        "mode": "gre",
                        "source_interfaces": ["Ethernet51", "Ethernet51"],
                        "source_ip_pool": "pool_31",
                    },
                },
            ],
        },
        p2p_uplinks_mtu=9214,
        validate_state_result=False,
    )
    helper.ethernet_interfaces()

    eth50 = helper.structured_config.ethernet_interfaces["Ethernet50"]
    assert eth50.mtu == 9214
    assert eth50.speed == "forced 10000full"
    assert eth50.ip_address == "192.168.0.0/31"
    assert eth50.metadata.validate_state is False
    assert eth50.metadata.peer is None
    assert eth50.metadata.peer_interface is None

    eth51 = helper.structured_config.ethernet_interfaces["Ethernet51"]
    assert eth51.mtu == 9214
    assert eth51.ip_address == "172.24.0.0/31"
    assert eth51.metadata.peer == "node2"
    assert eth51.metadata.peer_interface == "Ethernet51"
    assert eth51.metadata.peer_type == "other"
    assert eth51.metadata.validate_state is False


def test_tunnel_interface_description_ipsec_pmtud_structured_config_and_l3_edge() -> None:
    """TunnelInterfacesMixin renders descriptions, ipsec_profile, path_mtu_discovery, tunnel_structured_config, and l3_edge."""
    helper = _StubTunnelHelper(
        {
            "p2p_links": [
                {
                    "nodes": ["node1", "node2"],
                    "interfaces": ["Tunnel200", "Tunnel201"],
                    "ip": ["10.200.0.0/31", "10.200.0.1/31"],
                    "mtu": 1400,
                    "include_in_underlay_protocol": False,
                    "tunnel": {
                        "mode": "ipsec",
                        "ipsec_profile": "WAN-IPSEC",
                        "path_mtu_discovery": True,
                        "source_interfaces": ["Ethernet50", "Ethernet50"],
                        "source_ips": ["192.168.0.0/31", "192.168.1.0/31"],
                    },
                    "tunnel_structured_config": {"underlay_vrf": "WAN"},
                },
                {
                    "nodes": ["node1", "node2"],
                    "interfaces": ["Tunnel202", "Tunnel203"],
                    "descriptions": ["CUSTOM_{peer}_{interface}_{peer_interface}", "PEER_DESC"],
                    "include_in_underlay_protocol": False,
                    "tunnel": {
                        "mode": "gre",
                        "source_interfaces": ["Ethernet51", "Ethernet51"],
                        "source_ips": ["192.168.2.0/31", "192.168.3.0/31"],
                    },
                },
            ],
        },
        data_model="l3_edge",
    )
    helper.tunnel_interfaces()

    tun200 = helper.structured_config.tunnel_interfaces["Tunnel200"]
    assert tun200.description == "P2P_TUNNEL_TO_NODE2_Tunnel201"
    assert tun200.mtu == 1400
    assert tun200.ip_address == "10.200.0.0/31"
    assert tun200.tunnel_mode == "ipsec"
    assert tun200.ipsec_profile == "WAN-IPSEC"
    assert tun200.path_mtu_discovery is True
    assert tun200.source_interface == "Ethernet50"
    assert tun200.destination == "192.168.1.0"
    assert helper.custom_structured_configs.nested.tunnel_interfaces["Tunnel200"].underlay_vrf == "WAN"

    tun202 = helper.structured_config.tunnel_interfaces["Tunnel202"]
    assert tun202.description == "CUSTOM_node2_Tunnel202_Tunnel203"
    assert tun202.tunnel_mode == "gre"
    assert tun202.ipsec_profile is None
