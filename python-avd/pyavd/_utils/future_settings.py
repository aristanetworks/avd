# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
"""Versioned defaults for future behaviors shared by AVD Design and EOS Config."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from typing import Any


# Keep these versions aligned with the "Available from AVD" descriptions in the schemas.
# TODO: Replace this mapping with `introduced_in_version` metadata on each future flag's schema key.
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
        (6, 6, 0): (
            "configure_management_eapi_ipv4_acl_from_catalog",
            "configure_monitor_session_ipv4_acl_from_catalog",
            "configure_monitor_session_ipv6_acl_from_catalog",
            "configure_monitor_session_mac_acl_from_catalog",
            "configure_snmp_settings_vrfs_ipv4_acl_from_catalog",
            "configure_ssh_settings_vrfs_ipv4_acl_from_catalog",
            "remove_mpls_lsr_dependency_for_mpls_overlay_role_server",
        ),
    },
    "eos_config_future": {
        (6, 1, 0): ("new_ip_radius_cli_order", "new_ip_tacacs_cli_order"),
        (6, 2, 0): ("always_render_ip_routing_separator", "only_render_mpls_rsvp_with_settings"),
        (6, 3, 0): ("render_monitor_layer1_without_enabled", "render_spanning_tree_portfast_edge"),
        (6, 4, 0): ("render_combined_separator_for_ipv6_hardware_and_unicast_routing", "only_render_separator_with_boot_secret_key"),
        (6, 5, 0): ("new_bgp_peer_group_cli_order",),
        (6, 6, 0): ("only_render_address_locking_with_settings",),
    },
}


def resolve_future_flags(settings: dict[str, Any], future_key: str) -> dict[str, Any]:
    """Return resolved flag settings; null is unset and explicit booleans take precedence. Inputs must be schema-validated."""
    resolved = {key: value for key, value in settings.items() if value is not None}
    if (version := settings.get("opt_in_through")) is None:
        return resolved
    selected_version = tuple(map(int, version.split(".")))
    for since, flags in FUTURE_SETTINGS[future_key].items():
        if since <= selected_version:
            for flag in flags:
                resolved.setdefault(flag, True)
    return resolved
