# Copyright (c) 2023-2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

import re
from typing import TYPE_CHECKING, Protocol, cast

from pyavd._eos_cli_config_gen.schema import EosCliConfigGen
from pyavd._eos_designs.schema import EosDesigns
from pyavd._eos_designs.structured_config.structured_config_generator import structured_config_contributor
from pyavd._errors import AristaAvdHostInvalidInputsError, AristaAvdInvalidInputsError
from pyavd._utils.default import default
from pyavd._utils.format_string import AvdStringFormatter
from pyavd._utils.short_esi_to_route_target import short_esi_to_route_target
from pyavd._utils.strip_empties import strip_null_from_data
from pyavd._utils.undefined import Undefined
from pyavd.api.interface_descriptions import InterfaceDescriptionData
from pyavd.j2filters import range_expand

if TYPE_CHECKING:
    from . import AvdStructuredConfigConnectedEndpointsProtocol


class PortChannelInterfacesMixin(Protocol):
    """
    Mixin Class used to generate structured config for one key.

    Class should only be used as Mixin to a AvdStructuredConfig class.
    """

    @structured_config_contributor
    def port_channel_interfaces(self: AvdStructuredConfigConnectedEndpointsProtocol) -> None:
        """
        Return structured config for port_channel_interfaces.

        Duplicate checks following these rules:
        - Silently ignore duplicate port-channels if they contain _exactly_ the same configuration
        - Raise a duplicate error for any other duplicate port-channel interface
        """
        for connected_endpoint in self.shared_utils.filtered_connected_endpoints:
            for adapter in connected_endpoint.adapters:
                if not adapter.port_channel or not adapter.port_channel.mode:
                    continue

                default_channel_group_id = int("".join(re.findall(r"\d", adapter.switch_ports[0])))
                channel_group_id = adapter.port_channel.channel_id or default_channel_group_id

                port_channel_interface_name = f"Port-Channel{channel_group_id}"

                port_channel_interface = self._get_port_channel_interface_cfg(adapter, port_channel_interface_name, channel_group_id, connected_endpoint)

                self.structured_config_utils.parent_interfaces_tracker.register_port_channel_parent(port_channel_interface_name)

                self.structured_config.port_channel_interfaces.append(port_channel_interface)
                if adapter.port_channel.structured_config:
                    self.custom_structured_configs.nested.port_channel_interfaces.obtain(port_channel_interface.name)._deepmerge(
                        adapter.port_channel.structured_config, list_merge=self.custom_structured_configs.list_merge_strategy
                    )

                for subinterface in adapter.port_channel.subinterfaces:
                    port_channel_subinterface_name = f"Port-Channel{channel_group_id}.{subinterface.number}"

                    self.structured_config_utils.parent_interfaces_tracker.register_port_channel_subinterface(port_channel_subinterface_name)

                    self.structured_config.port_channel_interfaces.append(
                        self._get_port_channel_subinterface_cfg(
                            subinterface,
                            adapter,
                            connected_endpoint,
                            port_channel_subinterface_name,
                            channel_group_id,
                        )
                    )

        # Temporary dict of port-channel interfaces to be added by network ports.
        # We need this since network ports can override each other, so the last one "wins"
        # Notice this is keyed by the ethernet interface, so we get duplication check between the members.
        # Values are the real structured config and the custom structured config for this interface.
        network_ports_port_channel_interfaces: dict[str, tuple[EosCliConfigGen.PortChannelInterfacesItem, EosCliConfigGen.PortChannelInterfacesItem]] = {}
        for network_port in self.shared_utils.filtered_network_ports:
            if not network_port.port_channel.mode:
                continue

            connected_endpoint = EosDesigns._DynamicKeys.DynamicConnectedEndpointsItem.ConnectedEndpointsItem(name=network_port.endpoint or Undefined)
            connected_endpoint.type = "network_port"
            connected_endpoint._internal_data.context = "network_ports"
            network_port_as_adapter = network_port._cast_as(
                EosDesigns._DynamicKeys.DynamicConnectedEndpointsItem.ConnectedEndpointsItem.AdaptersItem, ignore_extra_keys=True
            )
            network_port_as_adapter._internal_data.context = network_port._internal_data.context
            for ethernet_interface_name in range_expand(network_port.switch_ports):
                # Override switches and switch_ports to only render for a single interface
                # The blank extra switch is only inserted to work around port_channel validations
                # This also means that port-channels defined with network_ports data model will be single-port per switch.
                # Caveat: "short_esi: auto" and "designated_forwarder_algorithm: auto" will not work correctly.
                network_port_as_adapter.switch_ports = EosDesigns._DynamicKeys.DynamicConnectedEndpointsItem.ConnectedEndpointsItem.AdaptersItem.SwitchPorts(
                    [ethernet_interface_name, ""]
                )
                network_port_as_adapter.switches = EosDesigns._DynamicKeys.DynamicConnectedEndpointsItem.ConnectedEndpointsItem.AdaptersItem.Switches(
                    [self.shared_utils.hostname, ""]
                )
                default_channel_group_id = int("".join(re.findall(r"\d", ethernet_interface_name)))
                channel_group_id = network_port_as_adapter.port_channel.channel_id or default_channel_group_id

                port_channel_interface_name = f"Port-Channel{channel_group_id}"

                # Using __setitem__ to replace any previous network_port.
                port_channel_interface = self._get_port_channel_interface_cfg(
                    network_port_as_adapter, port_channel_interface_name, channel_group_id, connected_endpoint
                )
                network_ports_port_channel_interfaces[ethernet_interface_name] = port_channel_interface, network_port_as_adapter.port_channel.structured_config

        # Now insert into the actual structured config and custom structured config
        for port_channel_interface, structured_config in network_ports_port_channel_interfaces.values():
            self.structured_config_utils.parent_interfaces_tracker.register_port_channel_parent(port_channel_interface.name)

            self.structured_config.port_channel_interfaces.append(port_channel_interface)
            if structured_config:
                self.custom_structured_configs.nested.port_channel_interfaces.obtain(port_channel_interface.name)._deepmerge(
                    structured_config, list_merge=self.custom_structured_configs.list_merge_strategy
                )

    def _get_port_channel_interface_cfg(
        self: AvdStructuredConfigConnectedEndpointsProtocol,
        adapter: EosDesigns._DynamicKeys.DynamicConnectedEndpointsItem.ConnectedEndpointsItem.AdaptersItem,
        port_channel_interface_name: str,
        channel_group_id: int,
        connected_endpoint: EosDesigns._DynamicKeys.DynamicConnectedEndpointsItem.ConnectedEndpointsItem,
    ) -> EosCliConfigGen.PortChannelInterfacesItem:
        """
        Return structured_config for one port_channel_interface.

        Args:
            adapter: The adapter item containing port-channel configuration.
            port_channel_interface_name: The name of the port-channel interface.
            channel_group_id: The channel group ID for the port-channel.
            connected_endpoint: The connected endpoint item.

        Returns:
            The port-channel interface configuration.

        Raises:
            AristaAvdInvalidInputsError: If the 'vlans' value is invalid for the given mode.
        """
        peer = connected_endpoint.name
        adapter_description = adapter.description
        port_channel_description = adapter.port_channel.description
        port_channel_mode = adapter.port_channel.mode
        peer_interface = adapter.port_channel.endpoint_port_channel
        node_index = adapter.switches.index(self.shared_utils.hostname)

        # if 'descriptions' is set, it is preferred
        adapter_description = interface_descriptions[node_index] if (interface_descriptions := adapter.descriptions) else adapter.description

        # Common port_channel_interface settings
        port_channel_interface = EosCliConfigGen.PortChannelInterfacesItem(
            name=port_channel_interface_name,
            description=self.shared_utils.interface_descriptions.connected_endpoints_port_channel_interface(
                InterfaceDescriptionData(
                    shared_utils=self.shared_utils,
                    interface=port_channel_interface_name,
                    peer=peer,
                    peer_interface=peer_interface,
                    peer_type=connected_endpoint.type,
                    description=adapter_description,
                    port_channel_id=channel_group_id,
                    port_channel_description=port_channel_description,
                )
            )
            or None,
            shutdown=not (adapter.port_channel.enabled if adapter.port_channel.enabled is not None else True),
            mtu=self.shared_utils.get_interface_mtu(port_channel_interface_name, adapter.mtu),
            storm_control=self._get_adapter_storm_control(adapter, output_type=EosCliConfigGen.PortChannelInterfacesItem.StormControl),
            service_profile=adapter.qos_profile,
            link_tracking_groups=self._get_adapter_link_tracking_groups(adapter, output_type=EosCliConfigGen.PortChannelInterfacesItem.LinkTrackingGroups),
            ptp=self._get_adapter_ptp(adapter, output_type=EosCliConfigGen.PortChannelInterfacesItem.Ptp),
            address_locking=self._get_adapter_address_locking(adapter, output_type=EosCliConfigGen.PortChannelInterfacesItem.AddressLocking),
            flow_tracker=self.shared_utils.get_flow_tracker(adapter.flow_tracking, output_type=EosCliConfigGen.PortChannelInterfacesItem.FlowTracker),
            eos_cli=adapter.port_channel.raw_eos_cli,
            metadata=EosCliConfigGen.PortChannelInterfacesItem.Metadata(
                # TODO: Make logic conditional once functionality allows to include (some) connected endpoints into the ACT topology definition file
                validate_state=self.structured_config_utils.get_interface_validate_state(adapter.validate_state),
                validate_lldp=adapter.validate_lldp,
            ),
        )

        if adapter.mac_acl_in is not None:
            port_channel_interface.mac_access_group_in = adapter.mac_acl_in
            self.structured_config_utils._set_mac_acl(adapter.mac_acl_in)

        if adapter.mac_acl_out is not None:
            port_channel_interface.mac_access_group_out = adapter.mac_acl_out
            self.structured_config_utils._set_mac_acl(adapter.mac_acl_out)

        port_channel_interface.sflow.enable = self.structured_config_utils.get_interface_sflow(
            port_channel_interface.name, default(adapter.sflow, self.inputs.fabric_sflow.endpoints)
        )

        self._validate_adapter_vlan_tags(adapter)
        if adapter.port_channel.subinterfaces:
            port_channel_interface.switchport.enabled = False
        else:
            port_channel_interface._update(
                l2_mtu=self._get_adapter_l2_mtu(adapter),
                l2_mru=self._get_adapter_l2_mru(adapter),
                spanning_tree_portfast=adapter.spanning_tree_portfast,
                spanning_tree_bpdufilter=adapter.spanning_tree_bpdufilter,
                spanning_tree_bpduguard=adapter.spanning_tree_bpduguard,
                spanning_tree_link_type=adapter.spanning_tree_link_type,
            )
            port_channel_interface.switchport._update(
                enabled=True,
                # 'mode: routed' is already rejected for port-channels in shared_utils._validate_routed_adapter_settings.
                mode=cast("EosCliConfigGen.PortChannelInterfacesItem.Switchport.Mode | None", adapter.mode),
                phone=self._get_adapter_phone(adapter, connected_endpoint, output_type=EosCliConfigGen.PortChannelInterfacesItem.Switchport.Phone),
            )
            if adapter.mode in ["access", "dot1q-tunnel"] and adapter.vlans is not None:
                try:
                    # For access ports we use the 'vlans' field (str) as 'access_vlan' (int). Attempting to convert.
                    port_channel_interface.switchport.access_vlan = int(adapter.vlans)
                except ValueError as e:
                    msg = (
                        "Adapter 'vlans' value must be a single vlan ID when mode is 'access' or 'dot1q-tunnel'. "
                        f"Got {adapter.vlans} for interface {port_channel_interface.name}."
                    )
                    raise AristaAvdInvalidInputsError(msg) from e

            elif adapter.mode in ["trunk", "trunk phone"]:
                port_channel_interface.switchport.trunk._update(
                    allowed_vlan=self._get_adapter_vlans(adapter),
                    groups=self._get_adapter_trunk_groups(
                        adapter, connected_endpoint, output_type=EosCliConfigGen.PortChannelInterfacesItem.Switchport.Trunk.Groups
                    ),
                    native_vlan_tag=adapter.native_vlan_tag,
                    native_vlan=adapter.native_vlan,
                )

        # EVPN A/A
        if (short_esi := self._get_short_esi(adapter, channel_group_id)) is not None:
            if evpn_ethernet_segment := self._get_adapter_evpn_ethernet_segment_cfg(
                adapter, short_esi, node_index, connected_endpoint, output_type=EosCliConfigGen.PortChannelInterfacesItem.EvpnEthernetSegment
            ):
                port_channel_interface.evpn_ethernet_segment = evpn_ethernet_segment
            if port_channel_mode == "active":
                port_channel_interface.lacp_id = short_esi.replace(":", ".")

        # Set MLAG ID on port-channel if connection is multi-homed and this switch is running MLAG
        elif self.shared_utils.mlag and len(set(adapter.switches)) > 1:
            if port_channel_interface.ptp.enable and adapter.port_channel.ptp_mpass:
                port_channel_interface.ptp.mpass = True
            port_channel_interface.mlag = channel_group_id

        # LACP Fallback
        if port_channel_mode in ["active", "passive"] and adapter.port_channel.lacp_fallback.mode is not None:
            port_channel_interface.lacp_fallback_mode = adapter.port_channel.lacp_fallback.mode
            port_channel_interface.lacp_fallback_timeout = adapter.port_channel.lacp_fallback.timeout

        return port_channel_interface

    def _get_port_channel_subinterface_cfg(
        self: AvdStructuredConfigConnectedEndpointsProtocol,
        subinterface: EosDesigns._DynamicKeys.DynamicConnectedEndpointsItem.ConnectedEndpointsItem.AdaptersItem.PortChannel.SubinterfacesItem,
        adapter: EosDesigns._DynamicKeys.DynamicConnectedEndpointsItem.ConnectedEndpointsItem.AdaptersItem,
        connected_endpoint: EosDesigns._DynamicKeys.DynamicConnectedEndpointsItem.ConnectedEndpointsItem,
        port_channel_subinterface_name: str,
        channel_group_id: int,
    ) -> EosCliConfigGen.PortChannelInterfacesItem:
        """Return structured_config for one port_channel_interface (subinterface)."""
        if (vlan_id := subinterface.vlan_id or subinterface.number) > 4094:
            msg = (
                f"'vlan_id' must be set for '{adapter._internal_data.context}.port_channel.subinterfaces[number={subinterface.number}]'"
                " since the subinterface number is above 4094."
            )
            raise AristaAvdHostInvalidInputsError(msg, host=self.shared_utils.hostname)
        if (dot1q_client_vlan := subinterface.encapsulation_vlan.client_dot1q or subinterface.number) > 4094:
            msg = (
                f"'encapsulation_vlan.client_dot1q' must be set for '{adapter._internal_data.context}.port_channel."
                f"subinterfaces[number={subinterface.number}]' since the subinterface number is above 4094."
            )
            raise AristaAvdHostInvalidInputsError(msg, host=self.shared_utils.hostname)

        # Common port_channel_interface settings
        port_channel_interface = EosCliConfigGen.PortChannelInterfacesItem(
            name=port_channel_subinterface_name,
            description=AvdStringFormatter().format(
                subinterface.description,
                subinterface=port_channel_subinterface_name,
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
        port_channel_interface.encapsulation_vlan.client._update(encapsulation="dot1q", vlan=dot1q_client_vlan)
        port_channel_interface.encapsulation_vlan.network.encapsulation = "client"

        # EVPN A/A
        if (
            short_esi := self._get_short_esi(
                adapter,
                channel_group_id,
                subif_short_esi=subinterface.short_esi,
                hash_extra_value=str(subinterface.number),
            )
        ) is not None:
            port_channel_interface.evpn_ethernet_segment._update(
                identifier=f"{self.inputs.evpn_short_esi_prefix}{short_esi}",
                route_target=short_esi_to_route_target(short_esi),
            )

        if subinterface.structured_config:
            self.custom_structured_configs.nested.port_channel_interfaces.obtain(port_channel_subinterface_name)._deepmerge(
                subinterface.structured_config, list_merge=self.custom_structured_configs.list_merge_strategy
            )

        return strip_null_from_data(port_channel_interface, strip_values_tuple=(None, ""))
