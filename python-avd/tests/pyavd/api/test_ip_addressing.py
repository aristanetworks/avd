# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

from unittest import mock

import pytest

from pyavd._eos_designs.eos_designs_facts.schema import EosDesignsFacts
from pyavd._eos_designs.schema import EosDesigns
from pyavd._eos_designs.shared_utils import SharedUtils
from pyavd.api.ip_addressing import AvdIpAddressing


def _make_ip_addressing(hostvars: dict) -> AvdIpAddressing:
    inputs = EosDesigns._from_dict(hostvars)
    shared_utils = SharedUtils(
        hostname="leaf1",
        hostvars=hostvars,
        inputs=inputs,
        templar=None,
        peer_facts={"leaf1": EosDesignsFacts(id=1)},
    )
    return AvdIpAddressing(hostvars=hostvars, inputs=inputs, shared_utils=shared_utils)


@pytest.mark.parametrize(
    ("fix_enabled", "underlay_ipv6_numbered", "node_defaults", "expected_pool"),
    [
        pytest.param(
            True,
            True,
            {"router_id_pool": "10.255.1.0/24"},
            "10.255.1.0/24",
            id="fix_underlay_ipv6_numbered_router_id_pool_only",
        ),
        pytest.param(
            True,
            True,
            {"router_id_pool": "10.255.1.0/24", "loopback_ipv4_pool": "10.255.2.0/24"},
            "10.255.1.0/24",
            id="fix_underlay_ipv6_numbered_prefers_router_id_pool",
        ),
        pytest.param(
            True,
            False,
            {"loopback_ipv4_pool": "10.255.2.0/24"},
            "10.255.2.0/24",
            id="fix_ipv4_underlay_uses_loopback_ipv4_pool",
        ),
        pytest.param(
            False,
            True,
            {"router_id_pool": "10.255.1.0/24", "loopback_ipv4_pool": "10.255.2.0/24"},
            "10.255.2.0/24",
            id="no_fix_underlay_ipv6_numbered_keeps_loopback_ipv4_pool",
        ),
        pytest.param(
            False,
            False,
            {"loopback_ipv4_pool": "10.255.2.0/24"},
            "10.255.2.0/24",
            id="no_fix_ipv4_underlay_uses_loopback_ipv4_pool",
        ),
    ],
)
def test_router_id_custom_template_pool(fix_enabled: bool, underlay_ipv6_numbered: bool, node_defaults: dict, expected_pool: str) -> None:
    """Verify router_id custom template receives router_id_pool with underlay_ipv6_numbered when the future fix is enabled."""
    hostvars = {
        "inventory_hostname": "leaf1",
        "avd_design_future": {"fix_custom_router_id_template_pool": fix_enabled},
        "type": "l3leaf",
        "underlay_ipv6": underlay_ipv6_numbered,
        "underlay_ipv6_numbered": underlay_ipv6_numbered,
        "node_type_keys": [
            {
                "key": "l3leaf",
                "type": "l3leaf",
                "ip_addressing": {
                    "router_id": "custom_templates/ip_addressing/router-id.j2",
                },
            },
        ],
        "l3leaf": {
            "defaults": node_defaults,
            "nodes": [
                {
                    "name": "leaf1",
                    "id": 1,
                    "bgp_as": "65101",
                },
            ],
        },
    }

    ip_addressing = _make_ip_addressing(hostvars)
    with mock.patch.object(AvdIpAddressing, "_template", return_value="10.255.1.21") as mock_template:
        result = ip_addressing.router_id()

    assert result == "10.255.1.21"
    mock_template.assert_called_once_with(
        "custom_templates/ip_addressing/router-id.j2",
        switch_id=1,
        loopback_ipv4_pool=expected_pool,
        loopback_ipv4_offset=0,
    )
