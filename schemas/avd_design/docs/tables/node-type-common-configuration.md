<!--
  ~ Copyright (c) 2026 Arista Networks, Inc.
  ~ Use of this source code is governed by the Apache License 2.0
  ~ that can be found in the LICENSE file.
  -->
=== "Table"

    | Variable | Type | Required | Default | Value Restrictions | Description |
    | -------- | ---- | -------- | ------- | ------------------ | ----------- |
    | [<samp>&lt;node_type_keys.key&gt;</samp>](## "<node_type_keys.key>") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;defaults</samp>](## "<node_type_keys.key>.defaults") | Dictionary |  |  |  | Define variables for all nodes of this type. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;id</samp>](## "<node_type_keys.key>.defaults.id") | Integer |  |  |  | Unique identifier used for IP addressing and other algorithms. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;platform</samp>](## "<node_type_keys.key>.defaults.platform") | String |  |  |  | Arista platform family. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;mac_address</samp>](## "<node_type_keys.key>.defaults.mac_address") | String |  |  |  | Leverage to document management interface mac address. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;system_mac_address</samp>](## "<node_type_keys.key>.defaults.system_mac_address") | String |  |  |  | System MAC Address in this following format: "xx:xx:xx:xx:xx:xx".<br>Set to the same MAC address as available in "show version" on the device.<br>"system_mac_address" can also be set directly as a hostvar.<br>If both are set, the setting under node type settings takes precedence.<br>Mutually exclusive with "custom_system_mac_address", whether defined globally or in node configuration.<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;custom_system_mac_address</samp>](## "<node_type_keys.key>.defaults.custom_system_mac_address") | String |  |  |  | Set a custom EOS system MAC address using an AVD string formatter template.<br>When set, the rendered value is configured with `system mac-address` and used as the effective system MAC address for EOS configuration, AVD metadata, SNMP engine ID generation, CloudVision identification and the CloudVision-based Zscaler integration.<br>The node configuration value takes precedence over the global `custom_system_mac_address` value.<br>Mutually exclusive with `system_mac_address`, whether defined globally or in node configuration.<br>If unset, the existing `system_mac_address` behavior is unchanged.<br>The rendered value must be a unicast MAC address in `hhhh.hhhh.hhhh`, `hh:hh:hh:hh:hh:hh` or `hhhhhhhhhhhh` format (where `h` is a hexadecimal digit). The all-zero address is reserved and not accepted by EOS.<br>Regardless of the input format, the MAC address is normalized to `hh:hh:hh:hh:hh:hh` format in the generated EOS configuration and AVD metadata.<br>Only the following template fields are supported: `device_id` (AVD node ID as an integer) and `hostname`.<br><br>Examples:<br>  - template `021c.7300.{device_id:04x}` will produce `021c.7300.0001` for device with ID 1 and `021c.7300.04d2` for device with ID 1234.<br>  - template `021c.{hostname:0>4.3}.{device_id:04x}` will produce `021c.0567.04d2` for device with ID 1234 and hostname `567-leaf01` (assuming first three characters of the hostname represent a numerical identifier of the deployment site which we want to encode into the 3rd and 4th octets of the generated MAC address). |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;serial_number</samp>](## "<node_type_keys.key>.defaults.serial_number") | String |  |  |  | Set to the Serial Number of the device.<br>Only used for documentation purpose in the fabric documentation and part of the structured_config.<br>"serial_number" can also be set directly as a hostvar.<br>If both are set, the setting under node type settings takes precedence.<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;rack</samp>](## "<node_type_keys.key>.defaults.rack") | String |  |  |  | Rack that the switch is located in (only used in snmp_settings location). |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;mgmt_ip</samp>](## "<node_type_keys.key>.defaults.mgmt_ip") | String |  |  |  | Node management interface IPv4 address/Mask or 'dhcp'.<br>Static IPv4 management routes are not generated when the OOB management interface is configured for DHCP and to accept the default route from DHCP. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;mgmt_subnet</samp>](## "<node_type_keys.key>.defaults.mgmt_subnet") | String |  |  | Format: ipv4_cidr | IPv4 subnet used to calculate the OOB management address.<br>Selects offset `mgmt_id - 1 + mgmt_ip_offset` from the first usable address; the result must fit in the usable range.<br>`mgmt_id` defaults to the resolved node `id`. The subnet prefix length is retained.<br>Host bits are ignored. Network and broadcast addresses are excluded except for `/31` and `/32`.<br>An explicit `mgmt_ip` (including `dhcp`) or applicable ACT override takes precedence and requires no management ID.<br>Gateways are not inferred or skipped; addresses are not reserved or checked for collisions.<br>Regenerate facts after changing addressing inputs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;mgmt_id</samp>](## "<node_type_keys.key>.defaults.mgmt_id") | Integer |  |  | Min: 1 | ID used to calculate IPv4 and IPv6 OOB management addresses from `mgmt_subnet` and `ipv6_mgmt_subnet`.<br>Defaults to the resolved node `id` when unset.<br>Only affects management addressing; the node ID and other addressing calculations are unchanged.<br>Changing the management ID, subnet, or offset can change the calculated address. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;mgmt_ip_offset</samp>](## "<node_type_keys.key>.defaults.mgmt_ip_offset") | Integer |  | `0` | Min: 0 | Additional IPv4 address offset when calculating the OOB management address from `mgmt_subnet`.<br>The offset counts addresses and is added to the one-based management ID.<br>For example, management ID 1 and offset 10 select 10.64.0.11/24 from 10.64.0.0/24. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;mgmt_gateway</samp>](## "<node_type_keys.key>.defaults.mgmt_gateway") | String |  |  |  | This key sets the management gateway for the device. It takes precedence over `mgmt_interface_settings.ipv4.gateway`.<br>This setting is ignored when the OOB management interface is configured for DHCP and to accept the default route from DHCP. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;ipv6_mgmt_ip</samp>](## "<node_type_keys.key>.defaults.ipv6_mgmt_ip") | String |  |  |  | Node management interface IPv6 address with prefix length or 'auto-config'.<br>Set 'auto-config' to use SLAAC to automatically configure the IPv6 address.<br>Static IPv6 management routes are not generated when the OOB management interface is configured for IPv6 autoconfiguration (SLAAC) and to accept the default route from Router Advertisements.<br>In this case, AVD also configures the management interface to accept the default route and honor route preferences from Router Advertisements. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;ipv6_mgmt_subnet</samp>](## "<node_type_keys.key>.defaults.ipv6_mgmt_subnet") | String |  |  | Format: ipv6_cidr | IPv6 subnet used to calculate the OOB management address.<br>Selects offset `mgmt_id - 1 + ipv6_mgmt_ip_offset` from the first usable address; the result must fit in the usable range.<br>`mgmt_id` defaults to the resolved node `id`. The subnet prefix length is retained.<br>Host bits are ignored. Subnet-router anycast is excluded except for `/127` and `/128`; the final address is usable.<br>An explicit `ipv6_mgmt_ip`, including `auto-config`, takes precedence and requires no management ID.<br>Gateways are not inferred or skipped; addresses are not reserved or checked for collisions.<br>Regenerate facts after changing addressing inputs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;ipv6_mgmt_ip_offset</samp>](## "<node_type_keys.key>.defaults.ipv6_mgmt_ip_offset") | Integer |  | `0` | Min: 0 | Additional IPv6 address offset when calculating the OOB management address from `ipv6_mgmt_subnet`.<br>The offset counts addresses and is added to the one-based management ID.<br>For example, management ID 1 and offset 16 select 2001:db8::11/64 from 2001:db8::/64. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;ipv6_mgmt_gateway</samp>](## "<node_type_keys.key>.defaults.ipv6_mgmt_gateway") | String |  |  |  | This key sets the ipv6 management gateway for the device. It takes precedence over `mgmt_interface_settings.ipv6.gateway`.<br>This setting is ignored when the OOB management interface is configured for IPv6 autoconfiguration (SLAAC) and to accept the default route from Router Advertisements. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;mgmt_interface</samp>](## "<node_type_keys.key>.defaults.mgmt_interface") | String |  |  |  | Management Interface Name.<br>Default -> platform_management_interface -> mgmt_interface -> "Management1".<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;lacp_port_id_range</samp>](## "<node_type_keys.key>.defaults.lacp_port_id_range") | Dictionary |  |  |  | This will generate the "lacp port-id range", "begin" and "end" values based on node "id" and the number of nodes in the "node_group".<br>Unique LACP port-id ranges are recommended for EVPN Multihoming designs.<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "<node_type_keys.key>.defaults.lacp_port_id_range.enabled") | Boolean |  | `False` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;size</samp>](## "<node_type_keys.key>.defaults.lacp_port_id_range.size") | Integer |  | `128` |  | Recommended size > = number of ports in the switch. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;offset</samp>](## "<node_type_keys.key>.defaults.lacp_port_id_range.offset") | Integer |  | `0` |  | Offset is used to avoid overlapping port-id ranges of different switches.<br>Useful when a "connected-endpoint" is connected to switches in different "node_groups".<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;always_configure_ip_routing</samp>](## "<node_type_keys.key>.defaults.always_configure_ip_routing") | Boolean |  | `False` |  | Force configuration of "ip routing" even on L2 devices.<br>Use this to retain behavior of AVD versions below 4.0.0.<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;raw_eos_cli</samp>](## "<node_type_keys.key>.defaults.raw_eos_cli") | String |  |  |  | EOS CLI rendered directly on the root level of the final EOS configuration. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;structured_config</samp>](## "<node_type_keys.key>.defaults.structured_config") | Dictionary |  |  |  | Custom structured config for the EOS Config schema. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;kernel_ecmp_cli</samp>](## "<node_type_keys.key>.defaults.kernel_ecmp_cli") | Boolean |  | `True` |  | Use EOS CLI to configure kernel forwarding ECMP programming.<br>For EOS kernel forwarding, ECMP programming can be enabled in two different ways, depending on the EOS version.<br>- For newer EOS versions (starting 4.33.2) use the proper CLI.<br>- For older EOS versions use an agent environment variable. Changing this requires restarting the KernelFib agent. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;flow_tracker_type</samp>](## "<node_type_keys.key>.defaults.flow_tracker_type") | String |  |  | Valid Values:<br>- <code>sampled</code><br>- <code>hardware</code> | Set the flow tracker type.<br>Override the `default_flow_tracker_type` set at the `node_type_key` level.<br>`default_flow_tracker_type` default value is `sampled`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;campus</samp>](## "<node_type_keys.key>.defaults.campus") | String |  |  |  | PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.<br>Name of the campus. Used to generate CloudVision device tags with the `generate_cv_tags.campus_fabric` feature. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;campus_pod</samp>](## "<node_type_keys.key>.defaults.campus_pod") | String |  |  |  | PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.<br>Name of the campus pod. Used to generate CloudVision device tags with the `generate_cv_tags.campus_fabric` feature. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;campus_access_pod</samp>](## "<node_type_keys.key>.defaults.campus_access_pod") | String |  |  |  | PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.<br>Name of the campus access pod. Used to generate CloudVision device tags with the `generate_cv_tags.campus_fabric` feature. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;cv_tags_topology_type</samp>](## "<node_type_keys.key>.defaults.cv_tags_topology_type") | String |  |  |  | Device type that CloudVision should use when generating the Topology like "leaf", "spine", "core", "edge" or "member-leaf". |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;validation_profile</samp>](## "<node_type_keys.key>.defaults.validation_profile") | String |  |  |  | Name of the validation profile to apply to this device.<br>The profile must be defined under `validation_profiles`.<br>Validation profiles define requirements (e.g., hardware and logging) used by the `anta_runner` role during post-deployment validation. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;aaa_settings_profile</samp>](## "<node_type_keys.key>.defaults.aaa_settings_profile") | String |  |  | Min Length: 1 | Name of the AAA settings profile to apply to this device.<br>The profile must be defined under `aaa_settings_profiles`.<br>The selected profile settings will be merged over the general `aaa_settings`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;cv_settings_profile</samp>](## "<node_type_keys.key>.defaults.cv_settings_profile") | String |  |  | Min Length: 1 | Name of the CloudVision settings profile to apply to this device.<br>The profile must be defined under `cv_settings_profiles`.<br>The selected profile settings will be merged over the general `cv_settings`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;dns_settings_profile</samp>](## "<node_type_keys.key>.defaults.dns_settings_profile") | String |  |  | Min Length: 1 | Name of the DNS settings profile to apply to this device.<br>The profile must be defined under `dns_settings_profiles`.<br>The selected profile settings will be merged over the general `dns_settings`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;mgmt_interface_settings_profile</samp>](## "<node_type_keys.key>.defaults.mgmt_interface_settings_profile") | String |  |  | Min Length: 1 | Name of the OOB management interface settings profile to apply to this device.<br>The profile must be defined under `mgmt_interface_settings_profiles`.<br>The selected profile settings will be merged over the general `mgmt_interface_settings`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;ntp_settings_profile</samp>](## "<node_type_keys.key>.defaults.ntp_settings_profile") | String |  |  | Min Length: 1 | Name of the NTP settings profile to apply to this device.<br>The profile must be defined under `ntp_settings_profiles`.<br>The selected profile settings will be merged over the general `ntp_settings`. |
    | [<samp>&nbsp;&nbsp;node_groups</samp>](## "<node_type_keys.key>.node_groups") | List, items: Dictionary |  |  |  | Define variables related to all nodes part of this group. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;-&nbsp;group</samp>](## "<node_type_keys.key>.node_groups.[].group") | String | Required, Unique |  |  | The Node Group Name is used for MLAG domain unless set with 'mlag_domain_id'.<br>The Node Group Name is also used for peer description on downstream switches' uplinks.<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;nodes</samp>](## "<node_type_keys.key>.node_groups.[].nodes") | List, items: Dictionary |  |  |  | Define variables per node. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;-&nbsp;name</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].name") | String | Required, Unique |  | Min Length: 1 | The Node Name is used as "hostname". |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;id</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].id") | Integer |  |  |  | Unique identifier used for IP addressing and other algorithms. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;platform</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].platform") | String |  |  |  | Arista platform family. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;mac_address</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].mac_address") | String |  |  |  | Leverage to document management interface mac address. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;system_mac_address</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].system_mac_address") | String |  |  |  | System MAC Address in this following format: "xx:xx:xx:xx:xx:xx".<br>Set to the same MAC address as available in "show version" on the device.<br>"system_mac_address" can also be set directly as a hostvar.<br>If both are set, the setting under node type settings takes precedence.<br>Mutually exclusive with "custom_system_mac_address", whether defined globally or in node configuration.<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;custom_system_mac_address</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].custom_system_mac_address") | String |  |  |  | Set a custom EOS system MAC address using an AVD string formatter template.<br>When set, the rendered value is configured with `system mac-address` and used as the effective system MAC address for EOS configuration, AVD metadata, SNMP engine ID generation, CloudVision identification and the CloudVision-based Zscaler integration.<br>The node configuration value takes precedence over the global `custom_system_mac_address` value.<br>Mutually exclusive with `system_mac_address`, whether defined globally or in node configuration.<br>If unset, the existing `system_mac_address` behavior is unchanged.<br>The rendered value must be a unicast MAC address in `hhhh.hhhh.hhhh`, `hh:hh:hh:hh:hh:hh` or `hhhhhhhhhhhh` format (where `h` is a hexadecimal digit). The all-zero address is reserved and not accepted by EOS.<br>Regardless of the input format, the MAC address is normalized to `hh:hh:hh:hh:hh:hh` format in the generated EOS configuration and AVD metadata.<br>Only the following template fields are supported: `device_id` (AVD node ID as an integer) and `hostname`.<br><br>Examples:<br>  - template `021c.7300.{device_id:04x}` will produce `021c.7300.0001` for device with ID 1 and `021c.7300.04d2` for device with ID 1234.<br>  - template `021c.{hostname:0>4.3}.{device_id:04x}` will produce `021c.0567.04d2` for device with ID 1234 and hostname `567-leaf01` (assuming first three characters of the hostname represent a numerical identifier of the deployment site which we want to encode into the 3rd and 4th octets of the generated MAC address). |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;serial_number</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].serial_number") | String |  |  |  | Set to the Serial Number of the device.<br>Only used for documentation purpose in the fabric documentation and part of the structured_config.<br>"serial_number" can also be set directly as a hostvar.<br>If both are set, the setting under node type settings takes precedence.<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;rack</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].rack") | String |  |  |  | Rack that the switch is located in (only used in snmp_settings location). |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;mgmt_ip</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].mgmt_ip") | String |  |  |  | Node management interface IPv4 address/Mask or 'dhcp'.<br>Static IPv4 management routes are not generated when the OOB management interface is configured for DHCP and to accept the default route from DHCP. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;mgmt_subnet</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].mgmt_subnet") | String |  |  | Format: ipv4_cidr | IPv4 subnet used to calculate the OOB management address.<br>Selects offset `mgmt_id - 1 + mgmt_ip_offset` from the first usable address; the result must fit in the usable range.<br>`mgmt_id` defaults to the resolved node `id`. The subnet prefix length is retained.<br>Host bits are ignored. Network and broadcast addresses are excluded except for `/31` and `/32`.<br>An explicit `mgmt_ip` (including `dhcp`) or applicable ACT override takes precedence and requires no management ID.<br>Gateways are not inferred or skipped; addresses are not reserved or checked for collisions.<br>Regenerate facts after changing addressing inputs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;mgmt_id</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].mgmt_id") | Integer |  |  | Min: 1 | ID used to calculate IPv4 and IPv6 OOB management addresses from `mgmt_subnet` and `ipv6_mgmt_subnet`.<br>Defaults to the resolved node `id` when unset.<br>Only affects management addressing; the node ID and other addressing calculations are unchanged.<br>Changing the management ID, subnet, or offset can change the calculated address. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;mgmt_ip_offset</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].mgmt_ip_offset") | Integer |  | `0` | Min: 0 | Additional IPv4 address offset when calculating the OOB management address from `mgmt_subnet`.<br>The offset counts addresses and is added to the one-based management ID.<br>For example, management ID 1 and offset 10 select 10.64.0.11/24 from 10.64.0.0/24. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;mgmt_gateway</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].mgmt_gateway") | String |  |  |  | This key sets the management gateway for the device. It takes precedence over `mgmt_interface_settings.ipv4.gateway`.<br>This setting is ignored when the OOB management interface is configured for DHCP and to accept the default route from DHCP. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ipv6_mgmt_ip</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].ipv6_mgmt_ip") | String |  |  |  | Node management interface IPv6 address with prefix length or 'auto-config'.<br>Set 'auto-config' to use SLAAC to automatically configure the IPv6 address.<br>Static IPv6 management routes are not generated when the OOB management interface is configured for IPv6 autoconfiguration (SLAAC) and to accept the default route from Router Advertisements.<br>In this case, AVD also configures the management interface to accept the default route and honor route preferences from Router Advertisements. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ipv6_mgmt_subnet</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].ipv6_mgmt_subnet") | String |  |  | Format: ipv6_cidr | IPv6 subnet used to calculate the OOB management address.<br>Selects offset `mgmt_id - 1 + ipv6_mgmt_ip_offset` from the first usable address; the result must fit in the usable range.<br>`mgmt_id` defaults to the resolved node `id`. The subnet prefix length is retained.<br>Host bits are ignored. Subnet-router anycast is excluded except for `/127` and `/128`; the final address is usable.<br>An explicit `ipv6_mgmt_ip`, including `auto-config`, takes precedence and requires no management ID.<br>Gateways are not inferred or skipped; addresses are not reserved or checked for collisions.<br>Regenerate facts after changing addressing inputs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ipv6_mgmt_ip_offset</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].ipv6_mgmt_ip_offset") | Integer |  | `0` | Min: 0 | Additional IPv6 address offset when calculating the OOB management address from `ipv6_mgmt_subnet`.<br>The offset counts addresses and is added to the one-based management ID.<br>For example, management ID 1 and offset 16 select 2001:db8::11/64 from 2001:db8::/64. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ipv6_mgmt_gateway</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].ipv6_mgmt_gateway") | String |  |  |  | This key sets the ipv6 management gateway for the device. It takes precedence over `mgmt_interface_settings.ipv6.gateway`.<br>This setting is ignored when the OOB management interface is configured for IPv6 autoconfiguration (SLAAC) and to accept the default route from Router Advertisements. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;mgmt_interface</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].mgmt_interface") | String |  |  |  | Management Interface Name.<br>Default -> platform_management_interface -> mgmt_interface -> "Management1".<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;lacp_port_id_range</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].lacp_port_id_range") | Dictionary |  |  |  | This will generate the "lacp port-id range", "begin" and "end" values based on node "id" and the number of nodes in the "node_group".<br>Unique LACP port-id ranges are recommended for EVPN Multihoming designs.<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].lacp_port_id_range.enabled") | Boolean |  | `False` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;size</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].lacp_port_id_range.size") | Integer |  | `128` |  | Recommended size > = number of ports in the switch. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;offset</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].lacp_port_id_range.offset") | Integer |  | `0` |  | Offset is used to avoid overlapping port-id ranges of different switches.<br>Useful when a "connected-endpoint" is connected to switches in different "node_groups".<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;always_configure_ip_routing</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].always_configure_ip_routing") | Boolean |  | `False` |  | Force configuration of "ip routing" even on L2 devices.<br>Use this to retain behavior of AVD versions below 4.0.0.<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;raw_eos_cli</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].raw_eos_cli") | String |  |  |  | EOS CLI rendered directly on the root level of the final EOS configuration. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;structured_config</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].structured_config") | Dictionary |  |  |  | Custom structured config for the EOS Config schema. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;kernel_ecmp_cli</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].kernel_ecmp_cli") | Boolean |  | `True` |  | Use EOS CLI to configure kernel forwarding ECMP programming.<br>For EOS kernel forwarding, ECMP programming can be enabled in two different ways, depending on the EOS version.<br>- For newer EOS versions (starting 4.33.2) use the proper CLI.<br>- For older EOS versions use an agent environment variable. Changing this requires restarting the KernelFib agent. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;flow_tracker_type</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].flow_tracker_type") | String |  |  | Valid Values:<br>- <code>sampled</code><br>- <code>hardware</code> | Set the flow tracker type.<br>Override the `default_flow_tracker_type` set at the `node_type_key` level.<br>`default_flow_tracker_type` default value is `sampled`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;campus</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].campus") | String |  |  |  | PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.<br>Name of the campus. Used to generate CloudVision device tags with the `generate_cv_tags.campus_fabric` feature. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;campus_pod</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].campus_pod") | String |  |  |  | PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.<br>Name of the campus pod. Used to generate CloudVision device tags with the `generate_cv_tags.campus_fabric` feature. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;campus_access_pod</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].campus_access_pod") | String |  |  |  | PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.<br>Name of the campus access pod. Used to generate CloudVision device tags with the `generate_cv_tags.campus_fabric` feature. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;cv_tags_topology_type</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].cv_tags_topology_type") | String |  |  |  | Device type that CloudVision should use when generating the Topology like "leaf", "spine", "core", "edge" or "member-leaf". |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;validation_profile</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].validation_profile") | String |  |  |  | Name of the validation profile to apply to this device.<br>The profile must be defined under `validation_profiles`.<br>Validation profiles define requirements (e.g., hardware and logging) used by the `anta_runner` role during post-deployment validation. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;aaa_settings_profile</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].aaa_settings_profile") | String |  |  | Min Length: 1 | Name of the AAA settings profile to apply to this device.<br>The profile must be defined under `aaa_settings_profiles`.<br>The selected profile settings will be merged over the general `aaa_settings`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;cv_settings_profile</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].cv_settings_profile") | String |  |  | Min Length: 1 | Name of the CloudVision settings profile to apply to this device.<br>The profile must be defined under `cv_settings_profiles`.<br>The selected profile settings will be merged over the general `cv_settings`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;dns_settings_profile</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].dns_settings_profile") | String |  |  | Min Length: 1 | Name of the DNS settings profile to apply to this device.<br>The profile must be defined under `dns_settings_profiles`.<br>The selected profile settings will be merged over the general `dns_settings`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;mgmt_interface_settings_profile</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].mgmt_interface_settings_profile") | String |  |  | Min Length: 1 | Name of the OOB management interface settings profile to apply to this device.<br>The profile must be defined under `mgmt_interface_settings_profiles`.<br>The selected profile settings will be merged over the general `mgmt_interface_settings`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ntp_settings_profile</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].ntp_settings_profile") | String |  |  | Min Length: 1 | Name of the NTP settings profile to apply to this device.<br>The profile must be defined under `ntp_settings_profiles`.<br>The selected profile settings will be merged over the general `ntp_settings`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;id</samp>](## "<node_type_keys.key>.node_groups.[].id") | Integer |  |  |  | Unique identifier used for IP addressing and other algorithms. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;platform</samp>](## "<node_type_keys.key>.node_groups.[].platform") | String |  |  |  | Arista platform family. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;mac_address</samp>](## "<node_type_keys.key>.node_groups.[].mac_address") | String |  |  |  | Leverage to document management interface mac address. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;system_mac_address</samp>](## "<node_type_keys.key>.node_groups.[].system_mac_address") | String |  |  |  | System MAC Address in this following format: "xx:xx:xx:xx:xx:xx".<br>Set to the same MAC address as available in "show version" on the device.<br>"system_mac_address" can also be set directly as a hostvar.<br>If both are set, the setting under node type settings takes precedence.<br>Mutually exclusive with "custom_system_mac_address", whether defined globally or in node configuration.<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;custom_system_mac_address</samp>](## "<node_type_keys.key>.node_groups.[].custom_system_mac_address") | String |  |  |  | Set a custom EOS system MAC address using an AVD string formatter template.<br>When set, the rendered value is configured with `system mac-address` and used as the effective system MAC address for EOS configuration, AVD metadata, SNMP engine ID generation, CloudVision identification and the CloudVision-based Zscaler integration.<br>The node configuration value takes precedence over the global `custom_system_mac_address` value.<br>Mutually exclusive with `system_mac_address`, whether defined globally or in node configuration.<br>If unset, the existing `system_mac_address` behavior is unchanged.<br>The rendered value must be a unicast MAC address in `hhhh.hhhh.hhhh`, `hh:hh:hh:hh:hh:hh` or `hhhhhhhhhhhh` format (where `h` is a hexadecimal digit). The all-zero address is reserved and not accepted by EOS.<br>Regardless of the input format, the MAC address is normalized to `hh:hh:hh:hh:hh:hh` format in the generated EOS configuration and AVD metadata.<br>Only the following template fields are supported: `device_id` (AVD node ID as an integer) and `hostname`.<br><br>Examples:<br>  - template `021c.7300.{device_id:04x}` will produce `021c.7300.0001` for device with ID 1 and `021c.7300.04d2` for device with ID 1234.<br>  - template `021c.{hostname:0>4.3}.{device_id:04x}` will produce `021c.0567.04d2` for device with ID 1234 and hostname `567-leaf01` (assuming first three characters of the hostname represent a numerical identifier of the deployment site which we want to encode into the 3rd and 4th octets of the generated MAC address). |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;serial_number</samp>](## "<node_type_keys.key>.node_groups.[].serial_number") | String |  |  |  | Set to the Serial Number of the device.<br>Only used for documentation purpose in the fabric documentation and part of the structured_config.<br>"serial_number" can also be set directly as a hostvar.<br>If both are set, the setting under node type settings takes precedence.<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;rack</samp>](## "<node_type_keys.key>.node_groups.[].rack") | String |  |  |  | Rack that the switch is located in (only used in snmp_settings location). |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;mgmt_ip</samp>](## "<node_type_keys.key>.node_groups.[].mgmt_ip") | String |  |  |  | Node management interface IPv4 address/Mask or 'dhcp'.<br>Static IPv4 management routes are not generated when the OOB management interface is configured for DHCP and to accept the default route from DHCP. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;mgmt_subnet</samp>](## "<node_type_keys.key>.node_groups.[].mgmt_subnet") | String |  |  | Format: ipv4_cidr | IPv4 subnet used to calculate the OOB management address.<br>Selects offset `mgmt_id - 1 + mgmt_ip_offset` from the first usable address; the result must fit in the usable range.<br>`mgmt_id` defaults to the resolved node `id`. The subnet prefix length is retained.<br>Host bits are ignored. Network and broadcast addresses are excluded except for `/31` and `/32`.<br>An explicit `mgmt_ip` (including `dhcp`) or applicable ACT override takes precedence and requires no management ID.<br>Gateways are not inferred or skipped; addresses are not reserved or checked for collisions.<br>Regenerate facts after changing addressing inputs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;mgmt_id</samp>](## "<node_type_keys.key>.node_groups.[].mgmt_id") | Integer |  |  | Min: 1 | ID used to calculate IPv4 and IPv6 OOB management addresses from `mgmt_subnet` and `ipv6_mgmt_subnet`.<br>Defaults to the resolved node `id` when unset.<br>Only affects management addressing; the node ID and other addressing calculations are unchanged.<br>Changing the management ID, subnet, or offset can change the calculated address. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;mgmt_ip_offset</samp>](## "<node_type_keys.key>.node_groups.[].mgmt_ip_offset") | Integer |  | `0` | Min: 0 | Additional IPv4 address offset when calculating the OOB management address from `mgmt_subnet`.<br>The offset counts addresses and is added to the one-based management ID.<br>For example, management ID 1 and offset 10 select 10.64.0.11/24 from 10.64.0.0/24. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;mgmt_gateway</samp>](## "<node_type_keys.key>.node_groups.[].mgmt_gateway") | String |  |  |  | This key sets the management gateway for the device. It takes precedence over `mgmt_interface_settings.ipv4.gateway`.<br>This setting is ignored when the OOB management interface is configured for DHCP and to accept the default route from DHCP. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ipv6_mgmt_ip</samp>](## "<node_type_keys.key>.node_groups.[].ipv6_mgmt_ip") | String |  |  |  | Node management interface IPv6 address with prefix length or 'auto-config'.<br>Set 'auto-config' to use SLAAC to automatically configure the IPv6 address.<br>Static IPv6 management routes are not generated when the OOB management interface is configured for IPv6 autoconfiguration (SLAAC) and to accept the default route from Router Advertisements.<br>In this case, AVD also configures the management interface to accept the default route and honor route preferences from Router Advertisements. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ipv6_mgmt_subnet</samp>](## "<node_type_keys.key>.node_groups.[].ipv6_mgmt_subnet") | String |  |  | Format: ipv6_cidr | IPv6 subnet used to calculate the OOB management address.<br>Selects offset `mgmt_id - 1 + ipv6_mgmt_ip_offset` from the first usable address; the result must fit in the usable range.<br>`mgmt_id` defaults to the resolved node `id`. The subnet prefix length is retained.<br>Host bits are ignored. Subnet-router anycast is excluded except for `/127` and `/128`; the final address is usable.<br>An explicit `ipv6_mgmt_ip`, including `auto-config`, takes precedence and requires no management ID.<br>Gateways are not inferred or skipped; addresses are not reserved or checked for collisions.<br>Regenerate facts after changing addressing inputs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ipv6_mgmt_ip_offset</samp>](## "<node_type_keys.key>.node_groups.[].ipv6_mgmt_ip_offset") | Integer |  | `0` | Min: 0 | Additional IPv6 address offset when calculating the OOB management address from `ipv6_mgmt_subnet`.<br>The offset counts addresses and is added to the one-based management ID.<br>For example, management ID 1 and offset 16 select 2001:db8::11/64 from 2001:db8::/64. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ipv6_mgmt_gateway</samp>](## "<node_type_keys.key>.node_groups.[].ipv6_mgmt_gateway") | String |  |  |  | This key sets the ipv6 management gateway for the device. It takes precedence over `mgmt_interface_settings.ipv6.gateway`.<br>This setting is ignored when the OOB management interface is configured for IPv6 autoconfiguration (SLAAC) and to accept the default route from Router Advertisements. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;mgmt_interface</samp>](## "<node_type_keys.key>.node_groups.[].mgmt_interface") | String |  |  |  | Management Interface Name.<br>Default -> platform_management_interface -> mgmt_interface -> "Management1".<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;lacp_port_id_range</samp>](## "<node_type_keys.key>.node_groups.[].lacp_port_id_range") | Dictionary |  |  |  | This will generate the "lacp port-id range", "begin" and "end" values based on node "id" and the number of nodes in the "node_group".<br>Unique LACP port-id ranges are recommended for EVPN Multihoming designs.<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "<node_type_keys.key>.node_groups.[].lacp_port_id_range.enabled") | Boolean |  | `False` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;size</samp>](## "<node_type_keys.key>.node_groups.[].lacp_port_id_range.size") | Integer |  | `128` |  | Recommended size > = number of ports in the switch. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;offset</samp>](## "<node_type_keys.key>.node_groups.[].lacp_port_id_range.offset") | Integer |  | `0` |  | Offset is used to avoid overlapping port-id ranges of different switches.<br>Useful when a "connected-endpoint" is connected to switches in different "node_groups".<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;always_configure_ip_routing</samp>](## "<node_type_keys.key>.node_groups.[].always_configure_ip_routing") | Boolean |  | `False` |  | Force configuration of "ip routing" even on L2 devices.<br>Use this to retain behavior of AVD versions below 4.0.0.<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;raw_eos_cli</samp>](## "<node_type_keys.key>.node_groups.[].raw_eos_cli") | String |  |  |  | EOS CLI rendered directly on the root level of the final EOS configuration. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;structured_config</samp>](## "<node_type_keys.key>.node_groups.[].structured_config") | Dictionary |  |  |  | Custom structured config for the EOS Config schema. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;kernel_ecmp_cli</samp>](## "<node_type_keys.key>.node_groups.[].kernel_ecmp_cli") | Boolean |  | `True` |  | Use EOS CLI to configure kernel forwarding ECMP programming.<br>For EOS kernel forwarding, ECMP programming can be enabled in two different ways, depending on the EOS version.<br>- For newer EOS versions (starting 4.33.2) use the proper CLI.<br>- For older EOS versions use an agent environment variable. Changing this requires restarting the KernelFib agent. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;flow_tracker_type</samp>](## "<node_type_keys.key>.node_groups.[].flow_tracker_type") | String |  |  | Valid Values:<br>- <code>sampled</code><br>- <code>hardware</code> | Set the flow tracker type.<br>Override the `default_flow_tracker_type` set at the `node_type_key` level.<br>`default_flow_tracker_type` default value is `sampled`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;campus</samp>](## "<node_type_keys.key>.node_groups.[].campus") | String |  |  |  | PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.<br>Name of the campus. Used to generate CloudVision device tags with the `generate_cv_tags.campus_fabric` feature. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;campus_pod</samp>](## "<node_type_keys.key>.node_groups.[].campus_pod") | String |  |  |  | PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.<br>Name of the campus pod. Used to generate CloudVision device tags with the `generate_cv_tags.campus_fabric` feature. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;campus_access_pod</samp>](## "<node_type_keys.key>.node_groups.[].campus_access_pod") | String |  |  |  | PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.<br>Name of the campus access pod. Used to generate CloudVision device tags with the `generate_cv_tags.campus_fabric` feature. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;cv_tags_topology_type</samp>](## "<node_type_keys.key>.node_groups.[].cv_tags_topology_type") | String |  |  |  | Device type that CloudVision should use when generating the Topology like "leaf", "spine", "core", "edge" or "member-leaf". |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;validation_profile</samp>](## "<node_type_keys.key>.node_groups.[].validation_profile") | String |  |  |  | Name of the validation profile to apply to this device.<br>The profile must be defined under `validation_profiles`.<br>Validation profiles define requirements (e.g., hardware and logging) used by the `anta_runner` role during post-deployment validation. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;aaa_settings_profile</samp>](## "<node_type_keys.key>.node_groups.[].aaa_settings_profile") | String |  |  | Min Length: 1 | Name of the AAA settings profile to apply to this device.<br>The profile must be defined under `aaa_settings_profiles`.<br>The selected profile settings will be merged over the general `aaa_settings`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;cv_settings_profile</samp>](## "<node_type_keys.key>.node_groups.[].cv_settings_profile") | String |  |  | Min Length: 1 | Name of the CloudVision settings profile to apply to this device.<br>The profile must be defined under `cv_settings_profiles`.<br>The selected profile settings will be merged over the general `cv_settings`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;dns_settings_profile</samp>](## "<node_type_keys.key>.node_groups.[].dns_settings_profile") | String |  |  | Min Length: 1 | Name of the DNS settings profile to apply to this device.<br>The profile must be defined under `dns_settings_profiles`.<br>The selected profile settings will be merged over the general `dns_settings`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;mgmt_interface_settings_profile</samp>](## "<node_type_keys.key>.node_groups.[].mgmt_interface_settings_profile") | String |  |  | Min Length: 1 | Name of the OOB management interface settings profile to apply to this device.<br>The profile must be defined under `mgmt_interface_settings_profiles`.<br>The selected profile settings will be merged over the general `mgmt_interface_settings`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ntp_settings_profile</samp>](## "<node_type_keys.key>.node_groups.[].ntp_settings_profile") | String |  |  | Min Length: 1 | Name of the NTP settings profile to apply to this device.<br>The profile must be defined under `ntp_settings_profiles`.<br>The selected profile settings will be merged over the general `ntp_settings`. |
    | [<samp>&nbsp;&nbsp;nodes</samp>](## "<node_type_keys.key>.nodes") | List, items: Dictionary |  |  |  | Define variables per node. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;-&nbsp;name</samp>](## "<node_type_keys.key>.nodes.[].name") | String | Required, Unique |  | Min Length: 1 | The Node Name is used as "hostname". |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;id</samp>](## "<node_type_keys.key>.nodes.[].id") | Integer |  |  |  | Unique identifier used for IP addressing and other algorithms. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;platform</samp>](## "<node_type_keys.key>.nodes.[].platform") | String |  |  |  | Arista platform family. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;mac_address</samp>](## "<node_type_keys.key>.nodes.[].mac_address") | String |  |  |  | Leverage to document management interface mac address. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;system_mac_address</samp>](## "<node_type_keys.key>.nodes.[].system_mac_address") | String |  |  |  | System MAC Address in this following format: "xx:xx:xx:xx:xx:xx".<br>Set to the same MAC address as available in "show version" on the device.<br>"system_mac_address" can also be set directly as a hostvar.<br>If both are set, the setting under node type settings takes precedence.<br>Mutually exclusive with "custom_system_mac_address", whether defined globally or in node configuration.<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;custom_system_mac_address</samp>](## "<node_type_keys.key>.nodes.[].custom_system_mac_address") | String |  |  |  | Set a custom EOS system MAC address using an AVD string formatter template.<br>When set, the rendered value is configured with `system mac-address` and used as the effective system MAC address for EOS configuration, AVD metadata, SNMP engine ID generation, CloudVision identification and the CloudVision-based Zscaler integration.<br>The node configuration value takes precedence over the global `custom_system_mac_address` value.<br>Mutually exclusive with `system_mac_address`, whether defined globally or in node configuration.<br>If unset, the existing `system_mac_address` behavior is unchanged.<br>The rendered value must be a unicast MAC address in `hhhh.hhhh.hhhh`, `hh:hh:hh:hh:hh:hh` or `hhhhhhhhhhhh` format (where `h` is a hexadecimal digit). The all-zero address is reserved and not accepted by EOS.<br>Regardless of the input format, the MAC address is normalized to `hh:hh:hh:hh:hh:hh` format in the generated EOS configuration and AVD metadata.<br>Only the following template fields are supported: `device_id` (AVD node ID as an integer) and `hostname`.<br><br>Examples:<br>  - template `021c.7300.{device_id:04x}` will produce `021c.7300.0001` for device with ID 1 and `021c.7300.04d2` for device with ID 1234.<br>  - template `021c.{hostname:0>4.3}.{device_id:04x}` will produce `021c.0567.04d2` for device with ID 1234 and hostname `567-leaf01` (assuming first three characters of the hostname represent a numerical identifier of the deployment site which we want to encode into the 3rd and 4th octets of the generated MAC address). |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;serial_number</samp>](## "<node_type_keys.key>.nodes.[].serial_number") | String |  |  |  | Set to the Serial Number of the device.<br>Only used for documentation purpose in the fabric documentation and part of the structured_config.<br>"serial_number" can also be set directly as a hostvar.<br>If both are set, the setting under node type settings takes precedence.<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;rack</samp>](## "<node_type_keys.key>.nodes.[].rack") | String |  |  |  | Rack that the switch is located in (only used in snmp_settings location). |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;mgmt_ip</samp>](## "<node_type_keys.key>.nodes.[].mgmt_ip") | String |  |  |  | Node management interface IPv4 address/Mask or 'dhcp'.<br>Static IPv4 management routes are not generated when the OOB management interface is configured for DHCP and to accept the default route from DHCP. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;mgmt_subnet</samp>](## "<node_type_keys.key>.nodes.[].mgmt_subnet") | String |  |  | Format: ipv4_cidr | IPv4 subnet used to calculate the OOB management address.<br>Selects offset `mgmt_id - 1 + mgmt_ip_offset` from the first usable address; the result must fit in the usable range.<br>`mgmt_id` defaults to the resolved node `id`. The subnet prefix length is retained.<br>Host bits are ignored. Network and broadcast addresses are excluded except for `/31` and `/32`.<br>An explicit `mgmt_ip` (including `dhcp`) or applicable ACT override takes precedence and requires no management ID.<br>Gateways are not inferred or skipped; addresses are not reserved or checked for collisions.<br>Regenerate facts after changing addressing inputs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;mgmt_id</samp>](## "<node_type_keys.key>.nodes.[].mgmt_id") | Integer |  |  | Min: 1 | ID used to calculate IPv4 and IPv6 OOB management addresses from `mgmt_subnet` and `ipv6_mgmt_subnet`.<br>Defaults to the resolved node `id` when unset.<br>Only affects management addressing; the node ID and other addressing calculations are unchanged.<br>Changing the management ID, subnet, or offset can change the calculated address. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;mgmt_ip_offset</samp>](## "<node_type_keys.key>.nodes.[].mgmt_ip_offset") | Integer |  | `0` | Min: 0 | Additional IPv4 address offset when calculating the OOB management address from `mgmt_subnet`.<br>The offset counts addresses and is added to the one-based management ID.<br>For example, management ID 1 and offset 10 select 10.64.0.11/24 from 10.64.0.0/24. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;mgmt_gateway</samp>](## "<node_type_keys.key>.nodes.[].mgmt_gateway") | String |  |  |  | This key sets the management gateway for the device. It takes precedence over `mgmt_interface_settings.ipv4.gateway`.<br>This setting is ignored when the OOB management interface is configured for DHCP and to accept the default route from DHCP. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ipv6_mgmt_ip</samp>](## "<node_type_keys.key>.nodes.[].ipv6_mgmt_ip") | String |  |  |  | Node management interface IPv6 address with prefix length or 'auto-config'.<br>Set 'auto-config' to use SLAAC to automatically configure the IPv6 address.<br>Static IPv6 management routes are not generated when the OOB management interface is configured for IPv6 autoconfiguration (SLAAC) and to accept the default route from Router Advertisements.<br>In this case, AVD also configures the management interface to accept the default route and honor route preferences from Router Advertisements. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ipv6_mgmt_subnet</samp>](## "<node_type_keys.key>.nodes.[].ipv6_mgmt_subnet") | String |  |  | Format: ipv6_cidr | IPv6 subnet used to calculate the OOB management address.<br>Selects offset `mgmt_id - 1 + ipv6_mgmt_ip_offset` from the first usable address; the result must fit in the usable range.<br>`mgmt_id` defaults to the resolved node `id`. The subnet prefix length is retained.<br>Host bits are ignored. Subnet-router anycast is excluded except for `/127` and `/128`; the final address is usable.<br>An explicit `ipv6_mgmt_ip`, including `auto-config`, takes precedence and requires no management ID.<br>Gateways are not inferred or skipped; addresses are not reserved or checked for collisions.<br>Regenerate facts after changing addressing inputs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ipv6_mgmt_ip_offset</samp>](## "<node_type_keys.key>.nodes.[].ipv6_mgmt_ip_offset") | Integer |  | `0` | Min: 0 | Additional IPv6 address offset when calculating the OOB management address from `ipv6_mgmt_subnet`.<br>The offset counts addresses and is added to the one-based management ID.<br>For example, management ID 1 and offset 16 select 2001:db8::11/64 from 2001:db8::/64. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ipv6_mgmt_gateway</samp>](## "<node_type_keys.key>.nodes.[].ipv6_mgmt_gateway") | String |  |  |  | This key sets the ipv6 management gateway for the device. It takes precedence over `mgmt_interface_settings.ipv6.gateway`.<br>This setting is ignored when the OOB management interface is configured for IPv6 autoconfiguration (SLAAC) and to accept the default route from Router Advertisements. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;mgmt_interface</samp>](## "<node_type_keys.key>.nodes.[].mgmt_interface") | String |  |  |  | Management Interface Name.<br>Default -> platform_management_interface -> mgmt_interface -> "Management1".<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;lacp_port_id_range</samp>](## "<node_type_keys.key>.nodes.[].lacp_port_id_range") | Dictionary |  |  |  | This will generate the "lacp port-id range", "begin" and "end" values based on node "id" and the number of nodes in the "node_group".<br>Unique LACP port-id ranges are recommended for EVPN Multihoming designs.<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "<node_type_keys.key>.nodes.[].lacp_port_id_range.enabled") | Boolean |  | `False` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;size</samp>](## "<node_type_keys.key>.nodes.[].lacp_port_id_range.size") | Integer |  | `128` |  | Recommended size > = number of ports in the switch. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;offset</samp>](## "<node_type_keys.key>.nodes.[].lacp_port_id_range.offset") | Integer |  | `0` |  | Offset is used to avoid overlapping port-id ranges of different switches.<br>Useful when a "connected-endpoint" is connected to switches in different "node_groups".<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;always_configure_ip_routing</samp>](## "<node_type_keys.key>.nodes.[].always_configure_ip_routing") | Boolean |  | `False` |  | Force configuration of "ip routing" even on L2 devices.<br>Use this to retain behavior of AVD versions below 4.0.0.<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;raw_eos_cli</samp>](## "<node_type_keys.key>.nodes.[].raw_eos_cli") | String |  |  |  | EOS CLI rendered directly on the root level of the final EOS configuration. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;structured_config</samp>](## "<node_type_keys.key>.nodes.[].structured_config") | Dictionary |  |  |  | Custom structured config for the EOS Config schema. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;kernel_ecmp_cli</samp>](## "<node_type_keys.key>.nodes.[].kernel_ecmp_cli") | Boolean |  | `True` |  | Use EOS CLI to configure kernel forwarding ECMP programming.<br>For EOS kernel forwarding, ECMP programming can be enabled in two different ways, depending on the EOS version.<br>- For newer EOS versions (starting 4.33.2) use the proper CLI.<br>- For older EOS versions use an agent environment variable. Changing this requires restarting the KernelFib agent. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;flow_tracker_type</samp>](## "<node_type_keys.key>.nodes.[].flow_tracker_type") | String |  |  | Valid Values:<br>- <code>sampled</code><br>- <code>hardware</code> | Set the flow tracker type.<br>Override the `default_flow_tracker_type` set at the `node_type_key` level.<br>`default_flow_tracker_type` default value is `sampled`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;campus</samp>](## "<node_type_keys.key>.nodes.[].campus") | String |  |  |  | PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.<br>Name of the campus. Used to generate CloudVision device tags with the `generate_cv_tags.campus_fabric` feature. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;campus_pod</samp>](## "<node_type_keys.key>.nodes.[].campus_pod") | String |  |  |  | PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.<br>Name of the campus pod. Used to generate CloudVision device tags with the `generate_cv_tags.campus_fabric` feature. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;campus_access_pod</samp>](## "<node_type_keys.key>.nodes.[].campus_access_pod") | String |  |  |  | PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.<br>Name of the campus access pod. Used to generate CloudVision device tags with the `generate_cv_tags.campus_fabric` feature. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;cv_tags_topology_type</samp>](## "<node_type_keys.key>.nodes.[].cv_tags_topology_type") | String |  |  |  | Device type that CloudVision should use when generating the Topology like "leaf", "spine", "core", "edge" or "member-leaf". |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;validation_profile</samp>](## "<node_type_keys.key>.nodes.[].validation_profile") | String |  |  |  | Name of the validation profile to apply to this device.<br>The profile must be defined under `validation_profiles`.<br>Validation profiles define requirements (e.g., hardware and logging) used by the `anta_runner` role during post-deployment validation. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;aaa_settings_profile</samp>](## "<node_type_keys.key>.nodes.[].aaa_settings_profile") | String |  |  | Min Length: 1 | Name of the AAA settings profile to apply to this device.<br>The profile must be defined under `aaa_settings_profiles`.<br>The selected profile settings will be merged over the general `aaa_settings`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;cv_settings_profile</samp>](## "<node_type_keys.key>.nodes.[].cv_settings_profile") | String |  |  | Min Length: 1 | Name of the CloudVision settings profile to apply to this device.<br>The profile must be defined under `cv_settings_profiles`.<br>The selected profile settings will be merged over the general `cv_settings`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;dns_settings_profile</samp>](## "<node_type_keys.key>.nodes.[].dns_settings_profile") | String |  |  | Min Length: 1 | Name of the DNS settings profile to apply to this device.<br>The profile must be defined under `dns_settings_profiles`.<br>The selected profile settings will be merged over the general `dns_settings`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;mgmt_interface_settings_profile</samp>](## "<node_type_keys.key>.nodes.[].mgmt_interface_settings_profile") | String |  |  | Min Length: 1 | Name of the OOB management interface settings profile to apply to this device.<br>The profile must be defined under `mgmt_interface_settings_profiles`.<br>The selected profile settings will be merged over the general `mgmt_interface_settings`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ntp_settings_profile</samp>](## "<node_type_keys.key>.nodes.[].ntp_settings_profile") | String |  |  | Min Length: 1 | Name of the NTP settings profile to apply to this device.<br>The profile must be defined under `ntp_settings_profiles`.<br>The selected profile settings will be merged over the general `ntp_settings`. |
    | [<samp>device_profiles</samp>](## "device_profiles") | List, items: Dictionary |  |  |  | PREVIEW - This datamodel is still under development and may change or get removed at any time. |
    | [<samp>&nbsp;&nbsp;-&nbsp;name</samp>](## "device_profiles.[].name") | String | Required, Unique |  |  | Profile Name |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;id</samp>](## "device_profiles.[].id") | Integer |  |  |  | Unique identifier used for IP addressing and other algorithms. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;platform</samp>](## "device_profiles.[].platform") | String |  |  |  | Arista platform family. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;mac_address</samp>](## "device_profiles.[].mac_address") | String |  |  |  | Leverage to document management interface mac address. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;system_mac_address</samp>](## "device_profiles.[].system_mac_address") | String |  |  |  | System MAC Address in this following format: "xx:xx:xx:xx:xx:xx".<br>Set to the same MAC address as available in "show version" on the device.<br>"system_mac_address" can also be set directly as a hostvar.<br>If both are set, the setting under node type settings takes precedence.<br>Mutually exclusive with "custom_system_mac_address", whether defined globally or in node configuration.<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;custom_system_mac_address</samp>](## "device_profiles.[].custom_system_mac_address") | String |  |  |  | Set a custom EOS system MAC address using an AVD string formatter template.<br>When set, the rendered value is configured with `system mac-address` and used as the effective system MAC address for EOS configuration, AVD metadata, SNMP engine ID generation, CloudVision identification and the CloudVision-based Zscaler integration.<br>The node configuration value takes precedence over the global `custom_system_mac_address` value.<br>Mutually exclusive with `system_mac_address`, whether defined globally or in node configuration.<br>If unset, the existing `system_mac_address` behavior is unchanged.<br>The rendered value must be a unicast MAC address in `hhhh.hhhh.hhhh`, `hh:hh:hh:hh:hh:hh` or `hhhhhhhhhhhh` format (where `h` is a hexadecimal digit). The all-zero address is reserved and not accepted by EOS.<br>Regardless of the input format, the MAC address is normalized to `hh:hh:hh:hh:hh:hh` format in the generated EOS configuration and AVD metadata.<br>Only the following template fields are supported: `device_id` (AVD node ID as an integer) and `hostname`.<br><br>Examples:<br>  - template `021c.7300.{device_id:04x}` will produce `021c.7300.0001` for device with ID 1 and `021c.7300.04d2` for device with ID 1234.<br>  - template `021c.{hostname:0>4.3}.{device_id:04x}` will produce `021c.0567.04d2` for device with ID 1234 and hostname `567-leaf01` (assuming first three characters of the hostname represent a numerical identifier of the deployment site which we want to encode into the 3rd and 4th octets of the generated MAC address). |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;serial_number</samp>](## "device_profiles.[].serial_number") | String |  |  |  | Set to the Serial Number of the device.<br>Only used for documentation purpose in the fabric documentation and part of the structured_config.<br>"serial_number" can also be set directly as a hostvar.<br>If both are set, the setting under node type settings takes precedence.<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;rack</samp>](## "device_profiles.[].rack") | String |  |  |  | Rack that the switch is located in (only used in snmp_settings location). |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;mgmt_ip</samp>](## "device_profiles.[].mgmt_ip") | String |  |  |  | Node management interface IPv4 address/Mask or 'dhcp'.<br>Static IPv4 management routes are not generated when the OOB management interface is configured for DHCP and to accept the default route from DHCP. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;mgmt_subnet</samp>](## "device_profiles.[].mgmt_subnet") | String |  |  | Format: ipv4_cidr | IPv4 subnet used to calculate the OOB management address.<br>Selects offset `mgmt_id - 1 + mgmt_ip_offset` from the first usable address; the result must fit in the usable range.<br>`mgmt_id` defaults to the resolved node `id`. The subnet prefix length is retained.<br>Host bits are ignored. Network and broadcast addresses are excluded except for `/31` and `/32`.<br>An explicit `mgmt_ip` (including `dhcp`) or applicable ACT override takes precedence and requires no management ID.<br>Gateways are not inferred or skipped; addresses are not reserved or checked for collisions.<br>Regenerate facts after changing addressing inputs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;mgmt_id</samp>](## "device_profiles.[].mgmt_id") | Integer |  |  | Min: 1 | ID used to calculate IPv4 and IPv6 OOB management addresses from `mgmt_subnet` and `ipv6_mgmt_subnet`.<br>Defaults to the resolved node `id` when unset.<br>Only affects management addressing; the node ID and other addressing calculations are unchanged.<br>Changing the management ID, subnet, or offset can change the calculated address. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;mgmt_ip_offset</samp>](## "device_profiles.[].mgmt_ip_offset") | Integer |  | `0` | Min: 0 | Additional IPv4 address offset when calculating the OOB management address from `mgmt_subnet`.<br>The offset counts addresses and is added to the one-based management ID.<br>For example, management ID 1 and offset 10 select 10.64.0.11/24 from 10.64.0.0/24. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;mgmt_gateway</samp>](## "device_profiles.[].mgmt_gateway") | String |  |  |  | This key sets the management gateway for the device. It takes precedence over `mgmt_interface_settings.ipv4.gateway`.<br>This setting is ignored when the OOB management interface is configured for DHCP and to accept the default route from DHCP. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;ipv6_mgmt_ip</samp>](## "device_profiles.[].ipv6_mgmt_ip") | String |  |  |  | Node management interface IPv6 address with prefix length or 'auto-config'.<br>Set 'auto-config' to use SLAAC to automatically configure the IPv6 address.<br>Static IPv6 management routes are not generated when the OOB management interface is configured for IPv6 autoconfiguration (SLAAC) and to accept the default route from Router Advertisements.<br>In this case, AVD also configures the management interface to accept the default route and honor route preferences from Router Advertisements. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;ipv6_mgmt_subnet</samp>](## "device_profiles.[].ipv6_mgmt_subnet") | String |  |  | Format: ipv6_cidr | IPv6 subnet used to calculate the OOB management address.<br>Selects offset `mgmt_id - 1 + ipv6_mgmt_ip_offset` from the first usable address; the result must fit in the usable range.<br>`mgmt_id` defaults to the resolved node `id`. The subnet prefix length is retained.<br>Host bits are ignored. Subnet-router anycast is excluded except for `/127` and `/128`; the final address is usable.<br>An explicit `ipv6_mgmt_ip`, including `auto-config`, takes precedence and requires no management ID.<br>Gateways are not inferred or skipped; addresses are not reserved or checked for collisions.<br>Regenerate facts after changing addressing inputs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;ipv6_mgmt_ip_offset</samp>](## "device_profiles.[].ipv6_mgmt_ip_offset") | Integer |  | `0` | Min: 0 | Additional IPv6 address offset when calculating the OOB management address from `ipv6_mgmt_subnet`.<br>The offset counts addresses and is added to the one-based management ID.<br>For example, management ID 1 and offset 16 select 2001:db8::11/64 from 2001:db8::/64. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;ipv6_mgmt_gateway</samp>](## "device_profiles.[].ipv6_mgmt_gateway") | String |  |  |  | This key sets the ipv6 management gateway for the device. It takes precedence over `mgmt_interface_settings.ipv6.gateway`.<br>This setting is ignored when the OOB management interface is configured for IPv6 autoconfiguration (SLAAC) and to accept the default route from Router Advertisements. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;mgmt_interface</samp>](## "device_profiles.[].mgmt_interface") | String |  |  |  | Management Interface Name.<br>Default -> platform_management_interface -> mgmt_interface -> "Management1".<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;lacp_port_id_range</samp>](## "device_profiles.[].lacp_port_id_range") | Dictionary |  |  |  | This will generate the "lacp port-id range", "begin" and "end" values based on node "id" and the number of nodes in the "node_group".<br>Unique LACP port-id ranges are recommended for EVPN Multihoming designs.<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "device_profiles.[].lacp_port_id_range.enabled") | Boolean |  | `False` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;size</samp>](## "device_profiles.[].lacp_port_id_range.size") | Integer |  | `128` |  | Recommended size > = number of ports in the switch. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;offset</samp>](## "device_profiles.[].lacp_port_id_range.offset") | Integer |  | `0` |  | Offset is used to avoid overlapping port-id ranges of different switches.<br>Useful when a "connected-endpoint" is connected to switches in different "node_groups".<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;always_configure_ip_routing</samp>](## "device_profiles.[].always_configure_ip_routing") | Boolean |  | `False` |  | Force configuration of "ip routing" even on L2 devices.<br>Use this to retain behavior of AVD versions below 4.0.0.<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;raw_eos_cli</samp>](## "device_profiles.[].raw_eos_cli") | String |  |  |  | EOS CLI rendered directly on the root level of the final EOS configuration. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;structured_config</samp>](## "device_profiles.[].structured_config") | Dictionary |  |  |  | Custom structured config for the EOS Config schema. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;kernel_ecmp_cli</samp>](## "device_profiles.[].kernel_ecmp_cli") | Boolean |  | `True` |  | Use EOS CLI to configure kernel forwarding ECMP programming.<br>For EOS kernel forwarding, ECMP programming can be enabled in two different ways, depending on the EOS version.<br>- For newer EOS versions (starting 4.33.2) use the proper CLI.<br>- For older EOS versions use an agent environment variable. Changing this requires restarting the KernelFib agent. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;flow_tracker_type</samp>](## "device_profiles.[].flow_tracker_type") | String |  |  | Valid Values:<br>- <code>sampled</code><br>- <code>hardware</code> | Set the flow tracker type.<br>Override the `default_flow_tracker_type` set at the `node_type_key` level.<br>`default_flow_tracker_type` default value is `sampled`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;campus</samp>](## "device_profiles.[].campus") | String |  |  |  | PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.<br>Name of the campus. Used to generate CloudVision device tags with the `generate_cv_tags.campus_fabric` feature. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;campus_pod</samp>](## "device_profiles.[].campus_pod") | String |  |  |  | PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.<br>Name of the campus pod. Used to generate CloudVision device tags with the `generate_cv_tags.campus_fabric` feature. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;campus_access_pod</samp>](## "device_profiles.[].campus_access_pod") | String |  |  |  | PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.<br>Name of the campus access pod. Used to generate CloudVision device tags with the `generate_cv_tags.campus_fabric` feature. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;cv_tags_topology_type</samp>](## "device_profiles.[].cv_tags_topology_type") | String |  |  |  | Device type that CloudVision should use when generating the Topology like "leaf", "spine", "core", "edge" or "member-leaf". |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;validation_profile</samp>](## "device_profiles.[].validation_profile") | String |  |  |  | Name of the validation profile to apply to this device.<br>The profile must be defined under `validation_profiles`.<br>Validation profiles define requirements (e.g., hardware and logging) used by the `anta_runner` role during post-deployment validation. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;aaa_settings_profile</samp>](## "device_profiles.[].aaa_settings_profile") | String |  |  | Min Length: 1 | Name of the AAA settings profile to apply to this device.<br>The profile must be defined under `aaa_settings_profiles`.<br>The selected profile settings will be merged over the general `aaa_settings`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;cv_settings_profile</samp>](## "device_profiles.[].cv_settings_profile") | String |  |  | Min Length: 1 | Name of the CloudVision settings profile to apply to this device.<br>The profile must be defined under `cv_settings_profiles`.<br>The selected profile settings will be merged over the general `cv_settings`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;dns_settings_profile</samp>](## "device_profiles.[].dns_settings_profile") | String |  |  | Min Length: 1 | Name of the DNS settings profile to apply to this device.<br>The profile must be defined under `dns_settings_profiles`.<br>The selected profile settings will be merged over the general `dns_settings`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;mgmt_interface_settings_profile</samp>](## "device_profiles.[].mgmt_interface_settings_profile") | String |  |  | Min Length: 1 | Name of the OOB management interface settings profile to apply to this device.<br>The profile must be defined under `mgmt_interface_settings_profiles`.<br>The selected profile settings will be merged over the general `mgmt_interface_settings`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;ntp_settings_profile</samp>](## "device_profiles.[].ntp_settings_profile") | String |  |  | Min Length: 1 | Name of the NTP settings profile to apply to this device.<br>The profile must be defined under `ntp_settings_profiles`.<br>The selected profile settings will be merged over the general `ntp_settings`. |
    | [<samp>devices</samp>](## "devices") | List, items: Dictionary |  |  |  | PREVIEW - This datamodel is still under development and may change or get removed at any time. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;name</samp>](## "devices.[].name") | String | Required, Unique |  | Min Length: 1 | The Node Name is used as "hostname". |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;id</samp>](## "devices.[].id") | Integer |  |  |  | Unique identifier used for IP addressing and other algorithms. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;platform</samp>](## "devices.[].platform") | String |  |  |  | Arista platform family. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;mac_address</samp>](## "devices.[].mac_address") | String |  |  |  | Leverage to document management interface mac address. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;system_mac_address</samp>](## "devices.[].system_mac_address") | String |  |  |  | System MAC Address in this following format: "xx:xx:xx:xx:xx:xx".<br>Set to the same MAC address as available in "show version" on the device.<br>"system_mac_address" can also be set directly as a hostvar.<br>If both are set, the setting under node type settings takes precedence.<br>Mutually exclusive with "custom_system_mac_address", whether defined globally or in node configuration.<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;custom_system_mac_address</samp>](## "devices.[].custom_system_mac_address") | String |  |  |  | Set a custom EOS system MAC address using an AVD string formatter template.<br>When set, the rendered value is configured with `system mac-address` and used as the effective system MAC address for EOS configuration, AVD metadata, SNMP engine ID generation, CloudVision identification and the CloudVision-based Zscaler integration.<br>The node configuration value takes precedence over the global `custom_system_mac_address` value.<br>Mutually exclusive with `system_mac_address`, whether defined globally or in node configuration.<br>If unset, the existing `system_mac_address` behavior is unchanged.<br>The rendered value must be a unicast MAC address in `hhhh.hhhh.hhhh`, `hh:hh:hh:hh:hh:hh` or `hhhhhhhhhhhh` format (where `h` is a hexadecimal digit). The all-zero address is reserved and not accepted by EOS.<br>Regardless of the input format, the MAC address is normalized to `hh:hh:hh:hh:hh:hh` format in the generated EOS configuration and AVD metadata.<br>Only the following template fields are supported: `device_id` (AVD node ID as an integer) and `hostname`.<br><br>Examples:<br>  - template `021c.7300.{device_id:04x}` will produce `021c.7300.0001` for device with ID 1 and `021c.7300.04d2` for device with ID 1234.<br>  - template `021c.{hostname:0>4.3}.{device_id:04x}` will produce `021c.0567.04d2` for device with ID 1234 and hostname `567-leaf01` (assuming first three characters of the hostname represent a numerical identifier of the deployment site which we want to encode into the 3rd and 4th octets of the generated MAC address). |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;serial_number</samp>](## "devices.[].serial_number") | String |  |  |  | Set to the Serial Number of the device.<br>Only used for documentation purpose in the fabric documentation and part of the structured_config.<br>"serial_number" can also be set directly as a hostvar.<br>If both are set, the setting under node type settings takes precedence.<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;rack</samp>](## "devices.[].rack") | String |  |  |  | Rack that the switch is located in (only used in snmp_settings location). |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;mgmt_ip</samp>](## "devices.[].mgmt_ip") | String |  |  |  | Node management interface IPv4 address/Mask or 'dhcp'.<br>Static IPv4 management routes are not generated when the OOB management interface is configured for DHCP and to accept the default route from DHCP. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;mgmt_subnet</samp>](## "devices.[].mgmt_subnet") | String |  |  | Format: ipv4_cidr | IPv4 subnet used to calculate the OOB management address.<br>Selects offset `mgmt_id - 1 + mgmt_ip_offset` from the first usable address; the result must fit in the usable range.<br>`mgmt_id` defaults to the resolved node `id`. The subnet prefix length is retained.<br>Host bits are ignored. Network and broadcast addresses are excluded except for `/31` and `/32`.<br>An explicit `mgmt_ip` (including `dhcp`) or applicable ACT override takes precedence and requires no management ID.<br>Gateways are not inferred or skipped; addresses are not reserved or checked for collisions.<br>Regenerate facts after changing addressing inputs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;mgmt_id</samp>](## "devices.[].mgmt_id") | Integer |  |  | Min: 1 | ID used to calculate IPv4 and IPv6 OOB management addresses from `mgmt_subnet` and `ipv6_mgmt_subnet`.<br>Defaults to the resolved node `id` when unset.<br>Only affects management addressing; the node ID and other addressing calculations are unchanged.<br>Changing the management ID, subnet, or offset can change the calculated address. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;mgmt_ip_offset</samp>](## "devices.[].mgmt_ip_offset") | Integer |  | `0` | Min: 0 | Additional IPv4 address offset when calculating the OOB management address from `mgmt_subnet`.<br>The offset counts addresses and is added to the one-based management ID.<br>For example, management ID 1 and offset 10 select 10.64.0.11/24 from 10.64.0.0/24. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;mgmt_gateway</samp>](## "devices.[].mgmt_gateway") | String |  |  |  | This key sets the management gateway for the device. It takes precedence over `mgmt_interface_settings.ipv4.gateway`.<br>This setting is ignored when the OOB management interface is configured for DHCP and to accept the default route from DHCP. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;ipv6_mgmt_ip</samp>](## "devices.[].ipv6_mgmt_ip") | String |  |  |  | Node management interface IPv6 address with prefix length or 'auto-config'.<br>Set 'auto-config' to use SLAAC to automatically configure the IPv6 address.<br>Static IPv6 management routes are not generated when the OOB management interface is configured for IPv6 autoconfiguration (SLAAC) and to accept the default route from Router Advertisements.<br>In this case, AVD also configures the management interface to accept the default route and honor route preferences from Router Advertisements. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;ipv6_mgmt_subnet</samp>](## "devices.[].ipv6_mgmt_subnet") | String |  |  | Format: ipv6_cidr | IPv6 subnet used to calculate the OOB management address.<br>Selects offset `mgmt_id - 1 + ipv6_mgmt_ip_offset` from the first usable address; the result must fit in the usable range.<br>`mgmt_id` defaults to the resolved node `id`. The subnet prefix length is retained.<br>Host bits are ignored. Subnet-router anycast is excluded except for `/127` and `/128`; the final address is usable.<br>An explicit `ipv6_mgmt_ip`, including `auto-config`, takes precedence and requires no management ID.<br>Gateways are not inferred or skipped; addresses are not reserved or checked for collisions.<br>Regenerate facts after changing addressing inputs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;ipv6_mgmt_ip_offset</samp>](## "devices.[].ipv6_mgmt_ip_offset") | Integer |  | `0` | Min: 0 | Additional IPv6 address offset when calculating the OOB management address from `ipv6_mgmt_subnet`.<br>The offset counts addresses and is added to the one-based management ID.<br>For example, management ID 1 and offset 16 select 2001:db8::11/64 from 2001:db8::/64. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;ipv6_mgmt_gateway</samp>](## "devices.[].ipv6_mgmt_gateway") | String |  |  |  | This key sets the ipv6 management gateway for the device. It takes precedence over `mgmt_interface_settings.ipv6.gateway`.<br>This setting is ignored when the OOB management interface is configured for IPv6 autoconfiguration (SLAAC) and to accept the default route from Router Advertisements. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;mgmt_interface</samp>](## "devices.[].mgmt_interface") | String |  |  |  | Management Interface Name.<br>Default -> platform_management_interface -> mgmt_interface -> "Management1".<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;lacp_port_id_range</samp>](## "devices.[].lacp_port_id_range") | Dictionary |  |  |  | This will generate the "lacp port-id range", "begin" and "end" values based on node "id" and the number of nodes in the "node_group".<br>Unique LACP port-id ranges are recommended for EVPN Multihoming designs.<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "devices.[].lacp_port_id_range.enabled") | Boolean |  | `False` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;size</samp>](## "devices.[].lacp_port_id_range.size") | Integer |  | `128` |  | Recommended size > = number of ports in the switch. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;offset</samp>](## "devices.[].lacp_port_id_range.offset") | Integer |  | `0` |  | Offset is used to avoid overlapping port-id ranges of different switches.<br>Useful when a "connected-endpoint" is connected to switches in different "node_groups".<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;always_configure_ip_routing</samp>](## "devices.[].always_configure_ip_routing") | Boolean |  | `False` |  | Force configuration of "ip routing" even on L2 devices.<br>Use this to retain behavior of AVD versions below 4.0.0.<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;raw_eos_cli</samp>](## "devices.[].raw_eos_cli") | String |  |  |  | EOS CLI rendered directly on the root level of the final EOS configuration. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;structured_config</samp>](## "devices.[].structured_config") | Dictionary |  |  |  | Custom structured config for the EOS Config schema. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;kernel_ecmp_cli</samp>](## "devices.[].kernel_ecmp_cli") | Boolean |  | `True` |  | Use EOS CLI to configure kernel forwarding ECMP programming.<br>For EOS kernel forwarding, ECMP programming can be enabled in two different ways, depending on the EOS version.<br>- For newer EOS versions (starting 4.33.2) use the proper CLI.<br>- For older EOS versions use an agent environment variable. Changing this requires restarting the KernelFib agent. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;flow_tracker_type</samp>](## "devices.[].flow_tracker_type") | String |  |  | Valid Values:<br>- <code>sampled</code><br>- <code>hardware</code> | Set the flow tracker type.<br>Override the `default_flow_tracker_type` set at the `node_type_key` level.<br>`default_flow_tracker_type` default value is `sampled`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;campus</samp>](## "devices.[].campus") | String |  |  |  | PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.<br>Name of the campus. Used to generate CloudVision device tags with the `generate_cv_tags.campus_fabric` feature. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;campus_pod</samp>](## "devices.[].campus_pod") | String |  |  |  | PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.<br>Name of the campus pod. Used to generate CloudVision device tags with the `generate_cv_tags.campus_fabric` feature. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;campus_access_pod</samp>](## "devices.[].campus_access_pod") | String |  |  |  | PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.<br>Name of the campus access pod. Used to generate CloudVision device tags with the `generate_cv_tags.campus_fabric` feature. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;cv_tags_topology_type</samp>](## "devices.[].cv_tags_topology_type") | String |  |  |  | Device type that CloudVision should use when generating the Topology like "leaf", "spine", "core", "edge" or "member-leaf". |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;validation_profile</samp>](## "devices.[].validation_profile") | String |  |  |  | Name of the validation profile to apply to this device.<br>The profile must be defined under `validation_profiles`.<br>Validation profiles define requirements (e.g., hardware and logging) used by the `anta_runner` role during post-deployment validation. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;aaa_settings_profile</samp>](## "devices.[].aaa_settings_profile") | String |  |  | Min Length: 1 | Name of the AAA settings profile to apply to this device.<br>The profile must be defined under `aaa_settings_profiles`.<br>The selected profile settings will be merged over the general `aaa_settings`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;cv_settings_profile</samp>](## "devices.[].cv_settings_profile") | String |  |  | Min Length: 1 | Name of the CloudVision settings profile to apply to this device.<br>The profile must be defined under `cv_settings_profiles`.<br>The selected profile settings will be merged over the general `cv_settings`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;dns_settings_profile</samp>](## "devices.[].dns_settings_profile") | String |  |  | Min Length: 1 | Name of the DNS settings profile to apply to this device.<br>The profile must be defined under `dns_settings_profiles`.<br>The selected profile settings will be merged over the general `dns_settings`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;mgmt_interface_settings_profile</samp>](## "devices.[].mgmt_interface_settings_profile") | String |  |  | Min Length: 1 | Name of the OOB management interface settings profile to apply to this device.<br>The profile must be defined under `mgmt_interface_settings_profiles`.<br>The selected profile settings will be merged over the general `mgmt_interface_settings`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;ntp_settings_profile</samp>](## "devices.[].ntp_settings_profile") | String |  |  | Min Length: 1 | Name of the NTP settings profile to apply to this device.<br>The profile must be defined under `ntp_settings_profiles`.<br>The selected profile settings will be merged over the general `ntp_settings`. |

=== "YAML"

    ```yaml
    <node_type_keys.key>:

      # Define variables for all nodes of this type.
      defaults:

        # Unique identifier used for IP addressing and other algorithms.
        id: <int>

        # Arista platform family.
        platform: <str>

        # Leverage to document management interface mac address.
        mac_address: <str>

        # System MAC Address in this following format: "xx:xx:xx:xx:xx:xx".
        # Set to the same MAC address as available in "show version" on the device.
        # "system_mac_address" can also be set directly as a hostvar.
        # If both are set, the setting under node type settings takes precedence.
        # Mutually exclusive with "custom_system_mac_address", whether defined globally or in node configuration.
        system_mac_address: <str>

        # Set a custom EOS system MAC address using an AVD string formatter template.
        # When set, the rendered value is configured with `system mac-address` and used as the effective system MAC address for EOS configuration, AVD metadata, SNMP engine ID generation, CloudVision identification and the CloudVision-based Zscaler integration.
        # The node configuration value takes precedence over the global `custom_system_mac_address` value.
        # Mutually exclusive with `system_mac_address`, whether defined globally or in node configuration.
        # If unset, the existing `system_mac_address` behavior is unchanged.
        # The rendered value must be a unicast MAC address in `hhhh.hhhh.hhhh`, `hh:hh:hh:hh:hh:hh` or `hhhhhhhhhhhh` format (where `h` is a hexadecimal digit). The all-zero address is reserved and not accepted by EOS.
        # Regardless of the input format, the MAC address is normalized to `hh:hh:hh:hh:hh:hh` format in the generated EOS configuration and AVD metadata.
        # Only the following template fields are supported: `device_id` (AVD node ID as an integer) and `hostname`.
        #
        # Examples:
        #   - template `021c.7300.{device_id:04x}` will produce `021c.7300.0001` for device with ID 1 and `021c.7300.04d2` for device with ID 1234.
        #   - template `021c.{hostname:0>4.3}.{device_id:04x}` will produce `021c.0567.04d2` for device with ID 1234 and hostname `567-leaf01` (assuming first three characters of the hostname represent a numerical identifier of the deployment site which we want to encode into the 3rd and 4th octets of the generated MAC address).
        custom_system_mac_address: <str>

        # Set to the Serial Number of the device.
        # Only used for documentation purpose in the fabric documentation and part of the structured_config.
        # "serial_number" can also be set directly as a hostvar.
        # If both are set, the setting under node type settings takes precedence.
        serial_number: <str>

        # Rack that the switch is located in (only used in snmp_settings location).
        rack: <str>

        # Node management interface IPv4 address/Mask or 'dhcp'.
        # Static IPv4 management routes are not generated when the OOB management interface is configured for DHCP and to accept the default route from DHCP.
        mgmt_ip: <str>

        # IPv4 subnet used to calculate the OOB management address.
        # Selects offset `mgmt_id - 1 + mgmt_ip_offset` from the first usable address; the result must fit in the usable range.
        # `mgmt_id` defaults to the resolved node `id`. The subnet prefix length is retained.
        # Host bits are ignored. Network and broadcast addresses are excluded except for `/31` and `/32`.
        # An explicit `mgmt_ip` (including `dhcp`) or applicable ACT override takes precedence and requires no management ID.
        # Gateways are not inferred or skipped; addresses are not reserved or checked for collisions.
        # Regenerate facts after changing addressing inputs.
        mgmt_subnet: <str>

        # ID used to calculate IPv4 and IPv6 OOB management addresses from `mgmt_subnet` and `ipv6_mgmt_subnet`.
        # Defaults to the resolved node `id` when unset.
        # Only affects management addressing; the node ID and other addressing calculations are unchanged.
        # Changing the management ID, subnet, or offset can change the calculated address.
        mgmt_id: <int; >=1>

        # Additional IPv4 address offset when calculating the OOB management address from `mgmt_subnet`.
        # The offset counts addresses and is added to the one-based management ID.
        # For example, management ID 1 and offset 10 select 10.64.0.11/24 from 10.64.0.0/24.
        mgmt_ip_offset: <int; >=0; default=0>

        # This key sets the management gateway for the device. It takes precedence over `mgmt_interface_settings.ipv4.gateway`.
        # This setting is ignored when the OOB management interface is configured for DHCP and to accept the default route from DHCP.
        mgmt_gateway: <str>

        # Node management interface IPv6 address with prefix length or 'auto-config'.
        # Set 'auto-config' to use SLAAC to automatically configure the IPv6 address.
        # Static IPv6 management routes are not generated when the OOB management interface is configured for IPv6 autoconfiguration (SLAAC) and to accept the default route from Router Advertisements.
        # In this case, AVD also configures the management interface to accept the default route and honor route preferences from Router Advertisements.
        ipv6_mgmt_ip: <str>

        # IPv6 subnet used to calculate the OOB management address.
        # Selects offset `mgmt_id - 1 + ipv6_mgmt_ip_offset` from the first usable address; the result must fit in the usable range.
        # `mgmt_id` defaults to the resolved node `id`. The subnet prefix length is retained.
        # Host bits are ignored. Subnet-router anycast is excluded except for `/127` and `/128`; the final address is usable.
        # An explicit `ipv6_mgmt_ip`, including `auto-config`, takes precedence and requires no management ID.
        # Gateways are not inferred or skipped; addresses are not reserved or checked for collisions.
        # Regenerate facts after changing addressing inputs.
        ipv6_mgmt_subnet: <str>

        # Additional IPv6 address offset when calculating the OOB management address from `ipv6_mgmt_subnet`.
        # The offset counts addresses and is added to the one-based management ID.
        # For example, management ID 1 and offset 16 select 2001:db8::11/64 from 2001:db8::/64.
        ipv6_mgmt_ip_offset: <int; >=0; default=0>

        # This key sets the ipv6 management gateway for the device. It takes precedence over `mgmt_interface_settings.ipv6.gateway`.
        # This setting is ignored when the OOB management interface is configured for IPv6 autoconfiguration (SLAAC) and to accept the default route from Router Advertisements.
        ipv6_mgmt_gateway: <str>

        # Management Interface Name.
        # Default -> platform_management_interface -> mgmt_interface -> "Management1".
        mgmt_interface: <str>

        # This will generate the "lacp port-id range", "begin" and "end" values based on node "id" and the number of nodes in the "node_group".
        # Unique LACP port-id ranges are recommended for EVPN Multihoming designs.
        lacp_port_id_range:
          enabled: <bool; default=False>

          # Recommended size > = number of ports in the switch.
          size: <int; default=128>

          # Offset is used to avoid overlapping port-id ranges of different switches.
          # Useful when a "connected-endpoint" is connected to switches in different "node_groups".
          offset: <int; default=0>

        # Force configuration of "ip routing" even on L2 devices.
        # Use this to retain behavior of AVD versions below 4.0.0.
        always_configure_ip_routing: <bool; default=False>

        # EOS CLI rendered directly on the root level of the final EOS configuration.
        raw_eos_cli: <str>

        # Custom structured config for the EOS Config schema.
        structured_config: <dict>

        # Use EOS CLI to configure kernel forwarding ECMP programming.
        # For EOS kernel forwarding, ECMP programming can be enabled in two different ways, depending on the EOS version.
        # - For newer EOS versions (starting 4.33.2) use the proper CLI.
        # - For older EOS versions use an agent environment variable. Changing this requires restarting the KernelFib agent.
        kernel_ecmp_cli: <bool; default=True>

        # Set the flow tracker type.
        # Override the `default_flow_tracker_type` set at the `node_type_key` level.
        # `default_flow_tracker_type` default value is `sampled`.
        flow_tracker_type: <str; "sampled" | "hardware">

        # PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.
        # Name of the campus. Used to generate CloudVision device tags with the `generate_cv_tags.campus_fabric` feature.
        campus: <str>

        # PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.
        # Name of the campus pod. Used to generate CloudVision device tags with the `generate_cv_tags.campus_fabric` feature.
        campus_pod: <str>

        # PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.
        # Name of the campus access pod. Used to generate CloudVision device tags with the `generate_cv_tags.campus_fabric` feature.
        campus_access_pod: <str>

        # Device type that CloudVision should use when generating the Topology like "leaf", "spine", "core", "edge" or "member-leaf".
        cv_tags_topology_type: <str>

        # Name of the validation profile to apply to this device.
        # The profile must be defined under `validation_profiles`.
        # Validation profiles define requirements (e.g., hardware and logging) used by the `anta_runner` role during post-deployment validation.
        validation_profile: <str>

        # Name of the AAA settings profile to apply to this device.
        # The profile must be defined under `aaa_settings_profiles`.
        # The selected profile settings will be merged over the general `aaa_settings`.
        aaa_settings_profile: <str; length >=1>

        # Name of the CloudVision settings profile to apply to this device.
        # The profile must be defined under `cv_settings_profiles`.
        # The selected profile settings will be merged over the general `cv_settings`.
        cv_settings_profile: <str; length >=1>

        # Name of the DNS settings profile to apply to this device.
        # The profile must be defined under `dns_settings_profiles`.
        # The selected profile settings will be merged over the general `dns_settings`.
        dns_settings_profile: <str; length >=1>

        # Name of the OOB management interface settings profile to apply to this device.
        # The profile must be defined under `mgmt_interface_settings_profiles`.
        # The selected profile settings will be merged over the general `mgmt_interface_settings`.
        mgmt_interface_settings_profile: <str; length >=1>

        # Name of the NTP settings profile to apply to this device.
        # The profile must be defined under `ntp_settings_profiles`.
        # The selected profile settings will be merged over the general `ntp_settings`.
        ntp_settings_profile: <str; length >=1>

      # Define variables related to all nodes part of this group.
      node_groups:

          # The Node Group Name is used for MLAG domain unless set with 'mlag_domain_id'.
          # The Node Group Name is also used for peer description on downstream switches' uplinks.
        - group: <str; required; unique>

          # Define variables per node.
          nodes:

              # The Node Name is used as "hostname".
            - name: <str; length >=1; required; unique>

              # Unique identifier used for IP addressing and other algorithms.
              id: <int>

              # Arista platform family.
              platform: <str>

              # Leverage to document management interface mac address.
              mac_address: <str>

              # System MAC Address in this following format: "xx:xx:xx:xx:xx:xx".
              # Set to the same MAC address as available in "show version" on the device.
              # "system_mac_address" can also be set directly as a hostvar.
              # If both are set, the setting under node type settings takes precedence.
              # Mutually exclusive with "custom_system_mac_address", whether defined globally or in node configuration.
              system_mac_address: <str>

              # Set a custom EOS system MAC address using an AVD string formatter template.
              # When set, the rendered value is configured with `system mac-address` and used as the effective system MAC address for EOS configuration, AVD metadata, SNMP engine ID generation, CloudVision identification and the CloudVision-based Zscaler integration.
              # The node configuration value takes precedence over the global `custom_system_mac_address` value.
              # Mutually exclusive with `system_mac_address`, whether defined globally or in node configuration.
              # If unset, the existing `system_mac_address` behavior is unchanged.
              # The rendered value must be a unicast MAC address in `hhhh.hhhh.hhhh`, `hh:hh:hh:hh:hh:hh` or `hhhhhhhhhhhh` format (where `h` is a hexadecimal digit). The all-zero address is reserved and not accepted by EOS.
              # Regardless of the input format, the MAC address is normalized to `hh:hh:hh:hh:hh:hh` format in the generated EOS configuration and AVD metadata.
              # Only the following template fields are supported: `device_id` (AVD node ID as an integer) and `hostname`.
              #
              # Examples:
              #   - template `021c.7300.{device_id:04x}` will produce `021c.7300.0001` for device with ID 1 and `021c.7300.04d2` for device with ID 1234.
              #   - template `021c.{hostname:0>4.3}.{device_id:04x}` will produce `021c.0567.04d2` for device with ID 1234 and hostname `567-leaf01` (assuming first three characters of the hostname represent a numerical identifier of the deployment site which we want to encode into the 3rd and 4th octets of the generated MAC address).
              custom_system_mac_address: <str>

              # Set to the Serial Number of the device.
              # Only used for documentation purpose in the fabric documentation and part of the structured_config.
              # "serial_number" can also be set directly as a hostvar.
              # If both are set, the setting under node type settings takes precedence.
              serial_number: <str>

              # Rack that the switch is located in (only used in snmp_settings location).
              rack: <str>

              # Node management interface IPv4 address/Mask or 'dhcp'.
              # Static IPv4 management routes are not generated when the OOB management interface is configured for DHCP and to accept the default route from DHCP.
              mgmt_ip: <str>

              # IPv4 subnet used to calculate the OOB management address.
              # Selects offset `mgmt_id - 1 + mgmt_ip_offset` from the first usable address; the result must fit in the usable range.
              # `mgmt_id` defaults to the resolved node `id`. The subnet prefix length is retained.
              # Host bits are ignored. Network and broadcast addresses are excluded except for `/31` and `/32`.
              # An explicit `mgmt_ip` (including `dhcp`) or applicable ACT override takes precedence and requires no management ID.
              # Gateways are not inferred or skipped; addresses are not reserved or checked for collisions.
              # Regenerate facts after changing addressing inputs.
              mgmt_subnet: <str>

              # ID used to calculate IPv4 and IPv6 OOB management addresses from `mgmt_subnet` and `ipv6_mgmt_subnet`.
              # Defaults to the resolved node `id` when unset.
              # Only affects management addressing; the node ID and other addressing calculations are unchanged.
              # Changing the management ID, subnet, or offset can change the calculated address.
              mgmt_id: <int; >=1>

              # Additional IPv4 address offset when calculating the OOB management address from `mgmt_subnet`.
              # The offset counts addresses and is added to the one-based management ID.
              # For example, management ID 1 and offset 10 select 10.64.0.11/24 from 10.64.0.0/24.
              mgmt_ip_offset: <int; >=0; default=0>

              # This key sets the management gateway for the device. It takes precedence over `mgmt_interface_settings.ipv4.gateway`.
              # This setting is ignored when the OOB management interface is configured for DHCP and to accept the default route from DHCP.
              mgmt_gateway: <str>

              # Node management interface IPv6 address with prefix length or 'auto-config'.
              # Set 'auto-config' to use SLAAC to automatically configure the IPv6 address.
              # Static IPv6 management routes are not generated when the OOB management interface is configured for IPv6 autoconfiguration (SLAAC) and to accept the default route from Router Advertisements.
              # In this case, AVD also configures the management interface to accept the default route and honor route preferences from Router Advertisements.
              ipv6_mgmt_ip: <str>

              # IPv6 subnet used to calculate the OOB management address.
              # Selects offset `mgmt_id - 1 + ipv6_mgmt_ip_offset` from the first usable address; the result must fit in the usable range.
              # `mgmt_id` defaults to the resolved node `id`. The subnet prefix length is retained.
              # Host bits are ignored. Subnet-router anycast is excluded except for `/127` and `/128`; the final address is usable.
              # An explicit `ipv6_mgmt_ip`, including `auto-config`, takes precedence and requires no management ID.
              # Gateways are not inferred or skipped; addresses are not reserved or checked for collisions.
              # Regenerate facts after changing addressing inputs.
              ipv6_mgmt_subnet: <str>

              # Additional IPv6 address offset when calculating the OOB management address from `ipv6_mgmt_subnet`.
              # The offset counts addresses and is added to the one-based management ID.
              # For example, management ID 1 and offset 16 select 2001:db8::11/64 from 2001:db8::/64.
              ipv6_mgmt_ip_offset: <int; >=0; default=0>

              # This key sets the ipv6 management gateway for the device. It takes precedence over `mgmt_interface_settings.ipv6.gateway`.
              # This setting is ignored when the OOB management interface is configured for IPv6 autoconfiguration (SLAAC) and to accept the default route from Router Advertisements.
              ipv6_mgmt_gateway: <str>

              # Management Interface Name.
              # Default -> platform_management_interface -> mgmt_interface -> "Management1".
              mgmt_interface: <str>

              # This will generate the "lacp port-id range", "begin" and "end" values based on node "id" and the number of nodes in the "node_group".
              # Unique LACP port-id ranges are recommended for EVPN Multihoming designs.
              lacp_port_id_range:
                enabled: <bool; default=False>

                # Recommended size > = number of ports in the switch.
                size: <int; default=128>

                # Offset is used to avoid overlapping port-id ranges of different switches.
                # Useful when a "connected-endpoint" is connected to switches in different "node_groups".
                offset: <int; default=0>

              # Force configuration of "ip routing" even on L2 devices.
              # Use this to retain behavior of AVD versions below 4.0.0.
              always_configure_ip_routing: <bool; default=False>

              # EOS CLI rendered directly on the root level of the final EOS configuration.
              raw_eos_cli: <str>

              # Custom structured config for the EOS Config schema.
              structured_config: <dict>

              # Use EOS CLI to configure kernel forwarding ECMP programming.
              # For EOS kernel forwarding, ECMP programming can be enabled in two different ways, depending on the EOS version.
              # - For newer EOS versions (starting 4.33.2) use the proper CLI.
              # - For older EOS versions use an agent environment variable. Changing this requires restarting the KernelFib agent.
              kernel_ecmp_cli: <bool; default=True>

              # Set the flow tracker type.
              # Override the `default_flow_tracker_type` set at the `node_type_key` level.
              # `default_flow_tracker_type` default value is `sampled`.
              flow_tracker_type: <str; "sampled" | "hardware">

              # PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.
              # Name of the campus. Used to generate CloudVision device tags with the `generate_cv_tags.campus_fabric` feature.
              campus: <str>

              # PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.
              # Name of the campus pod. Used to generate CloudVision device tags with the `generate_cv_tags.campus_fabric` feature.
              campus_pod: <str>

              # PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.
              # Name of the campus access pod. Used to generate CloudVision device tags with the `generate_cv_tags.campus_fabric` feature.
              campus_access_pod: <str>

              # Device type that CloudVision should use when generating the Topology like "leaf", "spine", "core", "edge" or "member-leaf".
              cv_tags_topology_type: <str>

              # Name of the validation profile to apply to this device.
              # The profile must be defined under `validation_profiles`.
              # Validation profiles define requirements (e.g., hardware and logging) used by the `anta_runner` role during post-deployment validation.
              validation_profile: <str>

              # Name of the AAA settings profile to apply to this device.
              # The profile must be defined under `aaa_settings_profiles`.
              # The selected profile settings will be merged over the general `aaa_settings`.
              aaa_settings_profile: <str; length >=1>

              # Name of the CloudVision settings profile to apply to this device.
              # The profile must be defined under `cv_settings_profiles`.
              # The selected profile settings will be merged over the general `cv_settings`.
              cv_settings_profile: <str; length >=1>

              # Name of the DNS settings profile to apply to this device.
              # The profile must be defined under `dns_settings_profiles`.
              # The selected profile settings will be merged over the general `dns_settings`.
              dns_settings_profile: <str; length >=1>

              # Name of the OOB management interface settings profile to apply to this device.
              # The profile must be defined under `mgmt_interface_settings_profiles`.
              # The selected profile settings will be merged over the general `mgmt_interface_settings`.
              mgmt_interface_settings_profile: <str; length >=1>

              # Name of the NTP settings profile to apply to this device.
              # The profile must be defined under `ntp_settings_profiles`.
              # The selected profile settings will be merged over the general `ntp_settings`.
              ntp_settings_profile: <str; length >=1>

          # Unique identifier used for IP addressing and other algorithms.
          id: <int>

          # Arista platform family.
          platform: <str>

          # Leverage to document management interface mac address.
          mac_address: <str>

          # System MAC Address in this following format: "xx:xx:xx:xx:xx:xx".
          # Set to the same MAC address as available in "show version" on the device.
          # "system_mac_address" can also be set directly as a hostvar.
          # If both are set, the setting under node type settings takes precedence.
          # Mutually exclusive with "custom_system_mac_address", whether defined globally or in node configuration.
          system_mac_address: <str>

          # Set a custom EOS system MAC address using an AVD string formatter template.
          # When set, the rendered value is configured with `system mac-address` and used as the effective system MAC address for EOS configuration, AVD metadata, SNMP engine ID generation, CloudVision identification and the CloudVision-based Zscaler integration.
          # The node configuration value takes precedence over the global `custom_system_mac_address` value.
          # Mutually exclusive with `system_mac_address`, whether defined globally or in node configuration.
          # If unset, the existing `system_mac_address` behavior is unchanged.
          # The rendered value must be a unicast MAC address in `hhhh.hhhh.hhhh`, `hh:hh:hh:hh:hh:hh` or `hhhhhhhhhhhh` format (where `h` is a hexadecimal digit). The all-zero address is reserved and not accepted by EOS.
          # Regardless of the input format, the MAC address is normalized to `hh:hh:hh:hh:hh:hh` format in the generated EOS configuration and AVD metadata.
          # Only the following template fields are supported: `device_id` (AVD node ID as an integer) and `hostname`.
          #
          # Examples:
          #   - template `021c.7300.{device_id:04x}` will produce `021c.7300.0001` for device with ID 1 and `021c.7300.04d2` for device with ID 1234.
          #   - template `021c.{hostname:0>4.3}.{device_id:04x}` will produce `021c.0567.04d2` for device with ID 1234 and hostname `567-leaf01` (assuming first three characters of the hostname represent a numerical identifier of the deployment site which we want to encode into the 3rd and 4th octets of the generated MAC address).
          custom_system_mac_address: <str>

          # Set to the Serial Number of the device.
          # Only used for documentation purpose in the fabric documentation and part of the structured_config.
          # "serial_number" can also be set directly as a hostvar.
          # If both are set, the setting under node type settings takes precedence.
          serial_number: <str>

          # Rack that the switch is located in (only used in snmp_settings location).
          rack: <str>

          # Node management interface IPv4 address/Mask or 'dhcp'.
          # Static IPv4 management routes are not generated when the OOB management interface is configured for DHCP and to accept the default route from DHCP.
          mgmt_ip: <str>

          # IPv4 subnet used to calculate the OOB management address.
          # Selects offset `mgmt_id - 1 + mgmt_ip_offset` from the first usable address; the result must fit in the usable range.
          # `mgmt_id` defaults to the resolved node `id`. The subnet prefix length is retained.
          # Host bits are ignored. Network and broadcast addresses are excluded except for `/31` and `/32`.
          # An explicit `mgmt_ip` (including `dhcp`) or applicable ACT override takes precedence and requires no management ID.
          # Gateways are not inferred or skipped; addresses are not reserved or checked for collisions.
          # Regenerate facts after changing addressing inputs.
          mgmt_subnet: <str>

          # ID used to calculate IPv4 and IPv6 OOB management addresses from `mgmt_subnet` and `ipv6_mgmt_subnet`.
          # Defaults to the resolved node `id` when unset.
          # Only affects management addressing; the node ID and other addressing calculations are unchanged.
          # Changing the management ID, subnet, or offset can change the calculated address.
          mgmt_id: <int; >=1>

          # Additional IPv4 address offset when calculating the OOB management address from `mgmt_subnet`.
          # The offset counts addresses and is added to the one-based management ID.
          # For example, management ID 1 and offset 10 select 10.64.0.11/24 from 10.64.0.0/24.
          mgmt_ip_offset: <int; >=0; default=0>

          # This key sets the management gateway for the device. It takes precedence over `mgmt_interface_settings.ipv4.gateway`.
          # This setting is ignored when the OOB management interface is configured for DHCP and to accept the default route from DHCP.
          mgmt_gateway: <str>

          # Node management interface IPv6 address with prefix length or 'auto-config'.
          # Set 'auto-config' to use SLAAC to automatically configure the IPv6 address.
          # Static IPv6 management routes are not generated when the OOB management interface is configured for IPv6 autoconfiguration (SLAAC) and to accept the default route from Router Advertisements.
          # In this case, AVD also configures the management interface to accept the default route and honor route preferences from Router Advertisements.
          ipv6_mgmt_ip: <str>

          # IPv6 subnet used to calculate the OOB management address.
          # Selects offset `mgmt_id - 1 + ipv6_mgmt_ip_offset` from the first usable address; the result must fit in the usable range.
          # `mgmt_id` defaults to the resolved node `id`. The subnet prefix length is retained.
          # Host bits are ignored. Subnet-router anycast is excluded except for `/127` and `/128`; the final address is usable.
          # An explicit `ipv6_mgmt_ip`, including `auto-config`, takes precedence and requires no management ID.
          # Gateways are not inferred or skipped; addresses are not reserved or checked for collisions.
          # Regenerate facts after changing addressing inputs.
          ipv6_mgmt_subnet: <str>

          # Additional IPv6 address offset when calculating the OOB management address from `ipv6_mgmt_subnet`.
          # The offset counts addresses and is added to the one-based management ID.
          # For example, management ID 1 and offset 16 select 2001:db8::11/64 from 2001:db8::/64.
          ipv6_mgmt_ip_offset: <int; >=0; default=0>

          # This key sets the ipv6 management gateway for the device. It takes precedence over `mgmt_interface_settings.ipv6.gateway`.
          # This setting is ignored when the OOB management interface is configured for IPv6 autoconfiguration (SLAAC) and to accept the default route from Router Advertisements.
          ipv6_mgmt_gateway: <str>

          # Management Interface Name.
          # Default -> platform_management_interface -> mgmt_interface -> "Management1".
          mgmt_interface: <str>

          # This will generate the "lacp port-id range", "begin" and "end" values based on node "id" and the number of nodes in the "node_group".
          # Unique LACP port-id ranges are recommended for EVPN Multihoming designs.
          lacp_port_id_range:
            enabled: <bool; default=False>

            # Recommended size > = number of ports in the switch.
            size: <int; default=128>

            # Offset is used to avoid overlapping port-id ranges of different switches.
            # Useful when a "connected-endpoint" is connected to switches in different "node_groups".
            offset: <int; default=0>

          # Force configuration of "ip routing" even on L2 devices.
          # Use this to retain behavior of AVD versions below 4.0.0.
          always_configure_ip_routing: <bool; default=False>

          # EOS CLI rendered directly on the root level of the final EOS configuration.
          raw_eos_cli: <str>

          # Custom structured config for the EOS Config schema.
          structured_config: <dict>

          # Use EOS CLI to configure kernel forwarding ECMP programming.
          # For EOS kernel forwarding, ECMP programming can be enabled in two different ways, depending on the EOS version.
          # - For newer EOS versions (starting 4.33.2) use the proper CLI.
          # - For older EOS versions use an agent environment variable. Changing this requires restarting the KernelFib agent.
          kernel_ecmp_cli: <bool; default=True>

          # Set the flow tracker type.
          # Override the `default_flow_tracker_type` set at the `node_type_key` level.
          # `default_flow_tracker_type` default value is `sampled`.
          flow_tracker_type: <str; "sampled" | "hardware">

          # PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.
          # Name of the campus. Used to generate CloudVision device tags with the `generate_cv_tags.campus_fabric` feature.
          campus: <str>

          # PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.
          # Name of the campus pod. Used to generate CloudVision device tags with the `generate_cv_tags.campus_fabric` feature.
          campus_pod: <str>

          # PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.
          # Name of the campus access pod. Used to generate CloudVision device tags with the `generate_cv_tags.campus_fabric` feature.
          campus_access_pod: <str>

          # Device type that CloudVision should use when generating the Topology like "leaf", "spine", "core", "edge" or "member-leaf".
          cv_tags_topology_type: <str>

          # Name of the validation profile to apply to this device.
          # The profile must be defined under `validation_profiles`.
          # Validation profiles define requirements (e.g., hardware and logging) used by the `anta_runner` role during post-deployment validation.
          validation_profile: <str>

          # Name of the AAA settings profile to apply to this device.
          # The profile must be defined under `aaa_settings_profiles`.
          # The selected profile settings will be merged over the general `aaa_settings`.
          aaa_settings_profile: <str; length >=1>

          # Name of the CloudVision settings profile to apply to this device.
          # The profile must be defined under `cv_settings_profiles`.
          # The selected profile settings will be merged over the general `cv_settings`.
          cv_settings_profile: <str; length >=1>

          # Name of the DNS settings profile to apply to this device.
          # The profile must be defined under `dns_settings_profiles`.
          # The selected profile settings will be merged over the general `dns_settings`.
          dns_settings_profile: <str; length >=1>

          # Name of the OOB management interface settings profile to apply to this device.
          # The profile must be defined under `mgmt_interface_settings_profiles`.
          # The selected profile settings will be merged over the general `mgmt_interface_settings`.
          mgmt_interface_settings_profile: <str; length >=1>

          # Name of the NTP settings profile to apply to this device.
          # The profile must be defined under `ntp_settings_profiles`.
          # The selected profile settings will be merged over the general `ntp_settings`.
          ntp_settings_profile: <str; length >=1>

      # Define variables per node.
      nodes:

          # The Node Name is used as "hostname".
        - name: <str; length >=1; required; unique>

          # Unique identifier used for IP addressing and other algorithms.
          id: <int>

          # Arista platform family.
          platform: <str>

          # Leverage to document management interface mac address.
          mac_address: <str>

          # System MAC Address in this following format: "xx:xx:xx:xx:xx:xx".
          # Set to the same MAC address as available in "show version" on the device.
          # "system_mac_address" can also be set directly as a hostvar.
          # If both are set, the setting under node type settings takes precedence.
          # Mutually exclusive with "custom_system_mac_address", whether defined globally or in node configuration.
          system_mac_address: <str>

          # Set a custom EOS system MAC address using an AVD string formatter template.
          # When set, the rendered value is configured with `system mac-address` and used as the effective system MAC address for EOS configuration, AVD metadata, SNMP engine ID generation, CloudVision identification and the CloudVision-based Zscaler integration.
          # The node configuration value takes precedence over the global `custom_system_mac_address` value.
          # Mutually exclusive with `system_mac_address`, whether defined globally or in node configuration.
          # If unset, the existing `system_mac_address` behavior is unchanged.
          # The rendered value must be a unicast MAC address in `hhhh.hhhh.hhhh`, `hh:hh:hh:hh:hh:hh` or `hhhhhhhhhhhh` format (where `h` is a hexadecimal digit). The all-zero address is reserved and not accepted by EOS.
          # Regardless of the input format, the MAC address is normalized to `hh:hh:hh:hh:hh:hh` format in the generated EOS configuration and AVD metadata.
          # Only the following template fields are supported: `device_id` (AVD node ID as an integer) and `hostname`.
          #
          # Examples:
          #   - template `021c.7300.{device_id:04x}` will produce `021c.7300.0001` for device with ID 1 and `021c.7300.04d2` for device with ID 1234.
          #   - template `021c.{hostname:0>4.3}.{device_id:04x}` will produce `021c.0567.04d2` for device with ID 1234 and hostname `567-leaf01` (assuming first three characters of the hostname represent a numerical identifier of the deployment site which we want to encode into the 3rd and 4th octets of the generated MAC address).
          custom_system_mac_address: <str>

          # Set to the Serial Number of the device.
          # Only used for documentation purpose in the fabric documentation and part of the structured_config.
          # "serial_number" can also be set directly as a hostvar.
          # If both are set, the setting under node type settings takes precedence.
          serial_number: <str>

          # Rack that the switch is located in (only used in snmp_settings location).
          rack: <str>

          # Node management interface IPv4 address/Mask or 'dhcp'.
          # Static IPv4 management routes are not generated when the OOB management interface is configured for DHCP and to accept the default route from DHCP.
          mgmt_ip: <str>

          # IPv4 subnet used to calculate the OOB management address.
          # Selects offset `mgmt_id - 1 + mgmt_ip_offset` from the first usable address; the result must fit in the usable range.
          # `mgmt_id` defaults to the resolved node `id`. The subnet prefix length is retained.
          # Host bits are ignored. Network and broadcast addresses are excluded except for `/31` and `/32`.
          # An explicit `mgmt_ip` (including `dhcp`) or applicable ACT override takes precedence and requires no management ID.
          # Gateways are not inferred or skipped; addresses are not reserved or checked for collisions.
          # Regenerate facts after changing addressing inputs.
          mgmt_subnet: <str>

          # ID used to calculate IPv4 and IPv6 OOB management addresses from `mgmt_subnet` and `ipv6_mgmt_subnet`.
          # Defaults to the resolved node `id` when unset.
          # Only affects management addressing; the node ID and other addressing calculations are unchanged.
          # Changing the management ID, subnet, or offset can change the calculated address.
          mgmt_id: <int; >=1>

          # Additional IPv4 address offset when calculating the OOB management address from `mgmt_subnet`.
          # The offset counts addresses and is added to the one-based management ID.
          # For example, management ID 1 and offset 10 select 10.64.0.11/24 from 10.64.0.0/24.
          mgmt_ip_offset: <int; >=0; default=0>

          # This key sets the management gateway for the device. It takes precedence over `mgmt_interface_settings.ipv4.gateway`.
          # This setting is ignored when the OOB management interface is configured for DHCP and to accept the default route from DHCP.
          mgmt_gateway: <str>

          # Node management interface IPv6 address with prefix length or 'auto-config'.
          # Set 'auto-config' to use SLAAC to automatically configure the IPv6 address.
          # Static IPv6 management routes are not generated when the OOB management interface is configured for IPv6 autoconfiguration (SLAAC) and to accept the default route from Router Advertisements.
          # In this case, AVD also configures the management interface to accept the default route and honor route preferences from Router Advertisements.
          ipv6_mgmt_ip: <str>

          # IPv6 subnet used to calculate the OOB management address.
          # Selects offset `mgmt_id - 1 + ipv6_mgmt_ip_offset` from the first usable address; the result must fit in the usable range.
          # `mgmt_id` defaults to the resolved node `id`. The subnet prefix length is retained.
          # Host bits are ignored. Subnet-router anycast is excluded except for `/127` and `/128`; the final address is usable.
          # An explicit `ipv6_mgmt_ip`, including `auto-config`, takes precedence and requires no management ID.
          # Gateways are not inferred or skipped; addresses are not reserved or checked for collisions.
          # Regenerate facts after changing addressing inputs.
          ipv6_mgmt_subnet: <str>

          # Additional IPv6 address offset when calculating the OOB management address from `ipv6_mgmt_subnet`.
          # The offset counts addresses and is added to the one-based management ID.
          # For example, management ID 1 and offset 16 select 2001:db8::11/64 from 2001:db8::/64.
          ipv6_mgmt_ip_offset: <int; >=0; default=0>

          # This key sets the ipv6 management gateway for the device. It takes precedence over `mgmt_interface_settings.ipv6.gateway`.
          # This setting is ignored when the OOB management interface is configured for IPv6 autoconfiguration (SLAAC) and to accept the default route from Router Advertisements.
          ipv6_mgmt_gateway: <str>

          # Management Interface Name.
          # Default -> platform_management_interface -> mgmt_interface -> "Management1".
          mgmt_interface: <str>

          # This will generate the "lacp port-id range", "begin" and "end" values based on node "id" and the number of nodes in the "node_group".
          # Unique LACP port-id ranges are recommended for EVPN Multihoming designs.
          lacp_port_id_range:
            enabled: <bool; default=False>

            # Recommended size > = number of ports in the switch.
            size: <int; default=128>

            # Offset is used to avoid overlapping port-id ranges of different switches.
            # Useful when a "connected-endpoint" is connected to switches in different "node_groups".
            offset: <int; default=0>

          # Force configuration of "ip routing" even on L2 devices.
          # Use this to retain behavior of AVD versions below 4.0.0.
          always_configure_ip_routing: <bool; default=False>

          # EOS CLI rendered directly on the root level of the final EOS configuration.
          raw_eos_cli: <str>

          # Custom structured config for the EOS Config schema.
          structured_config: <dict>

          # Use EOS CLI to configure kernel forwarding ECMP programming.
          # For EOS kernel forwarding, ECMP programming can be enabled in two different ways, depending on the EOS version.
          # - For newer EOS versions (starting 4.33.2) use the proper CLI.
          # - For older EOS versions use an agent environment variable. Changing this requires restarting the KernelFib agent.
          kernel_ecmp_cli: <bool; default=True>

          # Set the flow tracker type.
          # Override the `default_flow_tracker_type` set at the `node_type_key` level.
          # `default_flow_tracker_type` default value is `sampled`.
          flow_tracker_type: <str; "sampled" | "hardware">

          # PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.
          # Name of the campus. Used to generate CloudVision device tags with the `generate_cv_tags.campus_fabric` feature.
          campus: <str>

          # PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.
          # Name of the campus pod. Used to generate CloudVision device tags with the `generate_cv_tags.campus_fabric` feature.
          campus_pod: <str>

          # PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.
          # Name of the campus access pod. Used to generate CloudVision device tags with the `generate_cv_tags.campus_fabric` feature.
          campus_access_pod: <str>

          # Device type that CloudVision should use when generating the Topology like "leaf", "spine", "core", "edge" or "member-leaf".
          cv_tags_topology_type: <str>

          # Name of the validation profile to apply to this device.
          # The profile must be defined under `validation_profiles`.
          # Validation profiles define requirements (e.g., hardware and logging) used by the `anta_runner` role during post-deployment validation.
          validation_profile: <str>

          # Name of the AAA settings profile to apply to this device.
          # The profile must be defined under `aaa_settings_profiles`.
          # The selected profile settings will be merged over the general `aaa_settings`.
          aaa_settings_profile: <str; length >=1>

          # Name of the CloudVision settings profile to apply to this device.
          # The profile must be defined under `cv_settings_profiles`.
          # The selected profile settings will be merged over the general `cv_settings`.
          cv_settings_profile: <str; length >=1>

          # Name of the DNS settings profile to apply to this device.
          # The profile must be defined under `dns_settings_profiles`.
          # The selected profile settings will be merged over the general `dns_settings`.
          dns_settings_profile: <str; length >=1>

          # Name of the OOB management interface settings profile to apply to this device.
          # The profile must be defined under `mgmt_interface_settings_profiles`.
          # The selected profile settings will be merged over the general `mgmt_interface_settings`.
          mgmt_interface_settings_profile: <str; length >=1>

          # Name of the NTP settings profile to apply to this device.
          # The profile must be defined under `ntp_settings_profiles`.
          # The selected profile settings will be merged over the general `ntp_settings`.
          ntp_settings_profile: <str; length >=1>

    # PREVIEW - This datamodel is still under development and may change or get removed at any time.
    device_profiles:

        # Profile Name
      - name: <str; required; unique>

        # Unique identifier used for IP addressing and other algorithms.
        id: <int>

        # Arista platform family.
        platform: <str>

        # Leverage to document management interface mac address.
        mac_address: <str>

        # System MAC Address in this following format: "xx:xx:xx:xx:xx:xx".
        # Set to the same MAC address as available in "show version" on the device.
        # "system_mac_address" can also be set directly as a hostvar.
        # If both are set, the setting under node type settings takes precedence.
        # Mutually exclusive with "custom_system_mac_address", whether defined globally or in node configuration.
        system_mac_address: <str>

        # Set a custom EOS system MAC address using an AVD string formatter template.
        # When set, the rendered value is configured with `system mac-address` and used as the effective system MAC address for EOS configuration, AVD metadata, SNMP engine ID generation, CloudVision identification and the CloudVision-based Zscaler integration.
        # The node configuration value takes precedence over the global `custom_system_mac_address` value.
        # Mutually exclusive with `system_mac_address`, whether defined globally or in node configuration.
        # If unset, the existing `system_mac_address` behavior is unchanged.
        # The rendered value must be a unicast MAC address in `hhhh.hhhh.hhhh`, `hh:hh:hh:hh:hh:hh` or `hhhhhhhhhhhh` format (where `h` is a hexadecimal digit). The all-zero address is reserved and not accepted by EOS.
        # Regardless of the input format, the MAC address is normalized to `hh:hh:hh:hh:hh:hh` format in the generated EOS configuration and AVD metadata.
        # Only the following template fields are supported: `device_id` (AVD node ID as an integer) and `hostname`.
        #
        # Examples:
        #   - template `021c.7300.{device_id:04x}` will produce `021c.7300.0001` for device with ID 1 and `021c.7300.04d2` for device with ID 1234.
        #   - template `021c.{hostname:0>4.3}.{device_id:04x}` will produce `021c.0567.04d2` for device with ID 1234 and hostname `567-leaf01` (assuming first three characters of the hostname represent a numerical identifier of the deployment site which we want to encode into the 3rd and 4th octets of the generated MAC address).
        custom_system_mac_address: <str>

        # Set to the Serial Number of the device.
        # Only used for documentation purpose in the fabric documentation and part of the structured_config.
        # "serial_number" can also be set directly as a hostvar.
        # If both are set, the setting under node type settings takes precedence.
        serial_number: <str>

        # Rack that the switch is located in (only used in snmp_settings location).
        rack: <str>

        # Node management interface IPv4 address/Mask or 'dhcp'.
        # Static IPv4 management routes are not generated when the OOB management interface is configured for DHCP and to accept the default route from DHCP.
        mgmt_ip: <str>

        # IPv4 subnet used to calculate the OOB management address.
        # Selects offset `mgmt_id - 1 + mgmt_ip_offset` from the first usable address; the result must fit in the usable range.
        # `mgmt_id` defaults to the resolved node `id`. The subnet prefix length is retained.
        # Host bits are ignored. Network and broadcast addresses are excluded except for `/31` and `/32`.
        # An explicit `mgmt_ip` (including `dhcp`) or applicable ACT override takes precedence and requires no management ID.
        # Gateways are not inferred or skipped; addresses are not reserved or checked for collisions.
        # Regenerate facts after changing addressing inputs.
        mgmt_subnet: <str>

        # ID used to calculate IPv4 and IPv6 OOB management addresses from `mgmt_subnet` and `ipv6_mgmt_subnet`.
        # Defaults to the resolved node `id` when unset.
        # Only affects management addressing; the node ID and other addressing calculations are unchanged.
        # Changing the management ID, subnet, or offset can change the calculated address.
        mgmt_id: <int; >=1>

        # Additional IPv4 address offset when calculating the OOB management address from `mgmt_subnet`.
        # The offset counts addresses and is added to the one-based management ID.
        # For example, management ID 1 and offset 10 select 10.64.0.11/24 from 10.64.0.0/24.
        mgmt_ip_offset: <int; >=0; default=0>

        # This key sets the management gateway for the device. It takes precedence over `mgmt_interface_settings.ipv4.gateway`.
        # This setting is ignored when the OOB management interface is configured for DHCP and to accept the default route from DHCP.
        mgmt_gateway: <str>

        # Node management interface IPv6 address with prefix length or 'auto-config'.
        # Set 'auto-config' to use SLAAC to automatically configure the IPv6 address.
        # Static IPv6 management routes are not generated when the OOB management interface is configured for IPv6 autoconfiguration (SLAAC) and to accept the default route from Router Advertisements.
        # In this case, AVD also configures the management interface to accept the default route and honor route preferences from Router Advertisements.
        ipv6_mgmt_ip: <str>

        # IPv6 subnet used to calculate the OOB management address.
        # Selects offset `mgmt_id - 1 + ipv6_mgmt_ip_offset` from the first usable address; the result must fit in the usable range.
        # `mgmt_id` defaults to the resolved node `id`. The subnet prefix length is retained.
        # Host bits are ignored. Subnet-router anycast is excluded except for `/127` and `/128`; the final address is usable.
        # An explicit `ipv6_mgmt_ip`, including `auto-config`, takes precedence and requires no management ID.
        # Gateways are not inferred or skipped; addresses are not reserved or checked for collisions.
        # Regenerate facts after changing addressing inputs.
        ipv6_mgmt_subnet: <str>

        # Additional IPv6 address offset when calculating the OOB management address from `ipv6_mgmt_subnet`.
        # The offset counts addresses and is added to the one-based management ID.
        # For example, management ID 1 and offset 16 select 2001:db8::11/64 from 2001:db8::/64.
        ipv6_mgmt_ip_offset: <int; >=0; default=0>

        # This key sets the ipv6 management gateway for the device. It takes precedence over `mgmt_interface_settings.ipv6.gateway`.
        # This setting is ignored when the OOB management interface is configured for IPv6 autoconfiguration (SLAAC) and to accept the default route from Router Advertisements.
        ipv6_mgmt_gateway: <str>

        # Management Interface Name.
        # Default -> platform_management_interface -> mgmt_interface -> "Management1".
        mgmt_interface: <str>

        # This will generate the "lacp port-id range", "begin" and "end" values based on node "id" and the number of nodes in the "node_group".
        # Unique LACP port-id ranges are recommended for EVPN Multihoming designs.
        lacp_port_id_range:
          enabled: <bool; default=False>

          # Recommended size > = number of ports in the switch.
          size: <int; default=128>

          # Offset is used to avoid overlapping port-id ranges of different switches.
          # Useful when a "connected-endpoint" is connected to switches in different "node_groups".
          offset: <int; default=0>

        # Force configuration of "ip routing" even on L2 devices.
        # Use this to retain behavior of AVD versions below 4.0.0.
        always_configure_ip_routing: <bool; default=False>

        # EOS CLI rendered directly on the root level of the final EOS configuration.
        raw_eos_cli: <str>

        # Custom structured config for the EOS Config schema.
        structured_config: <dict>

        # Use EOS CLI to configure kernel forwarding ECMP programming.
        # For EOS kernel forwarding, ECMP programming can be enabled in two different ways, depending on the EOS version.
        # - For newer EOS versions (starting 4.33.2) use the proper CLI.
        # - For older EOS versions use an agent environment variable. Changing this requires restarting the KernelFib agent.
        kernel_ecmp_cli: <bool; default=True>

        # Set the flow tracker type.
        # Override the `default_flow_tracker_type` set at the `node_type_key` level.
        # `default_flow_tracker_type` default value is `sampled`.
        flow_tracker_type: <str; "sampled" | "hardware">

        # PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.
        # Name of the campus. Used to generate CloudVision device tags with the `generate_cv_tags.campus_fabric` feature.
        campus: <str>

        # PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.
        # Name of the campus pod. Used to generate CloudVision device tags with the `generate_cv_tags.campus_fabric` feature.
        campus_pod: <str>

        # PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.
        # Name of the campus access pod. Used to generate CloudVision device tags with the `generate_cv_tags.campus_fabric` feature.
        campus_access_pod: <str>

        # Device type that CloudVision should use when generating the Topology like "leaf", "spine", "core", "edge" or "member-leaf".
        cv_tags_topology_type: <str>

        # Name of the validation profile to apply to this device.
        # The profile must be defined under `validation_profiles`.
        # Validation profiles define requirements (e.g., hardware and logging) used by the `anta_runner` role during post-deployment validation.
        validation_profile: <str>

        # Name of the AAA settings profile to apply to this device.
        # The profile must be defined under `aaa_settings_profiles`.
        # The selected profile settings will be merged over the general `aaa_settings`.
        aaa_settings_profile: <str; length >=1>

        # Name of the CloudVision settings profile to apply to this device.
        # The profile must be defined under `cv_settings_profiles`.
        # The selected profile settings will be merged over the general `cv_settings`.
        cv_settings_profile: <str; length >=1>

        # Name of the DNS settings profile to apply to this device.
        # The profile must be defined under `dns_settings_profiles`.
        # The selected profile settings will be merged over the general `dns_settings`.
        dns_settings_profile: <str; length >=1>

        # Name of the OOB management interface settings profile to apply to this device.
        # The profile must be defined under `mgmt_interface_settings_profiles`.
        # The selected profile settings will be merged over the general `mgmt_interface_settings`.
        mgmt_interface_settings_profile: <str; length >=1>

        # Name of the NTP settings profile to apply to this device.
        # The profile must be defined under `ntp_settings_profiles`.
        # The selected profile settings will be merged over the general `ntp_settings`.
        ntp_settings_profile: <str; length >=1>

    # PREVIEW - This datamodel is still under development and may change or get removed at any time.
    devices:

        # The Node Name is used as "hostname".
        name: <str; length >=1; required; unique>

        # Unique identifier used for IP addressing and other algorithms.
        id: <int>

        # Arista platform family.
        platform: <str>

        # Leverage to document management interface mac address.
        mac_address: <str>

        # System MAC Address in this following format: "xx:xx:xx:xx:xx:xx".
        # Set to the same MAC address as available in "show version" on the device.
        # "system_mac_address" can also be set directly as a hostvar.
        # If both are set, the setting under node type settings takes precedence.
        # Mutually exclusive with "custom_system_mac_address", whether defined globally or in node configuration.
        system_mac_address: <str>

        # Set a custom EOS system MAC address using an AVD string formatter template.
        # When set, the rendered value is configured with `system mac-address` and used as the effective system MAC address for EOS configuration, AVD metadata, SNMP engine ID generation, CloudVision identification and the CloudVision-based Zscaler integration.
        # The node configuration value takes precedence over the global `custom_system_mac_address` value.
        # Mutually exclusive with `system_mac_address`, whether defined globally or in node configuration.
        # If unset, the existing `system_mac_address` behavior is unchanged.
        # The rendered value must be a unicast MAC address in `hhhh.hhhh.hhhh`, `hh:hh:hh:hh:hh:hh` or `hhhhhhhhhhhh` format (where `h` is a hexadecimal digit). The all-zero address is reserved and not accepted by EOS.
        # Regardless of the input format, the MAC address is normalized to `hh:hh:hh:hh:hh:hh` format in the generated EOS configuration and AVD metadata.
        # Only the following template fields are supported: `device_id` (AVD node ID as an integer) and `hostname`.
        #
        # Examples:
        #   - template `021c.7300.{device_id:04x}` will produce `021c.7300.0001` for device with ID 1 and `021c.7300.04d2` for device with ID 1234.
        #   - template `021c.{hostname:0>4.3}.{device_id:04x}` will produce `021c.0567.04d2` for device with ID 1234 and hostname `567-leaf01` (assuming first three characters of the hostname represent a numerical identifier of the deployment site which we want to encode into the 3rd and 4th octets of the generated MAC address).
        custom_system_mac_address: <str>

        # Set to the Serial Number of the device.
        # Only used for documentation purpose in the fabric documentation and part of the structured_config.
        # "serial_number" can also be set directly as a hostvar.
        # If both are set, the setting under node type settings takes precedence.
        serial_number: <str>

        # Rack that the switch is located in (only used in snmp_settings location).
        rack: <str>

        # Node management interface IPv4 address/Mask or 'dhcp'.
        # Static IPv4 management routes are not generated when the OOB management interface is configured for DHCP and to accept the default route from DHCP.
        mgmt_ip: <str>

        # IPv4 subnet used to calculate the OOB management address.
        # Selects offset `mgmt_id - 1 + mgmt_ip_offset` from the first usable address; the result must fit in the usable range.
        # `mgmt_id` defaults to the resolved node `id`. The subnet prefix length is retained.
        # Host bits are ignored. Network and broadcast addresses are excluded except for `/31` and `/32`.
        # An explicit `mgmt_ip` (including `dhcp`) or applicable ACT override takes precedence and requires no management ID.
        # Gateways are not inferred or skipped; addresses are not reserved or checked for collisions.
        # Regenerate facts after changing addressing inputs.
        mgmt_subnet: <str>

        # ID used to calculate IPv4 and IPv6 OOB management addresses from `mgmt_subnet` and `ipv6_mgmt_subnet`.
        # Defaults to the resolved node `id` when unset.
        # Only affects management addressing; the node ID and other addressing calculations are unchanged.
        # Changing the management ID, subnet, or offset can change the calculated address.
        mgmt_id: <int; >=1>

        # Additional IPv4 address offset when calculating the OOB management address from `mgmt_subnet`.
        # The offset counts addresses and is added to the one-based management ID.
        # For example, management ID 1 and offset 10 select 10.64.0.11/24 from 10.64.0.0/24.
        mgmt_ip_offset: <int; >=0; default=0>

        # This key sets the management gateway for the device. It takes precedence over `mgmt_interface_settings.ipv4.gateway`.
        # This setting is ignored when the OOB management interface is configured for DHCP and to accept the default route from DHCP.
        mgmt_gateway: <str>

        # Node management interface IPv6 address with prefix length or 'auto-config'.
        # Set 'auto-config' to use SLAAC to automatically configure the IPv6 address.
        # Static IPv6 management routes are not generated when the OOB management interface is configured for IPv6 autoconfiguration (SLAAC) and to accept the default route from Router Advertisements.
        # In this case, AVD also configures the management interface to accept the default route and honor route preferences from Router Advertisements.
        ipv6_mgmt_ip: <str>

        # IPv6 subnet used to calculate the OOB management address.
        # Selects offset `mgmt_id - 1 + ipv6_mgmt_ip_offset` from the first usable address; the result must fit in the usable range.
        # `mgmt_id` defaults to the resolved node `id`. The subnet prefix length is retained.
        # Host bits are ignored. Subnet-router anycast is excluded except for `/127` and `/128`; the final address is usable.
        # An explicit `ipv6_mgmt_ip`, including `auto-config`, takes precedence and requires no management ID.
        # Gateways are not inferred or skipped; addresses are not reserved or checked for collisions.
        # Regenerate facts after changing addressing inputs.
        ipv6_mgmt_subnet: <str>

        # Additional IPv6 address offset when calculating the OOB management address from `ipv6_mgmt_subnet`.
        # The offset counts addresses and is added to the one-based management ID.
        # For example, management ID 1 and offset 16 select 2001:db8::11/64 from 2001:db8::/64.
        ipv6_mgmt_ip_offset: <int; >=0; default=0>

        # This key sets the ipv6 management gateway for the device. It takes precedence over `mgmt_interface_settings.ipv6.gateway`.
        # This setting is ignored when the OOB management interface is configured for IPv6 autoconfiguration (SLAAC) and to accept the default route from Router Advertisements.
        ipv6_mgmt_gateway: <str>

        # Management Interface Name.
        # Default -> platform_management_interface -> mgmt_interface -> "Management1".
        mgmt_interface: <str>

        # This will generate the "lacp port-id range", "begin" and "end" values based on node "id" and the number of nodes in the "node_group".
        # Unique LACP port-id ranges are recommended for EVPN Multihoming designs.
        lacp_port_id_range:
          enabled: <bool; default=False>

          # Recommended size > = number of ports in the switch.
          size: <int; default=128>

          # Offset is used to avoid overlapping port-id ranges of different switches.
          # Useful when a "connected-endpoint" is connected to switches in different "node_groups".
          offset: <int; default=0>

        # Force configuration of "ip routing" even on L2 devices.
        # Use this to retain behavior of AVD versions below 4.0.0.
        always_configure_ip_routing: <bool; default=False>

        # EOS CLI rendered directly on the root level of the final EOS configuration.
        raw_eos_cli: <str>

        # Custom structured config for the EOS Config schema.
        structured_config: <dict>

        # Use EOS CLI to configure kernel forwarding ECMP programming.
        # For EOS kernel forwarding, ECMP programming can be enabled in two different ways, depending on the EOS version.
        # - For newer EOS versions (starting 4.33.2) use the proper CLI.
        # - For older EOS versions use an agent environment variable. Changing this requires restarting the KernelFib agent.
        kernel_ecmp_cli: <bool; default=True>

        # Set the flow tracker type.
        # Override the `default_flow_tracker_type` set at the `node_type_key` level.
        # `default_flow_tracker_type` default value is `sampled`.
        flow_tracker_type: <str; "sampled" | "hardware">

        # PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.
        # Name of the campus. Used to generate CloudVision device tags with the `generate_cv_tags.campus_fabric` feature.
        campus: <str>

        # PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.
        # Name of the campus pod. Used to generate CloudVision device tags with the `generate_cv_tags.campus_fabric` feature.
        campus_pod: <str>

        # PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.
        # Name of the campus access pod. Used to generate CloudVision device tags with the `generate_cv_tags.campus_fabric` feature.
        campus_access_pod: <str>

        # Device type that CloudVision should use when generating the Topology like "leaf", "spine", "core", "edge" or "member-leaf".
        cv_tags_topology_type: <str>

        # Name of the validation profile to apply to this device.
        # The profile must be defined under `validation_profiles`.
        # Validation profiles define requirements (e.g., hardware and logging) used by the `anta_runner` role during post-deployment validation.
        validation_profile: <str>

        # Name of the AAA settings profile to apply to this device.
        # The profile must be defined under `aaa_settings_profiles`.
        # The selected profile settings will be merged over the general `aaa_settings`.
        aaa_settings_profile: <str; length >=1>

        # Name of the CloudVision settings profile to apply to this device.
        # The profile must be defined under `cv_settings_profiles`.
        # The selected profile settings will be merged over the general `cv_settings`.
        cv_settings_profile: <str; length >=1>

        # Name of the DNS settings profile to apply to this device.
        # The profile must be defined under `dns_settings_profiles`.
        # The selected profile settings will be merged over the general `dns_settings`.
        dns_settings_profile: <str; length >=1>

        # Name of the OOB management interface settings profile to apply to this device.
        # The profile must be defined under `mgmt_interface_settings_profiles`.
        # The selected profile settings will be merged over the general `mgmt_interface_settings`.
        mgmt_interface_settings_profile: <str; length >=1>

        # Name of the NTP settings profile to apply to this device.
        # The profile must be defined under `ntp_settings_profiles`.
        # The selected profile settings will be merged over the general `ntp_settings`.
        ntp_settings_profile: <str; length >=1>
    ```
