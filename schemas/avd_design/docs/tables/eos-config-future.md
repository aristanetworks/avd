<!--
  ~ Copyright (c) 2026 Arista Networks, Inc.
  ~ Use of this source code is governed by the Apache License 2.0
  ~ that can be found in the LICENSE file.
  -->
=== "Table"

    | Variable | Type | Required | Default | Value Restrictions | Description |
    | -------- | ---- | -------- | ------- | ------------------ | ----------- |
    | [<samp>eos_config_future</samp>](## "eos_config_future") | Dictionary |  |  |  | Opt-in to future EOS CLI behaviors which will become default behaviors in a future AVD major version.<br>Individual flags are unset by default. Unset flags behave as `false`, unless `opt_in_through` includes the release where the behavior was introduced.<br>Explicit individual values take precedence over `opt_in_through`. |
    | [<samp>&nbsp;&nbsp;opt_in_through</samp>](## "eos_config_future.opt_in_through") | String |  |  | Valid Values:<br>- <code>6.1.0</code><br>- <code>6.2.0</code><br>- <code>6.3.0</code><br>- <code>6.4.0</code><br>- <code>6.5.0</code><br>- <code>6.6.0</code> | Enable all future EOS CLI behaviors introduced in the selected AVD release or earlier.<br>This setting only affects `eos_config_future` and does not opt in to behaviors in the other future namespace.<br>Explicit individual settings take precedence, including `false`. A flag set to `null` is treated as unset and follows `opt_in_through`.<br>When omitted, individual behaviors remain disabled unless explicitly enabled. |
    | [<samp>&nbsp;&nbsp;always_render_ip_routing_separator</samp>](## "eos_config_future.always_render_ip_routing_separator") | Boolean |  |  |  | Available from AVD 6.2.0.<br>Always render a '!' before the '(no) ip routing' command section.<br>Without this the '!' is missing when only configuring routing for VRFs. |
    | [<samp>&nbsp;&nbsp;render_combined_separator_for_ipv6_hardware_and_unicast_routing</samp>](## "eos_config_future.render_combined_separator_for_ipv6_hardware_and_unicast_routing") | Boolean |  |  |  | Available from AVD 6.4.0.<br>Render a single '!' separator for the combined IPv6 routing block when any of these are rendered:<br>- 'ipv6 unicast-routing'<br>- 'ipv6 unicast-routing vrf <vrf_name>'<br>- 'ipv6 hardware fib optimize prefixes profile <profile_name>'<br>Also render the '!' separator before the VRF IPv6 unicast-routing section even when 'ipv6 unicast-routing' and 'ipv6 hardware fib optimize prefixes' are not present globally, as long as at least one VRF is configured for IPv6 routing.<br>When 'false', separators are handled by each individual section. |
    | [<samp>&nbsp;&nbsp;new_ip_radius_cli_order</samp>](## "eos_config_future.new_ip_radius_cli_order") | Boolean |  |  |  | Available from AVD 6.1.0.<br>When `true`, renders the new EOS CLI order using `ip_radius`, sorted by VRF name.<br>When `false`, renders the legacy CLI order using `ip_radius_source_interfaces`, sorted by source interface name. |
    | [<samp>&nbsp;&nbsp;new_ip_tacacs_cli_order</samp>](## "eos_config_future.new_ip_tacacs_cli_order") | Boolean |  |  |  | Available from AVD 6.1.0.<br>When `true`, renders the new EOS CLI order using `ip_tacacs`, sorted by VRF name.<br>When `false`, renders the legacy CLI order using `ip_tacacs_source_interfaces`, sorted by source interface name. |
    | [<samp>&nbsp;&nbsp;only_render_mpls_rsvp_with_settings</samp>](## "eos_config_future.only_render_mpls_rsvp_with_settings") | Boolean |  |  |  | Available from AVD 6.2.0.<br>When `true`, only renders the `mpls rsvp` CLI block when at least one `mpls.rsvp.*` setting is defined.<br>When `false`, renders `mpls rsvp` whenever `mpls.rsvp` is defined, even if no sub-settings are set. |
    | [<samp>&nbsp;&nbsp;render_monitor_layer1_without_enabled</samp>](## "eos_config_future.render_monitor_layer1_without_enabled") | Boolean |  |  |  | Available from AVD 6.3.0.<br>When `true`, renders the `monitor layer1` CLI block only if `monitor_layer1.logging_transceiver.*` / `monitor_layer1.logging_mac_fault` sub-setting is `true` no matter the value of `monitor_layer1.enabled` is `true` or `false`.<br>When `false`, renders the `monitor layer1` cli block only if `monitor_layer1.enabled` is `true`. |
    | [<samp>&nbsp;&nbsp;render_spanning_tree_portfast_edge</samp>](## "eos_config_future.render_spanning_tree_portfast_edge") | Boolean |  |  |  | Available from AVD 6.3.0.<br>When `true`, renders `spanning-tree portfast edge` on `ethernet_interfaces` and `port_channel_interfaces` when `spanning_tree_portfast` is set to `edge`, matching the running-config preserved by EOS 4.33.2F and later.<br>When `false`, renders the legacy `spanning-tree portfast` without the `edge` keyword. |
    | [<samp>&nbsp;&nbsp;only_render_separator_with_boot_secret_key</samp>](## "eos_config_future.only_render_separator_with_boot_secret_key") | Boolean |  |  |  | Available from AVD 6.4.0.<br>When `true`, the '!' separator before 'boot secret' is only rendered when `boot.secret.key` is provided.<br>When `false`, the '!' separator is always rendered when `boot.secret` is defined, even if `boot.secret.key` is missing, for backward compatibility. |
    | [<samp>&nbsp;&nbsp;new_bgp_peer_group_cli_order</samp>](## "eos_config_future.new_bgp_peer_group_cli_order") | Boolean |  |  |  | Available from AVD 6.5.0.<br>When `true`, renders BGP peer groups globally and under address families in case-sensitive natural order, matching EOS CLI ordering.<br>When `false`, preserves the legacy case-insensitive natural order for BGP peer groups globally and under address families. |
    | [<samp>&nbsp;&nbsp;only_render_address_locking_with_settings</samp>](## "eos_config_future.only_render_address_locking_with_settings") | Boolean |  |  |  | Available from AVD 6.6.0.<br>When `true`, only renders the `address locking` CLI block when at least one `address_locking.*` setting renders a command.<br>When `false`, renders `address locking` whenever `address_locking` is defined, even if no sub-setting renders a command (for example when all `address_locking.*` booleans are `false`). |

=== "YAML"

    ```yaml
    # Opt-in to future EOS CLI behaviors which will become default behaviors in a future AVD major version.
    # Individual flags are unset by default. Unset flags behave as `false`, unless `opt_in_through` includes the release where the behavior was introduced.
    # Explicit individual values take precedence over `opt_in_through`.
    eos_config_future:

      # Enable all future EOS CLI behaviors introduced in the selected AVD release or earlier.
      # This setting only affects `eos_config_future` and does not opt in to behaviors in the other future namespace.
      # Explicit individual settings take precedence, including `false`. A flag set to `null` is treated as unset and follows `opt_in_through`.
      # When omitted, individual behaviors remain disabled unless explicitly enabled.
      opt_in_through: <str; "6.1.0" | "6.2.0" | "6.3.0" | "6.4.0" | "6.5.0" | "6.6.0">

      # Available from AVD 6.2.0.
      # Always render a '!' before the '(no) ip routing' command section.
      # Without this the '!' is missing when only configuring routing for VRFs.
      always_render_ip_routing_separator: <bool>

      # Available from AVD 6.4.0.
      # Render a single '!' separator for the combined IPv6 routing block when any of these are rendered:
      # - 'ipv6 unicast-routing'
      # - 'ipv6 unicast-routing vrf <vrf_name>'
      # - 'ipv6 hardware fib optimize prefixes profile <profile_name>'
      # Also render the '!' separator before the VRF IPv6 unicast-routing section even when 'ipv6 unicast-routing' and 'ipv6 hardware fib optimize prefixes' are not present globally, as long as at least one VRF is configured for IPv6 routing.
      # When 'false', separators are handled by each individual section.
      render_combined_separator_for_ipv6_hardware_and_unicast_routing: <bool>

      # Available from AVD 6.1.0.
      # When `true`, renders the new EOS CLI order using `ip_radius`, sorted by VRF name.
      # When `false`, renders the legacy CLI order using `ip_radius_source_interfaces`, sorted by source interface name.
      new_ip_radius_cli_order: <bool>

      # Available from AVD 6.1.0.
      # When `true`, renders the new EOS CLI order using `ip_tacacs`, sorted by VRF name.
      # When `false`, renders the legacy CLI order using `ip_tacacs_source_interfaces`, sorted by source interface name.
      new_ip_tacacs_cli_order: <bool>

      # Available from AVD 6.2.0.
      # When `true`, only renders the `mpls rsvp` CLI block when at least one `mpls.rsvp.*` setting is defined.
      # When `false`, renders `mpls rsvp` whenever `mpls.rsvp` is defined, even if no sub-settings are set.
      only_render_mpls_rsvp_with_settings: <bool>

      # Available from AVD 6.3.0.
      # When `true`, renders the `monitor layer1` CLI block only if `monitor_layer1.logging_transceiver.*` / `monitor_layer1.logging_mac_fault` sub-setting is `true` no matter the value of `monitor_layer1.enabled` is `true` or `false`.
      # When `false`, renders the `monitor layer1` cli block only if `monitor_layer1.enabled` is `true`.
      render_monitor_layer1_without_enabled: <bool>

      # Available from AVD 6.3.0.
      # When `true`, renders `spanning-tree portfast edge` on `ethernet_interfaces` and `port_channel_interfaces` when `spanning_tree_portfast` is set to `edge`, matching the running-config preserved by EOS 4.33.2F and later.
      # When `false`, renders the legacy `spanning-tree portfast` without the `edge` keyword.
      render_spanning_tree_portfast_edge: <bool>

      # Available from AVD 6.4.0.
      # When `true`, the '!' separator before 'boot secret' is only rendered when `boot.secret.key` is provided.
      # When `false`, the '!' separator is always rendered when `boot.secret` is defined, even if `boot.secret.key` is missing, for backward compatibility.
      only_render_separator_with_boot_secret_key: <bool>

      # Available from AVD 6.5.0.
      # When `true`, renders BGP peer groups globally and under address families in case-sensitive natural order, matching EOS CLI ordering.
      # When `false`, preserves the legacy case-insensitive natural order for BGP peer groups globally and under address families.
      new_bgp_peer_group_cli_order: <bool>

      # Available from AVD 6.6.0.
      # When `true`, only renders the `address locking` CLI block when at least one `address_locking.*` setting renders a command.
      # When `false`, renders `address locking` whenever `address_locking` is defined, even if no sub-setting renders a command (for example when all `address_locking.*` booleans are `false`).
      only_render_address_locking_with_settings: <bool>
    ```
