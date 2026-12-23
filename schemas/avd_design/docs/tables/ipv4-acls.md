<!--
  ~ Copyright (c) 2026 Arista Networks, Inc.
  ~ Use of this source code is governed by the Apache License 2.0
  ~ that can be found in the LICENSE file.
  -->
=== "Table"

    | Variable | Type | Required | Default | Value Restrictions | Description |
    | -------- | ---- | -------- | ------- | ------------------ | ----------- |
    | [<samp>ipv4_acls</samp>](## "ipv4_acls") | List, items: Dictionary |  |  |  | IPv4 extended access-lists supporting substitution on certain fields.<br>These access-lists can be referenced using `ipv4_acl_in` / `ipv4_acl_out` under network services `svis`, `l3_interfaces`, `l3_port_channels`, or under node type `l3_interfaces` and `l3_port_channels`,<br>or using `dot1x.authentication_failure.allow_access_list` under connected endpoints, network ports, and port profiles.<br>They can also be referenced using `dot1x.aaa.unresponsive.action.traffic_allow_ipv4_acl` under connected endpoints, network ports, and port profiles.<br>Field substitution is not supported for `dot1x.aaa.unresponsive.action` references.<br>They will only be configured on devices where they are in use.<br>They can also be referenced using `management_eapi.vrfs[].ipv4_acl` when `avd_design_future.configure_management_eapi_ipv4_acl_from_catalog` is enabled.<br>Field substitution is not supported for eAPI references.<br>They can also be referenced using `ssh_settings.vrfs[].ipv4_acl` when `avd_design_future.configure_ssh_settings_vrfs_ipv4_acl_from_catalog` is enabled.<br>Field substitution is not supported for `ssh_settings` references.<br>They can also be referenced using `snmp_settings.vrfs[].ipv4_acl` when `avd_design_future.configure_snmp_settings_vrfs_ipv4_acl_from_catalog` is enabled.<br>Field substitution is not supported for `snmp_settings` references.<br>Monitor sessions can also reference these access-lists via `source_settings.access_group` or `session_settings.access_group` when `avd_design_future.configure_monitor_session_ipv4_acl_from_catalog` is enabled and the access-group `type` is `ip`.<br>Field substitution using `interface_ip` is supported for source-level `source_settings.access_group` references when source interfaces have IPv4 addresses.<br>Field substitution is not supported for session-level `session_settings.access_group` references or for `peer_ip` in monitor-session references.<br><br>The substitution is useful when assigning the same access-list on multiple interfaces where certain fields require unique values.<br>When using substitution, the interface name will be appended to the ACL name.<br><br>The "interface_ip" substitution field is resolved per interface type:<br>- For SVIs: resolved from `ip_address`. If not set, `ip_address_virtual` is used as a fallback.<br>- For network services L3 interfaces: resolved from the node's entry in `ip_addresses`.<br>- For network services L3 port-channels: resolved from `ip_address`.<br>- For node type L3 interfaces and L3 port-channels: resolved from `ip_address`. If set to "dhcp" and `dhcp_ip` is set for the interface, `dhcp_ip` is used.<br>If the required field is not set, the substitution will fail with an error.<br><br>The "peer_ip" substitution field is resolved per interface type:<br>- For SVIs: not supported. Substitution will fail with an error if used.<br>- For network services L3 interfaces and L3 port-channels: not supported. Substitution will fail with an error if used.<br>- For node type L3 interfaces and L3 port-channels: resolved from `peer_ip`.<br>If `peer_ip` is not set on the interface, the substitution will fail with an error. |
    | [<samp>&nbsp;&nbsp;-&nbsp;name</samp>](## "ipv4_acls.[].name") | String | Required, Unique |  |  | Access-list name.<br>When using substitution for any fields, the interface name will be appended to the ACL name. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;entries</samp>](## "ipv4_acls.[].entries") | List, items: Dictionary | Required |  |  | ACL Entries. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;-&nbsp;source</samp>](## "ipv4_acls.[].entries.[].source") | String |  |  |  | This field supports substitution of the fields "interface_ip" and "peer_ip". "peer_ip" is only supported for node type L3 interfaces and L3 port-channels; it is not supported for SVIs or network services L3 interfaces and L3 port-channels.<br>Alternatively it can be set with a static value of "any", "<ip>/<mask>" or "<ip>".<br>"<ip>" without a mask means host.<br>Required except for remarks. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;destination</samp>](## "ipv4_acls.[].entries.[].destination") | String |  |  |  | This field supports substitution of the fields "interface_ip" and "peer_ip". "peer_ip" is only supported for node type L3 interfaces and L3 port-channels, it is not supported for SVIs or network services L3 interfaces and L3 port-channels.<br>Alternatively it can be set with a static value of "any", "<ip>/<mask>" or "<ip>".<br>"<ip>" without a mask means host.<br>Required except for remarks. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;sequence</samp>](## "ipv4_acls.[].entries.[].sequence") | Integer |  |  |  | ACL entry sequence number. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;remark</samp>](## "ipv4_acls.[].entries.[].remark") | String |  |  |  | Comment up to 100 characters.<br>If remark is defined, other keys in the ACL entry will be ignored. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;action</samp>](## "ipv4_acls.[].entries.[].action") | String |  |  | Valid Values:<br>- <code>permit</code><br>- <code>deny</code> | ACL action.<br>Required except for remarks. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;protocol</samp>](## "ipv4_acls.[].entries.[].protocol") | String |  |  |  | "ip", "tcp", "udp", "icmp" or other protocol name or number.<br>Required except for remarks. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;fragments</samp>](## "ipv4_acls.[].entries.[].fragments") | Boolean |  |  |  | Match non-head fragment packets. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ttl</samp>](## "ipv4_acls.[].entries.[].ttl") | Integer |  |  | Min: 0<br>Max: 255 | TTL value. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ttl_match</samp>](## "ipv4_acls.[].entries.[].ttl_match") | String |  | `eq` | Valid Values:<br>- <code>eq</code><br>- <code>gt</code><br>- <code>lt</code><br>- <code>neq</code> |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;vlan_inner</samp>](## "ipv4_acls.[].entries.[].vlan_inner") <span style="color:red">deprecated</span> | Boolean |  | `False` |  | Render vlan and mask as inner vlan.<br>Both 'inner_vlan_number' and 'inner_vlan_mask' are required when migrating to the new keys.<span style="color:red">This key is deprecated. Support will be removed in AVD version 7.0.0. Use <samp>inner_vlan_number</samp> instead.</span> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;source_ports_match</samp>](## "ipv4_acls.[].entries.[].source_ports_match") | String |  | `eq` | Valid Values:<br>- <code>eq</code><br>- <code>gt</code><br>- <code>lt</code><br>- <code>neq</code><br>- <code>range</code> |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;source_ports</samp>](## "ipv4_acls.[].entries.[].source_ports") | List, items: String |  |  | Min Length: 1 |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;-&nbsp;&lt;str&gt;</samp>](## "ipv4_acls.[].entries.[].source_ports.[]") | String |  |  |  | TCP/UDP source port name or number. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;destination_ports_match</samp>](## "ipv4_acls.[].entries.[].destination_ports_match") | String |  | `eq` | Valid Values:<br>- <code>eq</code><br>- <code>gt</code><br>- <code>lt</code><br>- <code>neq</code><br>- <code>range</code> |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;destination_ports</samp>](## "ipv4_acls.[].entries.[].destination_ports") | List, items: String |  |  | Min Length: 1 |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;-&nbsp;&lt;str&gt;</samp>](## "ipv4_acls.[].entries.[].destination_ports.[]") | String |  |  |  | TCP/UDP destination port name or number. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;tcp_flags</samp>](## "ipv4_acls.[].entries.[].tcp_flags") | List, items: String |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;-&nbsp;&lt;str&gt;</samp>](## "ipv4_acls.[].entries.[].tcp_flags.[]") | String |  |  |  | TCP Flag Name. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;copy_captive_portal</samp>](## "ipv4_acls.[].entries.[].copy_captive_portal") | Boolean |  |  |  | Copy packet to CPU queue for dot1x captive-portal.<br>Only supported with deny entries.<br>For deny entries, mutually exclusive with `log`. `copy_captive_portal` takes precedence. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;log</samp>](## "ipv4_acls.[].entries.[].log") | Boolean |  |  |  | Log matches against this rule.<br>For deny entries, mutually exclusive with `copy_captive_portal`. `copy_captive_portal` takes precedence. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;icmp_type</samp>](## "ipv4_acls.[].entries.[].icmp_type") | String |  |  |  | Message type name/number for ICMP packets. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;icmp_code</samp>](## "ipv4_acls.[].entries.[].icmp_code") | String |  |  |  | Message code for ICMP packets. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;nexthop_group</samp>](## "ipv4_acls.[].entries.[].nexthop_group") | String |  |  |  | nexthop-group name. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;tracked</samp>](## "ipv4_acls.[].entries.[].tracked") | Boolean |  |  |  | Match packets in existing ICMP/UDP/TCP connections. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;dscp</samp>](## "ipv4_acls.[].entries.[].dscp") | String |  |  |  | DSCP value or name. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;vlan_number</samp>](## "ipv4_acls.[].entries.[].vlan_number") | Integer |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;vlan_mask</samp>](## "ipv4_acls.[].entries.[].vlan_mask") | String |  |  |  | 0x000-0xFFF VLAN mask. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;inner_vlan_number</samp>](## "ipv4_acls.[].entries.[].inner_vlan_number") | Integer |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;inner_vlan_mask</samp>](## "ipv4_acls.[].entries.[].inner_vlan_mask") | String |  |  |  | 0x000-0xFFF inner VLAN mask. This field is required when `inner_vlan_number` is set. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;counters_per_entry</samp>](## "ipv4_acls.[].counters_per_entry") | Boolean |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;permit_response_traffic</samp>](## "ipv4_acls.[].permit_response_traffic") | String |  |  | Valid Values:<br>- <code>nat</code> | Permit response traffic automatically based on NAT translations.<br>Minimum EOS version requirement 4.32.2F. |

=== "YAML"

    ```yaml
    # IPv4 extended access-lists supporting substitution on certain fields.
    # These access-lists can be referenced using `ipv4_acl_in` / `ipv4_acl_out` under network services `svis`, `l3_interfaces`, `l3_port_channels`, or under node type `l3_interfaces` and `l3_port_channels`,
    # or using `dot1x.authentication_failure.allow_access_list` under connected endpoints, network ports, and port profiles.
    # They can also be referenced using `dot1x.aaa.unresponsive.action.traffic_allow_ipv4_acl` under connected endpoints, network ports, and port profiles.
    # Field substitution is not supported for `dot1x.aaa.unresponsive.action` references.
    # They will only be configured on devices where they are in use.
    # They can also be referenced using `management_eapi.vrfs[].ipv4_acl` when `avd_design_future.configure_management_eapi_ipv4_acl_from_catalog` is enabled.
    # Field substitution is not supported for eAPI references.
    # They can also be referenced using `ssh_settings.vrfs[].ipv4_acl` when `avd_design_future.configure_ssh_settings_vrfs_ipv4_acl_from_catalog` is enabled.
    # Field substitution is not supported for `ssh_settings` references.
    # They can also be referenced using `snmp_settings.vrfs[].ipv4_acl` when `avd_design_future.configure_snmp_settings_vrfs_ipv4_acl_from_catalog` is enabled.
    # Field substitution is not supported for `snmp_settings` references.
    # Monitor sessions can also reference these access-lists via `source_settings.access_group` or `session_settings.access_group` when `avd_design_future.configure_monitor_session_ipv4_acl_from_catalog` is enabled and the access-group `type` is `ip`.
    # Field substitution using `interface_ip` is supported for source-level `source_settings.access_group` references when source interfaces have IPv4 addresses.
    # Field substitution is not supported for session-level `session_settings.access_group` references or for `peer_ip` in monitor-session references.
    #
    # The substitution is useful when assigning the same access-list on multiple interfaces where certain fields require unique values.
    # When using substitution, the interface name will be appended to the ACL name.
    #
    # The "interface_ip" substitution field is resolved per interface type:
    # - For SVIs: resolved from `ip_address`. If not set, `ip_address_virtual` is used as a fallback.
    # - For network services L3 interfaces: resolved from the node's entry in `ip_addresses`.
    # - For network services L3 port-channels: resolved from `ip_address`.
    # - For node type L3 interfaces and L3 port-channels: resolved from `ip_address`. If set to "dhcp" and `dhcp_ip` is set for the interface, `dhcp_ip` is used.
    # If the required field is not set, the substitution will fail with an error.
    #
    # The "peer_ip" substitution field is resolved per interface type:
    # - For SVIs: not supported. Substitution will fail with an error if used.
    # - For network services L3 interfaces and L3 port-channels: not supported. Substitution will fail with an error if used.
    # - For node type L3 interfaces and L3 port-channels: resolved from `peer_ip`.
    # If `peer_ip` is not set on the interface, the substitution will fail with an error.
    ipv4_acls:

        # Access-list name.
        # When using substitution for any fields, the interface name will be appended to the ACL name.
      - name: <str; required; unique>

        # ACL Entries.
        entries: # required

            # This field supports substitution of the fields "interface_ip" and "peer_ip". "peer_ip" is only supported for node type L3 interfaces and L3 port-channels; it is not supported for SVIs or network services L3 interfaces and L3 port-channels.
            # Alternatively it can be set with a static value of "any", "<ip>/<mask>" or "<ip>".
            # "<ip>" without a mask means host.
            # Required except for remarks.
          - source: <str>

            # This field supports substitution of the fields "interface_ip" and "peer_ip". "peer_ip" is only supported for node type L3 interfaces and L3 port-channels, it is not supported for SVIs or network services L3 interfaces and L3 port-channels.
            # Alternatively it can be set with a static value of "any", "<ip>/<mask>" or "<ip>".
            # "<ip>" without a mask means host.
            # Required except for remarks.
            destination: <str>

            # ACL entry sequence number.
            sequence: <int>

            # Comment up to 100 characters.
            # If remark is defined, other keys in the ACL entry will be ignored.
            remark: <str>

            # ACL action.
            # Required except for remarks.
            action: <str; "permit" | "deny">

            # "ip", "tcp", "udp", "icmp" or other protocol name or number.
            # Required except for remarks.
            protocol: <str>

            # Match non-head fragment packets.
            fragments: <bool>

            # TTL value.
            ttl: <int; 0-255>
            ttl_match: <str; "eq" | "gt" | "lt" | "neq"; default="eq">

            # Render vlan and mask as inner vlan.
            # Both 'inner_vlan_number' and 'inner_vlan_mask' are required when migrating to the new keys.
            # This key is deprecated.
            # Support will be removed in AVD version 7.0.0.
            # Use `inner_vlan_number` instead.
            vlan_inner: <bool; default=False>
            source_ports_match: <str; "eq" | "gt" | "lt" | "neq" | "range"; default="eq">
            source_ports: # >=1 items

                # TCP/UDP source port name or number.
              - <str>
            destination_ports_match: <str; "eq" | "gt" | "lt" | "neq" | "range"; default="eq">
            destination_ports: # >=1 items

                # TCP/UDP destination port name or number.
              - <str>
            tcp_flags:

                # TCP Flag Name.
              - <str>

            # Copy packet to CPU queue for dot1x captive-portal.
            # Only supported with deny entries.
            # For deny entries, mutually exclusive with `log`. `copy_captive_portal` takes precedence.
            copy_captive_portal: <bool>

            # Log matches against this rule.
            # For deny entries, mutually exclusive with `copy_captive_portal`. `copy_captive_portal` takes precedence.
            log: <bool>

            # Message type name/number for ICMP packets.
            icmp_type: <str>

            # Message code for ICMP packets.
            icmp_code: <str>

            # nexthop-group name.
            nexthop_group: <str>

            # Match packets in existing ICMP/UDP/TCP connections.
            tracked: <bool>

            # DSCP value or name.
            dscp: <str>
            vlan_number: <int>

            # 0x000-0xFFF VLAN mask.
            vlan_mask: <str>
            inner_vlan_number: <int>

            # 0x000-0xFFF inner VLAN mask. This field is required when `inner_vlan_number` is set.
            inner_vlan_mask: <str>
        counters_per_entry: <bool>

        # Permit response traffic automatically based on NAT translations.
        # Minimum EOS version requirement 4.32.2F.
        permit_response_traffic: <str; "nat">
    ```
