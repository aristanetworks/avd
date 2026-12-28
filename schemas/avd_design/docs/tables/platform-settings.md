<!--
  ~ Copyright (c) 2026 Arista Networks, Inc.
  ~ Use of this source code is governed by the Apache License 2.0
  ~ that can be found in the LICENSE file.
  -->
=== "Table"

    | Variable | Type | Required | Default | Value Restrictions | Description |
    | -------- | ---- | -------- | ------- | ------------------ | ----------- |
    | [<samp>platform_settings</samp>](## "platform_settings") | List, items: Dictionary |  | See (+) on YAML tab |  | Platform settings.<br>The first entry found where the `platform` node setting is fully matched by any regex in the `platforms` list will be chosen.<br>If no matches are found, the first entry containing a platform `default` will be chosen.<br>The default values will be overridden if `platform_settings` is defined.<br>If you need to replace all the default platforms, it is recommended to copy the defaults and modify them.<br>If you need to add custom platforms, create them under `custom_platform_settings`.<br>Entries under `custom_platform_settings` will be matched before the equivalent entries from `platform_settings`.<br>Deprecated platforms in AVD 7.0: `720DP` (use `720DP-24S` or `720DP-48S`), `720DT` (use `720DT-24S` or `720DT-48S`). |
    | [<samp>&nbsp;&nbsp;-&nbsp;platforms</samp>](## "platform_settings.[].platforms") | List, items: String |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;-&nbsp;&lt;str&gt;</samp>](## "platform_settings.[].platforms.[]") | String |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;trident_forwarding_table_partition</samp>](## "platform_settings.[].trident_forwarding_table_partition") | String |  |  |  | Only applied when evpn_multicast is true. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;reload_delay</samp>](## "platform_settings.[].reload_delay") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;mlag</samp>](## "platform_settings.[].reload_delay.mlag") | Integer |  |  | Min: 0<br>Max: 86400 | In seconds. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;non_mlag</samp>](## "platform_settings.[].reload_delay.non_mlag") | Integer |  |  | Min: 0<br>Max: 86400 | In seconds. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;tcam_profile</samp>](## "platform_settings.[].tcam_profile") | String |  |  |  | TCAM profile name to activate as the system profile.<br>If the profile is defined under `tcam_profiles`, it will also be configured in the device.<br>Built-in profiles (e.g., system-profile) can be used without being defined in `tcam_profiles`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;additional_tcam_profiles</samp>](## "platform_settings.[].additional_tcam_profiles") | List, items: String |  |  |  | List of additional TCAM profile names that must be defined under `tcam_profiles`.<br>These profiles are configured in the device but are not set as the system profile.<br>If a profile is specified in both `tcam_profile` and `additional_tcam_profiles`, it will be configured only once. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;-&nbsp;&lt;str&gt;</samp>](## "platform_settings.[].additional_tcam_profiles.[]") | String |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;lag_hardware_only</samp>](## "platform_settings.[].lag_hardware_only") | Boolean |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;default_interface_mtu</samp>](## "platform_settings.[].default_interface_mtu") | Integer |  |  | Min: 68<br>Max: 65535 | Default interface MTU configured on EOS under "interface defaults".<br>Takes precedence over the root key "default_interface_mtu".<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;p2p_uplinks_mtu</samp>](## "platform_settings.[].p2p_uplinks_mtu") | Integer |  |  | Min: 68<br>Max: 65535 | Set MTU on point to point uplink interfaces.<br>Takes precedence over the root key "p2p_uplinks_mtu".<br><node_type>.uplink_mtu -> platform_settings.p2p_uplinks_mtu -> p2p_uplinks_mtu -> 9214.<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;feature_support</samp>](## "platform_settings.[].feature_support") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;dot1x_bpdu_bypass</samp>](## "platform_settings.[].feature_support.dot1x_bpdu_bypass") | Boolean |  | `True` |  | Support for 802.1X BPDU bypass.<br>The feature will be ignored on platforms where this is false. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;dot1x_mac_based_access_list</samp>](## "platform_settings.[].feature_support.dot1x_mac_based_access_list") | Boolean |  | `True` |  | Support for 802.1X Per-MAC ACL mode on the interfaces.<br>The feature will be ignored on platforms where this is false. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;address_locking</samp>](## "platform_settings.[].feature_support.address_locking") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;supported</samp>](## "platform_settings.[].feature_support.address_locking.supported") | Boolean |  | `True` |  | Global support for Address Locking feature.<br>The feature will be ignored on platforms where this is false. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ipv4_enforcement_disabled</samp>](## "platform_settings.[].feature_support.address_locking.ipv4_enforcement_disabled") | Boolean |  | `True` |  | Support for disabling enforcement for locked IPv4 addresses.<br>The feature will be ignored on platforms where this is false. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ipv6_enforcement_disabled</samp>](## "platform_settings.[].feature_support.address_locking.ipv6_enforcement_disabled") | Boolean |  | `True` |  | Support for disabling enforcement for locked IPv6 addresses.<br>The feature will be ignored on platforms where this is false. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ipv6_ethernet_interface</samp>](## "platform_settings.[].feature_support.address_locking.ipv6_ethernet_interface") | Boolean |  | `True` |  | Support for controlling IPv6 Address Locking on the Ethernet interface level.<br>The feature will be ignored on platforms where this is false. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ipv6_vlan</samp>](## "platform_settings.[].feature_support.address_locking.ipv6_vlan") | Boolean |  | `True` |  | Support for controlling IPv6 Address Locking on the VLAN level.<br>The feature will be ignored on platforms where this is false. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;queue_monitor</samp>](## "platform_settings.[].feature_support.queue_monitor") | Boolean |  | `True` |  | Support for LANZ.<br>The feature will be ignored on platforms where this is false. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;queue_monitor_length_notify</samp>](## "platform_settings.[].feature_support.queue_monitor_length_notify") | Boolean |  | `True` |  | Support for LANZ notifying mode. Requires the parent `queue_monitor` feature to be enabled.<br>The feature will be ignored on platforms where this is false. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;interface_storm_control</samp>](## "platform_settings.[].feature_support.interface_storm_control") | Boolean |  | `True` |  | Support for storm-control.<br>The feature will be ignored on platforms where this is false. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;explicit_interface_speed_auto_mode</samp>](## "platform_settings.[].feature_support.explicit_interface_speed_auto_mode") | Boolean |  | `True` |  | Support for `speed sfp-1000baset auto 100full` and `speed auto <mode>` commands on Ethernet interfaces.<br>When set to false, these commands are omitted while `speed auto`, `speed <mode>` and `speed forced <mode>` commands are preserved. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;poe</samp>](## "platform_settings.[].feature_support.poe") | Boolean |  | `False` |  | Support for PoE.<br>The feature will be ignored on platforms where this is false. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;subinterface_mtu</samp>](## "platform_settings.[].feature_support.subinterface_mtu") | Boolean |  | `True` |  | Support for MTU configuration under sub-interfaces.<br>When this key is set to False, MTU is not rendered under sub-interfaces even if it is set in the inputs.<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;subinterface_monitor_session</samp>](## "platform_settings.[].feature_support.subinterface_monitor_session") | Boolean |  | `True` |  | Support for monitor session configuration on sub-interfaces.<br>When this key is set to false, an error will be raised if a monitor session is configured on a sub-interface. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;per_interface_mtu</samp>](## "platform_settings.[].feature_support.per_interface_mtu") | Boolean |  | `True` |  | Support for configuration of per interface MTU for p2p links, MLAG SVIs and Network Services.<br>Effectively this means that all settings regarding interface MTU will be ignored if this is false.<br>Platforms without support for per interface MTU can use a single default interface MTU setting. Set this via "default_interface_mtu"<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;per_interface_l2_mtu</samp>](## "platform_settings.[].feature_support.per_interface_l2_mtu") | Boolean |  | `True` |  | Support for configuration of per interface L2 MTU on Ethernet or Port-channel interfaces.<br>The feature will be ignored on platforms where this is false.<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;per_interface_l2_mru</samp>](## "platform_settings.[].feature_support.per_interface_l2_mru") | Boolean |  | `True` |  | Support for configuration of per interface L2 MRU (maximum receive unit) on Ethernet and Port-Channel interfaces.<br>The feature will be ignored on platforms where this is false.<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;bgp_update_wait_install</samp>](## "platform_settings.[].feature_support.bgp_update_wait_install") | Boolean |  | `True` |  | Disables FIB updates and route advertisement when the BGP instance is initiated until the BGP convergence state is reached.<br>Can be overridden by setting "bgp_update_wait_install" host/group_vars.<br>The feature will be ignored on platforms where this is false.<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;bgp_update_wait_for_convergence</samp>](## "platform_settings.[].feature_support.bgp_update_wait_for_convergence") | Boolean |  | `True` |  | Do not advertise reachability to a prefix until that prefix has been installed in hardware.<br>This will eliminate any temporary black holes due to a BGP speaker advertising reachability to a prefix that may not yet be installed into the forwarding plane.<br>Can be overridden by setting "bgp_update_wait_for_convergence" host/group_vars.<br>The feature will be ignored on platforms where this is false.<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;platform_sfe_interface_profile</samp>](## "platform_settings.[].feature_support.platform_sfe_interface_profile") | Dictionary |  |  |  | Support for Platform SFE Interface Profiles. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;supported</samp>](## "platform_settings.[].feature_support.platform_sfe_interface_profile.supported") | Boolean |  | `False` |  | Capability flag for generation of SFE interface profile. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;max_rx_queues</samp>](## "platform_settings.[].feature_support.platform_sfe_interface_profile.max_rx_queues") | Integer |  | `6` |  | Maximum rx_queue count supported on any interface. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;evpn_gateway_all_active_multihoming</samp>](## "platform_settings.[].feature_support.evpn_gateway_all_active_multihoming") | Boolean |  | `False` |  | Support for all-active EVPN gateway redundancy.<br>An error will be raised if the feature is enabled and this is false. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;evpn_gateway_rd_rt_rewrite</samp>](## "platform_settings.[].feature_support.evpn_gateway_rd_rt_rewrite") | Boolean |  | `False` |  | Support for EVPN gateway RD/RT rewrite mode.<br>An error will be raised if the feature is enabled and this is false. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;hardware_counters</samp>](## "platform_settings.[].feature_support.hardware_counters") | Boolean |  | `True` |  | Support for enabling counters using programmable hardware counter resources.<br>Setting this key to `false` for the specific platform will ignore all hardware counter features for this platform. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;hardware_counter_features</samp>](## "platform_settings.[].feature_support.hardware_counter_features") | Dictionary |  |  |  | Per-feature support for the hardware counters.<br>Features set to `false` will be ignored for this platform. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;acl</samp>](## "platform_settings.[].feature_support.hardware_counter_features.acl") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;decap_group</samp>](## "platform_settings.[].feature_support.hardware_counter_features.decap_group") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;directflow</samp>](## "platform_settings.[].feature_support.hardware_counter_features.directflow") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ecn</samp>](## "platform_settings.[].feature_support.hardware_counter_features.ecn") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;flow_spec</samp>](## "platform_settings.[].feature_support.hardware_counter_features.flow_spec") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;gre_tunnel_interface</samp>](## "platform_settings.[].feature_support.hardware_counter_features.gre_tunnel_interface") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ip</samp>](## "platform_settings.[].feature_support.hardware_counter_features.ip") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;mpls_interface</samp>](## "platform_settings.[].feature_support.hardware_counter_features.mpls_interface") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;mpls_lfib</samp>](## "platform_settings.[].feature_support.hardware_counter_features.mpls_lfib") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;mpls_tunnel</samp>](## "platform_settings.[].feature_support.hardware_counter_features.mpls_tunnel") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;multicast</samp>](## "platform_settings.[].feature_support.hardware_counter_features.multicast") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;nexthop</samp>](## "platform_settings.[].feature_support.hardware_counter_features.nexthop") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;pbr</samp>](## "platform_settings.[].feature_support.hardware_counter_features.pbr") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;pdp</samp>](## "platform_settings.[].feature_support.hardware_counter_features.pdp") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;policing_interface</samp>](## "platform_settings.[].feature_support.hardware_counter_features.policing_interface") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;qos</samp>](## "platform_settings.[].feature_support.hardware_counter_features.qos") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;qos_dual_rate_policer</samp>](## "platform_settings.[].feature_support.hardware_counter_features.qos_dual_rate_policer") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;route</samp>](## "platform_settings.[].feature_support.hardware_counter_features.route") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;routed_port</samp>](## "platform_settings.[].feature_support.hardware_counter_features.routed_port") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;segment_security</samp>](## "platform_settings.[].feature_support.hardware_counter_features.segment_security") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;subinterface</samp>](## "platform_settings.[].feature_support.hardware_counter_features.subinterface") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;tapagg</samp>](## "platform_settings.[].feature_support.hardware_counter_features.tapagg") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;traffic_class</samp>](## "platform_settings.[].feature_support.hardware_counter_features.traffic_class") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;traffic_policy</samp>](## "platform_settings.[].feature_support.hardware_counter_features.traffic_policy") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;vlan</samp>](## "platform_settings.[].feature_support.hardware_counter_features.vlan") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;vlan_interface</samp>](## "platform_settings.[].feature_support.hardware_counter_features.vlan_interface") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;vni_decap</samp>](## "platform_settings.[].feature_support.hardware_counter_features.vni_decap") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;vni_encap</samp>](## "platform_settings.[].feature_support.hardware_counter_features.vni_encap") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;vtep_decap</samp>](## "platform_settings.[].feature_support.hardware_counter_features.vtep_decap") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;vtep_encap</samp>](## "platform_settings.[].feature_support.hardware_counter_features.vtep_encap") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;eapol</samp>](## "platform_settings.[].feature_support.hardware_counter_features.eapol") | Boolean |  | `False` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;hardware_speed_group</samp>](## "platform_settings.[].feature_support.hardware_speed_group") | Boolean |  | `True` |  | Support for configurable speeds per speed-group.<br>The feature will be ignored on platforms where this is false. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;private_vlan</samp>](## "platform_settings.[].feature_support.private_vlan") | Boolean |  | `True` |  | Support for PVLAN feature.<br>On platforms with additional requirements to use PVLAN, ex. 7280R/R2/R3 set this via "private_vlan" in the specific platform settings.<br>See the TOI at https://www.arista.com/en/support/toi/eos-4-25-0f/14609-support-for-private-vlan.<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;sflow</samp>](## "platform_settings.[].feature_support.sflow") | Boolean |  | `True` |  | Support for sFlow.<br>The feature will be ignored on platforms where this is false. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;sflow_subinterfaces</samp>](## "platform_settings.[].feature_support.sflow_subinterfaces") | Boolean |  | `True` |  | Support for sFlow on sub-interfaces.<br>The feature will be ignored on platforms where this is false. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;wan</samp>](## "platform_settings.[].feature_support.wan") | Boolean |  | `True` |  | Support for Arista WAN features.<br>An error will be raised if the feature is enabled and this is false. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ptp</samp>](## "platform_settings.[].feature_support.ptp") | Boolean |  | `True` |  | Support for Precision Time Protocol (PTP).<br>The feature will be ignored on platforms where this is false. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;hardware_validation</samp>](## "platform_settings.[].feature_support.hardware_validation") | Boolean |  | `True` |  | Enable hardware validation for the device.<br>When `false`, all hardware tests are skipped, therefore the `validation_profiles[].hardware` keys defined for the validation profile applied to the device are ignored. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;errdisable_causes</samp>](## "platform_settings.[].feature_support.errdisable_causes") | Dictionary |  |  |  | Per-cause support for errdisable detection and recovery.<br>Causes with `detection: false` will suppress detection for that cause even if enabled in `errdisable_settings.causes.<cause>.detection`.<br>Causes with `recovery: false` will suppress recovery for that cause even if enabled in `errdisable_settings.causes.<cause>.recovery`.<br>The supported causes depends on the EOS version and the hardware platform. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;acl</samp>](## "platform_settings.[].feature_support.errdisable_causes.acl") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;detection</samp>](## "platform_settings.[].feature_support.errdisable_causes.acl.detection") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;recovery</samp>](## "platform_settings.[].feature_support.errdisable_causes.acl.recovery") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;arp_inspection</samp>](## "platform_settings.[].feature_support.errdisable_causes.arp_inspection") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;detection</samp>](## "platform_settings.[].feature_support.errdisable_causes.arp_inspection.detection") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;recovery</samp>](## "platform_settings.[].feature_support.errdisable_causes.arp_inspection.recovery") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;bpduguard</samp>](## "platform_settings.[].feature_support.errdisable_causes.bpduguard") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;recovery</samp>](## "platform_settings.[].feature_support.errdisable_causes.bpduguard.recovery") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;dot1x</samp>](## "platform_settings.[].feature_support.errdisable_causes.dot1x") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;detection</samp>](## "platform_settings.[].feature_support.errdisable_causes.dot1x.detection") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;recovery</samp>](## "platform_settings.[].feature_support.errdisable_causes.dot1x.recovery") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;dot1x_coa</samp>](## "platform_settings.[].feature_support.errdisable_causes.dot1x_coa") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;detection</samp>](## "platform_settings.[].feature_support.errdisable_causes.dot1x_coa.detection") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;recovery</samp>](## "platform_settings.[].feature_support.errdisable_causes.dot1x_coa.recovery") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;dot1x_phone_classification</samp>](## "platform_settings.[].feature_support.errdisable_causes.dot1x_phone_classification") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;detection</samp>](## "platform_settings.[].feature_support.errdisable_causes.dot1x_phone_classification.detection") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;recovery</samp>](## "platform_settings.[].feature_support.errdisable_causes.dot1x_phone_classification.recovery") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;dot1x_session_replace</samp>](## "platform_settings.[].feature_support.errdisable_causes.dot1x_session_replace") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;detection</samp>](## "platform_settings.[].feature_support.errdisable_causes.dot1x_session_replace.detection") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;recovery</samp>](## "platform_settings.[].feature_support.errdisable_causes.dot1x_session_replace.recovery") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;error_correction_encoding</samp>](## "platform_settings.[].feature_support.errdisable_causes.error_correction_encoding") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;detection</samp>](## "platform_settings.[].feature_support.errdisable_causes.error_correction_encoding.detection") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;recovery</samp>](## "platform_settings.[].feature_support.errdisable_causes.error_correction_encoding.recovery") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;fabric_capacity_low</samp>](## "platform_settings.[].feature_support.errdisable_causes.fabric_capacity_low") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;detection</samp>](## "platform_settings.[].feature_support.errdisable_causes.fabric_capacity_low.detection") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;recovery</samp>](## "platform_settings.[].feature_support.errdisable_causes.fabric_capacity_low.recovery") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;hardware_speed_group</samp>](## "platform_settings.[].feature_support.errdisable_causes.hardware_speed_group") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;detection</samp>](## "platform_settings.[].feature_support.errdisable_causes.hardware_speed_group.detection") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;recovery</samp>](## "platform_settings.[].feature_support.errdisable_causes.hardware_speed_group.recovery") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;hitless_reload_down</samp>](## "platform_settings.[].feature_support.errdisable_causes.hitless_reload_down") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;recovery</samp>](## "platform_settings.[].feature_support.errdisable_causes.hitless_reload_down.recovery") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;interface_speed</samp>](## "platform_settings.[].feature_support.errdisable_causes.interface_speed") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;detection</samp>](## "platform_settings.[].feature_support.errdisable_causes.interface_speed.detection") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;recovery</samp>](## "platform_settings.[].feature_support.errdisable_causes.interface_speed.recovery") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;internal_error</samp>](## "platform_settings.[].feature_support.errdisable_causes.internal_error") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;detection</samp>](## "platform_settings.[].feature_support.errdisable_causes.internal_error.detection") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;recovery</samp>](## "platform_settings.[].feature_support.errdisable_causes.internal_error.recovery") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;lacp_rate_limit</samp>](## "platform_settings.[].feature_support.errdisable_causes.lacp_rate_limit") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;recovery</samp>](## "platform_settings.[].feature_support.errdisable_causes.lacp_rate_limit.recovery") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;link_change</samp>](## "platform_settings.[].feature_support.errdisable_causes.link_change") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;detection</samp>](## "platform_settings.[].feature_support.errdisable_causes.link_change.detection") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;link_flap</samp>](## "platform_settings.[].feature_support.errdisable_causes.link_flap") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;recovery</samp>](## "platform_settings.[].feature_support.errdisable_causes.link_flap.recovery") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;no_internal_vlan</samp>](## "platform_settings.[].feature_support.errdisable_causes.no_internal_vlan") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;recovery</samp>](## "platform_settings.[].feature_support.errdisable_causes.no_internal_vlan.recovery") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;port_breakout</samp>](## "platform_settings.[].feature_support.errdisable_causes.port_breakout") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;detection</samp>](## "platform_settings.[].feature_support.errdisable_causes.port_breakout.detection") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;recovery</samp>](## "platform_settings.[].feature_support.errdisable_causes.port_breakout.recovery") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;portchannelguard</samp>](## "platform_settings.[].feature_support.errdisable_causes.portchannelguard") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;recovery</samp>](## "platform_settings.[].feature_support.errdisable_causes.portchannelguard.recovery") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;portsec</samp>](## "platform_settings.[].feature_support.errdisable_causes.portsec") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;recovery</samp>](## "platform_settings.[].feature_support.errdisable_causes.portsec.recovery") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;speed_misconfigured</samp>](## "platform_settings.[].feature_support.errdisable_causes.speed_misconfigured") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;recovery</samp>](## "platform_settings.[].feature_support.errdisable_causes.speed_misconfigured.recovery") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;storm_control</samp>](## "platform_settings.[].feature_support.errdisable_causes.storm_control") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;detection</samp>](## "platform_settings.[].feature_support.errdisable_causes.storm_control.detection") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;recovery</samp>](## "platform_settings.[].feature_support.errdisable_causes.storm_control.recovery") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;stuck_queue</samp>](## "platform_settings.[].feature_support.errdisable_causes.stuck_queue") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;recovery</samp>](## "platform_settings.[].feature_support.errdisable_causes.stuck_queue.recovery") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;switchcard_unreachable</samp>](## "platform_settings.[].feature_support.errdisable_causes.switchcard_unreachable") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;detection</samp>](## "platform_settings.[].feature_support.errdisable_causes.switchcard_unreachable.detection") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;recovery</samp>](## "platform_settings.[].feature_support.errdisable_causes.switchcard_unreachable.recovery") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;tap_port_init</samp>](## "platform_settings.[].feature_support.errdisable_causes.tap_port_init") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;recovery</samp>](## "platform_settings.[].feature_support.errdisable_causes.tap_port_init.recovery") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;tapagg</samp>](## "platform_settings.[].feature_support.errdisable_causes.tapagg") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;detection</samp>](## "platform_settings.[].feature_support.errdisable_causes.tapagg.detection") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;recovery</samp>](## "platform_settings.[].feature_support.errdisable_causes.tapagg.recovery") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;tpid</samp>](## "platform_settings.[].feature_support.errdisable_causes.tpid") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;detection</samp>](## "platform_settings.[].feature_support.errdisable_causes.tpid.detection") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;recovery</samp>](## "platform_settings.[].feature_support.errdisable_causes.tpid.recovery") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;transceiver_adapter</samp>](## "platform_settings.[].feature_support.errdisable_causes.transceiver_adapter") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;detection</samp>](## "platform_settings.[].feature_support.errdisable_causes.transceiver_adapter.detection") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;recovery</samp>](## "platform_settings.[].feature_support.errdisable_causes.transceiver_adapter.recovery") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;uplink_failure_detection</samp>](## "platform_settings.[].feature_support.errdisable_causes.uplink_failure_detection") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;recovery</samp>](## "platform_settings.[].feature_support.errdisable_causes.uplink_failure_detection.recovery") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;xcvr_misconfigured</samp>](## "platform_settings.[].feature_support.errdisable_causes.xcvr_misconfigured") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;detection</samp>](## "platform_settings.[].feature_support.errdisable_causes.xcvr_misconfigured.detection") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;recovery</samp>](## "platform_settings.[].feature_support.errdisable_causes.xcvr_misconfigured.recovery") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;xcvr_overheat</samp>](## "platform_settings.[].feature_support.errdisable_causes.xcvr_overheat") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;detection</samp>](## "platform_settings.[].feature_support.errdisable_causes.xcvr_overheat.detection") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;recovery</samp>](## "platform_settings.[].feature_support.errdisable_causes.xcvr_overheat.recovery") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;xcvr_power_unsupported</samp>](## "platform_settings.[].feature_support.errdisable_causes.xcvr_power_unsupported") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;detection</samp>](## "platform_settings.[].feature_support.errdisable_causes.xcvr_power_unsupported.detection") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;recovery</samp>](## "platform_settings.[].feature_support.errdisable_causes.xcvr_power_unsupported.recovery") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;xcvr_unsupported</samp>](## "platform_settings.[].feature_support.errdisable_causes.xcvr_unsupported") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;recovery</samp>](## "platform_settings.[].feature_support.errdisable_causes.xcvr_unsupported.recovery") | Boolean |  | `True` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;management_interface</samp>](## "platform_settings.[].management_interface") | String |  | `Management1` |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;security_entropy_sources</samp>](## "platform_settings.[].security_entropy_sources") | Dictionary |  |  |  | Entropy source improves the randomness of the numbers used to generate MACsec's cryptographic keys. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;hardware</samp>](## "platform_settings.[].security_entropy_sources.hardware") | Boolean |  |  |  | Use a hardware based source. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;haveged</samp>](## "platform_settings.[].security_entropy_sources.haveged") | Boolean |  |  |  | Use the HAVEGE algorithm. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;cpu_jitter</samp>](## "platform_settings.[].security_entropy_sources.cpu_jitter") | Boolean |  |  |  | Use the Jitter RNG algorithm of a CPU based source. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;hardware_exclusive</samp>](## "platform_settings.[].security_entropy_sources.hardware_exclusive") | Boolean |  |  |  | Only use entropy from the hardware source. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;digital_twin</samp>](## "platform_settings.[].digital_twin") | Dictionary |  |  |  | PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.<br>Digital Twin settings applied when `avd_digital_twin_mode` is `true`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;platform</samp>](## "platform_settings.[].digital_twin.platform") | String |  |  |  | Name of an alternate `platform_settings` platform used when running in Digital Twin mode.<br>The `platform_settings` for the regular `platform` is used if this is not set. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;act_node_type</samp>](## "platform_settings.[].digital_twin.act_node_type") | String |  |  | Valid Values:<br>- <code>cloudeos</code><br>- <code>cvp</code><br>- <code>generic</code><br>- <code>third-party</code><br>- <code>tools-server</code><br>- <code>veos</code> | ACT node type. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;act_instance_type</samp>](## "platform_settings.[].digital_twin.act_instance_type") | String |  |  | Valid Values:<br>- <code>medium</code><br>- <code>large</code><br>- <code>xlarge</code> | ACT instance type to use for the ACT `instance_type`. ACT uses `medium` by default for all node types. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;structured_config</samp>](## "platform_settings.[].structured_config") | Dictionary |  |  |  | Custom structured config for the EOS Config schema. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;raw_eos_cli</samp>](## "platform_settings.[].raw_eos_cli") | String |  |  |  | EOS CLI rendered directly on the root level of the final EOS configuration. |

=== "YAML"

    ```yaml
    # Platform settings.
    # The first entry found where the `platform` node setting is fully matched by any regex in the `platforms` list will be chosen.
    # If no matches are found, the first entry containing a platform `default` will be chosen.
    # The default values will be overridden if `platform_settings` is defined.
    # If you need to replace all the default platforms, it is recommended to copy the defaults and modify them.
    # If you need to add custom platforms, create them under `custom_platform_settings`.
    # Entries under `custom_platform_settings` will be matched before the equivalent entries from `platform_settings`.
    # Deprecated platforms in AVD 7.0: `720DP` (use `720DP-24S` or `720DP-48S`), `720DT` (use `720DT-24S` or `720DT-48S`).
    platform_settings: # (1)!
      - platforms:
          - <str>

        # Only applied when evpn_multicast is true.
        trident_forwarding_table_partition: <str>
        reload_delay:

          # In seconds.
          mlag: <int; 0-86400>

          # In seconds.
          non_mlag: <int; 0-86400>

        # TCAM profile name to activate as the system profile.
        # If the profile is defined under `tcam_profiles`, it will also be configured in the device.
        # Built-in profiles (e.g., system-profile) can be used without being defined in `tcam_profiles`.
        tcam_profile: <str>

        # List of additional TCAM profile names that must be defined under `tcam_profiles`.
        # These profiles are configured in the device but are not set as the system profile.
        # If a profile is specified in both `tcam_profile` and `additional_tcam_profiles`, it will be configured only once.
        additional_tcam_profiles:
          - <str>
        lag_hardware_only: <bool>

        # Default interface MTU configured on EOS under "interface defaults".
        # Takes precedence over the root key "default_interface_mtu".
        default_interface_mtu: <int; 68-65535>

        # Set MTU on point to point uplink interfaces.
        # Takes precedence over the root key "p2p_uplinks_mtu".
        # <node_type>.uplink_mtu -> platform_settings.p2p_uplinks_mtu -> p2p_uplinks_mtu -> 9214.
        p2p_uplinks_mtu: <int; 68-65535>
        feature_support:

          # Support for 802.1X BPDU bypass.
          # The feature will be ignored on platforms where this is false.
          dot1x_bpdu_bypass: <bool; default=True>

          # Support for 802.1X Per-MAC ACL mode on the interfaces.
          # The feature will be ignored on platforms where this is false.
          dot1x_mac_based_access_list: <bool; default=True>
          address_locking:

            # Global support for Address Locking feature.
            # The feature will be ignored on platforms where this is false.
            supported: <bool; default=True>

            # Support for disabling enforcement for locked IPv4 addresses.
            # The feature will be ignored on platforms where this is false.
            ipv4_enforcement_disabled: <bool; default=True>

            # Support for disabling enforcement for locked IPv6 addresses.
            # The feature will be ignored on platforms where this is false.
            ipv6_enforcement_disabled: <bool; default=True>

            # Support for controlling IPv6 Address Locking on the Ethernet interface level.
            # The feature will be ignored on platforms where this is false.
            ipv6_ethernet_interface: <bool; default=True>

            # Support for controlling IPv6 Address Locking on the VLAN level.
            # The feature will be ignored on platforms where this is false.
            ipv6_vlan: <bool; default=True>

          # Support for LANZ.
          # The feature will be ignored on platforms where this is false.
          queue_monitor: <bool; default=True>

          # Support for LANZ notifying mode. Requires the parent `queue_monitor` feature to be enabled.
          # The feature will be ignored on platforms where this is false.
          queue_monitor_length_notify: <bool; default=True>

          # Support for storm-control.
          # The feature will be ignored on platforms where this is false.
          interface_storm_control: <bool; default=True>

          # Support for `speed sfp-1000baset auto 100full` and `speed auto <mode>` commands on Ethernet interfaces.
          # When set to false, these commands are omitted while `speed auto`, `speed <mode>` and `speed forced <mode>` commands are preserved.
          explicit_interface_speed_auto_mode: <bool; default=True>

          # Support for PoE.
          # The feature will be ignored on platforms where this is false.
          poe: <bool; default=False>

          # Support for MTU configuration under sub-interfaces.
          # When this key is set to False, MTU is not rendered under sub-interfaces even if it is set in the inputs.
          subinterface_mtu: <bool; default=True>

          # Support for monitor session configuration on sub-interfaces.
          # When this key is set to false, an error will be raised if a monitor session is configured on a sub-interface.
          subinterface_monitor_session: <bool; default=True>

          # Support for configuration of per interface MTU for p2p links, MLAG SVIs and Network Services.
          # Effectively this means that all settings regarding interface MTU will be ignored if this is false.
          # Platforms without support for per interface MTU can use a single default interface MTU setting. Set this via "default_interface_mtu"
          per_interface_mtu: <bool; default=True>

          # Support for configuration of per interface L2 MTU on Ethernet or Port-channel interfaces.
          # The feature will be ignored on platforms where this is false.
          per_interface_l2_mtu: <bool; default=True>

          # Support for configuration of per interface L2 MRU (maximum receive unit) on Ethernet and Port-Channel interfaces.
          # The feature will be ignored on platforms where this is false.
          per_interface_l2_mru: <bool; default=True>

          # Disables FIB updates and route advertisement when the BGP instance is initiated until the BGP convergence state is reached.
          # Can be overridden by setting "bgp_update_wait_install" host/group_vars.
          # The feature will be ignored on platforms where this is false.
          bgp_update_wait_install: <bool; default=True>

          # Do not advertise reachability to a prefix until that prefix has been installed in hardware.
          # This will eliminate any temporary black holes due to a BGP speaker advertising reachability to a prefix that may not yet be installed into the forwarding plane.
          # Can be overridden by setting "bgp_update_wait_for_convergence" host/group_vars.
          # The feature will be ignored on platforms where this is false.
          bgp_update_wait_for_convergence: <bool; default=True>

          # Support for Platform SFE Interface Profiles.
          platform_sfe_interface_profile:

            # Capability flag for generation of SFE interface profile.
            supported: <bool; default=False>

            # Maximum rx_queue count supported on any interface.
            max_rx_queues: <int; default=6>

          # Support for all-active EVPN gateway redundancy.
          # An error will be raised if the feature is enabled and this is false.
          evpn_gateway_all_active_multihoming: <bool; default=False>

          # Support for EVPN gateway RD/RT rewrite mode.
          # An error will be raised if the feature is enabled and this is false.
          evpn_gateway_rd_rt_rewrite: <bool; default=False>

          # Support for enabling counters using programmable hardware counter resources.
          # Setting this key to `false` for the specific platform will ignore all hardware counter features for this platform.
          hardware_counters: <bool; default=True>

          # Per-feature support for the hardware counters.
          # Features set to `false` will be ignored for this platform.
          hardware_counter_features:
            acl: <bool; default=True>
            decap_group: <bool; default=True>
            directflow: <bool; default=True>
            ecn: <bool; default=True>
            flow_spec: <bool; default=True>
            gre_tunnel_interface: <bool; default=True>
            ip: <bool; default=True>
            mpls_interface: <bool; default=True>
            mpls_lfib: <bool; default=True>
            mpls_tunnel: <bool; default=True>
            multicast: <bool; default=True>
            nexthop: <bool; default=True>
            pbr: <bool; default=True>
            pdp: <bool; default=True>
            policing_interface: <bool; default=True>
            qos: <bool; default=True>
            qos_dual_rate_policer: <bool; default=True>
            route: <bool; default=True>
            routed_port: <bool; default=True>
            segment_security: <bool; default=True>
            subinterface: <bool; default=True>
            tapagg: <bool; default=True>
            traffic_class: <bool; default=True>
            traffic_policy: <bool; default=True>
            vlan: <bool; default=True>
            vlan_interface: <bool; default=True>
            vni_decap: <bool; default=True>
            vni_encap: <bool; default=True>
            vtep_decap: <bool; default=True>
            vtep_encap: <bool; default=True>
            eapol: <bool; default=False>

          # Support for configurable speeds per speed-group.
          # The feature will be ignored on platforms where this is false.
          hardware_speed_group: <bool; default=True>

          # Support for PVLAN feature.
          # On platforms with additional requirements to use PVLAN, ex. 7280R/R2/R3 set this via "private_vlan" in the specific platform settings.
          # See the TOI at https://www.arista.com/en/support/toi/eos-4-25-0f/14609-support-for-private-vlan.
          private_vlan: <bool; default=True>

          # Support for sFlow.
          # The feature will be ignored on platforms where this is false.
          sflow: <bool; default=True>

          # Support for sFlow on sub-interfaces.
          # The feature will be ignored on platforms where this is false.
          sflow_subinterfaces: <bool; default=True>

          # Support for Arista WAN features.
          # An error will be raised if the feature is enabled and this is false.
          wan: <bool; default=True>

          # Support for Precision Time Protocol (PTP).
          # The feature will be ignored on platforms where this is false.
          ptp: <bool; default=True>

          # Enable hardware validation for the device.
          # When `false`, all hardware tests are skipped, therefore the `validation_profiles[].hardware` keys defined for the validation profile applied to the device are ignored.
          hardware_validation: <bool; default=True>

          # Per-cause support for errdisable detection and recovery.
          # Causes with `detection: false` will suppress detection for that cause even if enabled in `errdisable_settings.causes.<cause>.detection`.
          # Causes with `recovery: false` will suppress recovery for that cause even if enabled in `errdisable_settings.causes.<cause>.recovery`.
          # The supported causes depends on the EOS version and the hardware platform.
          errdisable_causes:
            acl:
              detection: <bool; default=True>
              recovery: <bool; default=True>
            arp_inspection:
              detection: <bool; default=True>
              recovery: <bool; default=True>
            bpduguard:
              recovery: <bool; default=True>
            dot1x:
              detection: <bool; default=True>
              recovery: <bool; default=True>
            dot1x_coa:
              detection: <bool; default=True>
              recovery: <bool; default=True>
            dot1x_phone_classification:
              detection: <bool; default=True>
              recovery: <bool; default=True>
            dot1x_session_replace:
              detection: <bool; default=True>
              recovery: <bool; default=True>
            error_correction_encoding:
              detection: <bool; default=True>
              recovery: <bool; default=True>
            fabric_capacity_low:
              detection: <bool; default=True>
              recovery: <bool; default=True>
            hardware_speed_group:
              detection: <bool; default=True>
              recovery: <bool; default=True>
            hitless_reload_down:
              recovery: <bool; default=True>
            interface_speed:
              detection: <bool; default=True>
              recovery: <bool; default=True>
            internal_error:
              detection: <bool; default=True>
              recovery: <bool; default=True>
            lacp_rate_limit:
              recovery: <bool; default=True>
            link_change:
              detection: <bool; default=True>
            link_flap:
              recovery: <bool; default=True>
            no_internal_vlan:
              recovery: <bool; default=True>
            port_breakout:
              detection: <bool; default=True>
              recovery: <bool; default=True>
            portchannelguard:
              recovery: <bool; default=True>
            portsec:
              recovery: <bool; default=True>
            speed_misconfigured:
              recovery: <bool; default=True>
            storm_control:
              detection: <bool; default=True>
              recovery: <bool; default=True>
            stuck_queue:
              recovery: <bool; default=True>
            switchcard_unreachable:
              detection: <bool; default=True>
              recovery: <bool; default=True>
            tap_port_init:
              recovery: <bool; default=True>
            tapagg:
              detection: <bool; default=True>
              recovery: <bool; default=True>
            tpid:
              detection: <bool; default=True>
              recovery: <bool; default=True>
            transceiver_adapter:
              detection: <bool; default=True>
              recovery: <bool; default=True>
            uplink_failure_detection:
              recovery: <bool; default=True>
            xcvr_misconfigured:
              detection: <bool; default=True>
              recovery: <bool; default=True>
            xcvr_overheat:
              detection: <bool; default=True>
              recovery: <bool; default=True>
            xcvr_power_unsupported:
              detection: <bool; default=True>
              recovery: <bool; default=True>
            xcvr_unsupported:
              recovery: <bool; default=True>
        management_interface: <str; default="Management1">

        # Entropy source improves the randomness of the numbers used to generate MACsec's cryptographic keys.
        security_entropy_sources:

          # Use a hardware based source.
          hardware: <bool>

          # Use the HAVEGE algorithm.
          haveged: <bool>

          # Use the Jitter RNG algorithm of a CPU based source.
          cpu_jitter: <bool>

          # Only use entropy from the hardware source.
          hardware_exclusive: <bool>

        # PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.
        # Digital Twin settings applied when `avd_digital_twin_mode` is `true`.
        digital_twin:

          # Name of an alternate `platform_settings` platform used when running in Digital Twin mode.
          # The `platform_settings` for the regular `platform` is used if this is not set.
          platform: <str>

          # ACT node type.
          act_node_type: <str; "cloudeos" | "cvp" | "generic" | "third-party" | "tools-server" | "veos">

          # ACT instance type to use for the ACT `instance_type`. ACT uses `medium` by default for all node types.
          act_instance_type: <str; "medium" | "large" | "xlarge">

        # Custom structured config for the EOS Config schema.
        structured_config: <dict>

        # EOS CLI rendered directly on the root level of the final EOS configuration.
        raw_eos_cli: <str>
    ```

    1. Default Value

        ```yaml
        platform_settings:
          - platforms:
              - default
            feature_support:
              queue_monitor_length_notify: false
            reload_delay:
              mlag: 300
              non_mlag: 330
            digital_twin:
              platform: vEOS-lab
          - platforms:
              - 7050X3
              - 7050CX3M-32S
            feature_support:
              hardware_counter_features:
                eapol: true
              queue_monitor_length_notify: false
              sflow_subinterfaces: false
              subinterface_mtu: false
              per_interface_l2_mru: false
              errdisable_causes:
                dot1x:
                  detection: false
                  recovery: false
                dot1x_coa:
                  detection: false
                  recovery: false
                dot1x_phone_classification:
                  detection: false
                  recovery: false
                dot1x_session_replace:
                  detection: false
                error_correction_encoding:
                  detection: false
                  recovery: false
                fabric_capacity_low:
                  detection: false
                  recovery: false
                hardware_speed_group:
                  detection: false
                  recovery: false
                interface_speed:
                  detection: false
                  recovery: false
                internal_error:
                  detection: false
                  recovery: false
                port_breakout:
                  detection: false
                  recovery: false
                speed_misconfigured:
                  recovery: false
                tap_port_init:
                  recovery: false
                tapagg:
                  detection: false
                tpid:
                  detection: false
                  recovery: false
                transceiver_adapter:
                  detection: false
                  recovery: false
            reload_delay:
              mlag: 300
              non_mlag: 330
            trident_forwarding_table_partition: flexible exact-match 16384 l2-shared 98304 l3-shared 131072
            digital_twin:
              platform: vEOS-lab
          - platforms:
              - 720XP
            feature_support:
              hardware_counter_features:
                eapol: false
              poe: true
              queue_monitor_length_notify: false
              sflow_subinterfaces: false
              subinterface_mtu: false
              per_interface_l2_mru: false
              errdisable_causes:
                dot1x:
                  detection: false
                  recovery: false
                dot1x_coa:
                  detection: false
                  recovery: false
                dot1x_phone_classification:
                  detection: false
                  recovery: false
                dot1x_session_replace:
                  detection: false
                error_correction_encoding:
                  detection: false
                  recovery: false
                fabric_capacity_low:
                  detection: false
                  recovery: false
                hardware_speed_group:
                  detection: false
                  recovery: false
                interface_speed:
                  detection: false
                  recovery: false
                internal_error:
                  detection: false
                  recovery: false
                port_breakout:
                  detection: false
                  recovery: false
                speed_misconfigured:
                  recovery: false
                tap_port_init:
                  recovery: false
                tapagg:
                  detection: false
                tpid:
                  detection: false
                  recovery: false
                transceiver_adapter:
                  detection: false
                  recovery: false
            reload_delay:
              mlag: 300
              non_mlag: 330
            trident_forwarding_table_partition: flexible exact-match 16000 l2-shared 18000 l3-shared 22000
            digital_twin:
              platform: vEOS-lab
          - platforms:
              - "750"
            management_interface: Management0
            feature_support:
              hardware_counter_features:
                eapol: false
              poe: true
              queue_monitor_length_notify: false
              subinterface_mtu: false
              per_interface_mtu: false
              per_interface_l2_mru: false
              sflow_subinterfaces: false
              errdisable_causes:
                dot1x:
                  detection: false
                  recovery: false
                dot1x_coa:
                  detection: false
                  recovery: false
                dot1x_phone_classification:
                  detection: false
                  recovery: false
                dot1x_session_replace:
                  detection: false
                error_correction_encoding:
                  detection: false
                  recovery: false
                fabric_capacity_low:
                  detection: false
                  recovery: false
                hardware_speed_group:
                  detection: false
                  recovery: false
                interface_speed:
                  detection: false
                  recovery: false
                internal_error:
                  detection: false
                  recovery: false
                port_breakout:
                  detection: false
                  recovery: false
                speed_misconfigured:
                  recovery: false
                tap_port_init:
                  recovery: false
                tapagg:
                  detection: false
                tpid:
                  detection: false
                  recovery: false
                transceiver_adapter:
                  detection: false
                  recovery: false
            trident_forwarding_table_partition: flexible exact-match 16384 l2-shared 98304 l3-shared 131072
            digital_twin:
              platform: vEOS-lab
          - platforms:
              - "755"
              - "758"
              - 755-CH
              - 758-CH
            management_interface: Management0
            feature_support:
              hardware_counter_features:
                eapol: true
              poe: true
              queue_monitor_length_notify: false
              subinterface_mtu: false
              per_interface_mtu: false
              per_interface_l2_mru: false
              sflow_subinterfaces: false
              errdisable_causes:
                dot1x:
                  detection: false
                  recovery: false
                dot1x_coa:
                  detection: false
                  recovery: false
                dot1x_phone_classification:
                  detection: false
                  recovery: false
                dot1x_session_replace:
                  detection: false
                fabric_capacity_low:
                  detection: false
                  recovery: false
                switchcard_unreachable:
                  detection: false
                  recovery: false
                tap_port_init:
                  recovery: false
                tpid:
                  detection: false
                  recovery: false
            reload_delay:
              mlag: 300
              non_mlag: 330
            digital_twin:
              platform: vEOS-lab
          - platforms:
              - 720DP
              - 720DP-24S
            feature_support:
              poe: true
              queue_monitor_length_notify: false
              subinterface_mtu: false
              per_interface_mtu: false
              per_interface_l2_mru: false
              sflow_subinterfaces: false
              errdisable_causes:
                dot1x:
                  detection: false
                  recovery: false
                dot1x_coa:
                  detection: false
                  recovery: false
                dot1x_session_replace:
                  detection: false
                fabric_capacity_low:
                  detection: false
                  recovery: false
                tap_port_init:
                  recovery: false
                tpid:
                  detection: false
                  recovery: false
            reload_delay:
              mlag: 300
              non_mlag: 330
            digital_twin:
              platform: vEOS-lab
          - platforms:
              - 720DP-48S
            feature_support:
              poe: true
              queue_monitor_length_notify: false
              subinterface_mtu: false
              per_interface_mtu: false
              per_interface_l2_mru: false
              sflow_subinterfaces: false
              errdisable_causes:
                dot1x:
                  detection: false
                  recovery: false
                dot1x_coa:
                  detection: false
                  recovery: false
                dot1x_session_replace:
                  detection: false
                fabric_capacity_low:
                  detection: false
                  recovery: false
                tap_port_init:
                  recovery: false
                tapagg:
                  detection: false
                tpid:
                  detection: false
                  recovery: false
            reload_delay:
              mlag: 300
              non_mlag: 330
            digital_twin:
              platform: vEOS-lab
          - platforms:
              - 722XP
              - 722XPM.*
            feature_support:
              hardware_counter_features:
                eapol: true
              poe: true
              queue_monitor_length_notify: false
              subinterface_mtu: false
              per_interface_mtu: false
              per_interface_l2_mru: false
              sflow_subinterfaces: false
              errdisable_causes:
                dot1x:
                  detection: false
                  recovery: false
                dot1x_coa:
                  detection: false
                  recovery: false
                dot1x_phone_classification:
                  detection: false
                  recovery: false
                dot1x_session_replace:
                  detection: false
                error_correction_encoding:
                  detection: false
                  recovery: false
                fabric_capacity_low:
                  detection: false
                  recovery: false
                hardware_speed_group:
                  detection: false
                  recovery: false
                interface_speed:
                  detection: false
                  recovery: false
                internal_error:
                  detection: false
                  recovery: false
                port_breakout:
                  detection: false
                  recovery: false
                speed_misconfigured:
                  recovery: false
                tap_port_init:
                  recovery: false
                tapagg:
                  detection: false
                tpid:
                  detection: false
                  recovery: false
                transceiver_adapter:
                  detection: false
                  recovery: false
            reload_delay:
              mlag: 300
              non_mlag: 330
            digital_twin:
              platform: vEOS-lab
          - platforms:
              - 710P
            feature_support:
              poe: true
              queue_monitor_length_notify: false
              subinterface_mtu: false
              per_interface_mtu: false
              per_interface_l2_mru: false
              sflow_subinterfaces: false
              errdisable_causes:
                dot1x:
                  detection: false
                  recovery: false
                dot1x_coa:
                  detection: false
                  recovery: false
                dot1x_phone_classification:
                  detection: false
                  recovery: false
                dot1x_session_replace:
                  detection: false
                fabric_capacity_low:
                  detection: false
                  recovery: false
                tap_port_init:
                  recovery: false
                tpid:
                  detection: false
                  recovery: false
            reload_delay:
              mlag: 300
              non_mlag: 330
            digital_twin:
              platform: vEOS-lab
          - platforms:
              - 720DP-24ZS
              - 720DP-48ZS
            feature_support:
              queue_monitor_length_notify: false
              poe: true
              subinterface_mtu: false
              per_interface_l2_mru: false
              sflow_subinterfaces: false
              errdisable_causes:
                dot1x:
                  detection: false
                  recovery: false
                dot1x_coa:
                  detection: false
                  recovery: false
                dot1x_phone_classification:
                  detection: false
                  recovery: false
                dot1x_session_replace:
                  detection: false
                fabric_capacity_low:
                  detection: false
                  recovery: false
                tap_port_init:
                  recovery: false
                tpid:
                  detection: false
                  recovery: false
            reload_delay:
              mlag: 300
              non_mlag: 330
            digital_twin:
              platform: vEOS-lab
          - platforms:
              - 720DF
            feature_support:
              queue_monitor_length_notify: false
              subinterface_mtu: false
              per_interface_l2_mru: false
              sflow_subinterfaces: false
              errdisable_causes:
                dot1x:
                  detection: false
                  recovery: false
                dot1x_coa:
                  detection: false
                  recovery: false
                dot1x_phone_classification:
                  detection: false
                  recovery: false
                dot1x_session_replace:
                  detection: false
                fabric_capacity_low:
                  detection: false
                  recovery: false
                tap_port_init:
                  recovery: false
                tpid:
                  detection: false
                  recovery: false
            reload_delay:
              mlag: 300
              non_mlag: 330
            digital_twin:
              platform: vEOS-lab
          - platforms:
              - 720DT
              - 720DT-48S
              - 7010TX
            feature_support:
              queue_monitor_length_notify: false
              subinterface_mtu: false
              per_interface_mtu: false
              per_interface_l2_mru: false
              sflow_subinterfaces: false
              errdisable_causes:
                dot1x:
                  detection: false
                  recovery: false
                dot1x_coa:
                  detection: false
                  recovery: false
                dot1x_session_replace:
                  detection: false
                tap_port_init:
                  recovery: false
                dot1x_phone_classification:
                  detection: false
                  recovery: false
                fabric_capacity_low:
                  detection: false
                  recovery: false
                tpid:
                  detection: false
                  recovery: false
            reload_delay:
              mlag: 300
              non_mlag: 330
            digital_twin:
              platform: vEOS-lab
          - platforms:
              - 720DT-24S
            feature_support:
              queue_monitor_length_notify: false
              subinterface_mtu: false
              per_interface_mtu: false
              per_interface_l2_mru: false
              sflow_subinterfaces: false
              errdisable_causes:
                dot1x:
                  detection: false
                  recovery: false
                dot1x_coa:
                  detection: false
                  recovery: false
                dot1x_session_replace:
                  detection: false
                fabric_capacity_low:
                  detection: false
                  recovery: false
                tap_port_init:
                  recovery: false
                tpid:
                  detection: false
                  recovery: false
            reload_delay:
              mlag: 300
              non_mlag: 330
            digital_twin:
              platform: vEOS-lab
          - platforms:
              - 7060X5
            feature_support:
              queue_monitor_length_notify: false
              subinterface_mtu: false
              subinterface_monitor_session: false
              per_interface_l2_mru: false
              hardware_counter_features:
                acl: false
                decap_group: false
                directflow: false
                ecn: false
                flow_spec: false
                mpls_interface: false
                mpls_lfib: false
                mpls_tunnel: false
                multicast: false
                nexthop: false
                pbr: false
                pdp: false
                policing_interface: false
                qos: false
                qos_dual_rate_policer: false
                route: false
                routed_port: false
                segment_security: false
                tapagg: false
                traffic_class: false
                traffic_policy: false
                vlan: false
              sflow_subinterfaces: false
              errdisable_causes:
                dot1x:
                  detection: false
                  recovery: false
                dot1x_phone_classification:
                  detection: false
                  recovery: false
                fabric_capacity_low:
                  detection: false
                  recovery: false
                tap_port_init:
                  recovery: false
                tapagg:
                  detection: false
                tpid:
                  detection: false
                  recovery: false
            reload_delay:
              mlag: 300
              non_mlag: 330
            digital_twin:
              platform: vEOS-lab
          - platforms:
              - 7280R
              - 7280SRM-40CX2
            lag_hardware_only: true
            reload_delay:
              mlag: 900
              non_mlag: 1020
            tcam_profile: vxlan-routing
            feature_support:
              hardware_counter_features:
                eapol: true
              subinterface_mtu: false
              per_interface_l2_mtu: false
              private_vlan: false
              errdisable_causes:
                acl:
                  recovery: false
                dot1x:
                  detection: false
                  recovery: false
                dot1x_phone_classification:
                  detection: false
                  recovery: false
                fabric_capacity_low:
                  detection: false
                  recovery: false
                port_breakout:
                  detection: false
                  recovery: false
                storm_control:
                  detection: false
                  recovery: false
                stuck_queue:
                  recovery: false
                switchcard_unreachable:
                  detection: false
                  recovery: false
                tapagg:
                  detection: false
                tpid:
                  detection: false
                  recovery: false
            digital_twin:
              platform: vEOS-lab
          - platforms:
              - 7280R2
              - 7280CR2M-30
              - 7280SRAM-48C6
            lag_hardware_only: true
            reload_delay:
              mlag: 900
              non_mlag: 1020
            tcam_profile: vxlan-routing
            feature_support:
              hardware_counter_features:
                eapol: true
              subinterface_mtu: false
              per_interface_l2_mtu: false
              private_vlan: false
              errdisable_causes:
                acl:
                  recovery: false
                dot1x:
                  detection: false
                  recovery: false
                dot1x_phone_classification:
                  detection: false
                  recovery: false
                error_correction_encoding:
                  detection: false
                  recovery: false
                fabric_capacity_low:
                  detection: false
                  recovery: false
                hardware_speed_group:
                  detection: false
                  recovery: false
                interface_speed:
                  detection: false
                  recovery: false
                internal_error:
                  detection: false
                  recovery: false
                port_breakout:
                  detection: false
                  recovery: false
                storm_control:
                  detection: false
                  recovery: false
                stuck_queue:
                  recovery: false
                switchcard_unreachable:
                  detection: false
                  recovery: false
                tpid:
                  detection: false
                  recovery: false
                transceiver_adapter:
                  detection: false
                  recovery: false
            digital_twin:
              platform: vEOS-lab
          - platforms:
              - 7020R
            lag_hardware_only: true
            reload_delay:
              mlag: 900
              non_mlag: 1020
            tcam_profile: vxlan-routing
            feature_support:
              hardware_counter_features:
                eapol: false
              subinterface_mtu: false
              subinterface_monitor_session: false
              per_interface_l2_mtu: false
              private_vlan: false
              errdisable_causes:
                acl:
                  recovery: false
                dot1x:
                  detection: false
                  recovery: false
                dot1x_phone_classification:
                  detection: false
                  recovery: false
                error_correction_encoding:
                  detection: false
                  recovery: false
                fabric_capacity_low:
                  detection: false
                  recovery: false
                hardware_speed_group:
                  detection: false
                  recovery: false
                interface_speed:
                  detection: false
                  recovery: false
                internal_error:
                  detection: false
                  recovery: false
                port_breakout:
                  detection: false
                  recovery: false
                storm_control:
                  detection: false
                  recovery: false
                stuck_queue:
                  recovery: false
                switchcard_unreachable:
                  detection: false
                  recovery: false
                tapagg:
                  detection: false
                tpid:
                  detection: false
                  recovery: false
                transceiver_adapter:
                  detection: false
                  recovery: false
            digital_twin:
              platform: vEOS-lab
          - platforms:
              - 7020R4.*
            lag_hardware_only: true
            reload_delay:
              mlag: 900
              non_mlag: 1020
            tcam_profile: vxlan-routing
            feature_support:
              hardware_counter_features:
                eapol: true
              subinterface_mtu: false
              subinterface_monitor_session: false
              per_interface_l2_mtu: false
              private_vlan: false
          - platforms:
              - 7280R4.*
            lag_hardware_only: true
            reload_delay:
              mlag: 900
              non_mlag: 1020
            tcam_profile: vxlan-routing
            feature_support:
              hardware_counter_features:
                eapol: true
              subinterface_mtu: false
              per_interface_l2_mtu: false
              private_vlan: false
          - platforms:
              - 7280R3
              - 7280.*R3.*
            reload_delay:
              mlag: 900
              non_mlag: 1020
            tcam_profile: vxlan-routing
            feature_support:
              hardware_counter_features:
                eapol: true
              evpn_gateway_all_active_multihoming: true
              evpn_gateway_rd_rt_rewrite: true
              per_interface_l2_mtu: false
              private_vlan: false
              errdisable_causes:
                acl:
                  recovery: false
                dot1x:
                  detection: false
                  recovery: false
                error_correction_encoding:
                  detection: false
                  recovery: false
                hardware_speed_group:
                  detection: false
                  recovery: false
                interface_speed:
                  detection: false
                  recovery: false
                internal_error:
                  detection: false
                  recovery: false
                port_breakout:
                  detection: false
                  recovery: false
                storm_control:
                  detection: false
                  recovery: false
                stuck_queue:
                  recovery: false
                switchcard_unreachable:
                  detection: false
                  recovery: false
                tap_port_init:
                  recovery: false
                tapagg:
                  detection: false
                transceiver_adapter:
                  detection: false
                  recovery: false
              subinterface_monitor_session: false
            digital_twin:
              platform: vEOS-lab
          - platforms:
              - 7388X5
            feature_support:
              queue_monitor_length_notify: false
              subinterface_mtu: false
              subinterface_monitor_session: false
              per_interface_l2_mru: false
              hardware_counter_features:
                acl: false
                decap_group: false
                directflow: false
                ecn: false
                flow_spec: false
                mpls_interface: false
                mpls_lfib: false
                mpls_tunnel: false
                multicast: false
                nexthop: false
                pbr: false
                pdp: false
                policing_interface: false
                qos: false
                qos_dual_rate_policer: false
                route: false
                routed_port: false
                segment_security: false
                tapagg: false
                traffic_class: false
                traffic_policy: false
                vlan: false
                eapol: false
              sflow_subinterfaces: false
              errdisable_causes:
                dot1x:
                  detection: false
                  recovery: false
                dot1x_phone_classification:
                  detection: false
                  recovery: false
                fabric_capacity_low:
                  detection: false
                  recovery: false
                tap_port_init:
                  recovery: false
                tapagg:
                  detection: false
                tpid:
                  detection: false
                  recovery: false
            management_interface: Management0
            reload_delay:
              mlag: 300
              non_mlag: 330
            digital_twin:
              platform: vEOS-lab
          - platforms:
              - 7500R
            lag_hardware_only: true
            management_interface: Management0
            reload_delay:
              mlag: 900
              non_mlag: 1020
            tcam_profile: vxlan-routing
            feature_support:
              hardware_counter_features:
                eapol: true
              subinterface_mtu: false
              per_interface_l2_mtu: false
              private_vlan: false
              errdisable_causes:
                acl:
                  recovery: false
                dot1x:
                  detection: false
                  recovery: false
                dot1x_phone_classification:
                  detection: false
                  recovery: false
                error_correction_encoding:
                  detection: false
                  recovery: false
                fabric_capacity_low:
                  detection: false
                  recovery: false
                hardware_speed_group:
                  detection: false
                  recovery: false
                interface_speed:
                  detection: false
                  recovery: false
                internal_error:
                  detection: false
                  recovery: false
                port_breakout:
                  detection: false
                  recovery: false
                storm_control:
                  detection: false
                  recovery: false
                stuck_queue:
                  recovery: false
                switchcard_unreachable:
                  detection: false
                  recovery: false
                tapagg:
                  detection: false
                tpid:
                  detection: false
                  recovery: false
                transceiver_adapter:
                  detection: false
                  recovery: false
            digital_twin:
              platform: vEOS-lab
          - platforms:
              - 7500R2
            lag_hardware_only: true
            management_interface: Management0
            reload_delay:
              mlag: 900
              non_mlag: 1020
            tcam_profile: vxlan-routing
            feature_support:
              hardware_counter_features:
                eapol: true
              subinterface_mtu: false
              subinterface_monitor_session: false
              per_interface_l2_mtu: false
              private_vlan: false
              errdisable_causes:
                acl:
                  recovery: false
                dot1x_coa:
                  detection: false
                  recovery: false
                dot1x_phone_classification:
                  detection: false
                  recovery: false
                dot1x_session_replace:
                  detection: false
                  recovery: false
                error_correction_encoding:
                  detection: false
                  recovery: false
                fabric_capacity_low:
                  detection: false
                  recovery: false
                hardware_speed_group:
                  detection: false
                  recovery: false
                interface_speed:
                  detection: false
                  recovery: false
                internal_error:
                  detection: false
                  recovery: false
                port_breakout:
                  detection: false
                  recovery: false
                storm_control:
                  detection: false
                  recovery: false
                stuck_queue:
                  recovery: false
                switchcard_unreachable:
                  detection: false
                  recovery: false
                tpid:
                  detection: false
                  recovery: false
                transceiver_adapter:
                  detection: false
                  recovery: false
            digital_twin:
              platform: vEOS-lab
          - platforms:
              - 7500R3
            management_interface: Management0
            reload_delay:
              mlag: 900
              non_mlag: 1020
            tcam_profile: vxlan-routing
            feature_support:
              hardware_counter_features:
                eapol: false
              per_interface_l2_mtu: false
              evpn_gateway_all_active_multihoming: true
              evpn_gateway_rd_rt_rewrite: true
              private_vlan: false
              errdisable_causes:
                acl:
                  recovery: false
                dot1x_coa:
                  detection: false
                  recovery: false
                dot1x_phone_classification:
                  detection: false
                  recovery: false
                error_correction_encoding:
                  detection: false
                  recovery: false
                fabric_capacity_low:
                  detection: false
                  recovery: false
                hardware_speed_group:
                  detection: false
                  recovery: false
                interface_speed:
                  detection: false
                  recovery: false
                internal_error:
                  detection: false
                  recovery: false
                port_breakout:
                  detection: false
                  recovery: false
                storm_control:
                  detection: false
                  recovery: false
                stuck_queue:
                  recovery: false
                switchcard_unreachable:
                  detection: false
                  recovery: false
                tpid:
                  detection: false
                  recovery: false
                transceiver_adapter:
                  detection: false
                  recovery: false
              subinterface_monitor_session: false
            digital_twin:
              platform: vEOS-lab
          - platforms:
              - 7800R4.*
            management_interface: Management0
            reload_delay:
              mlag: 900
              non_mlag: 1020
            tcam_profile: vxlan-routing
            feature_support:
              hardware_counter_features:
                eapol: true
              per_interface_l2_mtu: false
              evpn_gateway_all_active_multihoming: true
              evpn_gateway_rd_rt_rewrite: true
              private_vlan: false
          - platforms:
              - 7800R3
              - 7800R3.*
            management_interface: Management0
            reload_delay:
              mlag: 900
              non_mlag: 1020
            tcam_profile: vxlan-routing
            feature_support:
              hardware_counter_features:
                eapol: true
              per_interface_l2_mtu: false
              evpn_gateway_all_active_multihoming: true
              evpn_gateway_rd_rt_rewrite: true
              private_vlan: false
              errdisable_causes:
                acl:
                  recovery: false
                dot1x:
                  detection: false
                  recovery: false
                fabric_capacity_low:
                  detection: false
                  recovery: false
                storm_control:
                  detection: false
                  recovery: false
                stuck_queue:
                  recovery: false
                switchcard_unreachable:
                  detection: false
                  recovery: false
                tap_port_init:
                  recovery: false
                tapagg:
                  detection: false
                tpid:
                  detection: false
                  recovery: false
              subinterface_monitor_session: false
            digital_twin:
              platform: vEOS-lab
          - platforms:
              - 7358X4
            management_interface: Management1/1
            reload_delay:
              mlag: 300
              non_mlag: 330
            feature_support:
              queue_monitor_length_notify: false
              interface_storm_control: true
              subinterface_mtu: false
              per_interface_l2_mru: false
              bgp_update_wait_for_convergence: true
              bgp_update_wait_install: true
              sflow_subinterfaces: false
              errdisable_causes:
                dot1x:
                  detection: false
                  recovery: false
                error_correction_encoding:
                  detection: false
                  recovery: false
                fabric_capacity_low:
                  detection: false
                  recovery: false
                hardware_speed_group:
                  detection: false
                  recovery: false
                interface_speed:
                  detection: false
                  recovery: false
                internal_error:
                  detection: false
                  recovery: false
                port_breakout:
                  detection: false
                  recovery: false
                speed_misconfigured:
                  recovery: false
                tap_port_init:
                  recovery: false
                tpid:
                  detection: false
                  recovery: false
                transceiver_adapter:
                  detection: false
                  recovery: false
            digital_twin:
              platform: vEOS-lab
          - platforms:
              - 7368X4
            management_interface: Management0
            reload_delay:
              mlag: 300
              non_mlag: 330
            feature_support:
              subinterface_mtu: false
              per_interface_l2_mru: false
              sflow_subinterfaces: false
              errdisable_causes:
                dot1x:
                  detection: false
                  recovery: false
                error_correction_encoding:
                  detection: false
                  recovery: false
                fabric_capacity_low:
                  detection: false
                  recovery: false
                hardware_speed_group:
                  detection: false
                  recovery: false
                interface_speed:
                  detection: false
                  recovery: false
                internal_error:
                  detection: false
                  recovery: false
                port_breakout:
                  detection: false
                  recovery: false
                speed_misconfigured:
                  recovery: false
                tap_port_init:
                  recovery: false
                tpid:
                  detection: false
                  recovery: false
                transceiver_adapter:
                  detection: false
                  recovery: false
            digital_twin:
              platform: vEOS-lab
          - platforms:
              - 7300X3
            management_interface: Management0
            reload_delay:
              mlag: 1200
              non_mlag: 1320
            feature_support:
              subinterface_mtu: false
              per_interface_l2_mru: false
              sflow_subinterfaces: false
              errdisable_causes:
                dot1x_coa:
                  detection: false
                  recovery: false
                dot1x_phone_classification:
                  detection: false
                  recovery: false
                error_correction_encoding:
                  detection: false
                  recovery: false
                fabric_capacity_low:
                  detection: false
                  recovery: false
                hardware_speed_group:
                  detection: false
                  recovery: false
                interface_speed:
                  detection: false
                  recovery: false
                internal_error:
                  detection: false
                  recovery: false
                port_breakout:
                  detection: false
                  recovery: false
                speed_misconfigured:
                  recovery: false
                storm_control:
                  detection: false
                  recovery: false
                stuck_queue:
                  recovery: false
                switchcard_unreachable:
                  detection: false
                  recovery: false
                tap_port_init:
                  recovery: false
                tpid:
                  detection: false
                  recovery: false
                transceiver_adapter:
                  detection: false
                  recovery: false
                xcvr_misconfigured:
                  detection: false
                  recovery: false
                xcvr_overheat:
                  detection: false
                  recovery: false
                xcvr_power_unsupported:
                  detection: false
                  recovery: false
                xcvr_unsupported:
                  recovery: false
            trident_forwarding_table_partition: flexible exact-match 16384 l2-shared 98304 l3-shared 131072
            digital_twin:
              platform: vEOS-lab
          - platforms:
              - VEOS
              - VEOS-LAB
              - vEOS
              - vEOS-lab
            feature_support:
              hardware_counter_features:
                eapol: false
              address_locking:
                ipv6_enforcement_disabled: false
                ipv6_ethernet_interface: false
                ipv6_vlan: false
              dot1x_mac_based_access_list: false
              bgp_update_wait_for_convergence: false
              bgp_update_wait_install: false
              interface_storm_control: false
              explicit_interface_speed_auto_mode: false
              queue_monitor_length_notify: false
              subinterface_mtu: false
              per_interface_l2_mtu: false
              per_interface_l2_mru: false
              evpn_gateway_all_active_multihoming: true
              evpn_gateway_rd_rt_rewrite: true
              sflow_subinterfaces: false
              hardware_validation: false
              errdisable_causes:
                dot1x:
                  detection: false
                  recovery: false
                dot1x_coa:
                  detection: false
                  recovery: false
                dot1x_phone_classification:
                  detection: false
                  recovery: false
                dot1x_session_replace:
                  detection: false
                error_correction_encoding:
                  detection: false
                  recovery: false
                fabric_capacity_low:
                  detection: false
                  recovery: false
                hardware_speed_group:
                  detection: false
                  recovery: false
                interface_speed:
                  detection: false
                  recovery: false
                internal_error:
                  detection: false
                  recovery: false
                port_breakout:
                  detection: false
                  recovery: false
                speed_misconfigured:
                  recovery: false
                storm_control:
                  detection: false
                  recovery: false
                stuck_queue:
                  recovery: false
                switchcard_unreachable:
                  detection: false
                  recovery: false
                tap_port_init:
                  recovery: false
                tpid:
                  detection: false
                  recovery: false
                transceiver_adapter:
                  detection: false
                  recovery: false
                xcvr_misconfigured:
                  detection: false
                  recovery: false
                xcvr_overheat:
                  detection: false
                  recovery: false
                xcvr_power_unsupported:
                  detection: false
                  recovery: false
                xcvr_unsupported:
                  recovery: false
              subinterface_monitor_session: false
            reload_delay:
              mlag: 300
              non_mlag: 330
            digital_twin:
              act_node_type: veos
          - platforms:
              - CEOS
              - cEOS
              - ceos
              - cEOSLab
            feature_support:
              hardware_counter_features:
                eapol: false
              address_locking:
                ipv6_enforcement_disabled: false
                ipv6_ethernet_interface: false
                ipv6_vlan: false
              dot1x_mac_based_access_list: false
              bgp_update_wait_for_convergence: false
              bgp_update_wait_install: false
              interface_storm_control: false
              explicit_interface_speed_auto_mode: false
              queue_monitor_length_notify: false
              subinterface_mtu: false
              per_interface_l2_mtu: false
              per_interface_l2_mru: false
              evpn_gateway_all_active_multihoming: true
              evpn_gateway_rd_rt_rewrite: true
              sflow_subinterfaces: false
              hardware_validation: false
              errdisable_causes:
                dot1x:
                  detection: false
                  recovery: false
                dot1x_coa:
                  detection: false
                  recovery: false
                dot1x_phone_classification:
                  detection: false
                  recovery: false
                dot1x_session_replace:
                  detection: false
                error_correction_encoding:
                  detection: false
                  recovery: false
                fabric_capacity_low:
                  detection: false
                  recovery: false
                hardware_speed_group:
                  detection: false
                  recovery: false
                interface_speed:
                  detection: false
                  recovery: false
                internal_error:
                  detection: false
                  recovery: false
                port_breakout:
                  detection: false
                  recovery: false
                speed_misconfigured:
                  recovery: false
                storm_control:
                  detection: false
                  recovery: false
                stuck_queue:
                  recovery: false
                switchcard_unreachable:
                  detection: false
                  recovery: false
                tap_port_init:
                  recovery: false
                tpid:
                  detection: false
                  recovery: false
                transceiver_adapter:
                  detection: false
                  recovery: false
                xcvr_misconfigured:
                  detection: false
                  recovery: false
                xcvr_overheat:
                  detection: false
                  recovery: false
                xcvr_power_unsupported:
                  detection: false
                  recovery: false
                xcvr_unsupported:
                  recovery: false
              subinterface_monitor_session: false
            management_interface: Management1
            reload_delay:
              mlag: 300
              non_mlag: 330
            digital_twin:
              act_node_type: veos
          - platforms:
              - CloudEOS
            feature_support:
              hardware_counter_features:
                eapol: false
              dot1x_mac_based_access_list: false
              bgp_update_wait_install: false
              interface_storm_control: false
              explicit_interface_speed_auto_mode: false
              per_interface_l2_mru: false
              queue_monitor_length_notify: false
              sflow: false
              hardware_validation: false
              errdisable_causes:
                acl:
                  detection: false
                  recovery: false
                dot1x:
                  detection: false
                  recovery: false
                error_correction_encoding:
                  detection: false
                  recovery: false
                fabric_capacity_low:
                  detection: false
                  recovery: false
                hardware_speed_group:
                  detection: false
                  recovery: false
                interface_speed:
                  detection: false
                  recovery: false
                internal_error:
                  detection: false
                  recovery: false
                port_breakout:
                  detection: false
                  recovery: false
                speed_misconfigured:
                  recovery: false
                storm_control:
                  detection: false
                  recovery: false
                stuck_queue:
                  recovery: false
                switchcard_unreachable:
                  detection: false
                  recovery: false
                tap_port_init:
                  recovery: false
                tpid:
                  detection: false
                  recovery: false
                transceiver_adapter:
                  detection: false
                  recovery: false
                xcvr_misconfigured:
                  detection: false
                  recovery: false
                xcvr_overheat:
                  detection: false
                  recovery: false
                xcvr_power_unsupported:
                  detection: false
                  recovery: false
                xcvr_unsupported:
                  recovery: false
              subinterface_monitor_session: false
            p2p_uplinks_mtu: 9194
            digital_twin:
              act_node_type: cloudeos
          - platforms:
              - AWE-5310
              - AWE-7230R
            feature_support:
              bgp_update_wait_for_convergence: true
              bgp_update_wait_install: false
              interface_storm_control: false
              queue_monitor_length_notify: false
              subinterface_mtu: false
              subinterface_monitor_session: false
              per_interface_l2_mru: false
              platform_sfe_interface_profile:
                supported: true
                max_rx_queues: 6
              sflow: false
              errdisable_causes:
                acl:
                  detection: false
                  recovery: false
                dot1x:
                  detection: false
                  recovery: false
                error_correction_encoding:
                  detection: false
                  recovery: false
                fabric_capacity_low:
                  detection: false
                  recovery: false
                hardware_speed_group:
                  detection: false
                  recovery: false
                interface_speed:
                  detection: false
                  recovery: false
                internal_error:
                  detection: false
                  recovery: false
                port_breakout:
                  detection: false
                  recovery: false
                storm_control:
                  detection: false
                  recovery: false
                stuck_queue:
                  recovery: false
                switchcard_unreachable:
                  detection: false
                  recovery: false
                tap_port_init:
                  recovery: false
                tpid:
                  detection: false
                  recovery: false
                transceiver_adapter:
                  detection: false
                  recovery: false
            management_interface: Management1/1
            p2p_uplinks_mtu: 9194
            digital_twin:
              platform: CloudEOS
          - platforms:
              - AWE-5510
              - AWE-7250R
            feature_support:
              bgp_update_wait_for_convergence: true
              bgp_update_wait_install: false
              interface_storm_control: false
              queue_monitor_length_notify: false
              subinterface_mtu: false
              subinterface_monitor_session: false
              per_interface_l2_mru: false
              platform_sfe_interface_profile:
                supported: true
                max_rx_queues: 16
              sflow: false
              errdisable_causes:
                acl:
                  detection: false
                  recovery: false
                dot1x:
                  detection: false
                  recovery: false
                dot1x_phone_classification:
                  detection: false
                  recovery: false
                error_correction_encoding:
                  detection: false
                  recovery: false
                fabric_capacity_low:
                  detection: false
                  recovery: false
                hardware_speed_group:
                  detection: false
                  recovery: false
                interface_speed:
                  detection: false
                  recovery: false
                internal_error:
                  detection: false
                  recovery: false
                port_breakout:
                  detection: false
                  recovery: false
                storm_control:
                  detection: false
                  recovery: false
                stuck_queue:
                  recovery: false
                switchcard_unreachable:
                  detection: false
                  recovery: false
                tap_port_init:
                  recovery: false
                tpid:
                  detection: false
                  recovery: false
                transceiver_adapter:
                  detection: false
                  recovery: false
            management_interface: Management1/1
            p2p_uplinks_mtu: 9194
            digital_twin:
              platform: CloudEOS
          - platforms:
              - AWE-7220R
            feature_support:
              bgp_update_wait_for_convergence: true
              bgp_update_wait_install: false
              interface_storm_control: false
              queue_monitor_length_notify: false
              poe: true
              per_interface_l2_mru: false
              sflow: false
              errdisable_causes:
                acl:
                  detection: false
                  recovery: false
                dot1x:
                  detection: false
                  recovery: false
                error_correction_encoding:
                  detection: false
                  recovery: false
                fabric_capacity_low:
                  detection: false
                  recovery: false
                hardware_speed_group:
                  detection: false
                  recovery: false
                interface_speed:
                  detection: false
                  recovery: false
                internal_error:
                  detection: false
                  recovery: false
                port_breakout:
                  detection: false
                  recovery: false
                storm_control:
                  detection: false
                  recovery: false
                stuck_queue:
                  recovery: false
                switchcard_unreachable:
                  detection: false
                  recovery: false
                tap_port_init:
                  recovery: false
                tapagg:
                  detection: false
                tpid:
                  detection: false
                  recovery: false
                transceiver_adapter:
                  detection: false
                  recovery: false
              subinterface_monitor_session: false
            management_interface: Management1
            p2p_uplinks_mtu: 9194
            digital_twin:
              platform: CloudEOS
        ```
