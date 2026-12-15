<!--
  ~ Copyright (c) 2026 Arista Networks, Inc.
  ~ Use of this source code is governed by the Apache License 2.0
  ~ that can be found in the LICENSE file.
  -->
=== "Table"

    | Variable | Type | Required | Default | Value Restrictions | Description |
    | -------- | ---- | -------- | ------- | ------------------ | ----------- |
    | [<samp>eos_config_future</samp>](## "eos_config_future") | Dictionary |  |  |  | Opt-in to future EOS CLI behaviors which will become default behaviors in a future AVD major version. |
    | [<samp>&nbsp;&nbsp;always_render_ip_routing_separator</samp>](## "eos_config_future.always_render_ip_routing_separator") | Boolean |  | `False` |  | Available from AVD 6.2.0.<br>Always render a '!' before the '(no) ip routing' command section.<br>Without this the '!' is missing when only configuring routing for VRFs. |
    | [<samp>&nbsp;&nbsp;render_combined_separator_for_ipv6_hardware_and_unicast_routing</samp>](## "eos_config_future.render_combined_separator_for_ipv6_hardware_and_unicast_routing") | Boolean |  | `False` |  | Available from AVD 6.4.0.<br>Render a single '!' separator for the combined IPv6 routing block when any of these are rendered:<br>- 'ipv6 unicast-routing'<br>- 'ipv6 unicast-routing vrf <vrf_name>'<br>- 'ipv6 hardware fib optimize prefixes profile <profile_name>'<br>Also render the '!' separator before the VRF IPv6 unicast-routing section even when 'ipv6 unicast-routing' and 'ipv6 hardware fib optimize prefixes' are not present globally, as long as at least one VRF is configured for IPv6 routing.<br>When 'false', separators are handled by each individual section. |
    | [<samp>&nbsp;&nbsp;new_ip_radius_cli_order</samp>](## "eos_config_future.new_ip_radius_cli_order") | Boolean |  | `False` |  | Available from AVD 6.1.0.<br>When `true`, renders the new EOS CLI order using `ip_radius`, sorted by VRF name.<br>When `false` (default), renders the legacy CLI order using `ip_radius_source_interfaces`, sorted by source interface name. |
    | [<samp>&nbsp;&nbsp;new_ip_tacacs_cli_order</samp>](## "eos_config_future.new_ip_tacacs_cli_order") | Boolean |  | `False` |  | Available from AVD 6.1.0.<br>When `true`, renders the new EOS CLI order using `ip_tacacs`, sorted by VRF name.<br>When `false` (default), renders the legacy CLI order using `ip_tacacs_source_interfaces`, sorted by source interface name. |
    | [<samp>&nbsp;&nbsp;only_render_mpls_rsvp_with_settings</samp>](## "eos_config_future.only_render_mpls_rsvp_with_settings") | Boolean |  | `False` |  | Available from AVD 6.2.0.<br>When `true`, only renders the `mpls rsvp` CLI block when at least one `mpls.rsvp.*` setting is defined.<br>When `false` (default), renders `mpls rsvp` whenever `mpls.rsvp` is defined, even if no sub-settings are set. |
    | [<samp>&nbsp;&nbsp;render_monitor_layer1_without_enabled</samp>](## "eos_config_future.render_monitor_layer1_without_enabled") | Boolean |  | `False` |  | Available from AVD 6.3.0.<br>When `true`, renders the `monitor layer1` CLI block only if `monitor_layer1.logging_transceiver.*` / `monitor_layer1.logging_mac_fault` sub-setting is `true` no matter the value of `monitor_layer1.enabled` is `true` or `false`.<br>When `false` (default), renders the `monitor layer1` cli block only if `monitor_layer1.enabled` is `true`. |
    | [<samp>&nbsp;&nbsp;render_spanning_tree_portfast_edge</samp>](## "eos_config_future.render_spanning_tree_portfast_edge") | Boolean |  | `False` |  | Available from AVD 6.3.0.<br>When `true`, renders `spanning-tree portfast edge` on `ethernet_interfaces` and `port_channel_interfaces` when `spanning_tree_portfast` is set to `edge`, matching the running-config preserved by EOS 4.33.2F and later.<br>When `false` (default), renders the legacy `spanning-tree portfast` without the `edge` keyword. |
    | [<samp>&nbsp;&nbsp;only_render_separator_with_boot_secret_key</samp>](## "eos_config_future.only_render_separator_with_boot_secret_key") | Boolean |  | `False` |  | Available from AVD 6.4.0.<br>When `true`, the '!' separator before 'boot secret' is only rendered when `boot.secret.key` is provided.<br>When `false` (default), the '!' separator is always rendered when `boot.secret` is defined, even if `boot.secret.key` is missing, for backward compatibility. |
    | [<samp>&nbsp;&nbsp;new_bgp_peer_group_cli_order</samp>](## "eos_config_future.new_bgp_peer_group_cli_order") | Boolean |  | `False` |  | Available from AVD 6.5.0.<br>When `true`, renders BGP peer groups globally and under address families in case-sensitive natural order, matching EOS CLI ordering.<br>When `false` (default), preserves the legacy case-insensitive natural order for BGP peer groups globally and under address families. |
    | [<samp>&nbsp;&nbsp;render_bgp_ipv4_labeled_unicast_next_hop_originate_with_lfib_backup</samp>](## "eos_config_future.render_bgp_ipv4_labeled_unicast_next_hop_originate_with_lfib_backup") | Boolean |  | `False` |  | Available from AVD 6.6.0.<br>When `true`, always renders `next-hop <ip> originate` for `router_bgp.address_family_ipv4_labeled_unicast.next_hops`.<br>When `lfib_backup_ip_forwarding` is `true`, also renders `next-hop <ip> originate lfib-backup ip-forwarding` for the same address.<br>Plain originate commands are rendered first, followed by LFIB backup commands, with natural address sorting within each group.<br>EOS requires both commands to originate a route with LFIB backup.<br>When `false` (default), preserves the legacy behavior of rendering only one command per next-hop, in input order.<br>IPv6 labeled-unicast always renders both commands when LFIB backup is enabled, independently of this setting. |

=== "YAML"

    ```yaml
    # Opt-in to future EOS CLI behaviors which will become default behaviors in a future AVD major version.
    eos_config_future:

      # Available from AVD 6.2.0.
      # Always render a '!' before the '(no) ip routing' command section.
      # Without this the '!' is missing when only configuring routing for VRFs.
      always_render_ip_routing_separator: <bool; default=False>

      # Available from AVD 6.4.0.
      # Render a single '!' separator for the combined IPv6 routing block when any of these are rendered:
      # - 'ipv6 unicast-routing'
      # - 'ipv6 unicast-routing vrf <vrf_name>'
      # - 'ipv6 hardware fib optimize prefixes profile <profile_name>'
      # Also render the '!' separator before the VRF IPv6 unicast-routing section even when 'ipv6 unicast-routing' and 'ipv6 hardware fib optimize prefixes' are not present globally, as long as at least one VRF is configured for IPv6 routing.
      # When 'false', separators are handled by each individual section.
      render_combined_separator_for_ipv6_hardware_and_unicast_routing: <bool; default=False>

      # Available from AVD 6.1.0.
      # When `true`, renders the new EOS CLI order using `ip_radius`, sorted by VRF name.
      # When `false` (default), renders the legacy CLI order using `ip_radius_source_interfaces`, sorted by source interface name.
      new_ip_radius_cli_order: <bool; default=False>

      # Available from AVD 6.1.0.
      # When `true`, renders the new EOS CLI order using `ip_tacacs`, sorted by VRF name.
      # When `false` (default), renders the legacy CLI order using `ip_tacacs_source_interfaces`, sorted by source interface name.
      new_ip_tacacs_cli_order: <bool; default=False>

      # Available from AVD 6.2.0.
      # When `true`, only renders the `mpls rsvp` CLI block when at least one `mpls.rsvp.*` setting is defined.
      # When `false` (default), renders `mpls rsvp` whenever `mpls.rsvp` is defined, even if no sub-settings are set.
      only_render_mpls_rsvp_with_settings: <bool; default=False>

      # Available from AVD 6.3.0.
      # When `true`, renders the `monitor layer1` CLI block only if `monitor_layer1.logging_transceiver.*` / `monitor_layer1.logging_mac_fault` sub-setting is `true` no matter the value of `monitor_layer1.enabled` is `true` or `false`.
      # When `false` (default), renders the `monitor layer1` cli block only if `monitor_layer1.enabled` is `true`.
      render_monitor_layer1_without_enabled: <bool; default=False>

      # Available from AVD 6.3.0.
      # When `true`, renders `spanning-tree portfast edge` on `ethernet_interfaces` and `port_channel_interfaces` when `spanning_tree_portfast` is set to `edge`, matching the running-config preserved by EOS 4.33.2F and later.
      # When `false` (default), renders the legacy `spanning-tree portfast` without the `edge` keyword.
      render_spanning_tree_portfast_edge: <bool; default=False>

      # Available from AVD 6.4.0.
      # When `true`, the '!' separator before 'boot secret' is only rendered when `boot.secret.key` is provided.
      # When `false` (default), the '!' separator is always rendered when `boot.secret` is defined, even if `boot.secret.key` is missing, for backward compatibility.
      only_render_separator_with_boot_secret_key: <bool; default=False>

      # Available from AVD 6.5.0.
      # When `true`, renders BGP peer groups globally and under address families in case-sensitive natural order, matching EOS CLI ordering.
      # When `false` (default), preserves the legacy case-insensitive natural order for BGP peer groups globally and under address families.
      new_bgp_peer_group_cli_order: <bool; default=False>

      # Available from AVD 6.6.0.
      # When `true`, always renders `next-hop <ip> originate` for `router_bgp.address_family_ipv4_labeled_unicast.next_hops`.
      # When `lfib_backup_ip_forwarding` is `true`, also renders `next-hop <ip> originate lfib-backup ip-forwarding` for the same address.
      # Plain originate commands are rendered first, followed by LFIB backup commands, with natural address sorting within each group.
      # EOS requires both commands to originate a route with LFIB backup.
      # When `false` (default), preserves the legacy behavior of rendering only one command per next-hop, in input order.
      # IPv6 labeled-unicast always renders both commands when LFIB backup is enabled, independently of this setting.
      render_bgp_ipv4_labeled_unicast_next_hop_originate_with_lfib_backup: <bool; default=False>
    ```
