<!--
  ~ Copyright (c) 2026 Arista Networks, Inc.
  ~ Use of this source code is governed by the Apache License 2.0
  ~ that can be found in the LICENSE file.
  -->
=== "Table"

    | Variable | Type | Required | Default | Value Restrictions | Description |
    | -------- | ---- | -------- | ------- | ------------------ | ----------- |
    | [<samp>avd_design_future</samp>](## "avd_design_future") | Dictionary |  |  |  | Opt-in to future AVD behaviors which will become default behaviors in a future AVD major version.<br>Individual keys are unset by default. Unset keys behave as `false`, unless `opt_in_through` includes the release where the behavior was introduced.<br>Explicit individual values take precedence over `opt_in_through`. |
    | [<samp>&nbsp;&nbsp;opt_in_through</samp>](## "avd_design_future.opt_in_through") | String |  |  | Valid Values:<br>- <code>6.1.0</code><br>- <code>6.2.0</code><br>- <code>6.3.0</code><br>- <code>6.4.0</code><br>- <code>6.5.0</code><br>- <code>6.6.0</code> | Enable all future AVD Design behaviors introduced in the selected AVD release or earlier.<br>This setting only affects `avd_design_future` and does not opt in to behaviors in the other future namespace.<br>Explicit individual settings take precedence.<br>When omitted, individual behaviors remain disabled unless explicitly enabled. |
    | [<samp>&nbsp;&nbsp;accept_dhcp_default_route_for_mgmt_ip_dhcp</samp>](## "avd_design_future.accept_dhcp_default_route_for_mgmt_ip_dhcp") | Boolean |  |  |  | Available from AVD 6.2.0.<br>When this behavior is enabled, AVD configures the management interface to accept a DHCP default route when it obtains its IPv4 address through DHCP.<br>Otherwise, AVD does not configure DHCP default-route acceptance and continues to configure management static routes when a gateway is provided. |
    | [<samp>&nbsp;&nbsp;accept_ra_default_route_for_ipv6_mgmt_ip_auto_config</samp>](## "avd_design_future.accept_ra_default_route_for_ipv6_mgmt_ip_auto_config") | Boolean |  |  |  | Available from AVD 6.4.0.<br>When this behavior is enabled, AVD configures the management interface to accept a Router Advertisement default route when it uses IPv6 address autoconfiguration.<br>Otherwise, AVD does not configure Router Advertisement default-route acceptance and continues to configure IPv6 management static routes when a gateway is provided. |
    | [<samp>&nbsp;&nbsp;accept_dhcp_default_route_for_inband_mgmt_ip_dhcp</samp>](## "avd_design_future.accept_dhcp_default_route_for_inband_mgmt_ip_dhcp") | Boolean |  |  |  | Available from AVD 6.3.0.<br>When this behavior is enabled, AVD configures the inband management interface to accept a DHCP default route when it obtains its IPv4 address through DHCP.<br>Otherwise, AVD does not configure DHCP default-route acceptance and continues to use the configured inband management gateway. |
    | [<samp>&nbsp;&nbsp;allow_recursive_profile_inheritance</samp>](## "avd_design_future.allow_recursive_profile_inheritance") | Boolean |  |  |  | Available from AVD 6.5.0.<br>When this behavior is enabled, AVD follows the full parent-profile hierarchy for port, device, SVI, and L2 VLAN profiles.<br>Otherwise, AVD inherits only one parent level and ignores further ancestors. |
    | [<samp>&nbsp;&nbsp;configure_inband_mgmt_ipv6_vrf</samp>](## "avd_design_future.configure_inband_mgmt_ipv6_vrf") | Boolean |  |  |  | Available from AVD 6.2.0.<br>When this behavior is enabled, AVD configures the management VRF for IPv6-only inband management.<br>Otherwise, IPv6-only inband management does not cause AVD to configure that VRF. |
    | [<samp>&nbsp;&nbsp;configure_management_eapi_ipv4_acl_from_catalog</samp>](## "avd_design_future.configure_management_eapi_ipv4_acl_from_catalog") | Boolean |  |  |  | Available from AVD 6.6.0.<br>When this behavior is enabled, AVD configures extended IPv4 ACLs referenced by enabled eAPI VRFs from the IPv4 ACL catalog and raises an error if a referenced ACL is missing.<br>Otherwise, AVD references these ACLs by name without loading or validating their definitions from the catalog.<br>Standard ACLs must be referenced through the standard IPv4 ACL setting. |
    | [<samp>&nbsp;&nbsp;configure_monitor_session_ipv4_acl_from_catalog</samp>](## "avd_design_future.configure_monitor_session_ipv4_acl_from_catalog") | Boolean |  |  |  | Available from AVD 6.6.0.<br>When this behavior is enabled, AVD configures IPv4 ACLs referenced by monitor-session IPv4 access groups from the IPv4 ACL catalog and raises an error if a referenced ACL is missing.<br>Otherwise, AVD references these ACLs by name without loading or validating their definitions from the catalog for the monitor session. |
    | [<samp>&nbsp;&nbsp;configure_monitor_session_ipv6_acl_from_catalog</samp>](## "avd_design_future.configure_monitor_session_ipv6_acl_from_catalog") | Boolean |  |  |  | Available from AVD 6.6.0.<br>When this behavior is enabled, AVD configures IPv6 ACLs referenced by monitor-session IPv6 access groups from the IPv6 ACL catalog and raises an error if a referenced ACL is missing.<br>Otherwise, AVD references these ACLs by name without loading or validating their definitions from the catalog for the monitor session. |
    | [<samp>&nbsp;&nbsp;configure_monitor_session_mac_acl_from_catalog</samp>](## "avd_design_future.configure_monitor_session_mac_acl_from_catalog") | Boolean |  |  |  | Available from AVD 6.6.0.<br>When this behavior is enabled, AVD configures MAC ACLs referenced by monitor-session MAC access groups from the MAC ACL catalog and raises an error if a referenced ACL is missing.<br>Otherwise, AVD references these ACLs by name without loading or validating their definitions from the catalog for the monitor session. |
    | [<samp>&nbsp;&nbsp;configure_snmp_settings_vrfs_ipv4_acl_from_catalog</samp>](## "avd_design_future.configure_snmp_settings_vrfs_ipv4_acl_from_catalog") | Boolean |  |  |  | Available from AVD 6.6.0.<br>When this behavior is enabled, AVD configures extended IPv4 ACLs referenced by SNMP VRFs from the IPv4 ACL catalog and raises an error if a referenced ACL is missing.<br>This applies to VRFs with an explicit choice to enable or disable SNMP.<br>Otherwise, AVD references these ACLs by name without loading or validating their definitions from the catalog.<br>Standard ACLs must be referenced through the standard IPv4 ACL setting. |
    | [<samp>&nbsp;&nbsp;consistent_uplink_vlans</samp>](## "avd_design_future.consistent_uplink_vlans") | Boolean |  |  |  | Available from AVD 6.2.0.<br>When this behavior is enabled, AVD configures consistent allowed VLAN lists on both ends of Port-Channel uplinks and across all uplink switches, even when their available VLANs differ.<br>Otherwise, AVD derives the allowed VLAN list for each Port-Channel uplink independently, which can produce inconsistent lists. |
    | [<samp>&nbsp;&nbsp;fix_address_locking_dhcp_server_interfaces</samp>](## "avd_design_future.fix_address_locking_dhcp_server_interfaces") | Boolean |  |  |  | Available from AVD 6.4.0.<br>When this behavior is enabled, AVD configures explicitly selected or automatically discovered DHCP server interfaces for address locking.<br>Selecting DHCP server interfaces and a local interface together raises an error. Automatic discovery also raises an error if no suitable L2 uplink or MLAG interface is found.<br>Otherwise, AVD ignores the DHCP server interface selections and uses the local interface for address locking. |
    | [<samp>&nbsp;&nbsp;fix_match_ipv6_prefix_list_on_mlag_route_map</samp>](## "avd_design_future.fix_match_ipv6_prefix_list_on_mlag_route_map") | Boolean |  |  |  | Available from AVD 6.4.0.<br>When this behavior is enabled, AVD uses `match ipv6 address prefix-list` in the `RM-CONN-2-BGP-VRFS` route map for a numbered IPv6 underlay.<br>Otherwise, AVD uses `match ip address prefix-list`, even when the MLAG peering prefix list contains IPv6 prefixes. |
    | [<samp>&nbsp;&nbsp;fix_mlag_ibgp_peering_ipv6_pool</samp>](## "avd_design_future.fix_mlag_ibgp_peering_ipv6_pool") | Boolean |  |  |  | Available from AVD 6.5.0.<br>When this behavior is enabled, AVD derives each VRF's MLAG iBGP neighbor address from the same IPv6 pool as its peering SVI for a numbered IPv6 underlay.<br>A VRF-specific IPv6 MLAG iBGP peering pool takes precedence when provided; an IPv4 peering-pool override is ignored.<br>Otherwise, AVD uses the shared MLAG iBGP peer address unless a VRF-specific IPv4 peering pool overrides it, even with a numbered IPv6 underlay. |
    | [<samp>&nbsp;&nbsp;fix_mlag_ibgp_peering_vrfs_address_families</samp>](## "avd_design_future.fix_mlag_ibgp_peering_vrfs_address_families") | Boolean |  |  |  | Available from AVD 6.5.0.<br>When this behavior is enabled, AVD configures the address families of MLAG iBGP peerings in VRFs to match their IPv6 transport for a numbered IPv6 underlay.<br><br>- Without IPv4 over IPv6 next hops for overlay peerings, the dedicated VRF peer group activates the IPv6 address family instead of IPv4.<br>  AVD raises an error if a VRF with MLAG iBGP peering has IPv4 configured, whether it uses the shared or dedicated peer group.<br>- With IPv4 over IPv6 next hops for overlay peerings, both IPv4 and IPv6 address families are activated on the shared or dedicated MLAG peer group.<br>  AVD configures IPv6 next-hop origination for IPv4 and the IPv4-over-IPv6 and IPv6 routing commands globally or per VRF as needed.<br><br>Otherwise, AVD keeps the legacy address-family activation, including IPv4 activation on the dedicated VRF peer group for a numbered IPv6 underlay. |
    | [<samp>&nbsp;&nbsp;fix_radius_server_group_tls</samp>](## "avd_design_future.fix_radius_server_group_tls") | Boolean |  |  |  | Available from AVD 6.2.0.<br>When this behavior is enabled, AVD configures RADIUS server group members with the TLS settings of their corresponding global RADIUS servers.<br>Otherwise, AVD omits TLS settings from the server group members, even when their global server configuration uses TLS. |
    | [<samp>&nbsp;&nbsp;fix_sflow_parent_subinterface_conflicts</samp>](## "avd_design_future.fix_sflow_parent_subinterface_conflicts") | Boolean |  |  |  | Available from AVD 6.6.0.<br>When enabled on platforms that support sFlow subinterfaces, AVD resolves sFlow conflicts between physical Ethernet interfaces and their subinterfaces.<br>For AVD-managed fabric links, sFlow is not enabled on child subinterfaces when it is enabled on the physical link.<br>If sFlow is enabled on an Ethernet subinterface, it is explicitly disabled on its physical parent when the parent's sFlow setting is unset.<br>This includes automatically created parents.<br>An error is raised if sFlow is enabled on both a physical Ethernet interface and one of its subinterfaces.<br>Otherwise, AVD leaves parent/subinterface sFlow conflicts unresolved and does not raise an error for them. |
    | [<samp>&nbsp;&nbsp;fix_virtual_source_nat_address_families</samp>](## "avd_design_future.fix_virtual_source_nat_address_families") | Boolean |  |  |  | Available from AVD 6.5.0.<br>When this behavior is enabled, AVD selects the virtual source-NAT address independently for each address family, using the first loopback in the VRF with an address of that family.<br>The VTEP diagnostic loopback is considered first, followed by VRF loopbacks in input order.<br>Otherwise, AVD uses the first selected loopback's addresses and only fills a missing IPv6 address from subsequent tenant loopbacks. |
    | [<samp>&nbsp;&nbsp;only_configure_ipv6_inband_mgmt_prefix_list_when_used</samp>](## "avd_design_future.only_configure_ipv6_inband_mgmt_prefix_list_when_used") | Boolean |  |  |  | Available from AVD 6.2.0.<br>When this behavior is enabled, AVD configures the `IPv6-PL-L2LEAF-INBAND-MGMT` prefix list only when it is used to filter redistribution of IPv6 inband management routes.<br>Otherwise, AVD can configure the prefix list even when no route map references it. |
    | [<samp>&nbsp;&nbsp;only_configure_mlag_vrfs_peer_group_when_used</samp>](## "avd_design_future.only_configure_mlag_vrfs_peer_group_when_used") | Boolean |  |  |  | Available from AVD 6.2.0.<br>When this behavior is enabled, AVD configures the dedicated MLAG VRF peer group only when a VRF uses MLAG iBGP peering.<br>Otherwise, AVD also configures that peer group when separate MLAG VRF peer groups are selected but no VRF uses it. |
    | [<samp>&nbsp;&nbsp;only_configure_pvst_border_when_mode_is_mstp</samp>](## "avd_design_future.only_configure_pvst_border_when_mode_is_mstp") | Boolean |  |  |  | Available from AVD 6.3.0.<br>When this behavior is enabled, AVD configures PVST border parameters only in MSTP mode, where they take effect.<br>Otherwise, AVD also configures those parameters in other spanning-tree modes. |
    | [<samp>&nbsp;&nbsp;only_configure_route_map_connected_to_bgp_vrfs_when_used</samp>](## "avd_design_future.only_configure_route_map_connected_to_bgp_vrfs_when_used") | Boolean |  |  |  | Available from AVD 6.3.0.<br>When this behavior is enabled, AVD omits the `RM-CONN-2-BGP-VRFS` route map and its connected-route redistribution reference when both underlay and overlay peerings use IPv4 over IPv6 next hops.<br>Otherwise, AVD configures the route map and reference even though they are not needed in this case. |
    | [<samp>&nbsp;&nbsp;raise_for_port_channels_without_members</samp>](## "avd_design_future.raise_for_port_channels_without_members") | Boolean |  |  |  | Available from AVD 6.2.0.<br>When this behavior is enabled, AVD raises an error if a routed Port-Channel has no member interfaces.<br>Otherwise, AVD continues generating configuration without rejecting the empty routed Port-Channel. |
    | [<samp>&nbsp;&nbsp;raise_for_underlay_router_with_uplink_type_port_channel</samp>](## "avd_design_future.raise_for_underlay_router_with_uplink_type_port_channel") | Boolean |  |  |  | Available from AVD 6.2.0.<br>When this behavior is enabled, AVD raises an error if an underlay router uses Port-Channel uplinks, since that combination is unsupported.<br>Otherwise, AVD continues generating configuration without rejecting that combination. |
    | [<samp>&nbsp;&nbsp;remove_redundant_ipv4_unicast_for_peer_groups</samp>](## "avd_design_future.remove_redundant_ipv4_unicast_for_peer_groups") | Boolean |  |  |  | Available from AVD 6.1.0.<br>When this behavior is enabled, AVD deactivates the IPv4 unicast address family for overlay peer groups only when IPv4 unicast is activated by default.<br>Otherwise, AVD always configures the deactivation, including when it is redundant. |
    | [<samp>&nbsp;&nbsp;sort_snmp_acls_and_local_interfaces_by_vrf</samp>](## "avd_design_future.sort_snmp_acls_and_local_interfaces_by_vrf") | Boolean |  |  |  | Available from AVD 6.5.0.<br>When this behavior is enabled, AVD orders SNMP ACL and local-interface commands by VRF name and rejects conflicting source interfaces for the same VRF.<br>Otherwise, AVD keeps the legacy ordering by ACL or interface name. |
    | [<samp>&nbsp;&nbsp;only_configure_oob_mgmt_vrf_and_ipv4_static_routes_when_used</samp>](## "avd_design_future.only_configure_oob_mgmt_vrf_and_ipv4_static_routes_when_used") | Boolean |  |  |  | Available from AVD 6.5.0.<br>When this behavior is enabled, AVD configures the out-of-band management VRF only when out-of-band management is the default management method or an IPv4 or IPv6 management address is configured.<br>Out-of-band IPv4 static routes also require an IPv4 management address and the other route prerequisites.<br>Otherwise, AVD can configure the VRF from its name alone and IPv4 static routes without an IPv4 management address. |
    | [<samp>&nbsp;&nbsp;configure_ssh_settings_vrfs_ipv4_acl_from_catalog</samp>](## "avd_design_future.configure_ssh_settings_vrfs_ipv4_acl_from_catalog") | Boolean |  |  |  | Available from AVD 6.6.0.<br>When this behavior is enabled, AVD configures extended IPv4 ACLs referenced by enabled SSH VRFs from the IPv4 ACL catalog and raises an error if a referenced ACL is missing.<br>Otherwise, AVD references these ACLs by name without loading or validating their definitions from the catalog.<br>Standard ACLs must be referenced through the standard IPv4 ACL setting. |

=== "YAML"

    ```yaml
    # Opt-in to future AVD behaviors which will become default behaviors in a future AVD major version.
    # Individual keys are unset by default. Unset keys behave as `false`, unless `opt_in_through` includes the release where the behavior was introduced.
    # Explicit individual values take precedence over `opt_in_through`.
    avd_design_future:

      # Enable all future AVD Design behaviors introduced in the selected AVD release or earlier.
      # This setting only affects `avd_design_future` and does not opt in to behaviors in the other future namespace.
      # Explicit individual settings take precedence.
      # When omitted, individual behaviors remain disabled unless explicitly enabled.
      opt_in_through: <str; "6.1.0" | "6.2.0" | "6.3.0" | "6.4.0" | "6.5.0" | "6.6.0">

      # Available from AVD 6.2.0.
      # When this behavior is enabled, AVD configures the management interface to accept a DHCP default route when it obtains its IPv4 address through DHCP.
      # Otherwise, AVD does not configure DHCP default-route acceptance and continues to configure management static routes when a gateway is provided.
      accept_dhcp_default_route_for_mgmt_ip_dhcp: <bool>

      # Available from AVD 6.4.0.
      # When this behavior is enabled, AVD configures the management interface to accept a Router Advertisement default route when it uses IPv6 address autoconfiguration.
      # Otherwise, AVD does not configure Router Advertisement default-route acceptance and continues to configure IPv6 management static routes when a gateway is provided.
      accept_ra_default_route_for_ipv6_mgmt_ip_auto_config: <bool>

      # Available from AVD 6.3.0.
      # When this behavior is enabled, AVD configures the inband management interface to accept a DHCP default route when it obtains its IPv4 address through DHCP.
      # Otherwise, AVD does not configure DHCP default-route acceptance and continues to use the configured inband management gateway.
      accept_dhcp_default_route_for_inband_mgmt_ip_dhcp: <bool>

      # Available from AVD 6.5.0.
      # When this behavior is enabled, AVD follows the full parent-profile hierarchy for port, device, SVI, and L2 VLAN profiles.
      # Otherwise, AVD inherits only one parent level and ignores further ancestors.
      allow_recursive_profile_inheritance: <bool>

      # Available from AVD 6.2.0.
      # When this behavior is enabled, AVD configures the management VRF for IPv6-only inband management.
      # Otherwise, IPv6-only inband management does not cause AVD to configure that VRF.
      configure_inband_mgmt_ipv6_vrf: <bool>

      # Available from AVD 6.6.0.
      # When this behavior is enabled, AVD configures extended IPv4 ACLs referenced by enabled eAPI VRFs from the IPv4 ACL catalog and raises an error if a referenced ACL is missing.
      # Otherwise, AVD references these ACLs by name without loading or validating their definitions from the catalog.
      # Standard ACLs must be referenced through the standard IPv4 ACL setting.
      configure_management_eapi_ipv4_acl_from_catalog: <bool>

      # Available from AVD 6.6.0.
      # When this behavior is enabled, AVD configures IPv4 ACLs referenced by monitor-session IPv4 access groups from the IPv4 ACL catalog and raises an error if a referenced ACL is missing.
      # Otherwise, AVD references these ACLs by name without loading or validating their definitions from the catalog for the monitor session.
      configure_monitor_session_ipv4_acl_from_catalog: <bool>

      # Available from AVD 6.6.0.
      # When this behavior is enabled, AVD configures IPv6 ACLs referenced by monitor-session IPv6 access groups from the IPv6 ACL catalog and raises an error if a referenced ACL is missing.
      # Otherwise, AVD references these ACLs by name without loading or validating their definitions from the catalog for the monitor session.
      configure_monitor_session_ipv6_acl_from_catalog: <bool>

      # Available from AVD 6.6.0.
      # When this behavior is enabled, AVD configures MAC ACLs referenced by monitor-session MAC access groups from the MAC ACL catalog and raises an error if a referenced ACL is missing.
      # Otherwise, AVD references these ACLs by name without loading or validating their definitions from the catalog for the monitor session.
      configure_monitor_session_mac_acl_from_catalog: <bool>

      # Available from AVD 6.6.0.
      # When this behavior is enabled, AVD configures extended IPv4 ACLs referenced by SNMP VRFs from the IPv4 ACL catalog and raises an error if a referenced ACL is missing.
      # This applies to VRFs with an explicit choice to enable or disable SNMP.
      # Otherwise, AVD references these ACLs by name without loading or validating their definitions from the catalog.
      # Standard ACLs must be referenced through the standard IPv4 ACL setting.
      configure_snmp_settings_vrfs_ipv4_acl_from_catalog: <bool>

      # Available from AVD 6.2.0.
      # When this behavior is enabled, AVD configures consistent allowed VLAN lists on both ends of Port-Channel uplinks and across all uplink switches, even when their available VLANs differ.
      # Otherwise, AVD derives the allowed VLAN list for each Port-Channel uplink independently, which can produce inconsistent lists.
      consistent_uplink_vlans: <bool>

      # Available from AVD 6.4.0.
      # When this behavior is enabled, AVD configures explicitly selected or automatically discovered DHCP server interfaces for address locking.
      # Selecting DHCP server interfaces and a local interface together raises an error. Automatic discovery also raises an error if no suitable L2 uplink or MLAG interface is found.
      # Otherwise, AVD ignores the DHCP server interface selections and uses the local interface for address locking.
      fix_address_locking_dhcp_server_interfaces: <bool>

      # Available from AVD 6.4.0.
      # When this behavior is enabled, AVD uses `match ipv6 address prefix-list` in the `RM-CONN-2-BGP-VRFS` route map for a numbered IPv6 underlay.
      # Otherwise, AVD uses `match ip address prefix-list`, even when the MLAG peering prefix list contains IPv6 prefixes.
      fix_match_ipv6_prefix_list_on_mlag_route_map: <bool>

      # Available from AVD 6.5.0.
      # When this behavior is enabled, AVD derives each VRF's MLAG iBGP neighbor address from the same IPv6 pool as its peering SVI for a numbered IPv6 underlay.
      # A VRF-specific IPv6 MLAG iBGP peering pool takes precedence when provided; an IPv4 peering-pool override is ignored.
      # Otherwise, AVD uses the shared MLAG iBGP peer address unless a VRF-specific IPv4 peering pool overrides it, even with a numbered IPv6 underlay.
      fix_mlag_ibgp_peering_ipv6_pool: <bool>

      # Available from AVD 6.5.0.
      # When this behavior is enabled, AVD configures the address families of MLAG iBGP peerings in VRFs to match their IPv6 transport for a numbered IPv6 underlay.
      #
      # - Without IPv4 over IPv6 next hops for overlay peerings, the dedicated VRF peer group activates the IPv6 address family instead of IPv4.
      #   AVD raises an error if a VRF with MLAG iBGP peering has IPv4 configured, whether it uses the shared or dedicated peer group.
      # - With IPv4 over IPv6 next hops for overlay peerings, both IPv4 and IPv6 address families are activated on the shared or dedicated MLAG peer group.
      #   AVD configures IPv6 next-hop origination for IPv4 and the IPv4-over-IPv6 and IPv6 routing commands globally or per VRF as needed.
      #
      # Otherwise, AVD keeps the legacy address-family activation, including IPv4 activation on the dedicated VRF peer group for a numbered IPv6 underlay.
      fix_mlag_ibgp_peering_vrfs_address_families: <bool>

      # Available from AVD 6.2.0.
      # When this behavior is enabled, AVD configures RADIUS server group members with the TLS settings of their corresponding global RADIUS servers.
      # Otherwise, AVD omits TLS settings from the server group members, even when their global server configuration uses TLS.
      fix_radius_server_group_tls: <bool>

      # Available from AVD 6.6.0.
      # When enabled on platforms that support sFlow subinterfaces, AVD resolves sFlow conflicts between physical Ethernet interfaces and their subinterfaces.
      # For AVD-managed fabric links, sFlow is not enabled on child subinterfaces when it is enabled on the physical link.
      # If sFlow is enabled on an Ethernet subinterface, it is explicitly disabled on its physical parent when the parent's sFlow setting is unset.
      # This includes automatically created parents.
      # An error is raised if sFlow is enabled on both a physical Ethernet interface and one of its subinterfaces.
      # Otherwise, AVD leaves parent/subinterface sFlow conflicts unresolved and does not raise an error for them.
      fix_sflow_parent_subinterface_conflicts: <bool>

      # Available from AVD 6.5.0.
      # When this behavior is enabled, AVD selects the virtual source-NAT address independently for each address family, using the first loopback in the VRF with an address of that family.
      # The VTEP diagnostic loopback is considered first, followed by VRF loopbacks in input order.
      # Otherwise, AVD uses the first selected loopback's addresses and only fills a missing IPv6 address from subsequent tenant loopbacks.
      fix_virtual_source_nat_address_families: <bool>

      # Available from AVD 6.2.0.
      # When this behavior is enabled, AVD configures the `IPv6-PL-L2LEAF-INBAND-MGMT` prefix list only when it is used to filter redistribution of IPv6 inband management routes.
      # Otherwise, AVD can configure the prefix list even when no route map references it.
      only_configure_ipv6_inband_mgmt_prefix_list_when_used: <bool>

      # Available from AVD 6.2.0.
      # When this behavior is enabled, AVD configures the dedicated MLAG VRF peer group only when a VRF uses MLAG iBGP peering.
      # Otherwise, AVD also configures that peer group when separate MLAG VRF peer groups are selected but no VRF uses it.
      only_configure_mlag_vrfs_peer_group_when_used: <bool>

      # Available from AVD 6.3.0.
      # When this behavior is enabled, AVD configures PVST border parameters only in MSTP mode, where they take effect.
      # Otherwise, AVD also configures those parameters in other spanning-tree modes.
      only_configure_pvst_border_when_mode_is_mstp: <bool>

      # Available from AVD 6.3.0.
      # When this behavior is enabled, AVD omits the `RM-CONN-2-BGP-VRFS` route map and its connected-route redistribution reference when both underlay and overlay peerings use IPv4 over IPv6 next hops.
      # Otherwise, AVD configures the route map and reference even though they are not needed in this case.
      only_configure_route_map_connected_to_bgp_vrfs_when_used: <bool>

      # Available from AVD 6.2.0.
      # When this behavior is enabled, AVD raises an error if a routed Port-Channel has no member interfaces.
      # Otherwise, AVD continues generating configuration without rejecting the empty routed Port-Channel.
      raise_for_port_channels_without_members: <bool>

      # Available from AVD 6.2.0.
      # When this behavior is enabled, AVD raises an error if an underlay router uses Port-Channel uplinks, since that combination is unsupported.
      # Otherwise, AVD continues generating configuration without rejecting that combination.
      raise_for_underlay_router_with_uplink_type_port_channel: <bool>

      # Available from AVD 6.1.0.
      # When this behavior is enabled, AVD deactivates the IPv4 unicast address family for overlay peer groups only when IPv4 unicast is activated by default.
      # Otherwise, AVD always configures the deactivation, including when it is redundant.
      remove_redundant_ipv4_unicast_for_peer_groups: <bool>

      # Available from AVD 6.5.0.
      # When this behavior is enabled, AVD orders SNMP ACL and local-interface commands by VRF name and rejects conflicting source interfaces for the same VRF.
      # Otherwise, AVD keeps the legacy ordering by ACL or interface name.
      sort_snmp_acls_and_local_interfaces_by_vrf: <bool>

      # Available from AVD 6.5.0.
      # When this behavior is enabled, AVD configures the out-of-band management VRF only when out-of-band management is the default management method or an IPv4 or IPv6 management address is configured.
      # Out-of-band IPv4 static routes also require an IPv4 management address and the other route prerequisites.
      # Otherwise, AVD can configure the VRF from its name alone and IPv4 static routes without an IPv4 management address.
      only_configure_oob_mgmt_vrf_and_ipv4_static_routes_when_used: <bool>

      # Available from AVD 6.6.0.
      # When this behavior is enabled, AVD configures extended IPv4 ACLs referenced by enabled SSH VRFs from the IPv4 ACL catalog and raises an error if a referenced ACL is missing.
      # Otherwise, AVD references these ACLs by name without loading or validating their definitions from the catalog.
      # Standard ACLs must be referenced through the standard IPv4 ACL setting.
      configure_ssh_settings_vrfs_ipv4_acl_from_catalog: <bool>
    ```
