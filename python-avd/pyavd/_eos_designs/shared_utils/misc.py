# Copyright (c) 2023-2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

from functools import cached_property
from typing import TYPE_CHECKING, Protocol

from pyavd._eos_cli_config_gen.schema import EosCliConfigGen
from pyavd._eos_designs.eos_designs_facts.schema import EosDesignsFacts
from pyavd._eos_designs.schema import EosDesigns
from pyavd._errors import (
    AristaAvdError,
    AristaAvdHostInvalidInputsError,
    AristaAvdHostMissingVariableError,
    AristaAvdInvalidInputsError,
    AristaAvdMissingVariableError,
)
from pyavd._utils.default import default
from pyavd._utils.password_utils.password import simple_7_encrypt
from pyavd.api.interface_descriptions import InterfaceDescriptionData
from pyavd.api.pool_manager import PoolManager
from pyavd.j2filters import range_expand

if TYPE_CHECKING:
    from collections.abc import Callable

    from . import SharedUtilsProtocol


class MiscMixin(Protocol):
    """
    Mixin Class providing a subset of SharedUtils.

    Class should only be used as Mixin to the SharedUtils class.
    Using type-hint on self to get proper type-hints on attributes across all Mixins.
    """

    @cached_property
    def all_fabric_devices(self: SharedUtilsProtocol) -> frozenset[str]:
        return frozenset(self.peer_facts.keys())

    @cached_property
    def is_act_digital_twin(self: SharedUtilsProtocol) -> bool:
        """Return True when rendering the ACT Digital Twin version of the fabric."""
        return self.digital_twin and self.inputs.digital_twin.environment == "act"

    @cached_property
    def id(self: SharedUtilsProtocol) -> int | None:
        """
        Node ID.

        Will be sourced from different places depending on the context.

        If running under eos_designs_structured_config:
            Use 'id' from EosDesignsFacts or None

        If running under eos_designs_facts and pool manager is activated:
            Use 'self.node_config.id' if set, since explicit IDs have already been reserved
            and validated during pool preparation. Otherwise obtain a dynamic ID from the pool manager.

        If running under eos_designs_facts and pool manager is _not_ activated:
            Use 'self.node_config.id' which is the ID defined in the node type config or None.
        """
        # Check if we are running from eos_designs_structured_config (facts is an instance of EosDesignsFacts and not EosDesignsFactsGenerator)
        if isinstance(self.switch_facts, EosDesignsFacts):
            # Return id or None
            return self.switch_facts.id

        # We are running from eos_designs_facts.
        # Check if pool manager is activated.
        if self.inputs.fabric_numbering.node_id.algorithm == "pool_manager":
            if not isinstance(self.pool_manager, PoolManager):
                msg = "'fabric_numbering.id.algorithm' is set to 'pool_manager' but no PoolManager instance is available."
                raise AristaAvdError(msg)

            if (node_id := self.node_config.id) is not None:
                return node_id

            return self.pool_manager.get_assignment(pool_type="node_id_pools", shared_utils=self)

        # Pool manager is not activated. Return 'id' from node settings or None.
        return self.node_config.id

    @cached_property
    def filter_tags(self: SharedUtilsProtocol) -> list:
        """Return filter.tags + group if defined."""
        filter_tags = list(self.node_config.filter.tags)
        if self.group is not None:
            filter_tags.append(self.group)
        return filter_tags

    @cached_property
    def igmp_snooping_enabled(self: SharedUtilsProtocol) -> bool:
        return default(self.node_config.igmp_snooping_enabled, self.inputs.default_igmp_snooping_enabled)

    @cached_property
    def only_local_vlan_trunk_groups(self: SharedUtilsProtocol) -> bool:
        return self.inputs.enable_trunk_groups and self.inputs.only_local_vlan_trunk_groups

    @cached_property
    def uplink_switches(self: SharedUtilsProtocol) -> list[str]:
        return self.node_config.uplink_switches._as_list() or self.cv_topology_config.uplink_switches._as_list()

    @cached_property
    def uplink_interfaces(self: SharedUtilsProtocol) -> list[str]:
        if uplink_interface_candidates := range_expand(self.node_config.uplink_interfaces or self.cv_topology_config.uplink_interfaces):
            if len(uplink_interface_candidates) != len(self.uplink_switches):
                msg = (
                    f"Length of 'uplink_interfaces': {len(uplink_interface_candidates)} does not match the length of 'uplink_switches':"
                    f" {len(self.uplink_switches)}"
                )
                raise AristaAvdHostInvalidInputsError(msg, host=self.hostname)
            return uplink_interface_candidates

        uplink_interface_candidates = range_expand(self.default_interfaces.uplink_interfaces)
        if len(uplink_interface_candidates) < len(self.uplink_switches):
            msg = (
                f"Length of 'default_interfaces.uplink_interfaces': {len(uplink_interface_candidates)} is less than the length of 'uplink_switches': "
                f"{len(self.uplink_switches)}."
            )
            raise AristaAvdHostInvalidInputsError(msg, host=self.hostname)

        return uplink_interface_candidates[: len(self.uplink_switches)]

    @cached_property
    def uplink_switch_interfaces(self: SharedUtilsProtocol) -> list[str]:
        return list(self.switch_facts.uplink_switch_interfaces)

    @cached_property
    def serial_number(self: SharedUtilsProtocol) -> str | None:
        """
        serial_number.

        serial_number is inherited from
        Fabric Topology data model serial_number ->
            Host variable var serial_number.
        """
        return default(self.node_config.serial_number, self.inputs.serial_number)

    @cached_property
    def physical_location(self: SharedUtilsProtocol) -> EosCliConfigGen.Metadata:
        """Resolved physical location, preserving node-level rack override."""
        location = EosCliConfigGen.Metadata(rack=self.node_config._get_defined_attr("rack"), rack_unit=self.node_config._get_defined_attr("rack_unit"))
        if (location_name := self.node_config._get("physical_location")) is None:
            return location

        visited_locations: dict[str, None] = {}
        referenced_by = "node_config.physical_location"
        while location_name is not None:
            if location_name in visited_locations:
                cycle_path = [*visited_locations, location_name]
                msg = f"Cycle detected while trying to resolve 'physical_location': {' -> '.join(cycle_path)} (referenced by '{referenced_by}')."
                raise AristaAvdHostInvalidInputsError(msg, host=self.hostname)
            if location_name not in self.inputs.physical_locations:
                if visited_locations:
                    chain_keys = [*visited_locations, location_name]
                    msg = f"Unresolved physical location '{location_name}' while trying to resolve 'physical_location': {' -> '.join(chain_keys)}"
                else:
                    msg = f"Physical location '{location_name}' is missing while trying to resolve 'physical_location'"
                msg += f" (referenced by '{referenced_by}')."
                raise AristaAvdHostInvalidInputsError(msg, host=self.hostname)

            profile = self.inputs.physical_locations[location_name]._deepcopy()
            location._deepinherit(profile._cast_as(EosCliConfigGen.Metadata, ignore_extra_keys=True))
            visited_locations[location_name] = None
            referenced_by = f"physical_locations[name={location_name}].parent_location"
            location_name = profile._get("parent_location")

        return location

    @cached_property
    def site(self: SharedUtilsProtocol) -> str | None:
        return self.physical_location.site

    @cached_property
    def location(self: SharedUtilsProtocol) -> str | None:
        return self.physical_location.location

    @cached_property
    def row(self: SharedUtilsProtocol) -> str | None:
        return self.physical_location.row

    @cached_property
    def rack(self: SharedUtilsProtocol) -> str | None:
        return self.physical_location.rack

    @cached_property
    def rack_unit(self: SharedUtilsProtocol) -> str | None:
        return self.physical_location.rack_unit

    @cached_property
    def max_uplink_switches(self: SharedUtilsProtocol) -> int:
        """max_uplink_switches will default to the length of uplink_switches."""
        return default(self.node_config.max_uplink_switches, len(self.uplink_switches))

    @cached_property
    def p2p_uplinks_mtu(self: SharedUtilsProtocol) -> int | None:
        p2p_uplinks_mtu = default(self.platform_settings.p2p_uplinks_mtu, self.inputs.p2p_uplinks_mtu)
        return default(self.node_config.uplink_mtu, p2p_uplinks_mtu)

    @cached_property
    def fabric_name(self: SharedUtilsProtocol) -> str:
        if not self.inputs.fabric_name:
            msg = "fabric_name"
            raise AristaAvdMissingVariableError(msg)

        return self.inputs.fabric_name

    @cached_property
    def uplink_interface_speed(self: SharedUtilsProtocol) -> EosCliConfigGen.EthernetInterfacesItem.Speed | None:
        return default(self.node_config.uplink_interface_speed, self.default_interfaces.uplink_interface_speed)

    @cached_property
    def uplink_switch_interface_speed(self: SharedUtilsProtocol) -> EosCliConfigGen.EthernetInterfacesItem.Speed | None:
        # Keeping since we will need it when adding speed support under default interfaces.
        return self.node_config.uplink_switch_interface_speed

    @cached_property
    def default_interface_mtu(self: SharedUtilsProtocol) -> int | None:
        return default(self.platform_settings.default_interface_mtu, self.inputs.default_interface_mtu)

    @cached_property
    def evpn_multicast(self: SharedUtilsProtocol) -> bool:
        return self.switch_facts.evpn_multicast is True

    def get_interface_mtu(self: SharedUtilsProtocol, interface_name: str, configured_mtu: int | None) -> int | None:
        """Returns MTU value for the interface."""
        if not self.platform_settings.feature_support.per_interface_mtu:
            return None
        if "." in interface_name and not self.platform_settings.feature_support.subinterface_mtu:
            return None
        return configured_mtu

    def get_ipv4_acl_with_substitution(
        self: SharedUtilsProtocol, name: str, interface_name: str, *, interface_ip: str | None = None, peer_ip: str | None = None
    ) -> EosDesigns.Ipv4AclsItem:
        """
        Get one IPv4 ACL from "ipv4_acls" where fields have been substituted.

        If any substitution is done, the ACL name will get "_<interface_name>" appended.
        """
        if name not in self.inputs.ipv4_acls:
            msg = f"ipv4_acls[name={name}]"
            raise AristaAvdMissingVariableError(msg)
        org_ipv4_acl = self.inputs.ipv4_acls[name]
        # deepcopy to avoid inplace updates below from modifying the original.
        ipv4_acl = org_ipv4_acl._deepcopy()
        ip_replacements = {
            "interface_ip": interface_ip,
            "peer_ip": peer_ip,
        }
        changed = False
        for index, entry in enumerate(ipv4_acl.entries):
            if entry._get("remark"):
                continue

            err_context = f"ipv4_acls[name={name}].entries[{index}]"
            if not entry.source:
                msg = f"{err_context}.source"
                raise AristaAvdMissingVariableError(msg)
            if not entry.destination:
                msg = f"{err_context}.destination"
                raise AristaAvdMissingVariableError(msg)

            entry.source = self._get_acl_field_with_substitution(entry.source, ip_replacements, f"{err_context}.source", interface_name)
            entry.destination = self._get_acl_field_with_substitution(entry.destination, ip_replacements, f"{err_context}.destination", interface_name)
            if entry.source != org_ipv4_acl.entries[index].source or entry.destination != org_ipv4_acl.entries[index].destination:
                changed = True

        if changed:
            ipv4_acl.name += f"_{self.sanitize_interface_name(interface_name)}"
        return ipv4_acl

    def get_ipv4_acl(self: SharedUtilsProtocol, name: str, context: str) -> EosDesigns.Ipv4AclsItem:
        """Get one IPv4 ACL from the catalog without applying field substitution."""
        if (ipv4_acl := self.inputs.ipv4_acls.get(name, None)) is None:
            msg = f"ipv4_acls[name={name}]"
            raise AristaAvdHostMissingVariableError(msg, host=self.hostname)

        for index, entry in enumerate(ipv4_acl.entries):
            if entry._get("remark"):
                continue
            for field in ("source", "destination"):
                if not (field_value := entry._get(field)):
                    msg = f"ipv4_acls[name={name}].entries[{index}].{field}"
                    raise AristaAvdHostMissingVariableError(msg, host=self.hostname)
                if field_value in ("interface_ip", "peer_ip"):
                    msg = (
                        f"Field substitution of the value '{field_value}' defined under "
                        f"'ipv4_acls[name={name}].entries[{index}].{field}' "
                        f"is not supported for reference '{context}'."
                    )
                    raise AristaAvdHostInvalidInputsError(msg, host=self.hostname)

        return ipv4_acl

    def get_ipv6_acl(self: SharedUtilsProtocol, name: str, context: str) -> EosDesigns.Ipv6AclsItem:
        """Get one IPv6 ACL from the catalog without applying field substitution."""
        if (ipv6_acl := self.inputs.ipv6_acls.get(name, None)) is None:
            msg = f"ipv6_acls[name={name}]"
            raise AristaAvdHostMissingVariableError(msg, host=self.hostname)

        for index, entry in enumerate(ipv6_acl.entries):
            if entry._get("remark"):
                continue
            for field in ("source", "destination"):
                if not (field_value := entry._get(field)):
                    msg = f"ipv6_acls[name={name}].entries[{index}].{field}"
                    raise AristaAvdHostMissingVariableError(msg, host=self.hostname)
                # TODO: AVD 7.0.0 - Remove deprecated "interface_ip" token below.
                if field_value in ("interface_ipv6", "peer_ipv6", "interface_ip"):
                    msg = (
                        f"Field substitution of the value '{field_value}' defined under "
                        f"'ipv6_acls[name={name}].entries[{index}].{field}' "
                        f"is not supported for reference '{context}'."
                    )
                    raise AristaAvdHostInvalidInputsError(msg, host=self.hostname)

        return ipv6_acl

    def get_ipv6_acl_with_substitution(
        self: SharedUtilsProtocol, name: str, interface_name: str, *, interface_ipv6: str | None = None, peer_ipv6: str | None = None
    ) -> EosDesigns.Ipv6AclsItem:
        """
        Get one IPv6 ACL from "ipv6_acls" where fields have been substituted.

        If any substitution is done, the ACL name will get "_<interface_name>" appended.
        """
        if name not in self.inputs.ipv6_acls:
            msg = f"ipv6_acls[name={name}]"
            raise AristaAvdMissingVariableError(msg)
        org_ipv6_acl = self.inputs.ipv6_acls[name]
        # deepcopy to avoid inplace updates below from modifying the original.
        ipv6_acl = org_ipv6_acl._deepcopy()
        ip_replacements = {
            "interface_ipv6": interface_ipv6,
            "peer_ipv6": peer_ipv6,
            # TODO: AVD 7.0.0 - Remove deprecated token below.
            "interface_ip": interface_ipv6,
        }
        changed = False
        for index, entry in enumerate(ipv6_acl.entries):
            if entry._get("remark"):
                continue

            err_context = f"ipv6_acls[name={name}].entries[{index}]"
            if not entry.source:
                msg = f"{err_context}.source"
                raise AristaAvdMissingVariableError(msg)
            if not entry.destination:
                msg = f"{err_context}.destination"
                raise AristaAvdMissingVariableError(msg)

            entry.source = self._get_acl_field_with_substitution(entry.source, ip_replacements, f"{err_context}.source", interface_name)
            entry.destination = self._get_acl_field_with_substitution(entry.destination, ip_replacements, f"{err_context}.destination", interface_name)
            if entry.source != org_ipv6_acl.entries[index].source or entry.destination != org_ipv6_acl.entries[index].destination:
                changed = True

        if changed:
            ipv6_acl.name += f"_{self.sanitize_interface_name(interface_name)}"
        return ipv6_acl

    @staticmethod
    def _get_acl_field_with_substitution(field_value: str, replacements: dict[str, str | None], field_context: str, interface_name: str) -> str:
        """
        Checks one field if the value can be substituted.

        The given "replacements" dict will be parsed as:
          key: substitution field to look for
          value: replacement value to set.

        If a replacement is done, but the value is None, an error will be raised.
        """
        if field_value not in replacements:
            return field_value

        if (replacement_value := replacements[field_value]) is None:
            msg = (
                f"Unable to perform substitution of the value '{field_value}' defined under '{field_context}', "
                f"since no substitution value was found for interface '{interface_name}'. "
                "Make sure to set the appropriate fields on the interface."
            )
            raise AristaAvdError(msg)

        return replacement_value

    def get_prefix_list(self: SharedUtilsProtocol, name: str) -> EosCliConfigGen.PrefixListsItem:
        """Retrieve prefix list from self.inputs.ipv4_prefix_list_catalog."""
        if name not in self.inputs.ipv4_prefix_list_catalog:
            msg = f"ipv4_prefix_list_catalog[name={name}]"
            raise AristaAvdMissingVariableError(msg)
        return self.inputs.ipv4_prefix_list_catalog[name]._cast_as(EosCliConfigGen.PrefixListsItem)

    def get_ipv6_prefix_list(self: SharedUtilsProtocol, name: str) -> EosCliConfigGen.Ipv6PrefixListsItem:
        """Retrieve prefix list from self.inputs.ipv6_prefix_list_catalog."""
        if name not in self.inputs.ipv6_prefix_list_catalog:
            msg = f"ipv6_prefix_list_catalog[name={name}]"
            raise AristaAvdMissingVariableError(msg)
        return self.inputs.ipv6_prefix_list_catalog[name]._cast_as(EosCliConfigGen.Ipv6PrefixListsItem)

    def get_l3_bgp_route_map_in(self: SharedUtilsProtocol, name: str, prefix_list_name: str, *, no_advertise: bool = False) -> EosCliConfigGen.RouteMapsItem:
        """
        Generate the inbound route-map for the Router BGP neighbors for node_config.l3_interfaces or node_config.l3_port_channels.

        Args:
            name: the route-map name RM-BGP-<PEER-IP>-IN
            prefix_list_name: the prefix-list name to use for the sequence 10 permit match entry.
            no_advertise: if True, set the community no-advertise on the sequence 10 entry.
        """
        route_map = EosCliConfigGen.RouteMapsItem(name=name)
        sequence_number = EosCliConfigGen.RouteMapsItem.SequenceNumbersItem(
            sequence=10, type="permit", match=EosCliConfigGen.RouteMapsItem.SequenceNumbersItem.Match([f"ip address prefix-list {prefix_list_name}"])
        )
        # set no advertise is set only for WAN neighbors, which will also have prefix_list_in
        if no_advertise:
            sequence_number.set.append("community no-advertise additive")

        route_map.sequence_numbers.append(sequence_number)
        return route_map

    def get_l3_bgp_route_map_out(self: SharedUtilsProtocol, name: str, prefix_list_name: str | None = None) -> EosCliConfigGen.RouteMapsItem:
        """
        Generate the outbound route-map for the Router BGP neighbors for node_config.l3_interfaces or node_config.l3_port_channels.

        Args:
            name: the route-map name RM-BGP-<PEER-IP>-OUT
            prefix_list_name: the prefix-list name to use for the sequence 10 permit match entry,
        """
        route_map = EosCliConfigGen.RouteMapsItem(name=name)
        if prefix_list_name:
            route_map.sequence_numbers.append_new(
                sequence=10, type="permit", match=EosCliConfigGen.RouteMapsItem.SequenceNumbersItem.Match([f"ip address prefix-list {prefix_list_name}"])
            )
            route_map.sequence_numbers.append_new(sequence=20, type="deny")
        else:
            route_map.sequence_numbers.append_new(
                sequence=10,
                type="deny",
            )
        return route_map

    def get_l3_bgp_ipv6_route_map_in(self: SharedUtilsProtocol, name: str, prefix_list_name: str) -> EosCliConfigGen.RouteMapsItem:
        """Generate an inbound IPv6 route-map for an L3 interface or L3 Port-Channel BGP neighbor."""
        route_map = EosCliConfigGen.RouteMapsItem(name=name)
        route_map.sequence_numbers.append_new(
            sequence=10, type="permit", match=EosCliConfigGen.RouteMapsItem.SequenceNumbersItem.Match([f"ipv6 address prefix-list {prefix_list_name}"])
        )
        return route_map

    def get_l3_bgp_ipv6_route_map_out(self: SharedUtilsProtocol, name: str, prefix_list_name: str) -> EosCliConfigGen.RouteMapsItem:
        """Generate an outbound IPv6 route-map for an L3 interface or L3 Port-Channel BGP neighbor."""
        route_map = EosCliConfigGen.RouteMapsItem(name=name)
        route_map.sequence_numbers.append_new(
            sequence=10, type="permit", match=EosCliConfigGen.RouteMapsItem.SequenceNumbersItem.Match([f"ipv6 address prefix-list {prefix_list_name}"])
        )
        route_map.sequence_numbers.append_new(sequence=20, type="deny")
        return route_map

    def _get_l3_generic_interface_bgp_description(
        self: SharedUtilsProtocol,
        interface: (
            EosDesigns._DynamicKeys.DynamicNodeTypesItem.NodeTypes.NodesItem.L3InterfacesItem
            | EosDesigns._DynamicKeys.DynamicNodeTypesItem.NodeTypes.NodesItem.L3PortChannelsItem
        ),
        peer_interface: str | None,
        description_function: Callable[[InterfaceDescriptionData], str | None],
    ) -> str | None:
        """Returns the BGP neighbor description for an L3 interface or L3 Port-Channel."""
        return (
            interface.description
            or description_function(
                InterfaceDescriptionData(
                    shared_utils=self,
                    interface=interface.name,
                    peer=interface.peer,
                    peer_interface=peer_interface,
                    wan_carrier=interface.wan_carrier,
                    wan_circuit_id=interface.wan_circuit_id,
                ),
            )
            or None
        )

    def _update_l3_generic_interface_ipv4_bgp(
        self: SharedUtilsProtocol,
        interface: (
            EosDesigns._DynamicKeys.DynamicNodeTypesItem.NodeTypes.NodesItem.L3InterfacesItem
            | EosDesigns._DynamicKeys.DynamicNodeTypesItem.NodeTypes.NodesItem.L3PortChannelsItem
        ),
        description: str | None,
        context: str,
        neighbors: EosCliConfigGen.RouterBgp.Neighbors,
        prefix_lists: EosCliConfigGen.PrefixLists,
        route_maps: EosCliConfigGen.RouteMaps,
    ) -> None:
        """Creates an IPv4 BGP neighbor entry for an L3 interface or L3 Port-Channel if peer_ip and bgp are configured."""
        if not (interface.peer_ip and interface.bgp):
            return

        is_wan_interface = bool(interface.wan_carrier)

        if is_wan_interface and not interface.bgp.ipv4_prefix_list_in:
            # TODO: Use source here when available.
            msg = f"BGP is enabled but 'bgp.ipv4_prefix_list_in' is not configured for '{context}'."
            raise AristaAvdInvalidInputsError(msg)

        neighbor = EosCliConfigGen.RouterBgp.NeighborsItem(
            ip_address=interface.peer_ip,
            remote_as=interface.bgp.peer_as,
            description=description,
        )

        if interface.bgp.ipv4_prefix_list_in:
            if interface.bgp.ipv4_prefix_list_in not in prefix_lists:
                prefix_lists.append(self.get_prefix_list(interface.bgp.ipv4_prefix_list_in))
            rm_in_name = f"RM-BGP-{neighbor.ip_address}-IN"
            neighbor.route_map_in = rm_in_name
            route_maps.append(self.get_l3_bgp_route_map_in(rm_in_name, interface.bgp.ipv4_prefix_list_in, no_advertise=is_wan_interface))

        if interface.bgp.ipv4_prefix_list_out and interface.bgp.ipv4_prefix_list_out not in prefix_lists:
            prefix_lists.append(self.get_prefix_list(interface.bgp.ipv4_prefix_list_out))

        rm_out_name = f"RM-BGP-{neighbor.ip_address}-OUT"
        neighbor.route_map_out = rm_out_name
        route_maps.append(self.get_l3_bgp_route_map_out(rm_out_name, interface.bgp.ipv4_prefix_list_out))

        neighbors.append(neighbor)

    def _update_l3_generic_interface_ipv6_bgp(
        self: SharedUtilsProtocol,
        interface: (
            EosDesigns._DynamicKeys.DynamicNodeTypesItem.NodeTypes.NodesItem.L3InterfacesItem
            | EosDesigns._DynamicKeys.DynamicNodeTypesItem.NodeTypes.NodesItem.L3PortChannelsItem
        ),
        description: str | None,
        context: str,
        neighbors: EosCliConfigGen.RouterBgp.Neighbors,
        prefix_lists: EosCliConfigGen.Ipv6PrefixLists,
        route_maps: EosCliConfigGen.RouteMaps,
    ) -> None:
        """Create an IPv6 BGP neighbor and its prefix-list and route-map policy objects."""
        if not (interface.peer_ipv6 and interface.bgp):
            return

        if interface.wan_carrier:
            msg = f"IPv6 BGP peering is not supported on WAN interfaces. Got 'peer_ipv6: {interface.peer_ipv6}' on '{context}'"
            raise AristaAvdInvalidInputsError(msg)

        neighbor = EosCliConfigGen.RouterBgp.NeighborsItem(
            ip_address=interface.peer_ipv6,
            remote_as=interface.bgp.peer_as,
            description=description,
        )

        if interface.bgp.ipv6_prefix_list_in:
            if interface.bgp.ipv6_prefix_list_in not in prefix_lists:
                prefix_lists.append(self.get_ipv6_prefix_list(interface.bgp.ipv6_prefix_list_in))
            rm_in_name = f"RM-BGP-{neighbor.ip_address}-IN"
            neighbor.route_map_in = rm_in_name
            route_maps.append(self.get_l3_bgp_ipv6_route_map_in(rm_in_name, interface.bgp.ipv6_prefix_list_in))

        # Since IPv6 BGP is not supported on WAN interfaces, only configure an outbound route-map when an IPv6 prefix-list is explicitly defined.
        if interface.bgp.ipv6_prefix_list_out:
            if interface.bgp.ipv6_prefix_list_out not in prefix_lists:
                prefix_lists.append(self.get_ipv6_prefix_list(interface.bgp.ipv6_prefix_list_out))
            rm_out_name = f"RM-BGP-{neighbor.ip_address}-OUT"
            neighbor.route_map_out = rm_out_name
            route_maps.append(self.get_l3_bgp_ipv6_route_map_out(rm_out_name, interface.bgp.ipv6_prefix_list_out))

        neighbors.append(neighbor)

    @cached_property
    def l3_bgp_objects(
        self: SharedUtilsProtocol,
    ) -> tuple[EosCliConfigGen.RouterBgp.Neighbors, EosCliConfigGen.PrefixLists, EosCliConfigGen.Ipv6PrefixLists, EosCliConfigGen.RouteMaps]:
        """Generates the EosCliConfigGen Router BGP Neighbors and their associated PrefixListsItem and RouteMapsItem."""
        neighbors = EosCliConfigGen.RouterBgp.Neighbors()
        prefix_lists = EosCliConfigGen.PrefixLists()
        ipv6_prefix_lists = EosCliConfigGen.Ipv6PrefixLists()
        route_maps = EosCliConfigGen.RouteMaps()

        for interface in self.l3_interfaces:
            has_bgp = bool(interface.bgp and (interface.peer_ip or interface.peer_ipv6))
            description = (
                self._get_l3_generic_interface_bgp_description(interface, interface.peer_interface, self.interface_descriptions.underlay_ethernet_interface)
                if has_bgp
                else None
            )
            self._update_l3_generic_interface_ipv4_bgp(interface, description, f"l3_interfaces[{interface.name}]", neighbors, prefix_lists, route_maps)
            self._update_l3_generic_interface_ipv6_bgp(interface, description, f"l3_interfaces[{interface.name}]", neighbors, ipv6_prefix_lists, route_maps)

        for interface in self.node_config.l3_port_channels:
            has_bgp = bool(interface.bgp and (interface.peer_ip or interface.peer_ipv6))
            description = (
                self._get_l3_generic_interface_bgp_description(
                    interface, interface.peer_port_channel, self.interface_descriptions.underlay_port_channel_interface
                )
                if has_bgp
                else None
            )
            self._update_l3_generic_interface_ipv4_bgp(interface, description, f"l3_port_channels[{interface.name}]", neighbors, prefix_lists, route_maps)
            self._update_l3_generic_interface_ipv6_bgp(interface, description, f"l3_port_channels[{interface.name}]", neighbors, ipv6_prefix_lists, route_maps)

        return neighbors, prefix_lists, ipv6_prefix_lists, route_maps

    @property
    def l3_bgp_neighbors(self: SharedUtilsProtocol) -> EosCliConfigGen.RouterBgp.Neighbors:
        return self.l3_bgp_objects[0]

    @property
    def l3_bgp_prefix_lists(self: SharedUtilsProtocol) -> EosCliConfigGen.PrefixLists:
        return self.l3_bgp_objects[1]

    @property
    def l3_bgp_route_maps(self: SharedUtilsProtocol) -> EosCliConfigGen.RouteMaps:
        return self.l3_bgp_objects[3]

    @property
    def l3_bgp_ipv6_prefix_lists(self: SharedUtilsProtocol) -> EosCliConfigGen.Ipv6PrefixLists:
        return self.l3_bgp_objects[2]

    @cached_property
    def is_sfe_interface_profile_supported(self: SharedUtilsProtocol) -> bool:
        """Returns bool indicating whether platform SFE interface profile is supported."""
        return self.platform_settings.feature_support.platform_sfe_interface_profile.supported

    @cached_property
    def max_rx_queues(self: SharedUtilsProtocol) -> int:
        """
        Returns maximum value allowed for rx_queue count configured under L3 interface or L3 Port-Channel interface.

        This is used for building SFE interface profile.
        """
        if not self.is_sfe_interface_profile_supported:
            return 0
        return self.platform_settings.feature_support.platform_sfe_interface_profile.max_rx_queues

    @cached_property
    def all_connected_endpoints(
        self: SharedUtilsProtocol,
    ) -> EosDesigns._DynamicKeys.DynamicConnectedEndpoints:
        """Emit the complete list of connected_endpoints and custom_connected_endpoints, prioritizing custom_connected_endpoints."""
        all_connected_endpoints = EosDesigns._DynamicKeys.DynamicConnectedEndpoints()
        if self.inputs.connected_endpoints:
            dyn_connected_endpoints_item = EosDesigns._DynamicKeys.DynamicConnectedEndpointsItem(
                key="connected_endpoints",
                value=self.inputs.connected_endpoints._cast_as(EosDesigns._DynamicKeys.DynamicConnectedEndpointsItem.ConnectedEndpoints),
            )
            dyn_connected_endpoints_item._internal_data.description = None
            dyn_connected_endpoints_item._internal_data.type = None
            all_connected_endpoints.append(dyn_connected_endpoints_item)

        for dyn_connected_endpoints in self.inputs._dynamic_keys.custom_connected_endpoints:
            dyn_connected_endpoints_item = dyn_connected_endpoints._cast_as(EosDesigns._DynamicKeys.DynamicConnectedEndpointsItem)
            dyn_connected_endpoints_item._internal_data.description = self.inputs.custom_connected_endpoints_keys[dyn_connected_endpoints.key].description
            dyn_connected_endpoints_item._internal_data.type = self.inputs.custom_connected_endpoints_keys[dyn_connected_endpoints.key].type
            all_connected_endpoints.append(dyn_connected_endpoints_item)

        for dyn_connected_endpoints in self.inputs._dynamic_keys.connected_endpoints:
            if dyn_connected_endpoints.key not in all_connected_endpoints:
                dyn_connected_endpoints._internal_data.description = self.inputs.connected_endpoints_keys[dyn_connected_endpoints.key].description
                dyn_connected_endpoints._internal_data.type = self.inputs.connected_endpoints_keys[dyn_connected_endpoints.key].type
                all_connected_endpoints.append(dyn_connected_endpoints)

        return all_connected_endpoints

    def get_ipsec_key(self: SharedUtilsProtocol, cleartext_key: str, profile_name: str) -> str:
        """
        Return a type 7 encrypted shared key for IPsec.

        Args:
            cleartext_key: The cleartext key to encrypt
            profile_name: The profile name to derive a salt deterministically

        Returns:
            str: type 7 encrypted key.
        """
        # Need to compute it deterministically
        salt = sum(bytearray(profile_name, "ascii")) % 16

        return simple_7_encrypt(cleartext_key, salt)

    @cached_property
    def is_campus_device(self: SharedUtilsProtocol) -> bool:
        """Return True if generation of the Campus tags is globally enabled and current device is a Campus device."""
        return bool(self.inputs.generate_cv_tags.campus_fabric and default(self.node_config.campus, self.inputs.campus))
