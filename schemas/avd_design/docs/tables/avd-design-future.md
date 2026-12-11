<!--
  ~ Copyright (c) 2026 Arista Networks, Inc.
  ~ Use of this source code is governed by the Apache License 2.0
  ~ that can be found in the LICENSE file.
  -->
=== "Table"

    | Variable | Type | Required | Default | Value Restrictions | Description |
    | -------- | ---- | -------- | ------- | ------------------ | ----------- |
    | [<samp>avd_design_future</samp>](## "avd_design_future") | Dictionary |  |  |  | Opt-in to future AVD behaviors which will become default behaviors in a future AVD major version.<br>Individual flags are unset by default. Unset flags behave as `false`, unless `opt_in_through` includes the release where the behavior was introduced.<br>Explicit individual values take precedence over `opt_in_through`. |
    | [<samp>&nbsp;&nbsp;opt_in_through</samp>](## "avd_design_future.opt_in_through") | String |  |  | Valid Values:<br>- <code>6.1.0</code><br>- <code>6.2.0</code><br>- <code>6.3.0</code><br>- <code>6.4.0</code><br>- <code>6.5.0</code><br>- <code>6.6.0</code> | Enable all future AVD Design behaviors introduced in the selected AVD release or earlier.<br>This setting only affects `avd_design_future` and does not opt in to behaviors in the other future namespace.<br>Explicit individual settings take precedence, including `false`. A flag set to `null` is treated as unset and follows `opt_in_through`.<br>When omitted, individual behaviors remain disabled unless explicitly enabled. |
    | [<samp>&nbsp;&nbsp;accept_dhcp_default_route_for_mgmt_ip_dhcp</samp>](## "avd_design_future.accept_dhcp_default_route_for_mgmt_ip_dhcp") | Boolean |  |  |  | Available from AVD 6.2.0.<br>Configure management interface to accept DHCP default route when the management IP is set to 'dhcp'. |
    | [<samp>&nbsp;&nbsp;accept_ra_default_route_for_ipv6_mgmt_ip_auto_config</samp>](## "avd_design_future.accept_ra_default_route_for_ipv6_mgmt_ip_auto_config") | Boolean |  |  |  | Available from AVD 6.4.0.<br>Configure management interface to accept Router Advertisement default route when the IPv6 management IP is set to 'auto-config'. |
    | [<samp>&nbsp;&nbsp;accept_dhcp_default_route_for_inband_mgmt_ip_dhcp</samp>](## "avd_design_future.accept_dhcp_default_route_for_inband_mgmt_ip_dhcp") | Boolean |  |  |  | Available from AVD 6.3.0.<br>Configure inband management interface to accept DHCP default route when the inband management IP is set to 'dhcp'. |
    | [<samp>&nbsp;&nbsp;allow_recursive_profile_inheritance</samp>](## "avd_design_future.allow_recursive_profile_inheritance") | Boolean |  |  |  | Available from AVD 6.5.0.<br>Allow `parent_profile` to inherit from its own `parent_profile` in `port_profiles`, `device_profiles`, `svi_profiles` and `l2vlan_profiles`. |
    | [<samp>&nbsp;&nbsp;configure_inband_mgmt_ipv6_vrf</samp>](## "avd_design_future.configure_inband_mgmt_ipv6_vrf") | Boolean |  |  |  | Available from AVD 6.2.0.<br>Configure `inband_mgmt_vrf` for IPv6 inband management. |
    | [<samp>&nbsp;&nbsp;configure_management_eapi_ipv4_acl_from_catalog</samp>](## "avd_design_future.configure_management_eapi_ipv4_acl_from_catalog") | Boolean |  |  |  | Available from AVD 6.6.0.<br>Configure ACLs referenced by `management_eapi.vrfs[].ipv4_acl` from `ipv4_acls` for enabled eAPI VRFs.<br>An error will be raised if the referenced ACL is not defined under `ipv4_acls`.<br>If the referenced ACL is a standard ACL, use `management_eapi.vrfs[].ipv4_standard_acl` instead. |
    | [<samp>&nbsp;&nbsp;configure_snmp_settings_vrfs_ipv4_acl_from_catalog</samp>](## "avd_design_future.configure_snmp_settings_vrfs_ipv4_acl_from_catalog") | Boolean |  |  |  | Available from AVD 6.6.0.<br>Configure ACLs referenced by `snmp_settings.vrfs[].ipv4_acl` from `ipv4_acls`.<br>Applies to all VRFs where `snmp_settings.vrfs[].enable` is set.<br>An error will be raised if the referenced ACL is not defined under `ipv4_acls`.<br>If the referenced ACL is a standard ACL, use `snmp_settings.vrfs[].ipv4_standard_acl` instead. |
    | [<samp>&nbsp;&nbsp;consistent_uplink_vlans</samp>](## "avd_design_future.consistent_uplink_vlans") | Boolean |  |  |  | Available from AVD 6.2.0.<br>Always configure Port-Channel uplinks with consistent 'switchport trunk allowed' on both ends<br>and on all 'uplink_switches' even when available VLANs differ between the 'uplink_switches'. |
    | [<samp>&nbsp;&nbsp;fix_address_locking_dhcp_server_interfaces</samp>](## "avd_design_future.fix_address_locking_dhcp_server_interfaces") | Boolean |  |  |  | Available from AVD 6.4.0.<br>Fix support for `address_locking_settings.dhcp_server_interfaces` and `address_locking_settings.auto_dhcp_server_interfaces`.<br>When enabled, `address_locking_settings.dhcp_server_interfaces`/`address_locking_settings.auto_dhcp_server_interfaces` and `address_locking_settings.local_interface` are mutually exclusive. |
    | [<samp>&nbsp;&nbsp;fix_match_ipv6_prefix_list_on_mlag_route_map</samp>](## "avd_design_future.fix_match_ipv6_prefix_list_on_mlag_route_map") | Boolean |  |  |  | Available from AVD 6.4.0.<br>Fix to properly configure the `RM-CONN-2-BGP-VRFS` route-map with `match ipv6 address prefix-list`<br>instead of `match ip address prefix-list` when using `underlay_ipv6_numbered`. |
    | [<samp>&nbsp;&nbsp;fix_mlag_ibgp_peering_ipv6_pool</samp>](## "avd_design_future.fix_mlag_ibgp_peering_ipv6_pool") | Boolean |  |  |  | Available from AVD 6.5.0.<br>Fix the MLAG iBGP peering BGP neighbor in VRFs when using `underlay_ipv6_numbered`.<br>When enabled, the BGP neighbor is derived from the same IPv6 pool as the MLAG iBGP peering SVI,<br>using `mlag_ibgp_peering_ipv6_pool` when set, and `mlag_ibgp_peering_ipv4_pool` is ignored. |
    | [<samp>&nbsp;&nbsp;fix_mlag_ibgp_peering_vrfs_address_families</samp>](## "avd_design_future.fix_mlag_ibgp_peering_vrfs_address_families") | Boolean |  |  |  | Available from AVD 6.5.0.<br>Fix the BGP address families of the MLAG iBGP peerings in VRFs when using `underlay_ipv6_numbered`.<br>These iBGP sessions run over IPv6, so when enabled:<br>- With `overlay_mlag_rfc5549: false`, the dedicated `bgp_peer_groups.mlag_ipv4_vrfs_peer` peer group activates the IPv6 address family<br>  instead of the IPv4 address family. An error is raised if a VRF with MLAG iBGP peering has IPv4 configured, with either the shared<br>  or the dedicated peer group, since IPv4 routes cannot be exchanged over these sessions without `overlay_mlag_rfc5549: true`.<br>- With `overlay_mlag_rfc5549: true`, both the IPv4 address family (with `next-hop address-family ipv6 originate`) and the IPv6<br>  address family are activated on the MLAG peer group used for VRFs, either the shared `bgp_peer_groups.mlag_ipv4_underlay_peer`<br>  or the dedicated `bgp_peer_groups.mlag_ipv4_vrfs_peer`. `ip routing ipv6 interfaces` is configured globally when using the shared<br>  peer group, and `ip routing ipv6 interfaces vrf <vrf>` and `ipv6 unicast-routing vrf <vrf>` are configured for VRFs with MLAG iBGP peering.<br>  This allows dual-stack VRFs over a numbered IPv6 underlay. |
    | [<samp>&nbsp;&nbsp;fix_radius_server_group_tls</samp>](## "avd_design_future.fix_radius_server_group_tls") | Boolean |  |  |  | Available from AVD 6.2.0.<br>Fix to configure TLS on RADIUS server group members to match their global RADIUS server configurations. |
    | [<samp>&nbsp;&nbsp;fix_virtual_source_nat_address_families</samp>](## "avd_design_future.fix_virtual_source_nat_address_families") | Boolean |  |  |  | Available from AVD 6.5.0.<br>Fix the selection of the addresses used for the IPv4 and IPv6 virtual source-nat of a VRF.<br>When enabled, each address family uses the first loopback in the VRF with an address of that family.<br>The VTEP diagnostic loopback is used first, followed by the VRF loopbacks in input order. |
    | [<samp>&nbsp;&nbsp;only_configure_ipv6_inband_mgmt_prefix_list_when_used</samp>](## "avd_design_future.only_configure_ipv6_inband_mgmt_prefix_list_when_used") | Boolean |  |  |  | Available from AVD 6.2.0.<br>Configure `IPv6-PL-L2LEAF-INBAND-MGMT` prefix list only when it is needed. |
    | [<samp>&nbsp;&nbsp;only_configure_mlag_vrfs_peer_group_when_used</samp>](## "avd_design_future.only_configure_mlag_vrfs_peer_group_when_used") | Boolean |  |  |  | Available from AVD 6.2.0.<br>Configure the `mlag_ipv4_vrfs_peer` BGP peer group only when needed. |
    | [<samp>&nbsp;&nbsp;only_configure_pvst_border_when_mode_is_mstp</samp>](## "avd_design_future.only_configure_pvst_border_when_mode_is_mstp") | Boolean |  |  |  | Available from AVD 6.3.0.<br>PVST border parameters have no effect unless the spanning-tree mode is MSTP.<br>When enabled, AVD renders PVST border configuration only when the spanning-tree mode is set to 'mstp'. |
    | [<samp>&nbsp;&nbsp;only_configure_route_map_connected_to_bgp_vrfs_when_used</samp>](## "avd_design_future.only_configure_route_map_connected_to_bgp_vrfs_when_used") | Boolean |  |  |  | Available from AVD 6.3.0.<br>Configure the 'RM-CONN-2-BGP-VRFS' route map only when it is needed.<br>The route map is skipped when both 'underlay_rfc5549' and 'overlay_mlag_rfc5549' are set,<br>since 'redistribute connected route-map' is not required in that case. |
    | [<samp>&nbsp;&nbsp;raise_for_port_channels_without_members</samp>](## "avd_design_future.raise_for_port_channels_without_members") | Boolean |  |  |  | Available from AVD 6.2.0.<br>Raise an error if an L3 Port-Channel is configured without any member interfaces. |
    | [<samp>&nbsp;&nbsp;raise_for_underlay_router_with_uplink_type_port_channel</samp>](## "avd_design_future.raise_for_underlay_router_with_uplink_type_port_channel") | Boolean |  |  |  | Available from AVD 6.2.0.<br>Raise an error if a node has both 'underlay_router: true' and 'uplink_type: port-channel' set,<br>since this combination is not supported. |
    | [<samp>&nbsp;&nbsp;remove_redundant_ipv4_unicast_for_peer_groups</samp>](## "avd_design_future.remove_redundant_ipv4_unicast_for_peer_groups") | Boolean |  |  |  | Available from AVD 6.1.0.<br>Deactivate the IPv4 unicast Address Family for BGP Peer Groups only when IPv4 is activated by default instead of always deactivating it. |
    | [<samp>&nbsp;&nbsp;sort_snmp_acls_and_local_interfaces_by_vrf</samp>](## "avd_design_future.sort_snmp_acls_and_local_interfaces_by_vrf") | Boolean |  |  |  | Available from AVD 6.5.0.<br>Sort SNMP ACLs and local interfaces by VRF name in the generated configuration. |
    | [<samp>&nbsp;&nbsp;only_configure_oob_mgmt_vrf_and_ipv4_static_routes_when_used</samp>](## "avd_design_future.only_configure_oob_mgmt_vrf_and_ipv4_static_routes_when_used") | Boolean |  |  |  | Available from AVD 6.5.0.<br>Configure OOB management VRF and OOB IPv4 static routes only when OOB management is actually used.<br>When enabled:<br>- AVD renders the OOB management VRF only if `default_mgmt_method` is `oob`, or if `mgmt_ip` / `ipv6_mgmt_ip` is configured.<br>- Setting only `mgmt_interface_vrf` or `mgmt_interface_settings.vrf` does not by itself render the OOB management VRF.<br>- AVD renders OOB IPv4 static routes only when `mgmt_ip` is configured (and other existing route prerequisites are met). |
    | [<samp>&nbsp;&nbsp;configure_monitor_session_ipv4_acl_from_catalog</samp>](## "avd_design_future.configure_monitor_session_ipv4_acl_from_catalog") | Boolean |  |  |  | Available from AVD 6.6.0.<br>When enabled, raise an error if a monitor-session access group of type `ip` references an ACL missing from `ipv4_acls`.<br>Configure the referenced ACL definition from `ipv4_acls` for access groups of type `ip`. |
    | [<samp>&nbsp;&nbsp;configure_monitor_session_mac_acl_from_catalog</samp>](## "avd_design_future.configure_monitor_session_mac_acl_from_catalog") | Boolean |  |  |  | Available from AVD 6.6.0.<br>When enabled, raise an error if a monitor-session access group of type `mac` references an ACL missing from `mac_acls`.<br>Configure the referenced ACL definition from `mac_acls` for access groups of type `mac`. |
    | [<samp>&nbsp;&nbsp;configure_ssh_settings_vrfs_ipv4_acl_from_catalog</samp>](## "avd_design_future.configure_ssh_settings_vrfs_ipv4_acl_from_catalog") | Boolean |  |  |  | Available from AVD 6.6.0.<br>Configure ACLs referenced by `ssh_settings.vrfs[].ipv4_acl` from `ipv4_acls` for enabled SSH VRFs.<br>An error will be raised if the referenced ACL is not defined under `ipv4_acls`.<br>If the referenced ACL is a standard ACL, use `ssh_settings.vrfs[].ipv4_standard_acl` instead. |

=== "YAML"

    ```yaml
    # Opt-in to future AVD behaviors which will become default behaviors in a future AVD major version.
    # Individual flags are unset by default. Unset flags behave as `false`, unless `opt_in_through` includes the release where the behavior was introduced.
    # Explicit individual values take precedence over `opt_in_through`.
    avd_design_future:

      # Enable all future AVD Design behaviors introduced in the selected AVD release or earlier.
      # This setting only affects `avd_design_future` and does not opt in to behaviors in the other future namespace.
      # Explicit individual settings take precedence, including `false`. A flag set to `null` is treated as unset and follows `opt_in_through`.
      # When omitted, individual behaviors remain disabled unless explicitly enabled.
      opt_in_through: <str; "6.1.0" | "6.2.0" | "6.3.0" | "6.4.0" | "6.5.0" | "6.6.0">

      # Available from AVD 6.2.0.
      # Configure management interface to accept DHCP default route when the management IP is set to 'dhcp'.
      accept_dhcp_default_route_for_mgmt_ip_dhcp: <bool>

      # Available from AVD 6.4.0.
      # Configure management interface to accept Router Advertisement default route when the IPv6 management IP is set to 'auto-config'.
      accept_ra_default_route_for_ipv6_mgmt_ip_auto_config: <bool>

      # Available from AVD 6.3.0.
      # Configure inband management interface to accept DHCP default route when the inband management IP is set to 'dhcp'.
      accept_dhcp_default_route_for_inband_mgmt_ip_dhcp: <bool>

      # Available from AVD 6.5.0.
      # Allow `parent_profile` to inherit from its own `parent_profile` in `port_profiles`, `device_profiles`, `svi_profiles` and `l2vlan_profiles`.
      allow_recursive_profile_inheritance: <bool>

      # Available from AVD 6.2.0.
      # Configure `inband_mgmt_vrf` for IPv6 inband management.
      configure_inband_mgmt_ipv6_vrf: <bool>

      # Available from AVD 6.6.0.
      # Configure ACLs referenced by `management_eapi.vrfs[].ipv4_acl` from `ipv4_acls` for enabled eAPI VRFs.
      # An error will be raised if the referenced ACL is not defined under `ipv4_acls`.
      # If the referenced ACL is a standard ACL, use `management_eapi.vrfs[].ipv4_standard_acl` instead.
      configure_management_eapi_ipv4_acl_from_catalog: <bool>

      # Available from AVD 6.6.0.
      # Configure ACLs referenced by `snmp_settings.vrfs[].ipv4_acl` from `ipv4_acls`.
      # Applies to all VRFs where `snmp_settings.vrfs[].enable` is set.
      # An error will be raised if the referenced ACL is not defined under `ipv4_acls`.
      # If the referenced ACL is a standard ACL, use `snmp_settings.vrfs[].ipv4_standard_acl` instead.
      configure_snmp_settings_vrfs_ipv4_acl_from_catalog: <bool>

      # Available from AVD 6.2.0.
      # Always configure Port-Channel uplinks with consistent 'switchport trunk allowed' on both ends
      # and on all 'uplink_switches' even when available VLANs differ between the 'uplink_switches'.
      consistent_uplink_vlans: <bool>

      # Available from AVD 6.4.0.
      # Fix support for `address_locking_settings.dhcp_server_interfaces` and `address_locking_settings.auto_dhcp_server_interfaces`.
      # When enabled, `address_locking_settings.dhcp_server_interfaces`/`address_locking_settings.auto_dhcp_server_interfaces` and `address_locking_settings.local_interface` are mutually exclusive.
      fix_address_locking_dhcp_server_interfaces: <bool>

      # Available from AVD 6.4.0.
      # Fix to properly configure the `RM-CONN-2-BGP-VRFS` route-map with `match ipv6 address prefix-list`
      # instead of `match ip address prefix-list` when using `underlay_ipv6_numbered`.
      fix_match_ipv6_prefix_list_on_mlag_route_map: <bool>

      # Available from AVD 6.5.0.
      # Fix the MLAG iBGP peering BGP neighbor in VRFs when using `underlay_ipv6_numbered`.
      # When enabled, the BGP neighbor is derived from the same IPv6 pool as the MLAG iBGP peering SVI,
      # using `mlag_ibgp_peering_ipv6_pool` when set, and `mlag_ibgp_peering_ipv4_pool` is ignored.
      fix_mlag_ibgp_peering_ipv6_pool: <bool>

      # Available from AVD 6.5.0.
      # Fix the BGP address families of the MLAG iBGP peerings in VRFs when using `underlay_ipv6_numbered`.
      # These iBGP sessions run over IPv6, so when enabled:
      # - With `overlay_mlag_rfc5549: false`, the dedicated `bgp_peer_groups.mlag_ipv4_vrfs_peer` peer group activates the IPv6 address family
      #   instead of the IPv4 address family. An error is raised if a VRF with MLAG iBGP peering has IPv4 configured, with either the shared
      #   or the dedicated peer group, since IPv4 routes cannot be exchanged over these sessions without `overlay_mlag_rfc5549: true`.
      # - With `overlay_mlag_rfc5549: true`, both the IPv4 address family (with `next-hop address-family ipv6 originate`) and the IPv6
      #   address family are activated on the MLAG peer group used for VRFs, either the shared `bgp_peer_groups.mlag_ipv4_underlay_peer`
      #   or the dedicated `bgp_peer_groups.mlag_ipv4_vrfs_peer`. `ip routing ipv6 interfaces` is configured globally when using the shared
      #   peer group, and `ip routing ipv6 interfaces vrf <vrf>` and `ipv6 unicast-routing vrf <vrf>` are configured for VRFs with MLAG iBGP peering.
      #   This allows dual-stack VRFs over a numbered IPv6 underlay.
      fix_mlag_ibgp_peering_vrfs_address_families: <bool>

      # Available from AVD 6.2.0.
      # Fix to configure TLS on RADIUS server group members to match their global RADIUS server configurations.
      fix_radius_server_group_tls: <bool>

      # Available from AVD 6.5.0.
      # Fix the selection of the addresses used for the IPv4 and IPv6 virtual source-nat of a VRF.
      # When enabled, each address family uses the first loopback in the VRF with an address of that family.
      # The VTEP diagnostic loopback is used first, followed by the VRF loopbacks in input order.
      fix_virtual_source_nat_address_families: <bool>

      # Available from AVD 6.2.0.
      # Configure `IPv6-PL-L2LEAF-INBAND-MGMT` prefix list only when it is needed.
      only_configure_ipv6_inband_mgmt_prefix_list_when_used: <bool>

      # Available from AVD 6.2.0.
      # Configure the `mlag_ipv4_vrfs_peer` BGP peer group only when needed.
      only_configure_mlag_vrfs_peer_group_when_used: <bool>

      # Available from AVD 6.3.0.
      # PVST border parameters have no effect unless the spanning-tree mode is MSTP.
      # When enabled, AVD renders PVST border configuration only when the spanning-tree mode is set to 'mstp'.
      only_configure_pvst_border_when_mode_is_mstp: <bool>

      # Available from AVD 6.3.0.
      # Configure the 'RM-CONN-2-BGP-VRFS' route map only when it is needed.
      # The route map is skipped when both 'underlay_rfc5549' and 'overlay_mlag_rfc5549' are set,
      # since 'redistribute connected route-map' is not required in that case.
      only_configure_route_map_connected_to_bgp_vrfs_when_used: <bool>

      # Available from AVD 6.2.0.
      # Raise an error if an L3 Port-Channel is configured without any member interfaces.
      raise_for_port_channels_without_members: <bool>

      # Available from AVD 6.2.0.
      # Raise an error if a node has both 'underlay_router: true' and 'uplink_type: port-channel' set,
      # since this combination is not supported.
      raise_for_underlay_router_with_uplink_type_port_channel: <bool>

      # Available from AVD 6.1.0.
      # Deactivate the IPv4 unicast Address Family for BGP Peer Groups only when IPv4 is activated by default instead of always deactivating it.
      remove_redundant_ipv4_unicast_for_peer_groups: <bool>

      # Available from AVD 6.5.0.
      # Sort SNMP ACLs and local interfaces by VRF name in the generated configuration.
      sort_snmp_acls_and_local_interfaces_by_vrf: <bool>

      # Available from AVD 6.5.0.
      # Configure OOB management VRF and OOB IPv4 static routes only when OOB management is actually used.
      # When enabled:
      # - AVD renders the OOB management VRF only if `default_mgmt_method` is `oob`, or if `mgmt_ip` / `ipv6_mgmt_ip` is configured.
      # - Setting only `mgmt_interface_vrf` or `mgmt_interface_settings.vrf` does not by itself render the OOB management VRF.
      # - AVD renders OOB IPv4 static routes only when `mgmt_ip` is configured (and other existing route prerequisites are met).
      only_configure_oob_mgmt_vrf_and_ipv4_static_routes_when_used: <bool>

      # Available from AVD 6.6.0.
      # When enabled, raise an error if a monitor-session access group of type `ip` references an ACL missing from `ipv4_acls`.
      # Configure the referenced ACL definition from `ipv4_acls` for access groups of type `ip`.
      configure_monitor_session_ipv4_acl_from_catalog: <bool>

      # Available from AVD 6.6.0.
      # When enabled, raise an error if a monitor-session access group of type `mac` references an ACL missing from `mac_acls`.
      # Configure the referenced ACL definition from `mac_acls` for access groups of type `mac`.
      configure_monitor_session_mac_acl_from_catalog: <bool>

      # Available from AVD 6.6.0.
      # Configure ACLs referenced by `ssh_settings.vrfs[].ipv4_acl` from `ipv4_acls` for enabled SSH VRFs.
      # An error will be raised if the referenced ACL is not defined under `ipv4_acls`.
      # If the referenced ACL is a standard ACL, use `ssh_settings.vrfs[].ipv4_standard_acl` instead.
      configure_ssh_settings_vrfs_ipv4_acl_from_catalog: <bool>
    ```
