# Copyright (c) 2023-2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

import re
from typing import TYPE_CHECKING, Protocol

from pyavd._eos_cli_config_gen.schema import EosCliConfigGen
from pyavd._eos_designs.schema import EosDesigns
from pyavd._eos_designs.structured_config.structured_config_generator import structured_config_contributor
from pyavd._errors import AristaAvdError, AristaAvdInvalidInputsError
from pyavd._utils.default import default
from pyavd._utils.format_string import AvdStringFormatter
from pyavd._utils.short_esi_to_route_target import short_esi_to_route_target
from pyavd._utils.strip_empties import strip_null_from_data
from pyavd._utils.undefined import Undefined
from pyavd.api.interface_descriptions import InterfaceDescriptionData
from pyavd.j2filters import range_expand

if TYPE_CHECKING:
    from . import AvdStructuredConfigConnectedEndpointsProtocol


class EthernetInterfacesMixin(Protocol):
    """
    Mixin Class used to generate structured config for one key.

    Class should only be used as Mixin to a AvdStructuredConfig class.
    """

    @structured_config_contributor
    def ethernet_interfaces(self: AvdStructuredConfigConnectedEndpointsProtocol) -> None:
        """
        Return structured config for ethernet_interfaces.

        Duplicate checks following these rules:
        - Silently overwrite duplicate network_ports with other network_ports.
        - Silently overwrite duplicate network_ports with connected_endpoints.
        - Do NOT overwrite connected_endpoints with other connected_endpoints. Instead we raise a duplicate error.
        """
        for connected_endpoint in self.shared_utils.filtered_connected_endpoints:
            for adapter in connected_endpoint.adapters:
                for node_index, node_name in enumerate(adapter.switches):
                    if node_name != self.shared_utils.hostname:
                        continue

                    ethernet_interface = self._get_ethernet_interface_cfg(adapter, node_index, connected_endpoint)

                    self.structured_config_utils.parent_interfaces_tracker.register_ethernet_parent(ethernet_interface.name)

                    self.structured_config.ethernet_interfaces.append(ethernet_interface)
                    if adapter.structured_config:
                        self.custom_structured_configs.nested.ethernet_interfaces.obtain(ethernet_interface.name)._deepmerge(
                            adapter.structured_config, list_merge=self.custom_structured_configs.list_merge_strategy
                        )

                    for subinterface in adapter.subinterfaces:
                        ethernet_subinterface_name = f"{ethernet_interface.name}.{subinterface.number}"
                        self.structured_config_utils.parent_interfaces_tracker.register_ethernet_subinterface(ethernet_subinterface_name)
                        self.structured_config.ethernet_interfaces.append(
                            self._get_ethernet_subinterface_cfg(
                                subinterface,
                                adapter,
                                connected_endpoint,
                                ethernet_subinterface_name,
                            )
                        )

        # Temporary dict of ethernet interfaces to be added by network ports.
        # We need this since network ports can override each other, so the last one "wins"
        # Values are the real structured config and the custom structured config for this interface.
        network_ports_ethernet_interfaces: dict[str, tuple[EosCliConfigGen.EthernetInterfacesItem, EosCliConfigGen.EthernetInterfacesItem]] = {}
        for network_port in self.shared_utils.filtered_network_ports:
            connected_endpoint = EosDesigns._DynamicKeys.DynamicConnectedEndpointsItem.ConnectedEndpointsItem(name=network_port.endpoint or Undefined)
            connected_endpoint.type = "network_port"
            connected_endpoint._internal_data.context = "network_ports"
            network_port_as_adapter = network_port._cast_as(
                EosDesigns._DynamicKeys.DynamicConnectedEndpointsItem.ConnectedEndpointsItem.AdaptersItem, ignore_extra_keys=True
            )
            network_port_as_adapter._internal_data.context = network_port._internal_data.context
            for ethernet_interface_name in range_expand(network_port.switch_ports):
                # Skip the interface if it was already created by some other feature like connected endpoints or uplinks etc.
                if ethernet_interface_name in self.structured_config.ethernet_interfaces:
                    continue

                # Override switches and switch_ports to only render for a single interface
                network_port_as_adapter.switch_ports = EosDesigns._DynamicKeys.DynamicConnectedEndpointsItem.ConnectedEndpointsItem.AdaptersItem.SwitchPorts(
                    [ethernet_interface_name]
                )
                network_port_as_adapter.switches = EosDesigns._DynamicKeys.DynamicConnectedEndpointsItem.ConnectedEndpointsItem.AdaptersItem.Switches(
                    [self.shared_utils.hostname]
                )

                # Using __setitem__ to replace any previous network_port.
                ethernet_interface = self._get_ethernet_interface_cfg(network_port_as_adapter, 0, connected_endpoint)

                network_ports_ethernet_interfaces[ethernet_interface_name] = ethernet_interface, network_port_as_adapter.structured_config

        # Now insert into the actual structured config and custom structured config
        for ethernet_interface, structured_config in network_ports_ethernet_interfaces.values():
            self.structured_config_utils.parent_interfaces_tracker.register_ethernet_parent(ethernet_interface.name)

            self.structured_config.ethernet_interfaces.append(ethernet_interface)
            if structured_config:
                self.custom_structured_configs.nested.ethernet_interfaces.obtain(ethernet_interface.name)._deepmerge(
                    structured_config, list_merge=self.custom_structured_configs.list_merge_strategy
                )

    def _get_adapter_link_metadata(
        self: AvdStructuredConfigConnectedEndpointsProtocol,
        adapter: EosDesigns._DynamicKeys.DynamicConnectedEndpointsItem.ConnectedEndpointsItem.AdaptersItem,
        interface_name: str,
    ) -> EosCliConfigGen.EthernetInterfacesItem.Metadata:
        """
        Apply matching rules to the adapter's already-resolved link metadata.

        The input adapter's link_metadata already combines profile defaults and direct
        adapter overrides. This method copies those resolved values, then applies rules
        matching the current switch and interface in order, overriding only the fields
        each rule defines.
        """
        if adapter.link_metadata:
            link_metadata = adapter.link_metadata._cast_as(EosCliConfigGen.EthernetInterfacesItem.Metadata)
        else:
            link_metadata = EosCliConfigGen.EthernetInterfacesItem.Metadata()

        for index, rule in enumerate(adapter.link_metadata_rules):
            matches = True
            for key, value in (("switch_pattern", self.shared_utils.hostname), ("switch_port_pattern", interface_name)):
                if (pattern := getattr(rule, key)) is None:
                    continue
                try:
                    match = re.fullmatch(pattern, value)
                except re.error as err:
                    msg = (
                        f"Invalid regular expression '{pattern}' in '{adapter._internal_data.context}.link_metadata_rules[{index}].{key}' "
                        f"on node '{self.shared_utils.hostname}'."
                    )
                    raise AristaAvdInvalidInputsError(msg, host=self.shared_utils.hostname) from err
                if match is None:
                    matches = False
                    break

            if matches and (rule_metadata := rule._cast_as(EosCliConfigGen.EthernetInterfacesItem.Metadata, ignore_extra_keys=True)):
                link_metadata._deepmerge(rule_metadata)

        return link_metadata

    def _update_ethernet_interface_cfg(
        self: AvdStructuredConfigConnectedEndpointsProtocol,
        adapter: EosDesigns._DynamicKeys.DynamicConnectedEndpointsItem.ConnectedEndpointsItem.AdaptersItem,
        ethernet_interface: EosCliConfigGen.EthernetInterfacesItem,
        connected_endpoint: EosDesigns._DynamicKeys.DynamicConnectedEndpointsItem.ConnectedEndpointsItem,
    ) -> None:
        ethernet_interface._update(
            mtu=self.shared_utils.get_interface_mtu(ethernet_interface.name, adapter.mtu),
            ptp=self._get_adapter_ptp(adapter, output_type=EosCliConfigGen.EthernetInterfacesItem.Ptp),
            address_locking=self._get_adapter_address_locking(adapter, output_type=EosCliConfigGen.EthernetInterfacesItem.AddressLocking),
            service_profile=adapter.qos_profile,
            flow_tracker=self.shared_utils.get_flow_tracker(adapter.flow_tracking, output_type=EosCliConfigGen.EthernetInterfacesItem.FlowTracker),
            link_tracking_groups=self._get_adapter_link_tracking_groups(adapter, output_type=EosCliConfigGen.EthernetInterfacesItem.LinkTrackingGroups),
        )
        ethernet_interface.sflow.enable = self.structured_config_utils.get_interface_sflow(
            ethernet_interface.name, default(adapter.sflow, self.inputs.fabric_sflow.endpoints)
        )

        if adapter.subinterfaces:
            # TODO: Consider checking for switchport related inputs and error if we have conflicts instead of silently ignoring.
            ethernet_interface.switchport.enabled = False
            return

        ethernet_interface._update(
            l2_mtu=self._get_adapter_l2_mtu(adapter),
            l2_mru=self._get_adapter_l2_mru(adapter),
            spanning_tree_portfast=adapter.spanning_tree_portfast,
            spanning_tree_bpdufilter=adapter.spanning_tree_bpdufilter,
            spanning_tree_bpduguard=adapter.spanning_tree_bpduguard,
            spanning_tree_link_type=adapter.spanning_tree_link_type,
            storm_control=self._get_adapter_storm_control(adapter, output_type=EosCliConfigGen.EthernetInterfacesItem.StormControl),
        )

        ethernet_interface.switchport._update(
            enabled=True,
            mode=adapter.mode,
            phone=self._get_adapter_phone(adapter, connected_endpoint, output_type=EosCliConfigGen.EthernetInterfacesItem.Switchport.Phone),
        )
        if adapter.mode in ["access", "dot1q-tunnel"] and adapter.vlans is not None:
            try:
                # For access ports we use the 'vlans' field (str) as 'access_vlan' (int). Attempting to convert.
                ethernet_interface.switchport.access_vlan = int(adapter.vlans)
            except ValueError as e:
                msg = (
                    "Adapter 'vlans' value must be a single vlan ID when mode is 'access' or 'dot1q-tunnel'. "
                    f"Got {adapter.vlans} for interface {ethernet_interface.name}."
                )
                raise AristaAvdInvalidInputsError(msg) from e

        elif adapter.mode in ["trunk", "trunk phone"]:
            ethernet_interface.switchport.trunk._update(
                allowed_vlan=self._get_adapter_vlans(adapter),
                groups=self._get_adapter_trunk_groups(adapter, connected_endpoint, output_type=EosCliConfigGen.EthernetInterfacesItem.Switchport.Trunk.Groups),
                native_vlan_tag=adapter.native_vlan_tag,
                native_vlan=adapter.native_vlan,
            )

        if adapter.mac_acl_in is not None:
            ethernet_interface.mac_access_group_in = adapter.mac_acl_in
            self._set_mac_acl(adapter.mac_acl_in)

        if adapter.mac_acl_out is not None:
            ethernet_interface.mac_access_group_out = adapter.mac_acl_out
            self._set_mac_acl(adapter.mac_acl_out)

    def _get_ethernet_interface_cfg(
        self: AvdStructuredConfigConnectedEndpointsProtocol,
        adapter: EosDesigns._DynamicKeys.DynamicConnectedEndpointsItem.ConnectedEndpointsItem.AdaptersItem,
        node_index: int,
        connected_endpoint: EosDesigns._DynamicKeys.DynamicConnectedEndpointsItem.ConnectedEndpointsItem,
    ) -> EosCliConfigGen.EthernetInterfacesItem:
        """
        Return structured configuration for one ethernet interface.

        Args:
            adapter: The adapter configuration item.
            node_index: The index of the node in the list of nodes.
            connected_endpoint: The connected endpoint configuration item.

        Returns:
            The structured configuration for the ethernet interface.

        Raises:
            AristaAvdError: If the lengths of the lists 'switches', 'switch_ports', and 'descriptions' (if used) do not match.
            AristaAvdInvalidInputsError: If a port-channel set to LACP fallback mode 'individual' does not have a 'profile' defined.
        """
        peer = connected_endpoint.name
        endpoint_ports = adapter.endpoint_ports
        peer_interface = endpoint_ports[node_index] if node_index < len(endpoint_ports) else None
        default_channel_group_id = int("".join(re.findall(r"\d", adapter.switch_ports[0])))
        channel_group_id = adapter.port_channel.channel_id or default_channel_group_id
        short_esi = self._get_short_esi(adapter, channel_group_id)
        port_channel_mode = adapter.port_channel.mode

        # check lengths of lists
        nodes_length = len(adapter.switches)
        if len(adapter.switch_ports) != nodes_length or (adapter.descriptions and len(adapter.descriptions) != nodes_length):
            msg = (
                f"Length of lists 'switches', 'switch_ports', and 'descriptions' (if used) must match for adapter. Check configuration for {peer}, adapter"
                f" switch_ports {adapter.switch_ports._as_list()}."
            )
            raise AristaAvdError(msg)

        # if 'descriptions' is set, it is preferred
        interface_description = adapter.descriptions[node_index] if adapter.descriptions else adapter.description

        # Common ethernet_interface settings
        ethernet_interface = EosCliConfigGen.EthernetInterfacesItem(
            name=adapter.switch_ports[node_index],
            description=self.shared_utils.interface_descriptions.connected_endpoints_ethernet_interface(
                InterfaceDescriptionData(
                    shared_utils=self.shared_utils,
                    interface=adapter.switch_ports[node_index],
                    peer=peer,
                    peer_interface=peer_interface,
                    peer_type=connected_endpoint.type,
                    description=interface_description,
                    port_channel_id=channel_group_id if port_channel_mode is not None else None,
                ),
            )
            or None,
            speed=self.structured_config_utils.get_interface_speed(adapter.speed),
            shutdown=not (adapter.enabled if adapter.enabled is not None else True),
            poe=adapter.poe if self.shared_utils.platform_settings.feature_support.poe else Undefined,
            eos_cli=adapter.raw_eos_cli,
            metadata=EosCliConfigGen.EthernetInterfacesItem.Metadata(
                peer=peer,
                peer_site=connected_endpoint.site,
                peer_location=connected_endpoint.location,
                peer_row=connected_endpoint.row,
                peer_rack=connected_endpoint.rack,
                peer_rack_unit=connected_endpoint.rack_unit,
                peer_interface=peer_interface,
                peer_type=connected_endpoint.type,
                peer_platform=connected_endpoint.platform,
                peer_serial_number=connected_endpoint.serial_number,
                port_profile=adapter.profile,
                peer_key=connected_endpoint._internal_data.context,
                # TODO: Make logic conditional once functionality allows to include (some) connected endpoints into the ACT topology definition file
                validate_state=self.structured_config_utils.get_interface_validate_state(adapter.validate_state),
                validate_lldp=adapter.validate_lldp,
            ),
        )

        if link_metadata := self._get_adapter_link_metadata(adapter, ethernet_interface.name):
            ethernet_interface.metadata._deepmerge(link_metadata)

        # 802.1x settings
        if adapter.dot1x:
            ethernet_interface._update(
                dot1x=self._get_adapter_dot1x(adapter),
            )

        # Port-channel member
        if adapter.port_channel.mode:
            ethernet_interface.channel_group.id = channel_group_id
            ethernet_interface.channel_group.mode = adapter.port_channel.mode

            if adapter.port_channel.lacp_fallback.mode == "static":
                ethernet_interface.lacp_port_priority = 8192 if node_index == 0 else 32768

            elif individual_adapter_settings := self.shared_utils.get_merged_individual_adapter_settings(adapter):
                # if fallback is set to individual a profile _or_ mode+vlans have to be defined
                # Enforced here and not in facts or shared_utils to fail on the proper device.
                if not (
                    adapter.port_channel.lacp_fallback.individual.profile
                    or (adapter.port_channel.lacp_fallback.individual.mode and adapter.port_channel.lacp_fallback.individual.vlans)
                ):
                    msg = (
                        "A Port-channel which is set to LACP fallback mode 'individual' must have either 'profile' or ('mode' and 'vlans') set under "
                        f"'port_channel.lacp_fallback.individual'. This is missing for the connected endpoint with the name '{connected_endpoint.name}'."
                    )
                    raise AristaAvdInvalidInputsError(msg)

                self._update_ethernet_interface_cfg(individual_adapter_settings, ethernet_interface, connected_endpoint)

            if adapter.port_channel.mode != "on" and adapter.port_channel.lacp_timer.mode is not None:
                ethernet_interface.lacp_timer.mode = adapter.port_channel.lacp_timer.mode
                ethernet_interface.lacp_timer.multiplier = adapter.port_channel.lacp_timer.multiplier

        else:
            self._update_ethernet_interface_cfg(adapter, ethernet_interface, connected_endpoint)
            if evpn_ethernet_segment := self._get_adapter_evpn_ethernet_segment_cfg(
                adapter,
                short_esi,
                node_index,
                connected_endpoint,
                output_type=EosCliConfigGen.EthernetInterfacesItem.EvpnEthernetSegment,
                default_df_algo="auto",
                default_redundancy="single-active",
            ):
                ethernet_interface.evpn_ethernet_segment = evpn_ethernet_segment

        # More common ethernet_interface settings
        if adapter.flowcontrol:
            ethernet_interface.flowcontrol = adapter.flowcontrol

        # Propagate campus_link_type for campus devices
        if self.shared_utils.is_campus_device and adapter.campus_link_type:
            ethernet_interface._internal_data.campus_link_type = list(adapter.campus_link_type)

        return ethernet_interface

    def _get_ethernet_subinterface_cfg(
        self: AvdStructuredConfigConnectedEndpointsProtocol,
        subinterface: EosDesigns._DynamicKeys.DynamicConnectedEndpointsItem.ConnectedEndpointsItem.AdaptersItem.SubinterfacesItem,
        adapter: EosDesigns._DynamicKeys.DynamicConnectedEndpointsItem.ConnectedEndpointsItem.AdaptersItem,
        connected_endpoint: EosDesigns._DynamicKeys.DynamicConnectedEndpointsItem.ConnectedEndpointsItem,
        ethernet_subinterface_name: str,
    ) -> EosCliConfigGen.EthernetInterfacesItem:
        """Return structured_config for one ethernet_interface (subinterface)."""
        if (vlan_id := subinterface.vlan_id or subinterface.number) > 4094:
            msg = (
                f"'vlan_id' must be set for '{adapter._internal_data.context}.subinterfaces[number={subinterface.number}]'"
                " since the subinterface number is above 4094."
            )
            raise AristaAvdInvalidInputsError(msg, host=self.shared_utils.hostname)
        if (dot1q_client_vlan := subinterface.encapsulation_vlan.client_dot1q or subinterface.number) > 4094:
            msg = (
                f"'encapsulation_vlan.client_dot1q' must be set for '{adapter._internal_data.context}."
                f"subinterfaces[number={subinterface.number}]' since the subinterface number is above 4094."
            )
            raise AristaAvdInvalidInputsError(msg, host=self.shared_utils.hostname)

        # Common ethernet_interface settings
        ethernet_interface = EosCliConfigGen.EthernetInterfacesItem(
            name=ethernet_subinterface_name,
            description=AvdStringFormatter().format(
                subinterface.description,
                subinterface=ethernet_subinterface_name,
                subinterface_number=subinterface.number,
                vlan_id=vlan_id,
                dot1q_client_vlan=dot1q_client_vlan,
                endpoint_type=connected_endpoint.type,
                endpoint=connected_endpoint.name,
            )
            if subinterface.description
            else None,
            vlan_id=vlan_id,
            eos_cli=subinterface.raw_eos_cli,
        )
        ethernet_interface.encapsulation_vlan.client._update(encapsulation="dot1q", vlan=dot1q_client_vlan)
        ethernet_interface.encapsulation_vlan.network.encapsulation = "client"

        # EVPN A/A
        # The channel group is not relevant for these subinterfaces but included in the auto hash for consistency.
        dummy_channel_group_id = int("".join(re.findall(r"\d", adapter.switch_ports[0])))
        if (
            short_esi := self._get_short_esi(adapter, dummy_channel_group_id, subif_short_esi=subinterface.short_esi, hash_extra_value=str(subinterface.number))
        ) is not None:
            ethernet_interface.evpn_ethernet_segment._update(
                identifier=f"{self.inputs.evpn_short_esi_prefix}{short_esi}",
                route_target=short_esi_to_route_target(short_esi),
            )

        if subinterface.structured_config:
            self.custom_structured_configs.nested.ethernet_interfaces.obtain(ethernet_subinterface_name)._deepmerge(
                subinterface.structured_config, list_merge=self.custom_structured_configs.list_merge_strategy
            )

        return strip_null_from_data(ethernet_interface, strip_values_tuple=(None, ""))
