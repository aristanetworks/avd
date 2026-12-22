<!--
  ~ Copyright (c) 2026 Arista Networks, Inc.
  ~ Use of this source code is governed by the Apache License 2.0
  ~ that can be found in the LICENSE file.
  -->
=== "Table"

    | Variable | Type | Required | Default | Value Restrictions | Description |
    | -------- | ---- | -------- | ------- | ------------------ | ----------- |
    | [<samp>default_mgmt_method</samp>](## "default_mgmt_method") | String |  | `oob` | Valid Values:<br>- <code>oob</code><br>- <code>inband</code><br>- <code>none</code> | `default_mgmt_method` controls the default VRF and source interface used for the following management and monitoring protocols configured with AVD Design:<br>  - `aaa_settings`<br>  - `cv_settings`<br>  - `logging_settings`<br>  - `management_eapi`<br>  - `ntp_settings`<br>  - `sflow_settings`<br>  - `snmp_settings`<br>  - `ssh_settings`<br><br>`oob` means the protocols will be configured with the VRF set by `mgmt_interface_vrf` and `mgmt_interface` as the source interface.<br>`inband` means the protocols will be configured with the VRF set by `inband_mgmt_vrf` and `inband_mgmt_interface` as the source interface.<br>`none` means the VRF and or interface must be manually set for each protocol.<br>This can be overridden under the settings for each protocol.<br> |
    | [<samp>ipv6_mgmt_destination_networks</samp>](## "ipv6_mgmt_destination_networks") | List, items: String |  |  |  | List of IPv6 prefixes to configure as static routes towards the OOB IPv6 Management interface gateway.<br>Replaces the default route.<br>This setting is ignored when the OOB management interface is configured for IPv6 autoconfiguration (SLAAC) and to accept the default route from Router Advertisements.<br> |
    | [<samp>&nbsp;&nbsp;-&nbsp;&lt;str&gt;</samp>](## "ipv6_mgmt_destination_networks.[]") | String |  |  |  | IPv6_network/Mask. |
    | [<samp>ipv6_mgmt_gateway</samp>](## "ipv6_mgmt_gateway") <span style="color:red">deprecated</span> | String |  |  | Format: ipv6 | OOB Management interface gateway in IPv6 format.<br>Used as next-hop for default gateway or static routes defined under 'ipv6_mgmt_destination_networks'.<br>This setting is ignored when the OOB management interface is configured for IPv6 autoconfiguration (SLAAC) and to accept the default route from Router Advertisements.<br><span style="color:red">This key is deprecated. Support will be removed in AVD version 7.0.0. Use <samp>mgmt_interface_settings.ipv6.gateway</samp> instead.</span> |
    | [<samp>mgmt_destination_networks</samp>](## "mgmt_destination_networks") | List, items: String |  |  |  | List of IPv4 prefixes to configure as static routes towards the OOB Management interface gateway.<br>Replaces the default route.<br>This setting is ignored when the OOB management interface is configured for DHCP and to accept the default route from DHCP. |
    | [<samp>&nbsp;&nbsp;-&nbsp;&lt;str&gt;</samp>](## "mgmt_destination_networks.[]") | String |  |  |  | IPv4_address/Mask. |
    | [<samp>mgmt_gateway</samp>](## "mgmt_gateway") <span style="color:red">deprecated</span> | String |  |  |  | OOB Management interface gateway in IPv4 format.<br>Used as next-hop for default gateway or static routes defined under 'mgmt_destination_networks'.<br>This setting is ignored when the OOB management interface is configured for DHCP and to accept the default route from DHCP.<br><span style="color:red">This key is deprecated. Support will be removed in AVD version 7.0.0. Use <samp>mgmt_interface_settings.ipv4.gateway</samp> instead.</span> |
    | [<samp>mgmt_interface</samp>](## "mgmt_interface") <span style="color:red">deprecated</span> | String |  | `Management1` |  | OOB Management interface.<span style="color:red">This key is deprecated. Support will be removed in AVD version 7.0.0. Use <samp>mgmt_interface_settings.interface</samp> instead.</span> |
    | [<samp>mgmt_interface_description</samp>](## "mgmt_interface_description") <span style="color:red">deprecated</span> | String |  | `OOB_MANAGEMENT` |  | Management interface description.<br><span style="color:red">This key is deprecated. Support will be removed in AVD version 7.0.0. Use <samp>mgmt_interface_settings.description</samp> instead.</span> |
    | [<samp>mgmt_interface_settings</samp>](## "mgmt_interface_settings") | Dictionary |  |  |  | Out-of-Band (OOB) management interface settings.<br>Subnet-derived management addresses must differ from their effective gateways.<br>These settings override the corresponding global variables where applicable. |
    | [<samp>&nbsp;&nbsp;description</samp>](## "mgmt_interface_settings.description") | String |  | `OOB_MANAGEMENT` |  | Interface description configured on the management interface. |
    | [<samp>&nbsp;&nbsp;vrf</samp>](## "mgmt_interface_settings.vrf") | String |  | `MGMT` |  | VRF name used for the management interface. |
    | [<samp>&nbsp;&nbsp;vrf_routing</samp>](## "mgmt_interface_settings.vrf_routing") | Boolean |  | `False` |  | Enable IP routing in the management VRF. |
    | [<samp>&nbsp;&nbsp;interface</samp>](## "mgmt_interface_settings.interface") | String |  | `Management1` |  | Name of the management interface (e.g. Management0, Management1). |
    | [<samp>&nbsp;&nbsp;shutdown</samp>](## "mgmt_interface_settings.shutdown") | String |  | `false` | Value is converted to lower case.<br>Valid Values:<br>- <code>true</code><br>- <code>false</code><br>- <code>auto</code> | Control the management interface shutdown state.<br>- "true": Always shut down the interface, even when management addressing is configured.<br>- "false": Configure "no shutdown" when management addressing is configured; otherwise, generate no interface configuration.<br>- "auto": Configure "no shutdown" when management addressing is configured; otherwise, shut down the interface.<br>Management addressing includes a static IPv4 or IPv6 address, DHCP, or IPv6 autoconfiguration (SLAAC).<br>When shutting down an interface without management addressing, only its name and shutdown state are configured. |
    | [<samp>&nbsp;&nbsp;lldp</samp>](## "mgmt_interface_settings.lldp") | Dictionary |  |  |  | LLDP settings for the management interface. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;transmit</samp>](## "mgmt_interface_settings.lldp.transmit") | Boolean |  |  |  | Enable LLDP transmission on the management interface. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;receive</samp>](## "mgmt_interface_settings.lldp.receive") | Boolean |  |  |  | Enable LLDP reception on the management interface. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;ztp_vlan</samp>](## "mgmt_interface_settings.lldp.ztp_vlan") | Integer |  |  |  | VLAN ID advertised via LLDP for Zero Touch Provisioning (ZTP). |
    | [<samp>&nbsp;&nbsp;ipv4</samp>](## "mgmt_interface_settings.ipv4") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;gateway</samp>](## "mgmt_interface_settings.ipv4.gateway") | String |  |  | Format: ipv4 | OOB management IPv4 gateway used as next-hop for the default route or routes in `mgmt_destination_networks`.<br>When omitted, defaults to the first usable address of `subnet`, if configured. Set null to disable an inherited or inferred gateway.<br>The node-level `mgmt_gateway` takes precedence.<br>Ignored when using DHCP and accepting its learned default route. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;subnet</samp>](## "mgmt_interface_settings.ipv4.subnet") | String |  |  | Format: ipv4_cidr | IPv4 subnet used to calculate the OOB management address when node `mgmt_ip` is unset.<br>Selects offset `mgmt_id - 1 + ip_offset` from the first usable address; `mgmt_id` defaults to the resolved node `id`.<br>The result must fit in the usable range and retains the subnet prefix length. Host bits are ignored.<br>Network and broadcast addresses are excluded except for `/31` and `/32`.<br>Explicit `mgmt_ip` (including `dhcp`) and applicable ACT overrides take precedence; `default_dhcp` is only a fallback.<br>An allocated address matching the effective gateway raises an error; gateways are not skipped automatically. Duplicate addresses across devices are not checked. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;ip_offset</samp>](## "mgmt_interface_settings.ipv4.ip_offset") | Integer |  | `1` | Min: 0 | Additional IPv4 address offset when calculating the OOB management address from `subnet`.<br>The default offset of 1 leaves the first usable address for the gateway: management ID 1 selects 10.64.0.2/24 from 10.64.0.0/24. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;default_dhcp</samp>](## "mgmt_interface_settings.ipv4.default_dhcp") | Boolean |  | `False` |  | Use DHCP (Dynamic Host Configuration Protocol) for IPv4 management addressing when neither node `mgmt_ip` nor the resolved IPv4 `subnet` is set.<br>An explicit node `mgmt_ip`, including `dhcp`, or a subnet-derived address takes precedence. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;dhcp_accept_default_route</samp>](## "mgmt_interface_settings.ipv4.dhcp_accept_default_route") | Boolean |  | `True` |  | Accept the default route learned through DHCP.<br>When node `mgmt_ip` is set to `dhcp`, this also requires `avd_design_future.accept_dhcp_default_route_for_mgmt_ip_dhcp: true`.<br>That requirement does not apply when DHCP is enabled through `default_dhcp`.<br>When default-route acceptance is enabled, `gateway` and `mgmt_destination_networks` are ignored. |
    | [<samp>&nbsp;&nbsp;ipv6</samp>](## "mgmt_interface_settings.ipv6") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;gateway</samp>](## "mgmt_interface_settings.ipv6.gateway") | String |  |  | Format: ipv6 | OOB management IPv6 gateway used as next-hop for the default route or routes in `ipv6_mgmt_destination_networks`.<br>When omitted, defaults to the first usable address of `subnet`, if configured. Set null to disable an inherited or inferred gateway.<br>The node-level `ipv6_mgmt_gateway` takes precedence.<br>Ignored when using SLAAC and accepting its learned default route. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;subnet</samp>](## "mgmt_interface_settings.ipv6.subnet") | String |  |  | Format: ipv6_cidr | IPv6 subnet used to calculate the OOB management address when node `ipv6_mgmt_ip` is unset.<br>Selects offset `mgmt_id - 1 + ip_offset` from the first usable address; `mgmt_id` defaults to the resolved node `id`.<br>The result must fit in the usable range and retains the subnet prefix length. Host bits are ignored.<br>Subnet-router anycast is excluded except for `/127` and `/128`; the final address is usable.<br>Explicit `ipv6_mgmt_ip` (including `auto-config`) takes precedence; `default_auto_config` is only a fallback.<br>An allocated address matching the effective gateway raises an error; gateways are not skipped automatically. Duplicate addresses across devices are not checked. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;ip_offset</samp>](## "mgmt_interface_settings.ipv6.ip_offset") | Integer |  | `1` | Min: 0 | Additional IPv6 address offset when calculating the OOB management address from `subnet`.<br>The default offset of 1 leaves the first usable address for the gateway: management ID 1 selects 2001:db8::2/64 from 2001:db8::/64. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;default_auto_config</samp>](## "mgmt_interface_settings.ipv6.default_auto_config") | Boolean |  | `False` |  | Use SLAAC (Stateless Address Autoconfiguration) for IPv6 management addressing when neither node `ipv6_mgmt_ip` nor the resolved IPv6 `subnet` is set.<br>An explicit node `ipv6_mgmt_ip`, including `auto-config`, or a subnet-derived address takes precedence. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;auto_config_accept_default_route</samp>](## "mgmt_interface_settings.ipv6.auto_config_accept_default_route") | Boolean |  | `True` |  | Accept the default route and honor route preferences from Router Advertisements when using SLAAC.<br>When node `ipv6_mgmt_ip` is set to `auto-config`, this also requires `avd_design_future.accept_ra_default_route_for_ipv6_mgmt_ip_auto_config: true`.<br>That requirement does not apply when IPv6 autoconfiguration (SLAAC) is enabled through `default_auto_config`.<br>When default-route acceptance is enabled, `gateway` and `ipv6_mgmt_destination_networks` are ignored. |
    | [<samp>&nbsp;&nbsp;structured_config</samp>](## "mgmt_interface_settings.structured_config") | Dictionary |  |  |  | Custom structured config added under management_interfaces.[name=<management_interface>] for the EOS Config schema.<br>Applied to the resolved management interface name, even when no management addressing is configured.<br>Overrides the generated interface configuration.<br>Profiles recursively inherit unset fields from their parent profile and the global settings.<br>Set structured_config to null to clear the inherited block. |
    | [<samp>mgmt_interface_vrf</samp>](## "mgmt_interface_vrf") <span style="color:red">deprecated</span> | String |  | `MGMT` |  | OOB Management VRF.<span style="color:red">This key is deprecated. Support will be removed in AVD version 7.0.0. Use <samp>mgmt_interface_settings.vrf</samp> instead.</span> |
    | [<samp>mgmt_vrf_routing</samp>](## "mgmt_vrf_routing") <span style="color:red">deprecated</span> | Boolean |  | `False` |  | Configure IP routing for the OOB Management VRF.<span style="color:red">This key is deprecated. Support will be removed in AVD version 7.0.0. Use <samp>mgmt_interface_settings.vrf_routing</samp> instead.</span> |

=== "YAML"

    ```yaml
    # `default_mgmt_method` controls the default VRF and source interface used for the following management and monitoring protocols configured with AVD Design:
    #   - `aaa_settings`
    #   - `cv_settings`
    #   - `logging_settings`
    #   - `management_eapi`
    #   - `ntp_settings`
    #   - `sflow_settings`
    #   - `snmp_settings`
    #   - `ssh_settings`
    #
    # `oob` means the protocols will be configured with the VRF set by `mgmt_interface_vrf` and `mgmt_interface` as the source interface.
    # `inband` means the protocols will be configured with the VRF set by `inband_mgmt_vrf` and `inband_mgmt_interface` as the source interface.
    # `none` means the VRF and or interface must be manually set for each protocol.
    # This can be overridden under the settings for each protocol.
    default_mgmt_method: <str; "oob" | "inband" | "none"; default="oob">

    # List of IPv6 prefixes to configure as static routes towards the OOB IPv6 Management interface gateway.
    # Replaces the default route.
    # This setting is ignored when the OOB management interface is configured for IPv6 autoconfiguration (SLAAC) and to accept the default route from Router Advertisements.
    ipv6_mgmt_destination_networks:

        # IPv6_network/Mask.
      - <str>

    # OOB Management interface gateway in IPv6 format.
    # Used as next-hop for default gateway or static routes defined under 'ipv6_mgmt_destination_networks'.
    # This setting is ignored when the OOB management interface is configured for IPv6 autoconfiguration (SLAAC) and to accept the default route from Router Advertisements.
    # This key is deprecated.
    # Support will be removed in AVD version 7.0.0.
    # Use `mgmt_interface_settings.ipv6.gateway` instead.
    ipv6_mgmt_gateway: <str>

    # List of IPv4 prefixes to configure as static routes towards the OOB Management interface gateway.
    # Replaces the default route.
    # This setting is ignored when the OOB management interface is configured for DHCP and to accept the default route from DHCP.
    mgmt_destination_networks:

        # IPv4_address/Mask.
      - <str>

    # OOB Management interface gateway in IPv4 format.
    # Used as next-hop for default gateway or static routes defined under 'mgmt_destination_networks'.
    # This setting is ignored when the OOB management interface is configured for DHCP and to accept the default route from DHCP.
    # This key is deprecated.
    # Support will be removed in AVD version 7.0.0.
    # Use `mgmt_interface_settings.ipv4.gateway` instead.
    mgmt_gateway: <str>

    # OOB Management interface.
    # This key is deprecated.
    # Support will be removed in AVD version 7.0.0.
    # Use `mgmt_interface_settings.interface` instead.
    mgmt_interface: <str; default="Management1">

    # Management interface description.
    # This key is deprecated.
    # Support will be removed in AVD version 7.0.0.
    # Use `mgmt_interface_settings.description` instead.
    mgmt_interface_description: <str; default="OOB_MANAGEMENT">

    # Out-of-Band (OOB) management interface settings.
    # Subnet-derived management addresses must differ from their effective gateways.
    # These settings override the corresponding global variables where applicable.
    mgmt_interface_settings:

      # Interface description configured on the management interface.
      description: <str; default="OOB_MANAGEMENT">

      # VRF name used for the management interface.
      vrf: <str; default="MGMT">

      # Enable IP routing in the management VRF.
      vrf_routing: <bool; default=False>

      # Name of the management interface (e.g. Management0, Management1).
      interface: <str; default="Management1">

      # Control the management interface shutdown state.
      # - "true": Always shut down the interface, even when management addressing is configured.
      # - "false": Configure "no shutdown" when management addressing is configured; otherwise, generate no interface configuration.
      # - "auto": Configure "no shutdown" when management addressing is configured; otherwise, shut down the interface.
      # Management addressing includes a static IPv4 or IPv6 address, DHCP, or IPv6 autoconfiguration (SLAAC).
      # When shutting down an interface without management addressing, only its name and shutdown state are configured.
      shutdown: <str; "true" | "false" | "auto"; default="false">

      # LLDP settings for the management interface.
      lldp:

        # Enable LLDP transmission on the management interface.
        transmit: <bool>

        # Enable LLDP reception on the management interface.
        receive: <bool>

        # VLAN ID advertised via LLDP for Zero Touch Provisioning (ZTP).
        ztp_vlan: <int>
      ipv4:

        # OOB management IPv4 gateway used as next-hop for the default route or routes in `mgmt_destination_networks`.
        # When omitted, defaults to the first usable address of `subnet`, if configured. Set null to disable an inherited or inferred gateway.
        # The node-level `mgmt_gateway` takes precedence.
        # Ignored when using DHCP and accepting its learned default route.
        gateway: <str>

        # IPv4 subnet used to calculate the OOB management address when node `mgmt_ip` is unset.
        # Selects offset `mgmt_id - 1 + ip_offset` from the first usable address; `mgmt_id` defaults to the resolved node `id`.
        # The result must fit in the usable range and retains the subnet prefix length. Host bits are ignored.
        # Network and broadcast addresses are excluded except for `/31` and `/32`.
        # Explicit `mgmt_ip` (including `dhcp`) and applicable ACT overrides take precedence; `default_dhcp` is only a fallback.
        # An allocated address matching the effective gateway raises an error; gateways are not skipped automatically. Duplicate addresses across devices are not checked.
        subnet: <str>

        # Additional IPv4 address offset when calculating the OOB management address from `subnet`.
        # The default offset of 1 leaves the first usable address for the gateway: management ID 1 selects 10.64.0.2/24 from 10.64.0.0/24.
        ip_offset: <int; >=0; default=1>

        # Use DHCP (Dynamic Host Configuration Protocol) for IPv4 management addressing when neither node `mgmt_ip` nor the resolved IPv4 `subnet` is set.
        # An explicit node `mgmt_ip`, including `dhcp`, or a subnet-derived address takes precedence.
        default_dhcp: <bool; default=False>

        # Accept the default route learned through DHCP.
        # When node `mgmt_ip` is set to `dhcp`, this also requires `avd_design_future.accept_dhcp_default_route_for_mgmt_ip_dhcp: true`.
        # That requirement does not apply when DHCP is enabled through `default_dhcp`.
        # When default-route acceptance is enabled, `gateway` and `mgmt_destination_networks` are ignored.
        dhcp_accept_default_route: <bool; default=True>
      ipv6:

        # OOB management IPv6 gateway used as next-hop for the default route or routes in `ipv6_mgmt_destination_networks`.
        # When omitted, defaults to the first usable address of `subnet`, if configured. Set null to disable an inherited or inferred gateway.
        # The node-level `ipv6_mgmt_gateway` takes precedence.
        # Ignored when using SLAAC and accepting its learned default route.
        gateway: <str>

        # IPv6 subnet used to calculate the OOB management address when node `ipv6_mgmt_ip` is unset.
        # Selects offset `mgmt_id - 1 + ip_offset` from the first usable address; `mgmt_id` defaults to the resolved node `id`.
        # The result must fit in the usable range and retains the subnet prefix length. Host bits are ignored.
        # Subnet-router anycast is excluded except for `/127` and `/128`; the final address is usable.
        # Explicit `ipv6_mgmt_ip` (including `auto-config`) takes precedence; `default_auto_config` is only a fallback.
        # An allocated address matching the effective gateway raises an error; gateways are not skipped automatically. Duplicate addresses across devices are not checked.
        subnet: <str>

        # Additional IPv6 address offset when calculating the OOB management address from `subnet`.
        # The default offset of 1 leaves the first usable address for the gateway: management ID 1 selects 2001:db8::2/64 from 2001:db8::/64.
        ip_offset: <int; >=0; default=1>

        # Use SLAAC (Stateless Address Autoconfiguration) for IPv6 management addressing when neither node `ipv6_mgmt_ip` nor the resolved IPv6 `subnet` is set.
        # An explicit node `ipv6_mgmt_ip`, including `auto-config`, or a subnet-derived address takes precedence.
        default_auto_config: <bool; default=False>

        # Accept the default route and honor route preferences from Router Advertisements when using SLAAC.
        # When node `ipv6_mgmt_ip` is set to `auto-config`, this also requires `avd_design_future.accept_ra_default_route_for_ipv6_mgmt_ip_auto_config: true`.
        # That requirement does not apply when IPv6 autoconfiguration (SLAAC) is enabled through `default_auto_config`.
        # When default-route acceptance is enabled, `gateway` and `ipv6_mgmt_destination_networks` are ignored.
        auto_config_accept_default_route: <bool; default=True>

      # Custom structured config added under management_interfaces.[name=<management_interface>] for the EOS Config schema.
      # Applied to the resolved management interface name, even when no management addressing is configured.
      # Overrides the generated interface configuration.
      # Profiles recursively inherit unset fields from their parent profile and the global settings.
      # Set structured_config to null to clear the inherited block.
      structured_config: <dict>

    # OOB Management VRF.
    # This key is deprecated.
    # Support will be removed in AVD version 7.0.0.
    # Use `mgmt_interface_settings.vrf` instead.
    mgmt_interface_vrf: <str; default="MGMT">

    # Configure IP routing for the OOB Management VRF.
    # This key is deprecated.
    # Support will be removed in AVD version 7.0.0.
    # Use `mgmt_interface_settings.vrf_routing` instead.
    mgmt_vrf_routing: <bool; default=False>
    ```
