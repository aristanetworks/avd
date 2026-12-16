# Copyright (c) 2023-2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

import re
from hashlib import sha256
from typing import TYPE_CHECKING, Literal, Protocol

from pyavd._eos_cli_config_gen.schema import EosCliConfigGen
from pyavd._errors import AristaAvdError, AristaAvdHostInvalidInputsError, AristaAvdHostMissingVariableError, AristaAvdInvalidInputsError
from pyavd._utils.get import get_v2
from pyavd._utils.short_esi_to_route_target import short_esi_to_route_target
from pyavd._utils.undefined import Undefined, UndefinedType
from pyavd.j2filters import list_compress, range_expand

if TYPE_CHECKING:
    from typing import TypeVar

    from pyavd._eos_designs.schema import EosDesigns

    from . import AvdStructuredConfigConnectedEndpointsProtocol

    T_Ptp = TypeVar("T_Ptp", EosCliConfigGen.EthernetInterfacesItem.Ptp, EosCliConfigGen.PortChannelInterfacesItem.Ptp)
    T_Link_Tracking_Groups = TypeVar(
        "T_Link_Tracking_Groups", EosCliConfigGen.EthernetInterfacesItem.LinkTrackingGroups, EosCliConfigGen.PortChannelInterfacesItem.LinkTrackingGroups
    )
    T_Sflow = TypeVar("T_Sflow", EosCliConfigGen.EthernetInterfacesItem.Sflow, EosCliConfigGen.PortChannelInterfacesItem.Sflow)
    T_FlowTracker = TypeVar("T_FlowTracker", EosCliConfigGen.EthernetInterfacesItem.FlowTracker, EosCliConfigGen.PortChannelInterfacesItem.FlowTracker)
    T_StormControl = TypeVar("T_StormControl", EosCliConfigGen.EthernetInterfacesItem.StormControl, EosCliConfigGen.PortChannelInterfacesItem.StormControl)
    T_TrunkGroups = TypeVar(
        "T_TrunkGroups", EosCliConfigGen.EthernetInterfacesItem.Switchport.Trunk.Groups, EosCliConfigGen.PortChannelInterfacesItem.Switchport.Trunk.Groups
    )
    T_EvpnEthernetSegment = TypeVar(
        "T_EvpnEthernetSegment", EosCliConfigGen.EthernetInterfacesItem.EvpnEthernetSegment, EosCliConfigGen.PortChannelInterfacesItem.EvpnEthernetSegment
    )
    T_Phone = TypeVar("T_Phone", EosCliConfigGen.EthernetInterfacesItem.Switchport.Phone, EosCliConfigGen.PortChannelInterfacesItem.Switchport.Phone)
    T_AddressLocking = TypeVar(
        "T_AddressLocking", EosCliConfigGen.EthernetInterfacesItem.AddressLocking, EosCliConfigGen.PortChannelInterfacesItem.AddressLocking
    )


class UtilsMixin(Protocol):
    """
    Mixin Class with internal functions.

    Class should only be used as Mixin to a AvdStructuredConfig class or other Mixins.
    """

    def _get_short_esi(
        self: AvdStructuredConfigConnectedEndpointsProtocol,
        adapter: EosDesigns._DynamicKeys.DynamicConnectedEndpointsItem.ConnectedEndpointsItem.AdaptersItem,
        channel_group_id: int,
        subif_short_esi: str | None = None,
        hash_extra_value: str = "",
    ) -> str | None:
        """Return short_esi for one adapter or subinterface."""
        if not self.shared_utils.overlay_evpn or not (self.shared_utils.overlay_vtep or self.shared_utils.overlay_ler):
            return None

        if (short_esi := (subif_short_esi or adapter.ethernet_segment.short_esi)) is None:
            return None

        if len(set(adapter.switches)) < 2:
            # Only configure ESI for multi-homing.
            msg = f"The length of '{adapter._internal_data.context}.switches' should be greater than 1 to configure short ESI."
            raise AristaAvdInvalidInputsError(msg)

        endpoint_ports = adapter.endpoint_ports
        short_esi = str(short_esi)
        if short_esi.lower() == "auto":
            esi_hash = sha256(
                "".join(
                    [hash_extra_value, *adapter.switches[:2], *adapter.switch_ports[:2], *endpoint_ports[:2], str(channel_group_id)],
                ).encode("UTF-8"),
            ).hexdigest()
            short_esi = re.sub(r"([0-9a-f]{4})", "\\1:", esi_hash)[:14]

        if len(short_esi.split(":")) != 3:
            msg = f"Invalid 'short_esi': '{short_esi}' on connected endpoints adapter. Must be in the format xxxx:xxxx:xxxx"
            raise AristaAvdError(msg)

        return short_esi

    def _validate_routed_port_support(
        self: AvdStructuredConfigConnectedEndpointsProtocol,
        adapter: EosDesigns._DynamicKeys.DynamicConnectedEndpointsItem.ConnectedEndpointsItem.AdaptersItem,
    ) -> None:
        """
        Raise if routed ports are not supported on this device.

        Routed ports are placed in the default VRF and advertised through the 'redistribute connected' of the underlay.
        This is only the case for an 'ebgp' or 'ospf' underlay without overlay and outside of WAN.
        The protocol names are compared on purpose, so new protocols are not supported until verified.
        """
        shared_utils = self.shared_utils
        underlay_routing_protocol = shared_utils.underlay_routing_protocol
        if not shared_utils.underlay_router:
            reason = "on nodes with 'underlay_router: false'."
        elif shared_utils.is_wan_router:
            reason = "on WAN routers."
        elif shared_utils.overlay_routing_protocol != "none":
            reason = f"with 'overlay_routing_protocol: {shared_utils.overlay_routing_protocol}'. Only 'none' is supported."
        elif underlay_routing_protocol not in ("ebgp", "ospf"):
            reason = f"with 'underlay_routing_protocol: {underlay_routing_protocol}'. Only 'ebgp' and 'ospf' are supported."
        elif shared_utils.uplink_type not in ("p2p", "p2p-vrfs"):
            reason = f"with 'uplink_type: {shared_utils.uplink_type}'."
        elif underlay_routing_protocol == "ebgp" and shared_utils.underlay_ipv6_numbered:
            reason = "with 'underlay_ipv6_numbered: true'."
        else:
            return

        msg = f"'{adapter._internal_data.context}.mode: routed' is not supported {reason}"
        raise AristaAvdHostInvalidInputsError(msg, host=shared_utils.hostname)

    def _get_network_port_switch_ipv4_addresses(
        self: AvdStructuredConfigConnectedEndpointsProtocol,
        network_port: EosDesigns.NetworkPortsItem,
        switch_ports: list[str],
    ) -> list[str]:
        """
        Return the validated 'switch_ipv4_addresses' of a routed network_port, aligned with the expanded switch_ports.

        Returns an empty list for network_ports without 'mode: routed'.

        Raises:
            AristaAvdInvalidInputsError: If the number of addresses does not match the number of ports.
        """
        if network_port.mode != "routed":
            return []

        switch_ipv4_addresses = network_port.switch_ipv4_addresses._as_list()
        if len(switch_ipv4_addresses) != len(switch_ports):
            msg = (
                f"'{network_port._internal_data.context}.switch_ipv4_addresses' must have one address per port in the expanded 'switch_ports'. "
                f"Got {len(switch_ipv4_addresses)} addresses for {len(switch_ports)} ports."
            )
            raise AristaAvdHostInvalidInputsError(msg, host=self.shared_utils.hostname)

        return switch_ipv4_addresses

    def _get_adapter_trunk_groups(
        self: AvdStructuredConfigConnectedEndpointsProtocol,
        adapter: EosDesigns._DynamicKeys.DynamicConnectedEndpointsItem.ConnectedEndpointsItem.AdaptersItem,
        connected_endpoint: EosDesigns._DynamicKeys.DynamicConnectedEndpointsItem.ConnectedEndpointsItem,
        output_type: type[T_TrunkGroups],
    ) -> T_TrunkGroups | UndefinedType:
        """Return trunk_groups for one adapter."""
        if not self.inputs.enable_trunk_groups or adapter.mode not in ["trunk", "trunk phone"]:
            return Undefined

        if adapter._get("trunk_groups") is None:
            msg = f"'trunk_groups' for the connected_endpoint {connected_endpoint.name} is required."
            raise AristaAvdInvalidInputsError(msg)

        return output_type(adapter.trunk_groups)

    def _get_adapter_storm_control(
        self: AvdStructuredConfigConnectedEndpointsProtocol,
        adapter: EosDesigns._DynamicKeys.DynamicConnectedEndpointsItem.ConnectedEndpointsItem.AdaptersItem,
        output_type: type[T_StormControl],
    ) -> T_StormControl | UndefinedType:
        """Return storm_control for one adapter."""
        if self.shared_utils.platform_settings.feature_support.interface_storm_control and adapter.storm_control:
            return adapter.storm_control._cast_as(output_type)

        return Undefined

    def _get_adapter_evpn_ethernet_segment_cfg(
        self: AvdStructuredConfigConnectedEndpointsProtocol,
        adapter: EosDesigns._DynamicKeys.DynamicConnectedEndpointsItem.ConnectedEndpointsItem.AdaptersItem,
        short_esi: str | None,
        node_index: int,
        connected_endpoint: EosDesigns._DynamicKeys.DynamicConnectedEndpointsItem.ConnectedEndpointsItem,
        output_type: type[T_EvpnEthernetSegment],
        default_df_algo: str | None = None,
        default_redundancy: Literal["all-active", "single-active"] | None = None,
    ) -> T_EvpnEthernetSegment | UndefinedType:
        """Return evpn_ethernet_segment_cfg for one adapter."""
        if short_esi is None:
            return Undefined

        evpn_ethernet_segment = output_type(
            identifier=f"{self.inputs.evpn_short_esi_prefix}{short_esi}",
            redundancy=adapter.ethernet_segment.redundancy or default_redundancy,
            route_target=short_esi_to_route_target(short_esi),
        )
        if (designated_forwarder_algorithm := adapter.ethernet_segment.designated_forwarder_algorithm or default_df_algo) is None:
            return evpn_ethernet_segment

        if designated_forwarder_algorithm == "modulus":
            evpn_ethernet_segment.designated_forwarder_election.algorithm = "modulus"

        elif designated_forwarder_algorithm == "auto":
            auto_preferences = range((len(adapter.switches) - 1) * 100, -1, -100)
            evpn_ethernet_segment.designated_forwarder_election._update(
                algorithm="preference",
                preference_value=auto_preferences[node_index],
                dont_preempt=adapter.ethernet_segment._get_defined_attr("dont_preempt"),
            )

        elif designated_forwarder_algorithm == "preference":
            # TODO: Add check for length of designated_forwarder_preferences
            designated_forwarder_preferences = get_v2(
                adapter.ethernet_segment,
                "designated_forwarder_preferences",
                required=True,
                custom_error_msg=f"ethernet_segment.designated_forwarder_preferences for the connected_endpoint {connected_endpoint.name}.",
            )
            evpn_ethernet_segment.designated_forwarder_election._update(
                algorithm="preference",
                preference_value=designated_forwarder_preferences[node_index],
                dont_preempt=adapter.ethernet_segment._get_defined_attr("dont_preempt"),
            )

        return evpn_ethernet_segment

    def _get_adapter_link_tracking_groups(
        self: AvdStructuredConfigConnectedEndpointsProtocol,
        adapter: EosDesigns._DynamicKeys.DynamicConnectedEndpointsItem.ConnectedEndpointsItem.AdaptersItem,
        output_type: type[T_Link_Tracking_Groups],
    ) -> T_Link_Tracking_Groups | UndefinedType:
        """Return link_tracking_groups for one adapter."""
        if self.shared_utils.link_tracking_groups is None or not adapter.link_tracking.enabled:
            return Undefined

        output = output_type()
        default_name = next(iter(self.shared_utils.link_tracking_groups)).name
        output.append_new(name=adapter.link_tracking.name or default_name, direction="downstream")
        return output

    def _get_adapter_ptp(
        self: AvdStructuredConfigConnectedEndpointsProtocol,
        adapter: EosDesigns._DynamicKeys.DynamicConnectedEndpointsItem.ConnectedEndpointsItem.AdaptersItem,
        output_type: type[T_Ptp],
    ) -> T_Ptp | UndefinedType:
        """Return ptp for one adapter."""
        if not (adapter.ptp.enabled and self.shared_utils.platform_settings.feature_support.ptp):
            return Undefined

        # Apply PTP profile config
        if (ptp_profile_name := adapter.ptp.profile or self.shared_utils.ptp_profile_name) is not None:
            if ptp_profile_name not in self.inputs.ptp_profiles:
                msg = f"PTP Profile '{ptp_profile_name}' referenced under {adapter._internal_data.context} does not exist in `ptp_profiles`."
                raise AristaAvdInvalidInputsError(msg)

            # Create a copy and removes the .profile attribute since the target model has a .profile key with a different schema.
            ptp_profile_config = self.inputs.ptp_profiles[ptp_profile_name]._deepcopy()
            delattr(ptp_profile_config, "profile")
            ptp_config = ptp_profile_config._cast_as(output_type, ignore_extra_keys=True)
        else:
            ptp_config = output_type()

        ptp_config.enable = True

        if adapter.ptp.endpoint_role not in ["dynamic", "bmca"]:
            ptp_config.role = "master"

        return ptp_config

    def _get_adapter_phone(
        self: AvdStructuredConfigConnectedEndpointsProtocol,
        adapter: EosDesigns._DynamicKeys.DynamicConnectedEndpointsItem.ConnectedEndpointsItem.AdaptersItem,
        connected_endpoint: EosDesigns._DynamicKeys.DynamicConnectedEndpointsItem.ConnectedEndpointsItem,
        output_type: type[T_Phone],
    ) -> T_Phone | UndefinedType:
        """Return phone settings for one adapter."""
        if not adapter.phone_vlan:
            return Undefined

        # Verify that "mode" is set to "trunk phone"
        if adapter.mode != "trunk phone":
            msg = f"Setting 'phone_vlan' requires 'mode: trunk phone' to be set on connected endpoint '{connected_endpoint.name}'."
            raise AristaAvdError(msg)

        # Verify that "vlans" is not set, since data vlan is picked up from 'native_vlan'.
        if adapter.vlans:
            msg = (
                "With 'phone_vlan' and 'mode: trunk phone' the data VLAN is set via 'native_vlan' instead of 'vlans'. Found 'vlans' on connected endpoint"
                f" '{connected_endpoint.name}'."
            )
            raise AristaAvdError(msg)

        return output_type(trunk=adapter.phone_trunk_mode, vlan=adapter.phone_vlan)

    def _get_adapter_l2_mtu(
        self: AvdStructuredConfigConnectedEndpointsProtocol,
        adapter: EosDesigns._DynamicKeys.DynamicConnectedEndpointsItem.ConnectedEndpointsItem.AdaptersItem,
    ) -> int | None:
        """Return l2_mtu for one adapter."""
        if self.shared_utils.platform_settings.feature_support.per_interface_l2_mtu and adapter.l2_mtu:
            return adapter.l2_mtu

        return None

    def _get_adapter_address_locking(
        self: AvdStructuredConfigConnectedEndpointsProtocol,
        adapter: EosDesigns._DynamicKeys.DynamicConnectedEndpointsItem.ConnectedEndpointsItem.AdaptersItem,
        output_type: type[T_AddressLocking],
    ) -> T_AddressLocking | UndefinedType:
        """Return address_locking for one adapter, mapping ipv4/ipv6 flags to address_family format."""
        feature_support = self.shared_utils.platform_settings.feature_support
        if not (adapter.address_locking and feature_support.address_locking.supported):
            return Undefined

        address_locking = output_type()
        if isinstance(address_locking, EosCliConfigGen.PortChannelInterfacesItem.AddressLocking):
            if adapter.address_locking.ipv4 is False:
                address_locking.address_family.ipv4 = adapter.address_locking.ipv4
            if adapter.address_locking.ipv6 is False:
                address_locking.address_family.ipv6 = adapter.address_locking.ipv6
        else:  # EosCliConfigGen.EthernetInterfacesItem.AddressLocking
            address_locking.address_family.ipv4 = adapter.address_locking.ipv4
            if feature_support.address_locking.ipv6_ethernet_interface:
                address_locking.address_family.ipv6 = adapter.address_locking.ipv6
        return address_locking

    def _get_adapter_dot1x(
        self: AvdStructuredConfigConnectedEndpointsProtocol,
        adapter: EosDesigns._DynamicKeys.DynamicConnectedEndpointsItem.ConnectedEndpointsItem.AdaptersItem,
    ) -> EosCliConfigGen.EthernetInterfacesItem.Dot1x:
        """
        Return dot1x for one adapter.

        Raise AristaAvdInvalidInputsError if dot1x is not globally enabled.
        """
        if not self.inputs.dot1x_settings.enabled:
            msg = (
                f"802.1X settings are configured under '{adapter._internal_data.context}' but 802.1X is not enabled globally. "
                "802.1X must be enabled globally by setting 'dot1x_settings.enabled: true' before configuring 802.1X on any interface."
            )
            raise AristaAvdInvalidInputsError(msg)

        dot1x = adapter.dot1x._cast_as(EosCliConfigGen.EthernetInterfacesItem.Dot1x, ignore_extra_keys=True)
        action = adapter.dot1x.aaa.unresponsive.action
        ipv4_acl = action.traffic_allow_ipv4_acl
        ipv4_standard_acl = action.traffic_allow_ipv4_standard_acl
        legacy_access_list = action.traffic_allow_access_list
        context = f"{adapter._internal_data.context}.dot1x.aaa.unresponsive.action"
        # Check after inheritance to catch mutually exclusive keys supplied at different levels.
        self.structured_config_utils._validate_ipv4_acl_exclusion(
            ipv4_acl,
            ipv4_standard_acl,
            "traffic_allow_ipv4_acl",
            "traffic_allow_ipv4_standard_acl",
            context,
        )
        # TODO: 7.0.0: Remove these exclusion checks when the deprecated `traffic_allow_access_list` input is removed.
        self.structured_config_utils._validate_ipv4_acl_exclusion(ipv4_acl, legacy_access_list, "traffic_allow_ipv4_acl", "traffic_allow_access_list", context)
        self.structured_config_utils._validate_ipv4_acl_exclusion(
            ipv4_standard_acl,
            legacy_access_list,
            "traffic_allow_ipv4_standard_acl",
            "traffic_allow_access_list",
            context,
        )
        if ipv4_standard_acl:
            self.structured_config_utils._set_ipv4_standard_acl(ipv4_standard_acl)
            dot1x.aaa.unresponsive.action.traffic_allow_access_list = ipv4_standard_acl
        elif ipv4_acl:
            acl = self.shared_utils.get_ipv4_acl(
                name=ipv4_acl,
                context=f"{context}.traffic_allow_ipv4_acl",
            )
            self.structured_config_utils._set_ipv4_acl(acl)
            dot1x.aaa.unresponsive.action.traffic_allow_access_list = ipv4_acl
        if not self.shared_utils.platform_settings.feature_support.dot1x_mac_based_access_list:
            dot1x.mac_based_access_list = None
        if acl_name := adapter.dot1x.authentication_failure.allow_access_list:
            acl_found = False
            if acl_name in self.inputs.ipv4_acls:
                self.structured_config_utils._set_ipv4_acl(self.inputs.ipv4_acls[acl_name])
                acl_found = True
            if acl_name in self.inputs.ipv6_acls:
                self.structured_config_utils._set_ipv6_acl(self.inputs.ipv6_acls[acl_name])
                acl_found = True
            if not acl_found:
                msg = f"ipv4_acls[name={acl_name}] or ipv6_acls[name={acl_name}]"
                raise AristaAvdHostMissingVariableError(msg, host=self.shared_utils.hostname)

        return dot1x

    def _get_adapter_l2_mru(
        self: AvdStructuredConfigConnectedEndpointsProtocol,
        adapter: EosDesigns._DynamicKeys.DynamicConnectedEndpointsItem.ConnectedEndpointsItem.AdaptersItem,
    ) -> int | None:
        """Return l2_mru for one adapter."""
        if self.shared_utils.platform_settings.feature_support.per_interface_l2_mru and adapter.l2_mru:
            return adapter.l2_mru

        return None

    def _get_adapter_vlans(
        self: AvdStructuredConfigConnectedEndpointsProtocol,
        adapter: EosDesigns._DynamicKeys.DynamicConnectedEndpointsItem.ConnectedEndpointsItem.AdaptersItem,
    ) -> str | UndefinedType:
        """Return a list of allowed VLANs for a Trunk port for one adapter."""
        if adapter.vlan_tags:
            return self._get_adapter_vlans_from_vlan_tags(adapter)

        if adapter.mode == "trunk":
            if adapter.vlans == "defined_vlans":
                return self.facts.vlans or "none"
            # EOS default is implicit "switchport trunk allowed vlan 1-4094" ("all" is its alias)
            if adapter.vlans == "all":
                return Undefined
            # Covers both "none" and actual range of VLANs
            if adapter.vlans:
                return adapter.vlans

        return Undefined

    def _validate_adapter_vlan_tags(
        self: AvdStructuredConfigConnectedEndpointsProtocol,
        adapter: EosDesigns._DynamicKeys.DynamicConnectedEndpointsItem.ConnectedEndpointsItem.AdaptersItem,
    ) -> None:
        """Raise AristaAvdInvalidInputsError if "vlan_tags" is set together with an unsupported "mode" or "vlans" value."""
        if not adapter.vlan_tags:
            return

        if adapter.mode != "trunk":
            mode_msg = f"Found 'mode: {adapter.mode}'" if adapter.mode is not None else "'mode' is not set"
            msg = f"'vlan_tags' requires 'mode: trunk'. {mode_msg} under '{adapter._internal_data.context}'."
            raise AristaAvdHostInvalidInputsError(msg, host=self.shared_utils.hostname)

        if adapter.vlans in ["all", "defined_vlans", "none"]:
            msg = f"'vlan_tags' cannot be combined with 'vlans: {adapter.vlans}'. Found under '{adapter._internal_data.context}'."
            raise AristaAvdHostInvalidInputsError(msg, host=self.shared_utils.hostname)

        if adapter.subinterfaces:
            msg = f"'vlan_tags' cannot be combined with 'subinterfaces'. Found under '{adapter._internal_data.context}'."
            raise AristaAvdHostInvalidInputsError(msg, host=self.shared_utils.hostname)

        if adapter.port_channel.subinterfaces:
            msg = f"'vlan_tags' cannot be combined with 'port_channel.subinterfaces'. Found under '{adapter._internal_data.context}'."
            raise AristaAvdHostInvalidInputsError(msg, host=self.shared_utils.hostname)

    def _get_adapter_vlans_from_vlan_tags(
        self: AvdStructuredConfigConnectedEndpointsProtocol,
        adapter: EosDesigns._DynamicKeys.DynamicConnectedEndpointsItem.ConnectedEndpointsItem.AdaptersItem,
    ) -> str:
        """
        Return the allowed VLANs for a trunk port using "vlan_tags".

        The result is the union of the VLANs set in "vlans" (if any) and the VLANs configured on this device
        carrying at least one of the tags in "vlan_tags".
        Inputs are validated by "_validate_adapter_vlan_tags" before this is called.

        Raises AristaAvdInvalidInputsError if no VLANs configured on this device match "vlan_tags".
        """
        tagged_vlans = self.shared_utils.get_vlans_from_vlan_tags(adapter.vlan_tags).intersection(self.shared_utils.accepted_vlans)
        if not tagged_vlans:
            msg = f"No VLANs configured on this device match 'vlan_tags: [{', '.join(adapter.vlan_tags)}]'. Found under '{adapter._internal_data.context}'."
            raise AristaAvdHostInvalidInputsError(msg, host=self.shared_utils.hostname)

        vlans = {int(vlan) for vlan in range_expand(adapter.vlans)} if adapter.vlans else set()
        vlans.update(tagged_vlans)

        return list_compress(list(vlans))
