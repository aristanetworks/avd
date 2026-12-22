# Copyright (c) 2023-2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

from collections import defaultdict
from functools import cached_property
from re import fullmatch
from typing import TYPE_CHECKING, Protocol

from pyavd._eos_cli_config_gen.schema import EosCliConfigGen
from pyavd._eos_designs.structured_config.structured_config_generator import (
    StructuredConfigGenerator,
    StructuredConfigGeneratorProtocol,
    structured_config_contributor,
)
from pyavd._errors import (
    AristaAvdHostDuplicateDataError,
    AristaAvdHostInvalidInputsError,
    AristaAvdHostMissingVariableError,
    AristaAvdInvalidInputsError,
    AvdHostDeprecationWarning,
)
from pyavd._utils.default import default
from pyavd._utils.get import get_v2
from pyavd.j2filters import natural_sort

from .aaa_settings import AaaSettingsMixin
from .address_locking import AddressLockingMixin
from .daemon_terminattr import DaemonTerminattrMixin
from .dns_settings import DnsSettingsMixin
from .dot1x import Dot1xMixin
from .errdisable import ErrDisableMixin
from .logging import LoggingMixin
from .management_interface import ManagementInterfaceMixin
from .management_ssh import ManagementSshMixin
from .monitor_connectivity import MonitorConnectivityMixin
from .monitor_sessions import MonitorSessionsMixin
from .ntp import NtpMixin
from .platform_mixin import PlatformMixin
from .ptp import PtpMixin
from .router_bgp import RouterBgpMixin
from .router_general import RouterGeneralMixin
from .snmp_server import SnmpServerMixin
from .system import SystemMixin
from .utils import UtilsMixin

if TYPE_CHECKING:
    from pyavd._eos_designs.schema import EosDesigns


class AvdStructuredConfigBaseProtocol(
    AaaSettingsMixin,
    AddressLockingMixin,
    DaemonTerminattrMixin,
    DnsSettingsMixin,
    Dot1xMixin,
    ErrDisableMixin,
    ManagementInterfaceMixin,
    LoggingMixin,
    ManagementSshMixin,
    MonitorConnectivityMixin,
    NtpMixin,
    PtpMixin,
    SnmpServerMixin,
    SystemMixin,
    RouterBgpMixin,
    RouterGeneralMixin,
    PlatformMixin,
    MonitorSessionsMixin,
    UtilsMixin,
    StructuredConfigGeneratorProtocol,
    Protocol,
):
    """
    Protocol for the AvdStructuredConfig Class, which is imported by "get_structured_config" to render parts of the structured config.

    "get_structured_config" imports, instantiates and run the .render() method on the class.
    .render() runs all class methods not starting with _ and of type @cached property and inserts the returned data into
    a dict with the name of the method as key. This means that each key in the final dict corresponds to a method.

    The Class uses StructuredConfigGenerator, as the base class, to inherit the _hostvars, keys and other attributes.
    Other methods are included as "Mixins" to make the files more manageable.

    The order of the @cached_properties methods imported from Mixins will also control the order in the output.
    """

    @structured_config_contributor
    def hostname(self) -> None:
        self.structured_config.hostname = self.shared_utils.hostname

    @structured_config_contributor
    def eos_config_future(self) -> None:
        """Carry EOS Config future settings into the structured config for rendering."""
        if isinstance(future_settings := self.inputs._get_defined_attr("eos_config_future"), EosCliConfigGen.EosConfigFuture):
            self.structured_config.eos_config_future = future_settings._deepcopy()

    @structured_config_contributor
    def static_routes(self) -> None:
        """static_routes set based on mgmt_gateway, mgmt_destination_networks and mgmt_interface_vrf."""
        # Skip static routes when DHCP is expected to provide the default route,
        # since DHCP will provide the default route
        if self.shared_utils.oob_mgmt_ip == "dhcp" and self.shared_utils.mgmt_ip_dhcp_accept_default_route:
            return

        # Future behavior: skip OOB IPv4 static route rendering when no OOB IPv4 management address is configured.
        if self.inputs.avd_design_future.only_configure_oob_mgmt_vrf_and_ipv4_static_routes_when_used and self.shared_utils.oob_mgmt_ip is None:
            return

        if self.shared_utils.oob_mgmt_gateway is None:
            return

        self.structured_config_utils.set_once_oob_mgmt_vrf()

        if self.inputs.mgmt_destination_networks:
            for mgmt_destination_network in self.inputs.mgmt_destination_networks:
                self.structured_config.static_routes.append_new(
                    vrf=self.shared_utils.mgmt_interface_vrf, prefix=mgmt_destination_network, next_hop=self.shared_utils.oob_mgmt_gateway
                )
        else:
            self.structured_config.static_routes.append_new(
                vrf=self.shared_utils.mgmt_interface_vrf, prefix="0.0.0.0/0", next_hop=self.shared_utils.oob_mgmt_gateway
            )

    @structured_config_contributor
    def ipv6_static_routes(self) -> None:
        """ipv6_static_routes set based on ipv6_mgmt_gateway, ipv6_mgmt_destination_networks and mgmt_interface_vrf."""
        if self.shared_utils.ipv6_mgmt_gateway is None or self.shared_utils.ipv6_mgmt_ip is None:
            return

        if self.shared_utils.ipv6_mgmt_ip == "auto-config" and self.shared_utils.ipv6_mgmt_ip_auto_config_accept_default_route:
            return

        if self.inputs.ipv6_mgmt_destination_networks:
            for mgmt_destination_network in self.inputs.ipv6_mgmt_destination_networks:
                self.structured_config.ipv6_static_routes.append_new(
                    vrf=self.shared_utils.mgmt_interface_vrf, prefix=mgmt_destination_network, next_hop=self.shared_utils.ipv6_mgmt_gateway
                )
            return

        self.structured_config.ipv6_static_routes.append_new(
            vrf=self.shared_utils.mgmt_interface_vrf, prefix="::/0", next_hop=self.shared_utils.ipv6_mgmt_gateway
        )

    @structured_config_contributor
    def service_routing_protocols_model(self) -> None:
        """service_routing_protocols_model set to 'multi-agent'."""
        self.structured_config.service_routing_protocols_model = "multi-agent"

    @structured_config_contributor
    def ip_routing(self) -> None:
        """Set ip_routing, ip_routing_ipv6_interfaces and ipv6_unicast_routing based on underlay_rfc5549 variable."""
        if not self.shared_utils.underlay_router and not self.shared_utils.node_config.always_configure_ip_routing:
            return

        if self.inputs.underlay_rfc5549 or self.shared_utils.underlay_ipv6:
            self.structured_config.ipv6_unicast_routing = True
        # With the shared peer group, IPv4 is also activated on the MLAG underlay neighbor in the default VRF,
        # so IPv4 routes received with IPv6 next hops require 'ip routing ipv6 interfaces' globally.
        mlag_ipv4_over_ipv6_numbered = (
            self.inputs.avd_design_future.fix_mlag_ibgp_peering_vrfs_address_families
            and self.inputs.overlay_mlag_rfc5549
            and self.shared_utils.mlag_l3
            and self.shared_utils.underlay_ipv6_numbered
            and not self.shared_utils.use_separate_peer_group_for_mlag_vrfs
        )
        if self.inputs.underlay_rfc5549 or mlag_ipv4_over_ipv6_numbered:
            self.structured_config.ip_routing_ipv6_interfaces = True
        else:
            self.structured_config.ip_routing = True

    @structured_config_contributor
    def router_multicast(self) -> None:
        """router_multicast set based on underlay_multicast_<>, underlay_router and switch.evpn_multicast facts."""
        if not self.shared_utils.any_multicast_enabled:
            return

        self.structured_config.router_multicast.ipv4.routing = True
        if self.shared_utils.evpn_multicast:
            self.structured_config.router_multicast.ipv4.software_forwarding = "sfe"

    @structured_config_contributor
    def hardware_counters(self) -> None:
        """
        Set hardware_counters.

        Contributing data sources:
          - hardware_counters.features variable.
          - platform_settings.feature_support.hardware_counters fact.
          - platform_settings.feature_support.hardware_counter_features fact.
        """
        if not self.inputs.hardware_counters:
            return
        if not self.shared_utils.platform_settings.feature_support.hardware_counters:
            # Since we use the same data model in eos_cli_config_gen, it would pick up the input vars unless we explicitly set it to null.
            self.custom_structured_configs.nested.hardware_counters = EosCliConfigGen.HardwareCounters._from_null()
            return
        hardware_counters = self.inputs.hardware_counters._deepcopy()

        # Filter different hardware counter features based on the platform supportability
        hardware_counters.features = hardware_counters.features._filtered(
            lambda feature: get_v2(
                self.shared_utils.platform_settings.feature_support.hardware_counter_features,
                feature.name.replace(" ", "_").replace("-", "_"),
                # Assume all uncovered/new features are supported
                default=True,
            )
        )
        # Use case where all specific features are filtered out leaving an empty list
        if not hardware_counters.features:
            # Since we use the same data model in eos_cli_config_gen, it would pick up the input vars unless we explicitly set it to null.
            self.custom_structured_configs.nested.hardware_counters.features = EosCliConfigGen.HardwareCounters.Features._from_null()
            return

        self.structured_config.hardware_counters = hardware_counters

    @structured_config_contributor
    def hardware(self) -> None:
        """
        Hardware set based on platform_speed_groups variable and switch.platform fact.

        Converting nested dict to list of dict to support avd_v4.0.
        """
        if not self.shared_utils.platform_settings.feature_support.hardware_speed_group:
            return
        platform_speed_groups = self.inputs.platform_speed_groups
        switch_platform = self.shared_utils.platform
        if not platform_speed_groups or switch_platform is None:
            return

        if switch_platform not in platform_speed_groups:
            return

        tmp_speed_groups = {}
        for speed in platform_speed_groups[switch_platform].speeds._natural_sorted():
            for speed_group in speed.speed_groups:
                tmp_speed_groups[speed_group] = speed.speed

        if tmp_speed_groups:
            for speed_group in natural_sort(tmp_speed_groups):
                self.structured_config.hardware.speed_groups.append_new(speed_group=speed_group, serdes=tmp_speed_groups[speed_group])

    @structured_config_contributor
    def vlan_internal_order(self) -> None:
        """
        vlan_internal_order set based on internal_vlan_order data-model.

        TODO: Add platform_setting to control this.
        """
        if self.shared_utils.wan_role:
            return

        self.structured_config.vlan_internal_order = self.inputs.internal_vlan_order._cast_as(EosCliConfigGen.VlanInternalOrder)

    @structured_config_contributor
    def vlans(self) -> None:
        """Suspend vlans set based on general_settings.suspended_vlans data-model."""
        if not (suspended_vlans := self.inputs.general_settings.suspended_vlans):
            return

        for vlan in suspended_vlans:
            self.structured_config.vlans.append_new(id=vlan.id, name=vlan.name, state="suspend")

    @structured_config_contributor
    def config_end(self) -> None:
        """config_end is always set to match EOS default config and historic configs."""
        self.structured_config.config_end = True

    @structured_config_contributor
    def transceiver_qsfp_default_mode_4x10(self) -> None:
        """
        transceiver_qsfp_default_mode_4x10 is on for all devices except WAN routers.

        TODO: Add platform_setting to control this.
        """
        self.structured_config.transceiver_qsfp_default_mode_4x10 = not self.shared_utils.is_wan_router

    @structured_config_contributor
    def event_monitor(self) -> None:
        """event_monitor set based on event_monitor data-model."""
        self.structured_config.event_monitor = self.inputs.event_monitor

    @structured_config_contributor
    def event_handlers(self) -> None:
        """event_handlers set based on event_handlers data-model."""
        self.structured_config.event_handlers = self.inputs.event_handlers

    @structured_config_contributor
    def load_interval(self) -> None:
        """load_interval set based on load_interval_default variable."""
        self.structured_config.load_interval = self.inputs.load_interval

    @structured_config_contributor
    def queue_monitor_length(self) -> None:
        """
        Set queue_monitor_length.

        Contributing data sources:
          - queue_monitor_length data-model
          - platform_settings.feature_support.queue_monitor fact
          - platform_settings.feature_support.queue_monitor_length_notify fact.
        """
        if not self.inputs.queue_monitor_length:
            return
        if not self.shared_utils.platform_settings.feature_support.queue_monitor:
            # Since we use the same data model in eos_cli_config_gen, it would pick up the input vars unless we explicitly set it to null.
            self.custom_structured_configs.nested.queue_monitor_length = EosCliConfigGen.QueueMonitorLength._from_null()
            return

        # Remove notifying key if not supported by the platform settings.
        queue_monitor_length = self.inputs.queue_monitor_length._cast_as(EosCliConfigGen.QueueMonitorLength)
        if not self.shared_utils.platform_settings.feature_support.queue_monitor_length_notify and queue_monitor_length.notifying:
            del queue_monitor_length.notifying
        self.structured_config.queue_monitor_length = queue_monitor_length

    @structured_config_contributor
    def redundancy(self) -> None:
        """Redundancy set based on redundancy data-model."""
        if self.inputs.redundancy.protocol:
            self.structured_config.redundancy.protocol = self.inputs.redundancy.protocol

    @structured_config_contributor
    def interface_defaults(self) -> None:
        """interface_defaults set based on default_interface_mtu."""
        if self.shared_utils.default_interface_mtu is not None:
            self.structured_config.interface_defaults.mtu = self.shared_utils.default_interface_mtu
        if self.inputs.general_settings.interface_defaults.ethernet_shutdown:
            self.structured_config.interface_defaults.ethernet.shutdown = True

    @structured_config_contributor
    def spanning_tree(self) -> None:
        """Configure spanning tree using the resolved settings and node type overrides."""
        if not self.shared_utils.network_services_l2:
            self.structured_config.spanning_tree.mode = "none"
            return

        # If both set, settings from node configs get precedence
        node_config = self.shared_utils.node_config
        stp_settings = self.shared_utils.spanning_tree_settings

        spanning_tree_mode = node_config.spanning_tree_mode or stp_settings.mode
        # Added None here as default returns empty PortIdAllocationPortChannelRange object
        stp_po_range = default(
            node_config.spanning_tree_port_id_allocation_port_channel_range or None, stp_settings.port_id_allocation_port_channel_range or None
        )
        priority = node_config._get("spanning_tree_priority", stp_settings.priority)

        if node_config.spanning_tree_root_super is True:
            self.structured_config.spanning_tree.root_super = True

        # pvst_border is set regardless of mode, unless the future flag enables rendering it only in mstp mode.
        if node_config.spanning_tree_mst_pvst_boundary and (
            not self.inputs.avd_design_future.only_configure_pvst_border_when_mode_is_mstp or spanning_tree_mode == "mstp"
        ):
            self.structured_config.spanning_tree.mst.pvst_border = True

        if stp_po_range:
            self.structured_config.spanning_tree.port_id_allocation_port_channel_range = stp_po_range

        if stp_settings.loop_guard_default:
            self.structured_config.spanning_tree.loop_guard_default = True

        if stp_settings.edge_port_bpduguard_default:
            self.structured_config.spanning_tree.edge_port.bpduguard_default = True

        if spanning_tree_mode is not None:
            self.structured_config.spanning_tree.mode = spanning_tree_mode
            # "rapid-pvst" is not included below. Per vlan spanning-tree priorities are set under network-services.
            if spanning_tree_mode == "mstp":
                self.structured_config.spanning_tree.mst_instances.append_new(id="0", priority=priority)
                if stp_settings.mst:
                    self._configure_mst_region(stp_settings.mst, priority)
            elif spanning_tree_mode == "rstp":
                self.structured_config.spanning_tree.rstp_priority = priority

    def _configure_mst_region(self, mst: EosDesigns.SpanningTreeSettings.Mst, default_priority: int) -> None:
        """Validate the resolved MST mappings and generate the region and instance priorities."""
        spanning_tree = self.structured_config.spanning_tree
        region = spanning_tree.mst.configuration
        region._update(name=mst.name, revision=mst.revision)
        intervals: list[tuple[int, int, int, str]] = []

        for instance in mst.instances:
            context = f"spanning_tree_settings.mst.instances[id={instance.id}].vlans"
            if instance.vlans is None:
                msg = f"'{context}' must be configured directly or inherited from a profile."
                raise AristaAvdHostInvalidInputsError(msg, host=self.shared_utils.hostname)

            for token in instance.vlans.split(","):
                match = fullmatch(r"([0-9]{1,4})(?:[ \t]*-[ \t]*([0-9]{1,4}))?", token.strip(" \t"))
                if match is None:
                    msg = f"Invalid VLAN value {token!r} under '{context}'. Use comma-separated VLAN IDs or ranges."
                    raise AristaAvdHostInvalidInputsError(msg, host=self.shared_utils.hostname)

                first = int(match[1])
                last = int(match[2]) if match[2] is not None else first
                if not 1 <= first <= last <= 4094:
                    msg = f"Invalid VLAN value {token!r} under '{context}'. VLAN IDs must be within 1-4094 and ranges must be in ascending order."
                    raise AristaAvdHostInvalidInputsError(msg, host=self.shared_utils.hostname)

                intervals.append((first, last, instance.id, token))

        merged: list[tuple[int, int, int]] = []
        for first, last, instance_id, token in sorted(intervals):
            # The merged intervals are ordered and disjoint, so only the last one can overlap the new interval.
            if merged:
                previous_first, previous_last, previous_id = merged[-1]
                if first <= previous_last and instance_id != previous_id:
                    context = f"spanning_tree_settings.mst.instances[id={instance_id}].vlans"
                    msg = f"VLAN {first} from {token!r} under '{context}' is also mapped to MST instance {previous_id}."
                    raise AristaAvdHostInvalidInputsError(msg, host=self.shared_utils.hostname)
                if first <= previous_last + 1 and instance_id == previous_id:
                    merged[-1] = (previous_first, max(previous_last, last), instance_id)
                    continue
            merged.append((first, last, instance_id))

        vlan_ranges_by_instance: defaultdict[int, list[str]] = defaultdict(list)
        for first, last, instance_id in merged:
            vlan_ranges_by_instance[instance_id].append(str(first) if first == last else f"{first}-{last}")

        for instance in mst.instances:
            region.instances.append_new(id=instance.id, vlans=",".join(vlan_ranges_by_instance[instance.id]))
            spanning_tree.mst_instances.append_new(id=str(instance.id), priority=default(instance.priority, default_priority))

    @structured_config_contributor
    def service_unsupported_transceiver(self) -> None:
        """service_unsupported_transceiver based on unsupported_transceiver data-model."""
        self.structured_config.service_unsupported_transceiver = self.inputs.unsupported_transceiver

    @structured_config_contributor
    def clock(self) -> None:
        """Clock set based on timezone variable."""
        if self.inputs.timezone:
            self.structured_config.clock.timezone = self.inputs.timezone

    @structured_config_contributor
    def vrfs(self) -> None:
        """Vrfs set based on mgmt_interface_vrf variable."""
        if not self.inputs.avd_design_future.only_configure_oob_mgmt_vrf_and_ipv4_static_routes_when_used:
            self.structured_config_utils.set_once_oob_mgmt_vrf()
            return

        if self.inputs.default_mgmt_method == "oob":
            self.structured_config_utils.set_once_oob_mgmt_vrf()

    @structured_config_contributor
    def management_security(self) -> None:
        """Set the structured config for management_security."""
        self.structured_config.management_security.entropy_sources = self.shared_utils.platform_settings.security_entropy_sources._cast_as(
            EosCliConfigGen.ManagementSecurity.EntropySources
        )

    @structured_config_contributor
    def tcam_profile(self) -> None:
        """Set TCAM profiles based on platform settings."""
        tcam_profile_name = self.shared_utils.platform_settings.tcam_profile
        additional_tcam_profile_names = self.shared_utils.platform_settings.additional_tcam_profiles

        tcam_profiles = EosCliConfigGen.TcamProfile.Profiles()

        # Add additional profiles first
        for additional_tcam_profile_name in additional_tcam_profile_names:
            if additional_tcam_profile_name not in self.inputs.tcam_profiles:
                msg = f"TCAM profile '{additional_tcam_profile_name}' referenced under 'additional_tcam_profiles' is not defined under 'tcam_profiles'."
                raise AristaAvdHostInvalidInputsError(msg, host=self.shared_utils.hostname)
            if additional_tcam_profile_name != tcam_profile_name:
                tcam_profiles.append(self.inputs.tcam_profiles[additional_tcam_profile_name])

        # Set system profile if configured
        if tcam_profile_name:
            self.structured_config.tcam_profile.system = tcam_profile_name
            # Add the system profile if it's in tcam_profiles
            if tcam_profile_name in self.inputs.tcam_profiles:
                tcam_profiles.append(self.inputs.tcam_profiles[tcam_profile_name])

        self.structured_config.tcam_profile.profiles = tcam_profiles

    @structured_config_contributor
    def mac_address_table(self) -> None:
        """mac_address_table set based on mac_address_table data-model."""
        self.structured_config.mac_address_table = self.inputs.mac_address_table

    @structured_config_contributor
    def queue_monitor_streaming(self) -> None:
        """queue_monitor_streaming set based on queue_monitor_streaming data-model and platform_settings.feature_support.queue_monitor fact."""
        if not self.inputs.queue_monitor_streaming:
            return
        if not self.shared_utils.platform_settings.feature_support.queue_monitor:
            # Since we use the same data model in eos_cli_config_gen, it would pick up the input vars unless we explicitly set it to null.
            self.custom_structured_configs.nested.queue_monitor_streaming = EosCliConfigGen.QueueMonitorStreaming._from_null()
            return
        ip_access_group = self.inputs.queue_monitor_streaming.ip_access_group
        ipv4_acl = self.inputs.queue_monitor_streaming.ipv4_acl
        ipv4_standard_acl = self.inputs.queue_monitor_streaming.ipv4_standard_acl
        context = "queue-monitor streaming"
        # TODO: 7.0.0: Only validate ipv4_standard_acl and ipv4_acl, once ip_access_group is removed from the schema.
        self.structured_config_utils._validate_ipv4_acl_exclusion(ip_access_group, ipv4_acl, "ip_access_group", "ipv4_acl", context)
        self.structured_config_utils._validate_ipv4_acl_exclusion(ip_access_group, ipv4_standard_acl, "ip_access_group", "ipv4_standard_acl", context)
        self.structured_config_utils._validate_ipv4_acl_exclusion(ipv4_acl, ipv4_standard_acl, "ipv4_acl", "ipv4_standard_acl", context)

        queue_monitor_streaming = self.inputs.queue_monitor_streaming._cast_as(EosCliConfigGen.QueueMonitorStreaming, ignore_extra_keys=True)
        if ipv4_standard_acl is not None:
            self.structured_config_utils._set_ipv4_standard_acl(ipv4_standard_acl)
            queue_monitor_streaming.ip_access_group = ipv4_standard_acl
        elif ipv4_acl is not None:
            acl = self.shared_utils.get_ipv4_acl(
                name=ipv4_acl,
                context="queue_monitor_streaming.ipv4_acl",
            )
            self.structured_config_utils._set_ipv4_acl(acl)
            queue_monitor_streaming.ip_access_group = acl.name
        self.structured_config.queue_monitor_streaming = queue_monitor_streaming

    @structured_config_contributor
    def management_api_http(self) -> None:
        """management_api_http set based on management_eapi data-model."""
        if self.inputs.management_eapi.enabled:
            self.structured_config.management_api_http._update(
                enable_http=self.inputs.management_eapi.enable_http,
                enable_https=self.inputs.management_eapi.enable_https,
                default_services=self.inputs.management_eapi.default_services,
            )

            self._set_management_eapi_vrfs(self.inputs.management_eapi.vrfs)

        # Enforce eAPI management access in default VRF for ACT Digital Twin if required
        if self._act_ensure_eapi_access:
            self.structured_config.management_api_http.enable_https = True
            # Create item for default VRF if not present. If present, remove the IPv4 ACL reference.
            # Keep ACL definitions for ipv4_standard_acl and for ipv4_acl when configure_management_eapi_ipv4_acl_from_catalog is enabled.
            self.structured_config.management_api_http.enable_vrfs.obtain("default").access_group = None

    def _set_management_eapi_vrfs(self, vrfs: EosDesigns.ManagementEapi.Vrfs) -> None:
        """Configure enabled eAPI VRFs and their ACL references."""
        for vrf in vrfs:
            if not vrf.enabled:
                continue

            context = f"management_eapi.vrfs[name={vrf.name}]"
            vrf_name = self.shared_utils.get_vrf(vrf.name, context=f"self.inputs.{context}")
            self.structured_config_utils._validate_ipv4_acl_exclusion(vrf.ipv4_acl, vrf.ipv4_standard_acl, "ipv4_acl", "ipv4_standard_acl", context)

            enable_vrf = EosCliConfigGen.ManagementApiHttp.EnableVrfsItem(name=vrf_name, ipv6_access_group=vrf.ipv6_acl)
            if vrf.ipv4_standard_acl is not None:
                self.structured_config_utils._set_ipv4_standard_acl(vrf.ipv4_standard_acl)
                enable_vrf.access_group = vrf.ipv4_standard_acl
            elif vrf.ipv4_acl is not None and self.inputs.avd_design_future.configure_management_eapi_ipv4_acl_from_catalog:
                acl = self.shared_utils.get_ipv4_acl(name=vrf.ipv4_acl, context=f"{context}.ipv4_acl")
                self.structured_config_utils._set_ipv4_acl(acl)
                enable_vrf.access_group = vrf.ipv4_acl
            else:
                enable_vrf.access_group = vrf.ipv4_acl
            self.structured_config.management_api_http.enable_vrfs.append(enable_vrf)

    @structured_config_contributor
    def link_tracking_groups(self) -> None:
        """Set link_tracking_groups."""
        if link_tracking_groups := self.shared_utils.link_tracking_groups:
            self.structured_config.link_tracking_groups = link_tracking_groups

    @structured_config_contributor
    def lacp(self) -> None:
        """Lacp set based on lacp_port_id_range."""
        lacp_port_id_range = self.shared_utils.node_config.lacp_port_id_range
        if not lacp_port_id_range.enabled:
            return

        if (switch_id := self.shared_utils.id) is None:
            msg = f"'id' is not set on '{self.shared_utils.hostname}' to set LACP port ID ranges"
            raise AristaAvdInvalidInputsError(msg)

        node_group_length = max(len(self.shared_utils.node_group_config.nodes), 1) if self.shared_utils.node_group_config is not None else 1

        begin = 1 + (((switch_id - 1) % node_group_length) * lacp_port_id_range.size) + lacp_port_id_range.offset
        end = (((switch_id - 1) % node_group_length + 1) * lacp_port_id_range.size) + lacp_port_id_range.offset

        self.structured_config.lacp.port_id.range._update(begin=begin, end=end)

    @structured_config_contributor
    def eos_cli(self) -> None:
        """Aggregate the values of raw_eos_cli and platform_settings.platform_raw_eos_cli facts."""
        eos_cli = "\n".join(filter(None, [self.shared_utils.node_config.raw_eos_cli, self.shared_utils.platform_settings.raw_eos_cli]))
        if eos_cli:
            self.structured_config.eos_cli = eos_cli

    @structured_config_contributor
    def ip_ssh_client(self) -> None:
        """Parse ssh_settings.client_vrfs (or source_interfaces.ssh_client) and set list of source_interfaces."""
        if self.inputs.ssh_settings.client_vrfs and self.inputs.source_interfaces.ssh_client:
            raise AvdHostDeprecationWarning(
                key=["source_interfaces.ssh_client"],
                new_key="ssh_settings.client_vrfs",
                conflict=True,
                host=self.shared_utils.hostname,
            )

        if self.inputs.ssh_settings.client_vrfs:
            ip_ssh_client = EosCliConfigGen.IpSshClient()
            for client_vrf in self.inputs.ssh_settings.client_vrfs:
                vrf_name = self.shared_utils.get_vrf(
                    vrf_input=client_vrf.name,
                    context=f"ssh_settings.client_vrfs[name={client_vrf.name}]",
                )
                source_interface = self.shared_utils.get_source_interface(client_vrf.name, client_vrf.source_interface)
                if source_interface is None:
                    msg = f"ssh_settings.client_vrfs[name={client_vrf.name}].source_interface"
                    raise AristaAvdHostMissingVariableError(msg, host=self.shared_utils.hostname)

                if vrf_name == "default" and ip_ssh_client.source_interface and ip_ssh_client.source_interface != source_interface:
                    raise AristaAvdHostDuplicateDataError(
                        context="ssh_settings.client_vrfs",
                        context_item_a=str({"name": vrf_name, "source_interface": source_interface}),
                        context_item_b=str({"name": vrf_name, "source_interface": ip_ssh_client.source_interface}),
                        host=self.shared_utils.hostname,
                    )

                if vrf_name == "default":
                    ip_ssh_client.source_interface = source_interface
                else:
                    ip_ssh_client.vrfs.append_new(name=vrf_name, source_interface=source_interface)

            self.structured_config.ip_ssh_client = ip_ssh_client
            return

        if not (inputs := self.inputs.source_interfaces.ssh_client):
            return

        if source_interfaces := self._build_source_interfaces(
            inputs.mgmt_interface, inputs.inband_mgmt_interface, "IP SSH Client", output_type=EosCliConfigGen.IpSshClient
        ):
            self.structured_config.ip_ssh_client = source_interfaces

    @structured_config_contributor
    def ip_http_client(self) -> None:
        """Parse source_interfaces.http_client and set list of source_interfaces."""
        if not (inputs := self.inputs.source_interfaces.http_client):
            return

        if source_interfaces := self._build_source_interfaces(
            inputs.mgmt_interface, inputs.inband_mgmt_interface, "IP HTTP Client", output_type=EosCliConfigGen.IpHttpClient
        ):
            self.structured_config.ip_http_client = source_interfaces

    @structured_config_contributor
    def arp(self: AvdStructuredConfigBaseProtocol) -> None:
        """
        Set ARP configuration.

        ARP set based on "general_settings.arp" data-model.
        """
        if not (arp_settings := self.inputs.general_settings.arp):
            return

        self.structured_config.arp.persistent = arp_settings.persistent
        self.structured_config.arp.aging.timeout_default = arp_settings.aging.timeout_default

    @structured_config_contributor
    def ip_icmp_redirect(self: AvdStructuredConfigBaseProtocol) -> None:
        """
        Set IP ICMP redirect.

        IP ICMP redirect set based on "general_settings.ip_icmp_redirect" data-model.
        """
        self.structured_config.ip_icmp_redirect = self.inputs.general_settings.ip_icmp_redirect

    @structured_config_contributor
    def prefix_lists(self) -> None:
        self.structured_config.prefix_lists.extend(self.shared_utils.l3_bgp_prefix_lists)
        self.structured_config.ipv6_prefix_lists.extend(self.shared_utils.l3_bgp_ipv6_prefix_lists)

    @structured_config_contributor
    def route_maps(self) -> None:
        self.structured_config.route_maps.extend(self.shared_utils.l3_bgp_route_maps)

    @structured_config_contributor
    def struct_cfgs(self) -> None:
        if self.shared_utils.platform_settings.structured_config:
            self.custom_structured_configs.root.append(self.shared_utils.platform_settings.structured_config)

    @cached_property
    def _act_ensure_eapi_access(self) -> bool:
        """Flag indicating if we are in ACT Digital Twin mode and if eAPI access in default VRF is enforced."""
        return self.shared_utils.is_act_digital_twin and self.inputs.digital_twin.fabric.act_ensure_eapi_access

    @cached_property
    def _act_ensure_ssh_access(self) -> bool:
        """Flag indicating if we are in ACT Digital Twin mode and if SSH access in default VRF is enforced."""
        return self.shared_utils.is_act_digital_twin and self.inputs.digital_twin.fabric.act_ensure_ssh_access

    @structured_config_contributor
    def management_settings(self) -> None:
        """Configures management settings based on the input data model."""
        if not (management_settings := self.inputs.management_settings):
            return

        # Apply management console settings
        if management_settings.console:
            self.structured_config.management_console = management_settings.console._cast_as(EosCliConfigGen.ManagementConsole)

        # Apply banner settings
        if management_settings.banners:
            self.structured_config.banners = management_settings.banners._cast_as(EosCliConfigGen.Banners)

    @structured_config_contributor
    def ip_dhcp_relay(self: AvdStructuredConfigBaseProtocol) -> None:
        """Set ip dhcp relay global configurations."""
        if not (relay_settings := self.inputs.general_settings.dhcp_relay):
            return

        if relay_settings.information_option:
            self.structured_config.ip_dhcp_relay.information_option = relay_settings.information_option

    @structured_config_contributor
    def dhcp_relay(self: AvdStructuredConfigBaseProtocol) -> None:
        """Set general relay agent configuration."""
        if not (relay_settings := self.inputs.general_settings.dhcp_relay):
            return

        if relay_settings.reply_source_address_validation:
            self.structured_config.dhcp_relay.reply_source_address_validation = relay_settings.reply_source_address_validation

        if self.shared_utils.vtep:
            if relay_settings.tunnel_requests_disabled:
                self.structured_config.dhcp_relay.tunnel_requests_disabled = relay_settings.tunnel_requests_disabled
            if self.shared_utils.mlag and relay_settings.mlag_peerlink_requests_disabled:
                self.structured_config.dhcp_relay.mlag_peerlink_requests_disabled = relay_settings.mlag_peerlink_requests_disabled

    @structured_config_contributor
    def ip_software_forwarding(self: AvdStructuredConfigBaseProtocol) -> None:
        """Set IP software forwarding configuration."""
        if software_settings := self.inputs.general_settings.ip_software_forwarding_exceed_action_drop:
            self.structured_config.ip_software_forwarding.mtu.exceed_action_drop = software_settings.enabled
            self.structured_config.ip_software_forwarding.mtu.size = software_settings.mtu


class AvdStructuredConfigBase(StructuredConfigGenerator, AvdStructuredConfigBaseProtocol):
    """
    The AvdStructuredConfig Class is imported by "get_structured_config" to render parts of the structured config.

    "get_structured_config" imports, instantiates and run the .render() method on the class.
    .render() runs all class methods not starting with _ and of type @cached property and inserts the returned data into
    a dict with the name of the method as key. This means that each key in the final dict corresponds to a method.

    The Class uses StructuredConfigGenerator, as the base class, to inherit the _hostvars, keys and other attributes.
    Other methods are included as "Mixins" to make the files more manageable.

    The order of the @cached_properties methods imported from Mixins will also control the order in the output.
    """
