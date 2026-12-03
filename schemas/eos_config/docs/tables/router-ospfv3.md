<!--
  ~ Copyright (c) 2026 Arista Networks, Inc.
  ~ Use of this source code is governed by the Apache License 2.0
  ~ that can be found in the LICENSE file.
  -->
=== "Table"

    | Variable | Type | Required | Default | Value Restrictions | Description |
    | -------- | ---- | -------- | ------- | ------------------ | ----------- |
    | [<samp>router_ospfv3</samp>](## "router_ospfv3") | Dictionary |  |  |  | Mutually exclusive with 'ipv6_router_ospf' on EOS.<br>Use only one style across all VRFs and instances. |
    | [<samp>&nbsp;&nbsp;router_id</samp>](## "router_ospfv3.router_id") | String |  |  |  | 32-bit OSPF router ID as an IP address. |
    | [<samp>&nbsp;&nbsp;bfd_default</samp>](## "router_ospfv3.bfd_default") | Boolean |  |  |  | Enable BFD for OSPFv3 on the interface for both address families. An address-family BFD setting suppresses the shared<br>command only when that same address family is enabled (`enabled: true`) under this router OSPFv3 instance. A family<br>BFD command is rendered only when the family is enabled and its BFD setting is true. |
    | [<samp>&nbsp;&nbsp;bfd_adjacency_state_any</samp>](## "router_ospfv3.bfd_adjacency_state_any") | Boolean |  |  |  | Allow BFD sessions to be established in any OSPFv3 adjacency state. If an enabled address family defines<br>this setting, the shared BFD adjacency command is not rendered. A family BFD adjacency command is rendered only when that family setting is true. |
    | [<samp>&nbsp;&nbsp;passive_interface_default</samp>](## "router_ospfv3.passive_interface_default") | Boolean |  |  |  |  |
    | [<samp>&nbsp;&nbsp;auto_cost_reference_bandwidth</samp>](## "router_ospfv3.auto_cost_reference_bandwidth") | Integer |  |  | Min: 1<br>Max: 4294967 | Reference bandwidth in Mbps. |
    | [<samp>&nbsp;&nbsp;lsa</samp>](## "router_ospfv3.lsa") | Dictionary |  |  |  | Configure OSPFv3 LSA limits. An address-family `lsa` setting suppresses the shared `lsa limit` command<br>only when that address family is enabled (`enabled: true`) under this router OSPFv3 instance. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;limit</samp>](## "router_ospfv3.lsa.limit") | Integer | Required |  | Min: 0<br>Max: 100000 | Configure maximum number of LSAs permitted (0 for unlimited). |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;disabled_time</samp>](## "router_ospfv3.lsa.disabled_time") | Integer |  |  | Min: 1<br>Max: 60 | Minutes to shut down the instance. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;incident_count</samp>](## "router_ospfv3.lsa.incident_count") | Dictionary |  |  |  | Configure incident counting when the maximum number of LSAs is reached. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;clear_timeout</samp>](## "router_ospfv3.lsa.incident_count.clear_timeout") | Integer |  |  | Min: 1<br>Max: 60 | Minutes of not increasing the incident count before resetting the incident count. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;limit</samp>](## "router_ospfv3.lsa.incident_count.limit") | Integer |  |  | Min: 1<br>Max: 20 | Limit maximum number of times the maximum number of LSAs can be reached. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;exceed_action_warn</samp>](## "router_ospfv3.lsa.exceed_action_warn") | Boolean |  |  |  | Only give warning message when limit is exceeded. Not rendered when `disabled_time` or `incident_count` is set. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;warning_limit</samp>](## "router_ospfv3.lsa.warning_limit") | Integer |  |  | Min: 25<br>Max: 99 | Percentage of maximum number of LSAs to reach before warning. |
    | [<samp>&nbsp;&nbsp;timers</samp>](## "router_ospfv3.timers") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;spf</samp>](## "router_ospfv3.timers.spf") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;delay</samp>](## "router_ospfv3.timers.spf.delay") | Dictionary | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;initial</samp>](## "router_ospfv3.timers.spf.delay.initial") | Integer | Required |  | Min: 0<br>Max: 65535000 | Initial SPF schedule delay in msecs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;min_hold_time</samp>](## "router_ospfv3.timers.spf.delay.min_hold_time") | Integer | Required |  | Min: 0<br>Max: 65535000 | Min Hold time between two SPFs in msecs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;max_wait_time</samp>](## "router_ospfv3.timers.spf.delay.max_wait_time") | Integer | Required |  | Min: 0<br>Max: 65535000 | Max wait time between two SPFs in msecs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;lsa</samp>](## "router_ospfv3.timers.lsa") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;rx</samp>](## "router_ospfv3.timers.lsa.rx") | Dictionary |  |  |  | Configure OSPFv3 LSA receiving timers. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;min_interval</samp>](## "router_ospfv3.timers.lsa.rx.min_interval") | Integer | Required |  | Min: 0<br>Max: 600000 | Min interval in msecs between accepting the same LSA. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;tx</samp>](## "router_ospfv3.timers.lsa.tx") | Dictionary |  |  |  | Configure OSPFv3 LSA transmission timers. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;delay</samp>](## "router_ospfv3.timers.lsa.tx.delay") | Dictionary | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;initial</samp>](## "router_ospfv3.timers.lsa.tx.delay.initial") | Integer | Required |  | Min: 0<br>Max: 600000 | Delay to generate first occurrence of LSA in msecs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;min</samp>](## "router_ospfv3.timers.lsa.tx.delay.min") | Integer | Required |  | Min: 1<br>Max: 600000 | Min delay between originating the same LSA in msecs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;max</samp>](## "router_ospfv3.timers.lsa.tx.delay.max") | Integer | Required |  | Min: 1<br>Max: 600000 | Maximum delay between originating the same LSA in msecs. |
    | [<samp>&nbsp;&nbsp;graceful_restart</samp>](## "router_ospfv3.graceful_restart") | Dictionary |  |  |  | Graceful restart configuration.<br>This setting is mutually exclusive with the address-family level graceful-restart settings.<br>If both are provided, the address-family level settings take precedence. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "router_ospfv3.graceful_restart.enabled") | Boolean | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;grace_period</samp>](## "router_ospfv3.graceful_restart.grace_period") | Integer |  |  | Min: 1<br>Max: 1800 | Specify maximum time in seconds to wait for graceful-restart to complete. |
    | [<samp>&nbsp;&nbsp;graceful_restart_helper</samp>](## "router_ospfv3.graceful_restart_helper") | Boolean |  |  |  | Enable or disable graceful-restart helper at the router level.<br>This setting is mutually exclusive with the address-family level graceful-restart helper settings.<br>If both are provided, the enabled address-family level setting takes precedence. |
    | [<samp>&nbsp;&nbsp;address_family_ipv4</samp>](## "router_ospfv3.address_family_ipv4") | Dictionary |  |  |  | Address family IPv4 configuration.<br>Common configurations defined at the router-level and address-family level are mutually exclusive.<br>If both are provided, the address-family level configuration takes precedence. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "router_ospfv3.address_family_ipv4.enabled") | Boolean | Required |  |  | Activate the address family. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;router_id</samp>](## "router_ospfv3.address_family_ipv4.router_id") | String |  |  |  | 32-bit OSPF router ID as an IP address. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;bfd_default</samp>](## "router_ospfv3.address_family_ipv4.bfd_default") | Boolean |  |  |  | Enable BFD for this OSPFv3 address family. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;bfd_adjacency_state_any</samp>](## "router_ospfv3.address_family_ipv4.bfd_adjacency_state_any") | Boolean |  |  |  | Allow BFD sessions to be established in any OSPFv3 adjacency state for this address family. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;passive_interface_default</samp>](## "router_ospfv3.address_family_ipv4.passive_interface_default") | Boolean |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;auto_cost_reference_bandwidth</samp>](## "router_ospfv3.address_family_ipv4.auto_cost_reference_bandwidth") | Integer |  |  | Min: 1<br>Max: 4294967 | Reference bandwidth in Mbps. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;lsa</samp>](## "router_ospfv3.address_family_ipv4.lsa") | Dictionary |  |  |  | Configure OSPFv3 LSA limits for this address family. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;limit</samp>](## "router_ospfv3.address_family_ipv4.lsa.limit") | Integer | Required |  | Min: 0<br>Max: 100000 | Configure maximum number of LSAs permitted (0 for unlimited). |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;disabled_time</samp>](## "router_ospfv3.address_family_ipv4.lsa.disabled_time") | Integer |  |  | Min: 1<br>Max: 60 | Minutes to shut down the instance. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;incident_count</samp>](## "router_ospfv3.address_family_ipv4.lsa.incident_count") | Dictionary |  |  |  | Configure incident counting when the maximum number of LSAs is reached. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;clear_timeout</samp>](## "router_ospfv3.address_family_ipv4.lsa.incident_count.clear_timeout") | Integer |  |  | Min: 1<br>Max: 60 | Minutes of not increasing the incident count before resetting the incident count. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;limit</samp>](## "router_ospfv3.address_family_ipv4.lsa.incident_count.limit") | Integer |  |  | Min: 1<br>Max: 20 | Limit maximum number of times the maximum number of LSAs can be reached. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;exceed_action_warn</samp>](## "router_ospfv3.address_family_ipv4.lsa.exceed_action_warn") | Boolean |  |  |  | Only give warning message when limit is exceeded. Not rendered when `disabled_time` or `incident_count` is set. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;warning_limit</samp>](## "router_ospfv3.address_family_ipv4.lsa.warning_limit") | Integer |  |  | Min: 25<br>Max: 99 | Percentage of maximum number of LSAs to reach before warning. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;timers</samp>](## "router_ospfv3.address_family_ipv4.timers") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;spf</samp>](## "router_ospfv3.address_family_ipv4.timers.spf") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;delay</samp>](## "router_ospfv3.address_family_ipv4.timers.spf.delay") | Dictionary | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;initial</samp>](## "router_ospfv3.address_family_ipv4.timers.spf.delay.initial") | Integer | Required |  | Min: 0<br>Max: 65535000 | Initial SPF schedule delay in msecs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;min_hold_time</samp>](## "router_ospfv3.address_family_ipv4.timers.spf.delay.min_hold_time") | Integer | Required |  | Min: 0<br>Max: 65535000 | Min Hold time between two SPFs in msecs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;max_wait_time</samp>](## "router_ospfv3.address_family_ipv4.timers.spf.delay.max_wait_time") | Integer | Required |  | Min: 0<br>Max: 65535000 | Max wait time between two SPFs in msecs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;lsa</samp>](## "router_ospfv3.address_family_ipv4.timers.lsa") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;rx</samp>](## "router_ospfv3.address_family_ipv4.timers.lsa.rx") | Dictionary |  |  |  | Configure OSPFv3 LSA receiving timers. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;min_interval</samp>](## "router_ospfv3.address_family_ipv4.timers.lsa.rx.min_interval") | Integer | Required |  | Min: 0<br>Max: 600000 | Min interval in msecs between accepting the same LSA. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;tx</samp>](## "router_ospfv3.address_family_ipv4.timers.lsa.tx") | Dictionary |  |  |  | Configure OSPFv3 LSA transmission timers. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;delay</samp>](## "router_ospfv3.address_family_ipv4.timers.lsa.tx.delay") | Dictionary | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;initial</samp>](## "router_ospfv3.address_family_ipv4.timers.lsa.tx.delay.initial") | Integer | Required |  | Min: 0<br>Max: 600000 | Delay to generate first occurrence of LSA in msecs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;min</samp>](## "router_ospfv3.address_family_ipv4.timers.lsa.tx.delay.min") | Integer | Required |  | Min: 1<br>Max: 600000 | Min delay between originating the same LSA in msecs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;max</samp>](## "router_ospfv3.address_family_ipv4.timers.lsa.tx.delay.max") | Integer | Required |  | Min: 1<br>Max: 600000 | Maximum delay between originating the same LSA in msecs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;graceful_restart</samp>](## "router_ospfv3.address_family_ipv4.graceful_restart") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "router_ospfv3.address_family_ipv4.graceful_restart.enabled") | Boolean | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;grace_period</samp>](## "router_ospfv3.address_family_ipv4.graceful_restart.grace_period") | Integer |  |  | Min: 1<br>Max: 1800 | Specify maximum time in seconds to wait for graceful-restart to complete. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;graceful_restart_helper</samp>](## "router_ospfv3.address_family_ipv4.graceful_restart_helper") | Boolean |  |  |  | Enable or disable graceful-restart helper for this OSPFv3 address family.<br>If the router-level setting is also provided, this setting takes precedence when the address family is enabled. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;redistribute</samp>](## "router_ospfv3.address_family_ipv4.redistribute") | Dictionary |  |  |  | Redistribute routes into OSPFv3. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;bgp</samp>](## "router_ospfv3.address_family_ipv4.redistribute.bgp") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "router_ospfv3.address_family_ipv4.redistribute.bgp.enabled") | Boolean | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;route_map</samp>](## "router_ospfv3.address_family_ipv4.redistribute.bgp.route_map") | String |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;include_leaked</samp>](## "router_ospfv3.address_family_ipv4.redistribute.bgp.include_leaked") | Boolean |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;connected</samp>](## "router_ospfv3.address_family_ipv4.redistribute.connected") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "router_ospfv3.address_family_ipv4.redistribute.connected.enabled") | Boolean | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;route_map</samp>](## "router_ospfv3.address_family_ipv4.redistribute.connected.route_map") | String |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;include_leaked</samp>](## "router_ospfv3.address_family_ipv4.redistribute.connected.include_leaked") | Boolean |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;static</samp>](## "router_ospfv3.address_family_ipv4.redistribute.static") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "router_ospfv3.address_family_ipv4.redistribute.static.enabled") | Boolean | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;route_map</samp>](## "router_ospfv3.address_family_ipv4.redistribute.static.route_map") | String |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;include_leaked</samp>](## "router_ospfv3.address_family_ipv4.redistribute.static.include_leaked") | Boolean |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;isis</samp>](## "router_ospfv3.address_family_ipv4.redistribute.isis") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "router_ospfv3.address_family_ipv4.redistribute.isis.enabled") | Boolean | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;level</samp>](## "router_ospfv3.address_family_ipv4.redistribute.isis.level") | String |  |  | Valid Values:<br>- <code>level-1</code><br>- <code>level-2</code><br>- <code>level-1-2</code> |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;route_map</samp>](## "router_ospfv3.address_family_ipv4.redistribute.isis.route_map") | String |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;include_leaked</samp>](## "router_ospfv3.address_family_ipv4.redistribute.isis.include_leaked") | Boolean |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ospfv3</samp>](## "router_ospfv3.address_family_ipv4.redistribute.ospfv3") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;leaked</samp>](## "router_ospfv3.address_family_ipv4.redistribute.ospfv3.leaked") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "router_ospfv3.address_family_ipv4.redistribute.ospfv3.leaked.enabled") | Boolean | Required |  |  | Redistribute OSPFv3 leaked routes. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;match_internal</samp>](## "router_ospfv3.address_family_ipv4.redistribute.ospfv3.leaked.match_internal") | Boolean |  |  |  | Redistribute internal OSPFv3 leaked routes. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;route_map</samp>](## "router_ospfv3.address_family_ipv4.redistribute.ospfv3.leaked.route_map") | String |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;leaked_match_external</samp>](## "router_ospfv3.address_family_ipv4.redistribute.ospfv3.leaked_match_external") | Dictionary |  |  |  | Redistribute external OSPFv3 leaked routes. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "router_ospfv3.address_family_ipv4.redistribute.ospfv3.leaked_match_external.enabled") | Boolean | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;route_map</samp>](## "router_ospfv3.address_family_ipv4.redistribute.ospfv3.leaked_match_external.route_map") | String |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;leaked_match_nssa_external</samp>](## "router_ospfv3.address_family_ipv4.redistribute.ospfv3.leaked_match_nssa_external") | Dictionary |  |  |  | Redistribute NSSA external OSPFv3 leaked routes. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "router_ospfv3.address_family_ipv4.redistribute.ospfv3.leaked_match_nssa_external.enabled") | Boolean | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;route_map</samp>](## "router_ospfv3.address_family_ipv4.redistribute.ospfv3.leaked_match_nssa_external.route_map") | String |  |  |  |  |
    | [<samp>&nbsp;&nbsp;address_family_ipv6</samp>](## "router_ospfv3.address_family_ipv6") | Dictionary |  |  |  | Address family IPv6 configuration.<br>Common configurations defined at the router-level and address-family level are mutually exclusive.<br>If both are provided, the address-family level configuration takes precedence. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;redistribute</samp>](## "router_ospfv3.address_family_ipv6.redistribute") | Dictionary |  |  |  | Redistribute routes into OSPFv3. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;dhcp</samp>](## "router_ospfv3.address_family_ipv6.redistribute.dhcp") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "router_ospfv3.address_family_ipv6.redistribute.dhcp.enabled") | Boolean | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;route_map</samp>](## "router_ospfv3.address_family_ipv6.redistribute.dhcp.route_map") | String |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;bgp</samp>](## "router_ospfv3.address_family_ipv6.redistribute.bgp") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "router_ospfv3.address_family_ipv6.redistribute.bgp.enabled") | Boolean | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;route_map</samp>](## "router_ospfv3.address_family_ipv6.redistribute.bgp.route_map") | String |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;include_leaked</samp>](## "router_ospfv3.address_family_ipv6.redistribute.bgp.include_leaked") | Boolean |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;connected</samp>](## "router_ospfv3.address_family_ipv6.redistribute.connected") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "router_ospfv3.address_family_ipv6.redistribute.connected.enabled") | Boolean | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;route_map</samp>](## "router_ospfv3.address_family_ipv6.redistribute.connected.route_map") | String |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;include_leaked</samp>](## "router_ospfv3.address_family_ipv6.redistribute.connected.include_leaked") | Boolean |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;static</samp>](## "router_ospfv3.address_family_ipv6.redistribute.static") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "router_ospfv3.address_family_ipv6.redistribute.static.enabled") | Boolean | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;route_map</samp>](## "router_ospfv3.address_family_ipv6.redistribute.static.route_map") | String |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;include_leaked</samp>](## "router_ospfv3.address_family_ipv6.redistribute.static.include_leaked") | Boolean |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;isis</samp>](## "router_ospfv3.address_family_ipv6.redistribute.isis") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "router_ospfv3.address_family_ipv6.redistribute.isis.enabled") | Boolean | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;level</samp>](## "router_ospfv3.address_family_ipv6.redistribute.isis.level") | String |  |  | Valid Values:<br>- <code>level-1</code><br>- <code>level-2</code><br>- <code>level-1-2</code> |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;route_map</samp>](## "router_ospfv3.address_family_ipv6.redistribute.isis.route_map") | String |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;include_leaked</samp>](## "router_ospfv3.address_family_ipv6.redistribute.isis.include_leaked") | Boolean |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ospfv3</samp>](## "router_ospfv3.address_family_ipv6.redistribute.ospfv3") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;leaked</samp>](## "router_ospfv3.address_family_ipv6.redistribute.ospfv3.leaked") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "router_ospfv3.address_family_ipv6.redistribute.ospfv3.leaked.enabled") | Boolean | Required |  |  | Redistribute OSPFv3 leaked routes. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;match_internal</samp>](## "router_ospfv3.address_family_ipv6.redistribute.ospfv3.leaked.match_internal") | Boolean |  |  |  | Redistribute internal OSPFv3 leaked routes. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;route_map</samp>](## "router_ospfv3.address_family_ipv6.redistribute.ospfv3.leaked.route_map") | String |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;leaked_match_external</samp>](## "router_ospfv3.address_family_ipv6.redistribute.ospfv3.leaked_match_external") | Dictionary |  |  |  | Redistribute external OSPFv3 leaked routes. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "router_ospfv3.address_family_ipv6.redistribute.ospfv3.leaked_match_external.enabled") | Boolean | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;route_map</samp>](## "router_ospfv3.address_family_ipv6.redistribute.ospfv3.leaked_match_external.route_map") | String |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;leaked_match_nssa_external</samp>](## "router_ospfv3.address_family_ipv6.redistribute.ospfv3.leaked_match_nssa_external") | Dictionary |  |  |  | Redistribute NSSA external OSPFv3 leaked routes. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "router_ospfv3.address_family_ipv6.redistribute.ospfv3.leaked_match_nssa_external.enabled") | Boolean | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;route_map</samp>](## "router_ospfv3.address_family_ipv6.redistribute.ospfv3.leaked_match_nssa_external.route_map") | String |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "router_ospfv3.address_family_ipv6.enabled") | Boolean | Required |  |  | Activate the address family. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;router_id</samp>](## "router_ospfv3.address_family_ipv6.router_id") | String |  |  |  | 32-bit OSPF router ID as an IP address. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;bfd_default</samp>](## "router_ospfv3.address_family_ipv6.bfd_default") | Boolean |  |  |  | Enable BFD for this OSPFv3 address family. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;bfd_adjacency_state_any</samp>](## "router_ospfv3.address_family_ipv6.bfd_adjacency_state_any") | Boolean |  |  |  | Allow BFD sessions to be established in any OSPFv3 adjacency state for this address family. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;passive_interface_default</samp>](## "router_ospfv3.address_family_ipv6.passive_interface_default") | Boolean |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;auto_cost_reference_bandwidth</samp>](## "router_ospfv3.address_family_ipv6.auto_cost_reference_bandwidth") | Integer |  |  | Min: 1<br>Max: 4294967 | Reference bandwidth in Mbps. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;lsa</samp>](## "router_ospfv3.address_family_ipv6.lsa") | Dictionary |  |  |  | Configure OSPFv3 LSA limits for this address family. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;limit</samp>](## "router_ospfv3.address_family_ipv6.lsa.limit") | Integer | Required |  | Min: 0<br>Max: 100000 | Configure maximum number of LSAs permitted (0 for unlimited). |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;disabled_time</samp>](## "router_ospfv3.address_family_ipv6.lsa.disabled_time") | Integer |  |  | Min: 1<br>Max: 60 | Minutes to shut down the instance. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;incident_count</samp>](## "router_ospfv3.address_family_ipv6.lsa.incident_count") | Dictionary |  |  |  | Configure incident counting when the maximum number of LSAs is reached. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;clear_timeout</samp>](## "router_ospfv3.address_family_ipv6.lsa.incident_count.clear_timeout") | Integer |  |  | Min: 1<br>Max: 60 | Minutes of not increasing the incident count before resetting the incident count. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;limit</samp>](## "router_ospfv3.address_family_ipv6.lsa.incident_count.limit") | Integer |  |  | Min: 1<br>Max: 20 | Limit maximum number of times the maximum number of LSAs can be reached. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;exceed_action_warn</samp>](## "router_ospfv3.address_family_ipv6.lsa.exceed_action_warn") | Boolean |  |  |  | Only give warning message when limit is exceeded. Not rendered when `disabled_time` or `incident_count` is set. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;warning_limit</samp>](## "router_ospfv3.address_family_ipv6.lsa.warning_limit") | Integer |  |  | Min: 25<br>Max: 99 | Percentage of maximum number of LSAs to reach before warning. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;timers</samp>](## "router_ospfv3.address_family_ipv6.timers") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;spf</samp>](## "router_ospfv3.address_family_ipv6.timers.spf") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;delay</samp>](## "router_ospfv3.address_family_ipv6.timers.spf.delay") | Dictionary | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;initial</samp>](## "router_ospfv3.address_family_ipv6.timers.spf.delay.initial") | Integer | Required |  | Min: 0<br>Max: 65535000 | Initial SPF schedule delay in msecs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;min_hold_time</samp>](## "router_ospfv3.address_family_ipv6.timers.spf.delay.min_hold_time") | Integer | Required |  | Min: 0<br>Max: 65535000 | Min Hold time between two SPFs in msecs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;max_wait_time</samp>](## "router_ospfv3.address_family_ipv6.timers.spf.delay.max_wait_time") | Integer | Required |  | Min: 0<br>Max: 65535000 | Max wait time between two SPFs in msecs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;lsa</samp>](## "router_ospfv3.address_family_ipv6.timers.lsa") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;rx</samp>](## "router_ospfv3.address_family_ipv6.timers.lsa.rx") | Dictionary |  |  |  | Configure OSPFv3 LSA receiving timers. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;min_interval</samp>](## "router_ospfv3.address_family_ipv6.timers.lsa.rx.min_interval") | Integer | Required |  | Min: 0<br>Max: 600000 | Min interval in msecs between accepting the same LSA. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;tx</samp>](## "router_ospfv3.address_family_ipv6.timers.lsa.tx") | Dictionary |  |  |  | Configure OSPFv3 LSA transmission timers. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;delay</samp>](## "router_ospfv3.address_family_ipv6.timers.lsa.tx.delay") | Dictionary | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;initial</samp>](## "router_ospfv3.address_family_ipv6.timers.lsa.tx.delay.initial") | Integer | Required |  | Min: 0<br>Max: 600000 | Delay to generate first occurrence of LSA in msecs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;min</samp>](## "router_ospfv3.address_family_ipv6.timers.lsa.tx.delay.min") | Integer | Required |  | Min: 1<br>Max: 600000 | Min delay between originating the same LSA in msecs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;max</samp>](## "router_ospfv3.address_family_ipv6.timers.lsa.tx.delay.max") | Integer | Required |  | Min: 1<br>Max: 600000 | Maximum delay between originating the same LSA in msecs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;graceful_restart</samp>](## "router_ospfv3.address_family_ipv6.graceful_restart") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "router_ospfv3.address_family_ipv6.graceful_restart.enabled") | Boolean | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;grace_period</samp>](## "router_ospfv3.address_family_ipv6.graceful_restart.grace_period") | Integer |  |  | Min: 1<br>Max: 1800 | Specify maximum time in seconds to wait for graceful-restart to complete. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;graceful_restart_helper</samp>](## "router_ospfv3.address_family_ipv6.graceful_restart_helper") | Boolean |  |  |  | Enable or disable graceful-restart helper for this OSPFv3 address family.<br>If the router-level setting is also provided, this setting takes precedence when the address family is enabled. |
    | [<samp>&nbsp;&nbsp;vrfs</samp>](## "router_ospfv3.vrfs") | List, items: Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;-&nbsp;name</samp>](## "router_ospfv3.vrfs.[].name") | String | Required, Unique |  | Pattern: `(?!default$).+` | VRF name.<br>VRF 'default' must be configured directly under 'router_ospfv3'. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;router_id</samp>](## "router_ospfv3.vrfs.[].router_id") | String |  |  |  | 32-bit OSPF router ID as an IP address. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;bfd_default</samp>](## "router_ospfv3.vrfs.[].bfd_default") | Boolean |  |  |  | Enable BFD for OSPFv3 on the interface for both address families in this VRF. An address-family BFD setting suppresses<br>the shared command only when that same address family is enabled (`enabled: true`) in this VRF. A family BFD command<br>is rendered only when the family is enabled and its BFD setting is true. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;bfd_adjacency_state_any</samp>](## "router_ospfv3.vrfs.[].bfd_adjacency_state_any") | Boolean |  |  |  | Allow BFD sessions to be established in any OSPFv3 adjacency state in this VRF. If an enabled address family defines<br>this setting, the shared BFD adjacency command is not rendered. A family BFD adjacency command is rendered only when that family setting is true. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;passive_interface_default</samp>](## "router_ospfv3.vrfs.[].passive_interface_default") | Boolean |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;auto_cost_reference_bandwidth</samp>](## "router_ospfv3.vrfs.[].auto_cost_reference_bandwidth") | Integer |  |  | Min: 1<br>Max: 4294967 | Reference bandwidth in Mbps. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;lsa</samp>](## "router_ospfv3.vrfs.[].lsa") | Dictionary |  |  |  | Configure OSPFv3 LSA limits in this VRF. An address-family `lsa` setting suppresses the shared `lsa limit` command<br>only when that address family is enabled (`enabled: true`) in this VRF. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;limit</samp>](## "router_ospfv3.vrfs.[].lsa.limit") | Integer | Required |  | Min: 0<br>Max: 100000 | Configure maximum number of LSAs permitted (0 for unlimited). |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;disabled_time</samp>](## "router_ospfv3.vrfs.[].lsa.disabled_time") | Integer |  |  | Min: 1<br>Max: 60 | Minutes to shut down the instance. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;incident_count</samp>](## "router_ospfv3.vrfs.[].lsa.incident_count") | Dictionary |  |  |  | Configure incident counting when the maximum number of LSAs is reached. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;clear_timeout</samp>](## "router_ospfv3.vrfs.[].lsa.incident_count.clear_timeout") | Integer |  |  | Min: 1<br>Max: 60 | Minutes of not increasing the incident count before resetting the incident count. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;limit</samp>](## "router_ospfv3.vrfs.[].lsa.incident_count.limit") | Integer |  |  | Min: 1<br>Max: 20 | Limit maximum number of times the maximum number of LSAs can be reached. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;exceed_action_warn</samp>](## "router_ospfv3.vrfs.[].lsa.exceed_action_warn") | Boolean |  |  |  | Only give warning message when limit is exceeded. Not rendered when `disabled_time` or `incident_count` is set. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;warning_limit</samp>](## "router_ospfv3.vrfs.[].lsa.warning_limit") | Integer |  |  | Min: 25<br>Max: 99 | Percentage of maximum number of LSAs to reach before warning. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;timers</samp>](## "router_ospfv3.vrfs.[].timers") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;spf</samp>](## "router_ospfv3.vrfs.[].timers.spf") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;delay</samp>](## "router_ospfv3.vrfs.[].timers.spf.delay") | Dictionary | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;initial</samp>](## "router_ospfv3.vrfs.[].timers.spf.delay.initial") | Integer | Required |  | Min: 0<br>Max: 65535000 | Initial SPF schedule delay in msecs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;min_hold_time</samp>](## "router_ospfv3.vrfs.[].timers.spf.delay.min_hold_time") | Integer | Required |  | Min: 0<br>Max: 65535000 | Min Hold time between two SPFs in msecs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;max_wait_time</samp>](## "router_ospfv3.vrfs.[].timers.spf.delay.max_wait_time") | Integer | Required |  | Min: 0<br>Max: 65535000 | Max wait time between two SPFs in msecs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;lsa</samp>](## "router_ospfv3.vrfs.[].timers.lsa") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;rx</samp>](## "router_ospfv3.vrfs.[].timers.lsa.rx") | Dictionary |  |  |  | Configure OSPFv3 LSA receiving timers. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;min_interval</samp>](## "router_ospfv3.vrfs.[].timers.lsa.rx.min_interval") | Integer | Required |  | Min: 0<br>Max: 600000 | Min interval in msecs between accepting the same LSA. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;tx</samp>](## "router_ospfv3.vrfs.[].timers.lsa.tx") | Dictionary |  |  |  | Configure OSPFv3 LSA transmission timers. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;delay</samp>](## "router_ospfv3.vrfs.[].timers.lsa.tx.delay") | Dictionary | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;initial</samp>](## "router_ospfv3.vrfs.[].timers.lsa.tx.delay.initial") | Integer | Required |  | Min: 0<br>Max: 600000 | Delay to generate first occurrence of LSA in msecs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;min</samp>](## "router_ospfv3.vrfs.[].timers.lsa.tx.delay.min") | Integer | Required |  | Min: 1<br>Max: 600000 | Min delay between originating the same LSA in msecs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;max</samp>](## "router_ospfv3.vrfs.[].timers.lsa.tx.delay.max") | Integer | Required |  | Min: 1<br>Max: 600000 | Maximum delay between originating the same LSA in msecs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;graceful_restart</samp>](## "router_ospfv3.vrfs.[].graceful_restart") | Dictionary |  |  |  | Graceful restart configuration.<br>This setting is mutually exclusive with the address-family level graceful-restart settings.<br>If both are provided, the address-family level settings take precedence. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "router_ospfv3.vrfs.[].graceful_restart.enabled") | Boolean | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;grace_period</samp>](## "router_ospfv3.vrfs.[].graceful_restart.grace_period") | Integer |  |  | Min: 1<br>Max: 1800 | Specify maximum time in seconds to wait for graceful-restart to complete. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;graceful_restart_helper</samp>](## "router_ospfv3.vrfs.[].graceful_restart_helper") | Boolean |  |  |  | Enable or disable graceful-restart helper at the router level for this VRF.<br>This setting is mutually exclusive with the address-family level graceful-restart helper settings.<br>If both are provided, the enabled address-family level setting takes precedence. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;address_family_ipv4</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4") | Dictionary |  |  |  | Address family IPv4 configuration.<br>Common configurations defined at the router-level and address-family level are mutually exclusive.<br>If both are provided, the address-family level configuration takes precedence. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.enabled") | Boolean | Required |  |  | Activate the address family. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;router_id</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.router_id") | String |  |  |  | 32-bit OSPF router ID as an IP address. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;bfd_default</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.bfd_default") | Boolean |  |  |  | Enable BFD for this OSPFv3 address family. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;bfd_adjacency_state_any</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.bfd_adjacency_state_any") | Boolean |  |  |  | Allow BFD sessions to be established in any OSPFv3 adjacency state for this address family. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;passive_interface_default</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.passive_interface_default") | Boolean |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;auto_cost_reference_bandwidth</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.auto_cost_reference_bandwidth") | Integer |  |  | Min: 1<br>Max: 4294967 | Reference bandwidth in Mbps. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;lsa</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.lsa") | Dictionary |  |  |  | Configure OSPFv3 LSA limits for this address family. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;limit</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.lsa.limit") | Integer | Required |  | Min: 0<br>Max: 100000 | Configure maximum number of LSAs permitted (0 for unlimited). |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;disabled_time</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.lsa.disabled_time") | Integer |  |  | Min: 1<br>Max: 60 | Minutes to shut down the instance. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;incident_count</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.lsa.incident_count") | Dictionary |  |  |  | Configure incident counting when the maximum number of LSAs is reached. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;clear_timeout</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.lsa.incident_count.clear_timeout") | Integer |  |  | Min: 1<br>Max: 60 | Minutes of not increasing the incident count before resetting the incident count. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;limit</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.lsa.incident_count.limit") | Integer |  |  | Min: 1<br>Max: 20 | Limit maximum number of times the maximum number of LSAs can be reached. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;exceed_action_warn</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.lsa.exceed_action_warn") | Boolean |  |  |  | Only give warning message when limit is exceeded. Not rendered when `disabled_time` or `incident_count` is set. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;warning_limit</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.lsa.warning_limit") | Integer |  |  | Min: 25<br>Max: 99 | Percentage of maximum number of LSAs to reach before warning. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;timers</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.timers") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;spf</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.timers.spf") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;delay</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.timers.spf.delay") | Dictionary | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;initial</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.timers.spf.delay.initial") | Integer | Required |  | Min: 0<br>Max: 65535000 | Initial SPF schedule delay in msecs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;min_hold_time</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.timers.spf.delay.min_hold_time") | Integer | Required |  | Min: 0<br>Max: 65535000 | Min Hold time between two SPFs in msecs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;max_wait_time</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.timers.spf.delay.max_wait_time") | Integer | Required |  | Min: 0<br>Max: 65535000 | Max wait time between two SPFs in msecs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;lsa</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.timers.lsa") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;rx</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.timers.lsa.rx") | Dictionary |  |  |  | Configure OSPFv3 LSA receiving timers. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;min_interval</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.timers.lsa.rx.min_interval") | Integer | Required |  | Min: 0<br>Max: 600000 | Min interval in msecs between accepting the same LSA. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;tx</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.timers.lsa.tx") | Dictionary |  |  |  | Configure OSPFv3 LSA transmission timers. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;delay</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.timers.lsa.tx.delay") | Dictionary | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;initial</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.timers.lsa.tx.delay.initial") | Integer | Required |  | Min: 0<br>Max: 600000 | Delay to generate first occurrence of LSA in msecs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;min</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.timers.lsa.tx.delay.min") | Integer | Required |  | Min: 1<br>Max: 600000 | Min delay between originating the same LSA in msecs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;max</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.timers.lsa.tx.delay.max") | Integer | Required |  | Min: 1<br>Max: 600000 | Maximum delay between originating the same LSA in msecs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;graceful_restart</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.graceful_restart") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.graceful_restart.enabled") | Boolean | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;grace_period</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.graceful_restart.grace_period") | Integer |  |  | Min: 1<br>Max: 1800 | Specify maximum time in seconds to wait for graceful-restart to complete. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;graceful_restart_helper</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.graceful_restart_helper") | Boolean |  |  |  | Enable or disable graceful-restart helper for this OSPFv3 address family.<br>If the router-level setting is also provided, this setting takes precedence when the address family is enabled. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;redistribute</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.redistribute") | Dictionary |  |  |  | Redistribute routes into OSPFv3. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;bgp</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.redistribute.bgp") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.redistribute.bgp.enabled") | Boolean | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;route_map</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.redistribute.bgp.route_map") | String |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;include_leaked</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.redistribute.bgp.include_leaked") | Boolean |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;connected</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.redistribute.connected") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.redistribute.connected.enabled") | Boolean | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;route_map</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.redistribute.connected.route_map") | String |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;include_leaked</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.redistribute.connected.include_leaked") | Boolean |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;static</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.redistribute.static") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.redistribute.static.enabled") | Boolean | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;route_map</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.redistribute.static.route_map") | String |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;include_leaked</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.redistribute.static.include_leaked") | Boolean |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;isis</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.redistribute.isis") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.redistribute.isis.enabled") | Boolean | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;level</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.redistribute.isis.level") | String |  |  | Valid Values:<br>- <code>level-1</code><br>- <code>level-2</code><br>- <code>level-1-2</code> |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;route_map</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.redistribute.isis.route_map") | String |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;include_leaked</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.redistribute.isis.include_leaked") | Boolean |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ospfv3</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.redistribute.ospfv3") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;leaked</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.redistribute.ospfv3.leaked") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.redistribute.ospfv3.leaked.enabled") | Boolean | Required |  |  | Redistribute OSPFv3 leaked routes. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;match_internal</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.redistribute.ospfv3.leaked.match_internal") | Boolean |  |  |  | Redistribute internal OSPFv3 leaked routes. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;route_map</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.redistribute.ospfv3.leaked.route_map") | String |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;leaked_match_external</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.redistribute.ospfv3.leaked_match_external") | Dictionary |  |  |  | Redistribute external OSPFv3 leaked routes. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.redistribute.ospfv3.leaked_match_external.enabled") | Boolean | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;route_map</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.redistribute.ospfv3.leaked_match_external.route_map") | String |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;leaked_match_nssa_external</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.redistribute.ospfv3.leaked_match_nssa_external") | Dictionary |  |  |  | Redistribute NSSA external OSPFv3 leaked routes. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.redistribute.ospfv3.leaked_match_nssa_external.enabled") | Boolean | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;route_map</samp>](## "router_ospfv3.vrfs.[].address_family_ipv4.redistribute.ospfv3.leaked_match_nssa_external.route_map") | String |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;address_family_ipv6</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6") | Dictionary |  |  |  | Address family IPv6 configuration.<br>Common configurations defined at the router-level and address-family level are mutually exclusive.<br>If both are provided, the address-family level configuration takes precedence. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;redistribute</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.redistribute") | Dictionary |  |  |  | Redistribute routes into OSPFv3. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;dhcp</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.redistribute.dhcp") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.redistribute.dhcp.enabled") | Boolean | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;route_map</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.redistribute.dhcp.route_map") | String |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;bgp</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.redistribute.bgp") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.redistribute.bgp.enabled") | Boolean | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;route_map</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.redistribute.bgp.route_map") | String |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;include_leaked</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.redistribute.bgp.include_leaked") | Boolean |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;connected</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.redistribute.connected") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.redistribute.connected.enabled") | Boolean | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;route_map</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.redistribute.connected.route_map") | String |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;include_leaked</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.redistribute.connected.include_leaked") | Boolean |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;static</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.redistribute.static") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.redistribute.static.enabled") | Boolean | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;route_map</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.redistribute.static.route_map") | String |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;include_leaked</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.redistribute.static.include_leaked") | Boolean |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;isis</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.redistribute.isis") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.redistribute.isis.enabled") | Boolean | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;level</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.redistribute.isis.level") | String |  |  | Valid Values:<br>- <code>level-1</code><br>- <code>level-2</code><br>- <code>level-1-2</code> |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;route_map</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.redistribute.isis.route_map") | String |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;include_leaked</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.redistribute.isis.include_leaked") | Boolean |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ospfv3</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.redistribute.ospfv3") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;leaked</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.redistribute.ospfv3.leaked") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.redistribute.ospfv3.leaked.enabled") | Boolean | Required |  |  | Redistribute OSPFv3 leaked routes. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;match_internal</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.redistribute.ospfv3.leaked.match_internal") | Boolean |  |  |  | Redistribute internal OSPFv3 leaked routes. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;route_map</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.redistribute.ospfv3.leaked.route_map") | String |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;leaked_match_external</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.redistribute.ospfv3.leaked_match_external") | Dictionary |  |  |  | Redistribute external OSPFv3 leaked routes. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.redistribute.ospfv3.leaked_match_external.enabled") | Boolean | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;route_map</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.redistribute.ospfv3.leaked_match_external.route_map") | String |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;leaked_match_nssa_external</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.redistribute.ospfv3.leaked_match_nssa_external") | Dictionary |  |  |  | Redistribute NSSA external OSPFv3 leaked routes. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.redistribute.ospfv3.leaked_match_nssa_external.enabled") | Boolean | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;route_map</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.redistribute.ospfv3.leaked_match_nssa_external.route_map") | String |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.enabled") | Boolean | Required |  |  | Activate the address family. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;router_id</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.router_id") | String |  |  |  | 32-bit OSPF router ID as an IP address. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;bfd_default</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.bfd_default") | Boolean |  |  |  | Enable BFD for this OSPFv3 address family. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;bfd_adjacency_state_any</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.bfd_adjacency_state_any") | Boolean |  |  |  | Allow BFD sessions to be established in any OSPFv3 adjacency state for this address family. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;passive_interface_default</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.passive_interface_default") | Boolean |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;auto_cost_reference_bandwidth</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.auto_cost_reference_bandwidth") | Integer |  |  | Min: 1<br>Max: 4294967 | Reference bandwidth in Mbps. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;lsa</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.lsa") | Dictionary |  |  |  | Configure OSPFv3 LSA limits for this address family. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;limit</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.lsa.limit") | Integer | Required |  | Min: 0<br>Max: 100000 | Configure maximum number of LSAs permitted (0 for unlimited). |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;disabled_time</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.lsa.disabled_time") | Integer |  |  | Min: 1<br>Max: 60 | Minutes to shut down the instance. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;incident_count</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.lsa.incident_count") | Dictionary |  |  |  | Configure incident counting when the maximum number of LSAs is reached. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;clear_timeout</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.lsa.incident_count.clear_timeout") | Integer |  |  | Min: 1<br>Max: 60 | Minutes of not increasing the incident count before resetting the incident count. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;limit</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.lsa.incident_count.limit") | Integer |  |  | Min: 1<br>Max: 20 | Limit maximum number of times the maximum number of LSAs can be reached. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;exceed_action_warn</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.lsa.exceed_action_warn") | Boolean |  |  |  | Only give warning message when limit is exceeded. Not rendered when `disabled_time` or `incident_count` is set. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;warning_limit</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.lsa.warning_limit") | Integer |  |  | Min: 25<br>Max: 99 | Percentage of maximum number of LSAs to reach before warning. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;timers</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.timers") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;spf</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.timers.spf") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;delay</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.timers.spf.delay") | Dictionary | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;initial</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.timers.spf.delay.initial") | Integer | Required |  | Min: 0<br>Max: 65535000 | Initial SPF schedule delay in msecs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;min_hold_time</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.timers.spf.delay.min_hold_time") | Integer | Required |  | Min: 0<br>Max: 65535000 | Min Hold time between two SPFs in msecs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;max_wait_time</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.timers.spf.delay.max_wait_time") | Integer | Required |  | Min: 0<br>Max: 65535000 | Max wait time between two SPFs in msecs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;lsa</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.timers.lsa") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;rx</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.timers.lsa.rx") | Dictionary |  |  |  | Configure OSPFv3 LSA receiving timers. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;min_interval</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.timers.lsa.rx.min_interval") | Integer | Required |  | Min: 0<br>Max: 600000 | Min interval in msecs between accepting the same LSA. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;tx</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.timers.lsa.tx") | Dictionary |  |  |  | Configure OSPFv3 LSA transmission timers. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;delay</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.timers.lsa.tx.delay") | Dictionary | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;initial</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.timers.lsa.tx.delay.initial") | Integer | Required |  | Min: 0<br>Max: 600000 | Delay to generate first occurrence of LSA in msecs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;min</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.timers.lsa.tx.delay.min") | Integer | Required |  | Min: 1<br>Max: 600000 | Min delay between originating the same LSA in msecs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;max</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.timers.lsa.tx.delay.max") | Integer | Required |  | Min: 1<br>Max: 600000 | Maximum delay between originating the same LSA in msecs. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;graceful_restart</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.graceful_restart") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.graceful_restart.enabled") | Boolean | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;grace_period</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.graceful_restart.grace_period") | Integer |  |  | Min: 1<br>Max: 1800 | Specify maximum time in seconds to wait for graceful-restart to complete. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;graceful_restart_helper</samp>](## "router_ospfv3.vrfs.[].address_family_ipv6.graceful_restart_helper") | Boolean |  |  |  | Enable or disable graceful-restart helper for this OSPFv3 address family.<br>If the router-level setting is also provided, this setting takes precedence when the address family is enabled. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;eos_cli</samp>](## "router_ospfv3.vrfs.[].eos_cli") | String |  |  |  | Multiline EOS CLI rendered directly on this VRF OSPFv3 instance. |
    | [<samp>&nbsp;&nbsp;eos_cli</samp>](## "router_ospfv3.eos_cli") | String |  |  |  | Multiline EOS CLI rendered directly on the default VRF OSPFv3 instance. |

=== "YAML"

    ```yaml
    # Mutually exclusive with 'ipv6_router_ospf' on EOS.
    # Use only one style across all VRFs and instances.
    router_ospfv3:

      # 32-bit OSPF router ID as an IP address.
      router_id: <str>

      # Enable BFD for OSPFv3 on the interface for both address families. An address-family BFD setting suppresses the shared
      # command only when that same address family is enabled (`enabled: true`) under this router OSPFv3 instance. A family
      # BFD command is rendered only when the family is enabled and its BFD setting is true.
      bfd_default: <bool>

      # Allow BFD sessions to be established in any OSPFv3 adjacency state. If an enabled address family defines
      # this setting, the shared BFD adjacency command is not rendered. A family BFD adjacency command is rendered only when that family setting is true.
      bfd_adjacency_state_any: <bool>
      passive_interface_default: <bool>

      # Reference bandwidth in Mbps.
      auto_cost_reference_bandwidth: <int; 1-4294967>

      # Configure OSPFv3 LSA limits. An address-family `lsa` setting suppresses the shared `lsa limit` command
      # only when that address family is enabled (`enabled: true`) under this router OSPFv3 instance.
      lsa:

        # Configure maximum number of LSAs permitted (0 for unlimited).
        limit: <int; 0-100000; required>

        # Minutes to shut down the instance.
        disabled_time: <int; 1-60>

        # Configure incident counting when the maximum number of LSAs is reached.
        incident_count:

          # Minutes of not increasing the incident count before resetting the incident count.
          clear_timeout: <int; 1-60>

          # Limit maximum number of times the maximum number of LSAs can be reached.
          limit: <int; 1-20>

        # Only give warning message when limit is exceeded. Not rendered when `disabled_time` or `incident_count` is set.
        exceed_action_warn: <bool>

        # Percentage of maximum number of LSAs to reach before warning.
        warning_limit: <int; 25-99>
      timers:
        spf:
          delay: # required

            # Initial SPF schedule delay in msecs.
            initial: <int; 0-65535000; required>

            # Min Hold time between two SPFs in msecs.
            min_hold_time: <int; 0-65535000; required>

            # Max wait time between two SPFs in msecs.
            max_wait_time: <int; 0-65535000; required>
        lsa:

          # Configure OSPFv3 LSA receiving timers.
          rx:

            # Min interval in msecs between accepting the same LSA.
            min_interval: <int; 0-600000; required>

          # Configure OSPFv3 LSA transmission timers.
          tx:
            delay: # required

              # Delay to generate first occurrence of LSA in msecs.
              initial: <int; 0-600000; required>

              # Min delay between originating the same LSA in msecs.
              min: <int; 1-600000; required>

              # Maximum delay between originating the same LSA in msecs.
              max: <int; 1-600000; required>

      # Graceful restart configuration.
      # This setting is mutually exclusive with the address-family level graceful-restart settings.
      # If both are provided, the address-family level settings take precedence.
      graceful_restart:
        enabled: <bool; required>

        # Specify maximum time in seconds to wait for graceful-restart to complete.
        grace_period: <int; 1-1800>

      # Enable or disable graceful-restart helper at the router level.
      # This setting is mutually exclusive with the address-family level graceful-restart helper settings.
      # If both are provided, the enabled address-family level setting takes precedence.
      graceful_restart_helper: <bool>

      # Address family IPv4 configuration.
      # Common configurations defined at the router-level and address-family level are mutually exclusive.
      # If both are provided, the address-family level configuration takes precedence.
      address_family_ipv4:

        # Activate the address family.
        enabled: <bool; required>

        # 32-bit OSPF router ID as an IP address.
        router_id: <str>

        # Enable BFD for this OSPFv3 address family.
        bfd_default: <bool>

        # Allow BFD sessions to be established in any OSPFv3 adjacency state for this address family.
        bfd_adjacency_state_any: <bool>
        passive_interface_default: <bool>

        # Reference bandwidth in Mbps.
        auto_cost_reference_bandwidth: <int; 1-4294967>

        # Configure OSPFv3 LSA limits for this address family.
        lsa:

          # Configure maximum number of LSAs permitted (0 for unlimited).
          limit: <int; 0-100000; required>

          # Minutes to shut down the instance.
          disabled_time: <int; 1-60>

          # Configure incident counting when the maximum number of LSAs is reached.
          incident_count:

            # Minutes of not increasing the incident count before resetting the incident count.
            clear_timeout: <int; 1-60>

            # Limit maximum number of times the maximum number of LSAs can be reached.
            limit: <int; 1-20>

          # Only give warning message when limit is exceeded. Not rendered when `disabled_time` or `incident_count` is set.
          exceed_action_warn: <bool>

          # Percentage of maximum number of LSAs to reach before warning.
          warning_limit: <int; 25-99>
        timers:
          spf:
            delay: # required

              # Initial SPF schedule delay in msecs.
              initial: <int; 0-65535000; required>

              # Min Hold time between two SPFs in msecs.
              min_hold_time: <int; 0-65535000; required>

              # Max wait time between two SPFs in msecs.
              max_wait_time: <int; 0-65535000; required>
          lsa:

            # Configure OSPFv3 LSA receiving timers.
            rx:

              # Min interval in msecs between accepting the same LSA.
              min_interval: <int; 0-600000; required>

            # Configure OSPFv3 LSA transmission timers.
            tx:
              delay: # required

                # Delay to generate first occurrence of LSA in msecs.
                initial: <int; 0-600000; required>

                # Min delay between originating the same LSA in msecs.
                min: <int; 1-600000; required>

                # Maximum delay between originating the same LSA in msecs.
                max: <int; 1-600000; required>
        graceful_restart:
          enabled: <bool; required>

          # Specify maximum time in seconds to wait for graceful-restart to complete.
          grace_period: <int; 1-1800>

        # Enable or disable graceful-restart helper for this OSPFv3 address family.
        # If the router-level setting is also provided, this setting takes precedence when the address family is enabled.
        graceful_restart_helper: <bool>

        # Redistribute routes into OSPFv3.
        redistribute:
          bgp:
            enabled: <bool; required>
            route_map: <str>
            include_leaked: <bool>
          connected:
            enabled: <bool; required>
            route_map: <str>
            include_leaked: <bool>
          static:
            enabled: <bool; required>
            route_map: <str>
            include_leaked: <bool>
          isis:
            enabled: <bool; required>
            level: <str; "level-1" | "level-2" | "level-1-2">
            route_map: <str>
            include_leaked: <bool>
          ospfv3:
            leaked:

              # Redistribute OSPFv3 leaked routes.
              enabled: <bool; required>

              # Redistribute internal OSPFv3 leaked routes.
              match_internal: <bool>
              route_map: <str>

            # Redistribute external OSPFv3 leaked routes.
            leaked_match_external:
              enabled: <bool; required>
              route_map: <str>

            # Redistribute NSSA external OSPFv3 leaked routes.
            leaked_match_nssa_external:
              enabled: <bool; required>
              route_map: <str>

      # Address family IPv6 configuration.
      # Common configurations defined at the router-level and address-family level are mutually exclusive.
      # If both are provided, the address-family level configuration takes precedence.
      address_family_ipv6:

        # Redistribute routes into OSPFv3.
        redistribute:
          dhcp:
            enabled: <bool; required>
            route_map: <str>
          bgp:
            enabled: <bool; required>
            route_map: <str>
            include_leaked: <bool>
          connected:
            enabled: <bool; required>
            route_map: <str>
            include_leaked: <bool>
          static:
            enabled: <bool; required>
            route_map: <str>
            include_leaked: <bool>
          isis:
            enabled: <bool; required>
            level: <str; "level-1" | "level-2" | "level-1-2">
            route_map: <str>
            include_leaked: <bool>
          ospfv3:
            leaked:

              # Redistribute OSPFv3 leaked routes.
              enabled: <bool; required>

              # Redistribute internal OSPFv3 leaked routes.
              match_internal: <bool>
              route_map: <str>

            # Redistribute external OSPFv3 leaked routes.
            leaked_match_external:
              enabled: <bool; required>
              route_map: <str>

            # Redistribute NSSA external OSPFv3 leaked routes.
            leaked_match_nssa_external:
              enabled: <bool; required>
              route_map: <str>

        # Activate the address family.
        enabled: <bool; required>

        # 32-bit OSPF router ID as an IP address.
        router_id: <str>

        # Enable BFD for this OSPFv3 address family.
        bfd_default: <bool>

        # Allow BFD sessions to be established in any OSPFv3 adjacency state for this address family.
        bfd_adjacency_state_any: <bool>
        passive_interface_default: <bool>

        # Reference bandwidth in Mbps.
        auto_cost_reference_bandwidth: <int; 1-4294967>

        # Configure OSPFv3 LSA limits for this address family.
        lsa:

          # Configure maximum number of LSAs permitted (0 for unlimited).
          limit: <int; 0-100000; required>

          # Minutes to shut down the instance.
          disabled_time: <int; 1-60>

          # Configure incident counting when the maximum number of LSAs is reached.
          incident_count:

            # Minutes of not increasing the incident count before resetting the incident count.
            clear_timeout: <int; 1-60>

            # Limit maximum number of times the maximum number of LSAs can be reached.
            limit: <int; 1-20>

          # Only give warning message when limit is exceeded. Not rendered when `disabled_time` or `incident_count` is set.
          exceed_action_warn: <bool>

          # Percentage of maximum number of LSAs to reach before warning.
          warning_limit: <int; 25-99>
        timers:
          spf:
            delay: # required

              # Initial SPF schedule delay in msecs.
              initial: <int; 0-65535000; required>

              # Min Hold time between two SPFs in msecs.
              min_hold_time: <int; 0-65535000; required>

              # Max wait time between two SPFs in msecs.
              max_wait_time: <int; 0-65535000; required>
          lsa:

            # Configure OSPFv3 LSA receiving timers.
            rx:

              # Min interval in msecs between accepting the same LSA.
              min_interval: <int; 0-600000; required>

            # Configure OSPFv3 LSA transmission timers.
            tx:
              delay: # required

                # Delay to generate first occurrence of LSA in msecs.
                initial: <int; 0-600000; required>

                # Min delay between originating the same LSA in msecs.
                min: <int; 1-600000; required>

                # Maximum delay between originating the same LSA in msecs.
                max: <int; 1-600000; required>
        graceful_restart:
          enabled: <bool; required>

          # Specify maximum time in seconds to wait for graceful-restart to complete.
          grace_period: <int; 1-1800>

        # Enable or disable graceful-restart helper for this OSPFv3 address family.
        # If the router-level setting is also provided, this setting takes precedence when the address family is enabled.
        graceful_restart_helper: <bool>
      vrfs:

          # VRF name.
          # VRF 'default' must be configured directly under 'router_ospfv3'.
        - name: <str; required; unique>

          # 32-bit OSPF router ID as an IP address.
          router_id: <str>

          # Enable BFD for OSPFv3 on the interface for both address families in this VRF. An address-family BFD setting suppresses
          # the shared command only when that same address family is enabled (`enabled: true`) in this VRF. A family BFD command
          # is rendered only when the family is enabled and its BFD setting is true.
          bfd_default: <bool>

          # Allow BFD sessions to be established in any OSPFv3 adjacency state in this VRF. If an enabled address family defines
          # this setting, the shared BFD adjacency command is not rendered. A family BFD adjacency command is rendered only when that family setting is true.
          bfd_adjacency_state_any: <bool>
          passive_interface_default: <bool>

          # Reference bandwidth in Mbps.
          auto_cost_reference_bandwidth: <int; 1-4294967>

          # Configure OSPFv3 LSA limits in this VRF. An address-family `lsa` setting suppresses the shared `lsa limit` command
          # only when that address family is enabled (`enabled: true`) in this VRF.
          lsa:

            # Configure maximum number of LSAs permitted (0 for unlimited).
            limit: <int; 0-100000; required>

            # Minutes to shut down the instance.
            disabled_time: <int; 1-60>

            # Configure incident counting when the maximum number of LSAs is reached.
            incident_count:

              # Minutes of not increasing the incident count before resetting the incident count.
              clear_timeout: <int; 1-60>

              # Limit maximum number of times the maximum number of LSAs can be reached.
              limit: <int; 1-20>

            # Only give warning message when limit is exceeded. Not rendered when `disabled_time` or `incident_count` is set.
            exceed_action_warn: <bool>

            # Percentage of maximum number of LSAs to reach before warning.
            warning_limit: <int; 25-99>
          timers:
            spf:
              delay: # required

                # Initial SPF schedule delay in msecs.
                initial: <int; 0-65535000; required>

                # Min Hold time between two SPFs in msecs.
                min_hold_time: <int; 0-65535000; required>

                # Max wait time between two SPFs in msecs.
                max_wait_time: <int; 0-65535000; required>
            lsa:

              # Configure OSPFv3 LSA receiving timers.
              rx:

                # Min interval in msecs between accepting the same LSA.
                min_interval: <int; 0-600000; required>

              # Configure OSPFv3 LSA transmission timers.
              tx:
                delay: # required

                  # Delay to generate first occurrence of LSA in msecs.
                  initial: <int; 0-600000; required>

                  # Min delay between originating the same LSA in msecs.
                  min: <int; 1-600000; required>

                  # Maximum delay between originating the same LSA in msecs.
                  max: <int; 1-600000; required>

          # Graceful restart configuration.
          # This setting is mutually exclusive with the address-family level graceful-restart settings.
          # If both are provided, the address-family level settings take precedence.
          graceful_restart:
            enabled: <bool; required>

            # Specify maximum time in seconds to wait for graceful-restart to complete.
            grace_period: <int; 1-1800>

          # Enable or disable graceful-restart helper at the router level for this VRF.
          # This setting is mutually exclusive with the address-family level graceful-restart helper settings.
          # If both are provided, the enabled address-family level setting takes precedence.
          graceful_restart_helper: <bool>

          # Address family IPv4 configuration.
          # Common configurations defined at the router-level and address-family level are mutually exclusive.
          # If both are provided, the address-family level configuration takes precedence.
          address_family_ipv4:

            # Activate the address family.
            enabled: <bool; required>

            # 32-bit OSPF router ID as an IP address.
            router_id: <str>

            # Enable BFD for this OSPFv3 address family.
            bfd_default: <bool>

            # Allow BFD sessions to be established in any OSPFv3 adjacency state for this address family.
            bfd_adjacency_state_any: <bool>
            passive_interface_default: <bool>

            # Reference bandwidth in Mbps.
            auto_cost_reference_bandwidth: <int; 1-4294967>

            # Configure OSPFv3 LSA limits for this address family.
            lsa:

              # Configure maximum number of LSAs permitted (0 for unlimited).
              limit: <int; 0-100000; required>

              # Minutes to shut down the instance.
              disabled_time: <int; 1-60>

              # Configure incident counting when the maximum number of LSAs is reached.
              incident_count:

                # Minutes of not increasing the incident count before resetting the incident count.
                clear_timeout: <int; 1-60>

                # Limit maximum number of times the maximum number of LSAs can be reached.
                limit: <int; 1-20>

              # Only give warning message when limit is exceeded. Not rendered when `disabled_time` or `incident_count` is set.
              exceed_action_warn: <bool>

              # Percentage of maximum number of LSAs to reach before warning.
              warning_limit: <int; 25-99>
            timers:
              spf:
                delay: # required

                  # Initial SPF schedule delay in msecs.
                  initial: <int; 0-65535000; required>

                  # Min Hold time between two SPFs in msecs.
                  min_hold_time: <int; 0-65535000; required>

                  # Max wait time between two SPFs in msecs.
                  max_wait_time: <int; 0-65535000; required>
              lsa:

                # Configure OSPFv3 LSA receiving timers.
                rx:

                  # Min interval in msecs between accepting the same LSA.
                  min_interval: <int; 0-600000; required>

                # Configure OSPFv3 LSA transmission timers.
                tx:
                  delay: # required

                    # Delay to generate first occurrence of LSA in msecs.
                    initial: <int; 0-600000; required>

                    # Min delay between originating the same LSA in msecs.
                    min: <int; 1-600000; required>

                    # Maximum delay between originating the same LSA in msecs.
                    max: <int; 1-600000; required>
            graceful_restart:
              enabled: <bool; required>

              # Specify maximum time in seconds to wait for graceful-restart to complete.
              grace_period: <int; 1-1800>

            # Enable or disable graceful-restart helper for this OSPFv3 address family.
            # If the router-level setting is also provided, this setting takes precedence when the address family is enabled.
            graceful_restart_helper: <bool>

            # Redistribute routes into OSPFv3.
            redistribute:
              bgp:
                enabled: <bool; required>
                route_map: <str>
                include_leaked: <bool>
              connected:
                enabled: <bool; required>
                route_map: <str>
                include_leaked: <bool>
              static:
                enabled: <bool; required>
                route_map: <str>
                include_leaked: <bool>
              isis:
                enabled: <bool; required>
                level: <str; "level-1" | "level-2" | "level-1-2">
                route_map: <str>
                include_leaked: <bool>
              ospfv3:
                leaked:

                  # Redistribute OSPFv3 leaked routes.
                  enabled: <bool; required>

                  # Redistribute internal OSPFv3 leaked routes.
                  match_internal: <bool>
                  route_map: <str>

                # Redistribute external OSPFv3 leaked routes.
                leaked_match_external:
                  enabled: <bool; required>
                  route_map: <str>

                # Redistribute NSSA external OSPFv3 leaked routes.
                leaked_match_nssa_external:
                  enabled: <bool; required>
                  route_map: <str>

          # Address family IPv6 configuration.
          # Common configurations defined at the router-level and address-family level are mutually exclusive.
          # If both are provided, the address-family level configuration takes precedence.
          address_family_ipv6:

            # Redistribute routes into OSPFv3.
            redistribute:
              dhcp:
                enabled: <bool; required>
                route_map: <str>
              bgp:
                enabled: <bool; required>
                route_map: <str>
                include_leaked: <bool>
              connected:
                enabled: <bool; required>
                route_map: <str>
                include_leaked: <bool>
              static:
                enabled: <bool; required>
                route_map: <str>
                include_leaked: <bool>
              isis:
                enabled: <bool; required>
                level: <str; "level-1" | "level-2" | "level-1-2">
                route_map: <str>
                include_leaked: <bool>
              ospfv3:
                leaked:

                  # Redistribute OSPFv3 leaked routes.
                  enabled: <bool; required>

                  # Redistribute internal OSPFv3 leaked routes.
                  match_internal: <bool>
                  route_map: <str>

                # Redistribute external OSPFv3 leaked routes.
                leaked_match_external:
                  enabled: <bool; required>
                  route_map: <str>

                # Redistribute NSSA external OSPFv3 leaked routes.
                leaked_match_nssa_external:
                  enabled: <bool; required>
                  route_map: <str>

            # Activate the address family.
            enabled: <bool; required>

            # 32-bit OSPF router ID as an IP address.
            router_id: <str>

            # Enable BFD for this OSPFv3 address family.
            bfd_default: <bool>

            # Allow BFD sessions to be established in any OSPFv3 adjacency state for this address family.
            bfd_adjacency_state_any: <bool>
            passive_interface_default: <bool>

            # Reference bandwidth in Mbps.
            auto_cost_reference_bandwidth: <int; 1-4294967>

            # Configure OSPFv3 LSA limits for this address family.
            lsa:

              # Configure maximum number of LSAs permitted (0 for unlimited).
              limit: <int; 0-100000; required>

              # Minutes to shut down the instance.
              disabled_time: <int; 1-60>

              # Configure incident counting when the maximum number of LSAs is reached.
              incident_count:

                # Minutes of not increasing the incident count before resetting the incident count.
                clear_timeout: <int; 1-60>

                # Limit maximum number of times the maximum number of LSAs can be reached.
                limit: <int; 1-20>

              # Only give warning message when limit is exceeded. Not rendered when `disabled_time` or `incident_count` is set.
              exceed_action_warn: <bool>

              # Percentage of maximum number of LSAs to reach before warning.
              warning_limit: <int; 25-99>
            timers:
              spf:
                delay: # required

                  # Initial SPF schedule delay in msecs.
                  initial: <int; 0-65535000; required>

                  # Min Hold time between two SPFs in msecs.
                  min_hold_time: <int; 0-65535000; required>

                  # Max wait time between two SPFs in msecs.
                  max_wait_time: <int; 0-65535000; required>
              lsa:

                # Configure OSPFv3 LSA receiving timers.
                rx:

                  # Min interval in msecs between accepting the same LSA.
                  min_interval: <int; 0-600000; required>

                # Configure OSPFv3 LSA transmission timers.
                tx:
                  delay: # required

                    # Delay to generate first occurrence of LSA in msecs.
                    initial: <int; 0-600000; required>

                    # Min delay between originating the same LSA in msecs.
                    min: <int; 1-600000; required>

                    # Maximum delay between originating the same LSA in msecs.
                    max: <int; 1-600000; required>
            graceful_restart:
              enabled: <bool; required>

              # Specify maximum time in seconds to wait for graceful-restart to complete.
              grace_period: <int; 1-1800>

            # Enable or disable graceful-restart helper for this OSPFv3 address family.
            # If the router-level setting is also provided, this setting takes precedence when the address family is enabled.
            graceful_restart_helper: <bool>

          # Multiline EOS CLI rendered directly on this VRF OSPFv3 instance.
          eos_cli: <str>

      # Multiline EOS CLI rendered directly on the default VRF OSPFv3 instance.
      eos_cli: <str>
    ```
