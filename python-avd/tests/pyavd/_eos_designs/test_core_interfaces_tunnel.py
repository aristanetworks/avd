# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

from ipaddress import IPv4Interface
from types import SimpleNamespace
from typing import Any

import pytest

from pyavd._eos_cli_config_gen.schema import EosCliConfigGen
from pyavd._eos_designs.schema import EosDesigns
from pyavd._eos_designs.structured_config.core_interfaces_and_l3_edge.static_routes import StaticRoutesMixin
from pyavd._eos_designs.structured_config.core_interfaces_and_l3_edge.utils import UtilsMixin
from pyavd._errors import AristaAvdInvalidInputsError


class _StubTunnelHelper(UtilsMixin, StaticRoutesMixin):
    """Minimal harness to exercise UtilsMixin and StaticRoutesMixin without full fabric setup."""

    def __init__(self, core_interfaces_dict: dict[str, Any], hostname: str = "node1") -> None:
        self.data_model = "core_interfaces"
        self.inputs_data = EosDesigns.CoreInterfaces._from_dict(core_interfaces_dict)
        self.shared_utils = SimpleNamespace(
            hostname=hostname,
            underlay_sr=False,
            underlay_ipv6=False,
            get_peer_facts=lambda *_args, **_kwargs: None,
            get_asn=lambda asn: asn,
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
    ("source_ip_cidr", "expected_peer"),
    [
        ("10.0.0.0/31", "10.0.0.1"),
        ("10.0.0.1/31", "10.0.0.0"),
        ("192.168.0.254/31", "192.168.0.255"),
        ("192.168.0.255/31", "192.168.0.254"),
        ("10.0.0.1/30", "10.0.0.2"),
        ("10.0.0.2/30", "10.0.0.1"),
        ("172.16.10.5/30", "172.16.10.6"),
        ("172.16.10.6/30", "172.16.10.5"),
    ],
)
def test_get_crypto_peer_ip_valid(source_ip_cidr: str, expected_peer: str) -> None:
    """Derives the other host IP in /30 and /31 subnets."""
    assert UtilsMixin._get_crypto_peer_ip(source_ip_cidr) == expected_peer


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
                    "tunnel": {"mode": "gre", "source_interfaces": ["Ethernet1", "Ethernet1"], "source_ip_pool": "pool_31"},
                },
                {
                    "id": 1,
                    "nodes": ["node1", "node2"],
                    "interfaces": ["Tunnel2", "Tunnel2"],
                    "tunnel": {"mode": "gre", "source_interfaces": ["Ethernet2", "Ethernet2"], "source_ip_pool": "pool_30"},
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
    # Same /31 subnet: peer is directly connected, so no crypto next-hop static route is needed.
    assert data1["crypto_peer_ip"] is None

    link2, data2 = links[1]
    assert list(link2.tunnel.source_ips) == ["172.25.0.1/30", "172.25.0.2/30"]
    assert data2["source_ip"] == "172.25.0.1/30"
    assert data2["peer_source_ip"] == "172.25.0.2"
    assert data2["crypto_peer_ip"] is None


def test_explicit_source_ips_override_pool_without_id() -> None:
    """Explicit source_ips take precedence over inherited source_ip_pool without requiring id."""
    helper = _StubTunnelHelper(
        {
            "p2p_links_ip_pools": [{"name": "pool_31", "ipv4_pool": "172.24.0.0/24"}],
            "p2p_links_profiles": [{"name": "gre_prof", "tunnel": {"mode": "gre", "source_ip_pool": "pool_31"}}],
            "p2p_links": [
                {
                    "profile": "gre_prof",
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
                        "port_channel": {"mode": "active"},
                        "tunnel": {"mode": "gre", "source_interfaces": ["Ethernet1", "Ethernet1"], "source_ips": ["192.168.0.0/31", "192.168.1.0/31"]},
                    }
                ],
            },
            "'tunnel' is not supported .* when 'port_channel' is configured",
        ),
    ],
)
def test_tunnel_validation_errors(core_interfaces_dict: dict[str, Any], match: str) -> None:
    """Invalid tunnel p2p_link configurations raise clear AristaAvdInvalidInputsError messages."""
    helper = _StubTunnelHelper(core_interfaces_dict)
    with pytest.raises(AristaAvdInvalidInputsError, match=match):
        _ = helper._filtered_p2p_links


def test_static_routes_generated_only_for_remote_tunnel_endpoints() -> None:
    """Static route is generated for remote crypto endpoints and omitted for same-subnet source IPs."""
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
    assert routes[0].name == "Tunnel endpoint node2"
