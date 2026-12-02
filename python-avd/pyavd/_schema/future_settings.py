# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
"""Versioned defaults for future behaviors shared by AVD Design and EOS Config."""

from __future__ import annotations

from collections import ChainMap
from collections.abc import Mapping
from typing import TYPE_CHECKING

from pyavd._errors import AristaAvdInvalidInputsError
from pyavd._schema.coerce_type import coerce_type
from pyavd._utils.undefined import Undefined

if TYPE_CHECKING:
    from typing import Any

    from pyavd._schema.models.avd_model import AvdModel


# Keep these versions aligned with the "Available from AVD" descriptions in the schemas.
FUTURE_SETTINGS = {
    "avd_design_future": {
        (6, 1, 0): ("remove_redundant_ipv4_unicast_for_peer_groups",),
        (6, 2, 0): (
            "accept_dhcp_default_route_for_mgmt_ip_dhcp",
            "configure_inband_mgmt_ipv6_vrf",
            "consistent_uplink_vlans",
            "fix_radius_server_group_tls",
            "only_configure_ipv6_inband_mgmt_prefix_list_when_used",
            "only_configure_mlag_vrfs_peer_group_when_used",
            "raise_for_port_channels_without_members",
            "raise_for_underlay_router_with_uplink_type_port_channel",
        ),
        (6, 3, 0): (
            "accept_dhcp_default_route_for_inband_mgmt_ip_dhcp",
            "only_configure_pvst_border_when_mode_is_mstp",
            "only_configure_route_map_connected_to_bgp_vrfs_when_used",
        ),
        (6, 4, 0): (
            "accept_ra_default_route_for_ipv6_mgmt_ip_auto_config",
            "fix_address_locking_dhcp_server_interfaces",
            "fix_match_ipv6_prefix_list_on_mlag_route_map",
        ),
        (6, 5, 0): (
            "allow_recursive_profile_inheritance",
            "fix_mlag_ibgp_peering_ipv6_pool",
            "fix_mlag_ibgp_peering_vrfs_address_families",
            "fix_virtual_source_nat_address_families",
            "sort_snmp_acls_and_local_interfaces_by_vrf",
            "only_configure_oob_mgmt_vrf_and_ipv4_static_routes_when_used",
        ),
        (6, 6, 0): ("configure_management_eapi_ipv4_acl_from_catalog", "configure_ssh_settings_vrfs_ipv4_acl_from_catalog"),
    },
    "eos_config_future": {
        (6, 1, 0): ("new_ip_radius_cli_order", "new_ip_tacacs_cli_order"),
        (6, 2, 0): ("always_render_ip_routing_separator", "only_render_mpls_rsvp_with_settings"),
        (6, 3, 0): ("render_monitor_layer1_without_enabled", "render_spanning_tree_portfast_edge"),
        (6, 4, 0): ("render_combined_separator_for_ipv6_hardware_and_unicast_routing", "only_render_separator_with_boot_secret_key"),
        (6, 5, 0): ("new_bgp_peer_group_cli_order",),
    },
}


def get_future_defaults(version: str, future_key: str) -> dict[str, bool]:
    """Get the flags introduced in or before the selected release."""
    if version not in ("6.1", "6.2", "6.3", "6.4", "6.5", "6.6"):
        msg = f"'{future_key}.opt_in_through' must be one of '6.1', '6.2', '6.3', '6.4', '6.5', '6.6'. Got {version!r}."
        raise AristaAvdInvalidInputsError(msg)
    selected_version = (*map(int, version.split(".")), 0)
    return {flag: True for since, flags in FUTURE_SETTINGS[future_key].items() if since <= selected_version for flag in flags}


def with_future_settings(data: Mapping[str, Any], future_key: str) -> Mapping[str, Any]:
    """Overlay versioned defaults without modifying inputs or overriding explicit flags."""
    if (settings := data.get(future_key)) is None or (version := settings.get("opt_in_through")) is None:
        return data
    defaults = get_future_defaults(version, future_key)
    return ChainMap({future_key: ChainMap(settings, defaults)}, data)


def apply_future_settings(model: AvdModel, future_key: str) -> None:
    """Resolve one root model's future settings without modifying caller-owned settings."""
    if (settings := model._get_defined_attr(future_key)) is Undefined or settings is None:
        return
    if isinstance(settings, Mapping):
        if (version := settings.get("opt_in_through")) is None:
            return
        settings = coerce_type(settings, model._fields[future_key]["type"])
    elif settings._created_from_null or (version := settings._get_defined_attr("opt_in_through")) is Undefined or version is None:
        return
    defaults = get_future_defaults(version, future_key)
    settings = settings._deepcopy()
    for flag, value in defaults.items():
        if settings._get_defined_attr(flag) is Undefined:
            setattr(settings, flag, value)
    setattr(model, future_key, settings)
