# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

from unittest import mock
from unittest.mock import Mock, PropertyMock

import pytest

from pyavd._eos_designs.eos_designs_facts.schema import EosDesignsFacts
from pyavd._eos_designs.schema import EosDesigns
from pyavd._eos_designs.shared_utils import SharedUtils
from pyavd._errors import AristaAvdInvalidInputsError, AristaAvdMissingVariableError
from pyavd.api.ip_addressing import AvdIpAddressing


def get_ip_addressing(node_config: dict[str, str | None], *, ipv6_numbered: bool = False, template: bool = False) -> AvdIpAddressing:
    """Create an addressing instance with real node configuration and pool accessors."""
    inputs = EosDesigns._from_dict(
        {
            "type": "spine",
            "underlay_ipv6": ipv6_numbered,
            "underlay_ipv6_numbered": ipv6_numbered,
            "node_type_keys": [
                {"key": "spine", "type": "spine", "ip_addressing": {"router_id": "router-id.j2" if template else None}},
            ],
            "spine": {"nodes": [{"name": "spine1", "id": 1, **node_config}]},
        }
    )
    return SharedUtils(hostname="spine1", hostvars={}, inputs=inputs, templar=None, peer_facts={"spine1": EosDesignsFacts(id=1)}).ip_addressing


@pytest.mark.parametrize("pool", [None, ""])
@pytest.mark.parametrize("address", [None, "192.0.2.1"])
def test_loopback_pool_accessor_reports_only_the_missing_pool(pool: str | None, address: str | None) -> None:
    addressing = get_ip_addressing({"loopback_ipv4_pool": pool, "loopback_ipv4_address": address})

    with pytest.raises(AristaAvdMissingVariableError) as exc_info:
        _ = addressing._loopback_ipv4_pool

    assert exc_info.value.variable == "loopback_ipv4_pool"
    assert str(exc_info.value) == "'loopback_ipv4_pool' is required but was not found."


@pytest.mark.parametrize("pool", [None, ""])
def test_vtep_loopback_pool_accessor_reports_missing_pool(pool: str | None) -> None:
    addressing = get_ip_addressing({"vtep_loopback_ipv4_pool": pool})

    with pytest.raises(AristaAvdMissingVariableError) as exc_info:
        _ = addressing._vtep_loopback_ipv4_pool

    assert exc_info.value.variable == "vtep_loopback_ipv4_pool"
    assert str(exc_info.value) == "'vtep_loopback_ipv4_pool' is required but was not found."


def test_router_id_missing_ipv4_pool_explains_the_applicable_inputs() -> None:
    # Supplying router_id_pool must not hide the missing IPv4 loopback pool.
    addressing = get_ip_addressing({"router_id_pool": "192.0.2.0/24"})

    with pytest.raises(AristaAvdInvalidInputsError) as exc_info:
        addressing.router_id()

    assert str(exc_info.value) == "Cannot determine router_id: configure 'loopback_ipv4_pool' or set 'loopback_ipv4_address' explicitly."
    assert isinstance(exc_info.value.__cause__, AristaAvdMissingVariableError)
    assert exc_info.value.__cause__.variable == "loopback_ipv4_pool"


def test_router_id_missing_ipv6_pool_explains_the_applicable_inputs() -> None:
    addressing = get_ip_addressing({"loopback_ipv4_pool": "192.0.2.0/24"}, ipv6_numbered=True)

    with pytest.raises(AristaAvdInvalidInputsError) as exc_info:
        addressing.router_id()

    assert str(exc_info.value) == "Cannot determine router_id: configure 'router_id_pool' or set 'loopback_ipv4_address' explicitly."
    assert isinstance(exc_info.value.__cause__, AristaAvdMissingVariableError)
    assert exc_info.value.__cause__.variable == "router_id_pool"


@pytest.mark.parametrize("ipv6_numbered", [False, True])
def test_router_id_explicit_address_needs_no_pool(*, ipv6_numbered: bool) -> None:
    addressing = get_ip_addressing({"loopback_ipv4_address": "192.0.2.1"}, ipv6_numbered=ipv6_numbered, template=True)

    assert addressing.router_id() == "192.0.2.1"


@pytest.mark.parametrize("ipv6_numbered", [False, True])
@pytest.mark.parametrize("missing_other_pool", [False, True])
def test_router_id_preserves_unrelated_pool_lookup_errors(monkeypatch: pytest.MonkeyPatch, *, ipv6_numbered: bool, missing_other_pool: bool) -> None:
    addressing = get_ip_addressing({}, ipv6_numbered=ipv6_numbered)
    other_pool = "loopback_ipv4_pool" if ipv6_numbered else "router_id_pool"
    error = AristaAvdMissingVariableError(other_pool if missing_other_pool else "custom_pool")
    pool_accessor = "_router_id_pool" if ipv6_numbered else "_loopback_ipv4_pool"
    monkeypatch.setattr(AvdIpAddressing, pool_accessor, PropertyMock(side_effect=error))

    with pytest.raises(AristaAvdMissingVariableError) as exc_info:
        addressing.router_id()

    assert exc_info.value is error


@pytest.mark.parametrize("ipv6_numbered", [False, True])
def test_router_id_preserves_template_errors(monkeypatch: pytest.MonkeyPatch, *, ipv6_numbered: bool) -> None:
    addressing = get_ip_addressing({"loopback_ipv4_pool": "192.0.2.0/24", "router_id_pool": "198.51.100.0/24"}, ipv6_numbered=ipv6_numbered, template=True)
    error = AristaAvdMissingVariableError("template_variable")
    monkeypatch.setattr(addressing, "_template", Mock(side_effect=error))

    with pytest.raises(AristaAvdMissingVariableError) as exc_info:
        addressing.router_id()

    assert exc_info.value is error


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
    ("underlay_ipv6_numbered", "node_defaults", "expected_loopback_ipv4_pool", "expected_router_id_pool"),
    [
        pytest.param(
            True,
            {"router_id_pool": "10.255.1.0/24"},
            None,
            "10.255.1.0/24",
            id="underlay_ipv6_numbered_router_id_pool_only",
        ),
        pytest.param(
            True,
            {"router_id_pool": "10.255.1.0/24", "loopback_ipv4_pool": "10.255.2.0/24"},
            "10.255.2.0/24",
            "10.255.1.0/24",
            id="underlay_ipv6_numbered_both_pools",
        ),
        pytest.param(
            False,
            {"loopback_ipv4_pool": "10.255.2.0/24"},
            "10.255.2.0/24",
            None,
            id="ipv4_underlay_loopback_ipv4_pool_only",
        ),
        pytest.param(
            False,
            {"router_id_pool": "10.255.1.0/24", "loopback_ipv4_pool": "10.255.2.0/24"},
            "10.255.2.0/24",
            "10.255.1.0/24",
            id="ipv4_underlay_both_pools",
        ),
    ],
)
def test_router_id_custom_template_pool(
    underlay_ipv6_numbered: bool, node_defaults: dict, expected_loopback_ipv4_pool: str | None, expected_router_id_pool: str | None
) -> None:
    """Verify router_id custom template receives raw loopback_ipv4_pool and router_id_pool values."""
    hostvars = {
        "inventory_hostname": "leaf1",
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
        loopback_ipv4_pool=expected_loopback_ipv4_pool,
        router_id_pool=expected_router_id_pool,
        loopback_ipv4_offset=0,
    )
