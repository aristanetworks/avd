<!--
  ~ Copyright (c) 2026 Arista Networks, Inc.
  ~ Use of this source code is governed by the Apache License 2.0
  ~ that can be found in the LICENSE file.
  -->
=== "Table"

    | Variable | Type | Required | Default | Value Restrictions | Description |
    | -------- | ---- | -------- | ------- | ------------------ | ----------- |
    | [<samp>eos_config_future</samp>](## "eos_config_future") | Dictionary |  |  |  | Opt-in to future EOS CLI behaviors which will become default behaviors in a future AVD major version.<br>Individual keys are unset by default. Unset keys behave as `false`, unless `opt_in_through` includes the release where the behavior was introduced.<br>Explicit individual values take precedence over `opt_in_through`. |
    | [<samp>&nbsp;&nbsp;opt_in_through</samp>](## "eos_config_future.opt_in_through") | String |  |  | Valid Values:<br>- <code>6.1.0</code><br>- <code>6.2.0</code><br>- <code>6.3.0</code><br>- <code>6.4.0</code><br>- <code>6.5.0</code><br>- <code>6.6.0</code> | Enable all future EOS CLI behaviors introduced in the selected AVD release or earlier.<br>This setting only affects `eos_config_future` and does not opt in to behaviors in the other future namespace.<br>Explicit individual settings take precedence.<br>When omitted, individual behaviors remain disabled unless explicitly enabled. |
    | [<samp>&nbsp;&nbsp;always_render_ip_routing_separator</samp>](## "eos_config_future.always_render_ip_routing_separator") | Boolean |  |  |  | Available from AVD 6.2.0.<br>When this behavior is enabled, AVD renders a `!` separator before the IP routing command section, including when routing is configured only for VRFs.<br>Otherwise, the separator can be missing when only per-VRF routing commands are rendered. |
    | [<samp>&nbsp;&nbsp;render_combined_separator_for_ipv6_hardware_and_unicast_routing</samp>](## "eos_config_future.render_combined_separator_for_ipv6_hardware_and_unicast_routing") | Boolean |  |  |  | Available from AVD 6.4.0.<br>When this behavior is enabled, AVD renders a single `!` separator for the combined IPv6 routing block containing global and per-VRF unicast-routing commands and the hardware FIB optimization profile.<br>The separator is also rendered when only per-VRF IPv6 unicast-routing commands are present.<br>Otherwise, separators are handled independently for global IPv6 routing, hardware FIB optimization, and per-VRF IPv6 routing. |
    | [<samp>&nbsp;&nbsp;new_ip_radius_cli_order</samp>](## "eos_config_future.new_ip_radius_cli_order") | Boolean |  |  |  | Available from AVD 6.1.0.<br>When this behavior is enabled, AVD renders VRF-based RADIUS source-interface settings using current EOS CLI syntax, with the default VRF first and other VRFs sorted by name.<br>Otherwise, AVD renders the legacy commands sorted by source interface name.<br>Deprecated interface-based RADIUS settings retain their legacy rendering. |
    | [<samp>&nbsp;&nbsp;new_ip_tacacs_cli_order</samp>](## "eos_config_future.new_ip_tacacs_cli_order") | Boolean |  |  |  | Available from AVD 6.1.0.<br>When this behavior is enabled, AVD renders VRF-based TACACS+ source-interface settings using current EOS CLI syntax, with the default VRF first and other VRFs sorted by name.<br>Otherwise, AVD renders the legacy commands sorted by source interface name.<br>Deprecated interface-based TACACS+ settings retain their legacy rendering. |
    | [<samp>&nbsp;&nbsp;only_render_mpls_rsvp_with_settings</samp>](## "eos_config_future.only_render_mpls_rsvp_with_settings") | Boolean |  |  |  | Available from AVD 6.2.0.<br>When this behavior is enabled, AVD renders the `mpls rsvp` CLI block only when at least one RSVP setting is provided.<br>Otherwise, AVD also renders the block when RSVP is present in the input without any settings. |
    | [<samp>&nbsp;&nbsp;render_monitor_layer1_without_enabled</samp>](## "eos_config_future.render_monitor_layer1_without_enabled") | Boolean |  |  |  | Available from AVD 6.3.0.<br>When this behavior is enabled, AVD renders the `monitor layer1` CLI block when Layer 1 monitoring is explicitly enabled or when any transceiver or MAC fault logging option is enabled.<br>Otherwise, AVD renders the block only when Layer 1 monitoring is explicitly enabled. |
    | [<samp>&nbsp;&nbsp;render_spanning_tree_portfast_edge</samp>](## "eos_config_future.render_spanning_tree_portfast_edge") | Boolean |  |  |  | Available from AVD 6.3.0.<br>When this behavior is enabled, AVD renders `spanning-tree portfast edge` for Ethernet and Port-Channel interfaces configured as spanning-tree edge ports, matching the running configuration preserved by EOS 4.33.2F and later.<br>Otherwise, AVD renders the legacy `spanning-tree portfast` command without the `edge` keyword. |
    | [<samp>&nbsp;&nbsp;only_render_separator_with_boot_secret_key</samp>](## "eos_config_future.only_render_separator_with_boot_secret_key") | Boolean |  |  |  | Available from AVD 6.4.0.<br>When this behavior is enabled, AVD renders the `!` separator before `boot secret` only when a boot secret key is provided.<br>Otherwise, AVD also renders the separator when boot secret settings are present without a key. |
    | [<samp>&nbsp;&nbsp;new_bgp_peer_group_cli_order</samp>](## "eos_config_future.new_bgp_peer_group_cli_order") | Boolean |  |  |  | Available from AVD 6.5.0.<br>When this behavior is enabled, AVD renders BGP peer groups globally and under address families in case-sensitive natural order, matching EOS CLI ordering.<br>Otherwise, AVD preserves the legacy case-insensitive natural order for BGP peer groups globally and under address families. |
    | [<samp>&nbsp;&nbsp;only_render_address_locking_with_settings</samp>](## "eos_config_future.only_render_address_locking_with_settings") | Boolean |  |  |  | Available from AVD 6.6.0.<br>When this behavior is enabled, AVD renders the `address locking` CLI block only when at least one address-locking setting renders a command.<br>Otherwise, AVD also renders the block when address-locking input is present but none of its settings render a command. |
    | [<samp>&nbsp;&nbsp;render_bgp_ipv4_labeled_unicast_next_hop_originate_with_lfib_backup</samp>](## "eos_config_future.render_bgp_ipv4_labeled_unicast_next_hop_originate_with_lfib_backup") | Boolean |  |  |  | Available from AVD 6.6.0.<br>When this behavior is enabled, always renders `next-hop <ip> originate` for `router_bgp.address_family_ipv4_labeled_unicast.next_hops`.<br>When `lfib_backup_ip_forwarding` is `true`, also renders `next-hop <ip> originate lfib-backup ip-forwarding` for the same address.<br>Plain originate commands are rendered first, followed by LFIB backup commands, with natural address sorting within each group.<br>EOS requires both commands to originate a route with LFIB backup.<br>Otherwise, preserves the legacy behavior of rendering only one command per next-hop, in input order.<br>IPv6 labeled-unicast always renders both commands when LFIB backup is enabled, independently of this setting. |

=== "YAML"

    ```yaml
    # Opt-in to future EOS CLI behaviors which will become default behaviors in a future AVD major version.
    # Individual keys are unset by default. Unset keys behave as `false`, unless `opt_in_through` includes the release where the behavior was introduced.
    # Explicit individual values take precedence over `opt_in_through`.
    eos_config_future:

      # Enable all future EOS CLI behaviors introduced in the selected AVD release or earlier.
      # This setting only affects `eos_config_future` and does not opt in to behaviors in the other future namespace.
      # Explicit individual settings take precedence.
      # When omitted, individual behaviors remain disabled unless explicitly enabled.
      opt_in_through: <str; "6.1.0" | "6.2.0" | "6.3.0" | "6.4.0" | "6.5.0" | "6.6.0">

      # Available from AVD 6.2.0.
      # When this behavior is enabled, AVD renders a `!` separator before the IP routing command section, including when routing is configured only for VRFs.
      # Otherwise, the separator can be missing when only per-VRF routing commands are rendered.
      always_render_ip_routing_separator: <bool>

      # Available from AVD 6.4.0.
      # When this behavior is enabled, AVD renders a single `!` separator for the combined IPv6 routing block containing global and per-VRF unicast-routing commands and the hardware FIB optimization profile.
      # The separator is also rendered when only per-VRF IPv6 unicast-routing commands are present.
      # Otherwise, separators are handled independently for global IPv6 routing, hardware FIB optimization, and per-VRF IPv6 routing.
      render_combined_separator_for_ipv6_hardware_and_unicast_routing: <bool>

      # Available from AVD 6.1.0.
      # When this behavior is enabled, AVD renders VRF-based RADIUS source-interface settings using current EOS CLI syntax, with the default VRF first and other VRFs sorted by name.
      # Otherwise, AVD renders the legacy commands sorted by source interface name.
      # Deprecated interface-based RADIUS settings retain their legacy rendering.
      new_ip_radius_cli_order: <bool>

      # Available from AVD 6.1.0.
      # When this behavior is enabled, AVD renders VRF-based TACACS+ source-interface settings using current EOS CLI syntax, with the default VRF first and other VRFs sorted by name.
      # Otherwise, AVD renders the legacy commands sorted by source interface name.
      # Deprecated interface-based TACACS+ settings retain their legacy rendering.
      new_ip_tacacs_cli_order: <bool>

      # Available from AVD 6.2.0.
      # When this behavior is enabled, AVD renders the `mpls rsvp` CLI block only when at least one RSVP setting is provided.
      # Otherwise, AVD also renders the block when RSVP is present in the input without any settings.
      only_render_mpls_rsvp_with_settings: <bool>

      # Available from AVD 6.3.0.
      # When this behavior is enabled, AVD renders the `monitor layer1` CLI block when Layer 1 monitoring is explicitly enabled or when any transceiver or MAC fault logging option is enabled.
      # Otherwise, AVD renders the block only when Layer 1 monitoring is explicitly enabled.
      render_monitor_layer1_without_enabled: <bool>

      # Available from AVD 6.3.0.
      # When this behavior is enabled, AVD renders `spanning-tree portfast edge` for Ethernet and Port-Channel interfaces configured as spanning-tree edge ports, matching the running configuration preserved by EOS 4.33.2F and later.
      # Otherwise, AVD renders the legacy `spanning-tree portfast` command without the `edge` keyword.
      render_spanning_tree_portfast_edge: <bool>

      # Available from AVD 6.4.0.
      # When this behavior is enabled, AVD renders the `!` separator before `boot secret` only when a boot secret key is provided.
      # Otherwise, AVD also renders the separator when boot secret settings are present without a key.
      only_render_separator_with_boot_secret_key: <bool>

      # Available from AVD 6.5.0.
      # When this behavior is enabled, AVD renders BGP peer groups globally and under address families in case-sensitive natural order, matching EOS CLI ordering.
      # Otherwise, AVD preserves the legacy case-insensitive natural order for BGP peer groups globally and under address families.
      new_bgp_peer_group_cli_order: <bool>

      # Available from AVD 6.6.0.
      # When this behavior is enabled, AVD renders the `address locking` CLI block only when at least one address-locking setting renders a command.
      # Otherwise, AVD also renders the block when address-locking input is present but none of its settings render a command.
      only_render_address_locking_with_settings: <bool>

      # Available from AVD 6.6.0.
      # When this behavior is enabled, always renders `next-hop <ip> originate` for `router_bgp.address_family_ipv4_labeled_unicast.next_hops`.
      # When `lfib_backup_ip_forwarding` is `true`, also renders `next-hop <ip> originate lfib-backup ip-forwarding` for the same address.
      # Plain originate commands are rendered first, followed by LFIB backup commands, with natural address sorting within each group.
      # EOS requires both commands to originate a route with LFIB backup.
      # Otherwise, preserves the legacy behavior of rendering only one command per next-hop, in input order.
      # IPv6 labeled-unicast always renders both commands when LFIB backup is enabled, independently of this setting.
      render_bgp_ipv4_labeled_unicast_next_hop_originate_with_lfib_backup: <bool>
    ```
