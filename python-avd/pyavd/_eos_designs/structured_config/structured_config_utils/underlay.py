# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

import ipaddress
from typing import TYPE_CHECKING, Protocol

from pyavd._eos_cli_config_gen.schema import EosCliConfigGen
from pyavd._errors import AristaAvdInvalidInputsError
from pyavd._utils.as_path_list_match_from_bgp_asns import as_path_list_match_from_bgp_asns
from pyavd._utils.password_utils.password import bgp_decrypt, bgp_encrypt
from pyavd._utils.run_once import run_once_method

if TYPE_CHECKING:
    from . import StructuredConfigUtilsProtocol

MSG_PREFIX = "Invalid combination of inputs."


class UnderlayMixin(Protocol):
    @run_once_method
    def set_once_peer_group_ipv4_underlay_peers(self: StructuredConfigUtilsProtocol) -> None:
        """
        Add IPv4 underlay peer group to structured_config.

        Also adds required route-maps and prefix-lists.
        """
        af_type = "ipv4" if not self.shared_utils.underlay_ipv6_numbered else "ipv6"

        peer_group = EosCliConfigGen.RouterBgp.PeerGroupsItem(
            name=self.inputs.bgp_peer_groups.ipv4_underlay_peers.name,
            password=self.shared_utils.get_bgp_password(self.inputs.bgp_peer_groups.ipv4_underlay_peers),
            bfd=self.inputs.bgp_peer_groups.ipv4_underlay_peers.bfd or None,
            maximum_routes=self.inputs.bgp_peer_groups.ipv4_underlay_peers.maximum_routes,
            send_community="all",
        )
        peer_group.metadata.type = af_type
        if self.inputs.bgp_peer_groups.ipv4_underlay_peers.structured_config:
            self.custom_structured_configs.nested.router_bgp.peer_groups.obtain(self.inputs.bgp_peer_groups.ipv4_underlay_peers.name)._deepmerge(
                self.inputs.bgp_peer_groups.ipv4_underlay_peers.structured_config, list_merge=self.custom_structured_configs.list_merge_strategy
            )

        if self.shared_utils.is_cv_pathfinder_router:
            peer_group.route_map_in = "RM-BGP-UNDERLAY-PEERS-IN"
            self.set_route_map_bgp_underlay_peers_in()
            if self.shared_utils.wan_ha:
                peer_group.route_map_out = "RM-BGP-UNDERLAY-PEERS-OUT"
                self.set_route_map_bgp_underlay_peers_out()
                if self.shared_utils.use_uplinks_for_wan_ha:
                    # For HA need to add allowas_in 1
                    peer_group.allowas_in._update(enabled=True, times=1)

        self.structured_config.router_bgp.peer_groups.append(peer_group)

        # Address Families
        # TODO: - see if it makes sense to extract logic in method
        if not self.shared_utils.underlay_ipv6_numbered:
            address_family_ipv4_peer_group = EosCliConfigGen.RouterBgp.AddressFamilyIpv4.PeerGroupsItem(
                name=self.inputs.bgp_peer_groups.ipv4_underlay_peers.name, activate=True
            )
            if self.inputs.underlay_rfc5549 is True:
                address_family_ipv4_peer_group.next_hop.address_family_ipv6._update(enabled=True, originate=True)

            self.structured_config.router_bgp.address_family_ipv4.peer_groups.append(address_family_ipv4_peer_group)

        if self.shared_utils.underlay_ipv6:
            self.structured_config.router_bgp.address_family_ipv6.peer_groups.append_new(
                name=self.inputs.bgp_peer_groups.ipv4_underlay_peers.name, activate=True
            )

    def validate_underlay_ibgp(self: StructuredConfigUtilsProtocol) -> None:
        """
        Raise if the inputs of this node are not supported with 'underlay_routing_protocol: ibgp'.

        Does nothing if this node is not an iBGP underlay router.
        The route reflector groups and cluster IDs are validated per node while generating facts, in 'eos_designs_facts.underlay_ibgp'.
        """
        if not self.shared_utils.underlay_ibgp:
            return

        if self.inputs.underlay_rfc5549 is not True:
            msg = f"{MSG_PREFIX} 'underlay_routing_protocol: ibgp' requires 'underlay_rfc5549: true'."
            raise AristaAvdInvalidInputsError(msg, host=self.shared_utils.hostname)

        if self.shared_utils.underlay_ipv6 or self.inputs.underlay_ipv6_numbered:
            msg = f"{MSG_PREFIX} 'underlay_routing_protocol: ibgp' does not support 'underlay_ipv6' or 'underlay_ipv6_numbered'; set them to false."
            raise AristaAvdInvalidInputsError(msg, host=self.shared_utils.hostname)

        if self.shared_utils.overlay_routing_protocol != "none":
            msg = (
                f"{MSG_PREFIX} 'underlay_routing_protocol: ibgp' requires 'overlay_routing_protocol: none', "
                f"but got '{self.shared_utils.overlay_routing_protocol}'."
            )
            raise AristaAvdInvalidInputsError(msg, host=self.shared_utils.hostname)

        if self.shared_utils.uplink_type != "p2p":
            msg = f"{MSG_PREFIX} 'underlay_routing_protocol: ibgp' requires 'uplink_type: p2p', but got '{self.shared_utils.uplink_type}'."
            raise AristaAvdInvalidInputsError(msg, host=self.shared_utils.hostname)

        if self.shared_utils.mpls_lsr:
            msg = f"{MSG_PREFIX} 'underlay_routing_protocol: ibgp' is not supported on node types with 'mpls_lsr: true'."
            raise AristaAvdInvalidInputsError(msg, host=self.shared_utils.hostname)

        if self.shared_utils.mlag:
            msg = f"{MSG_PREFIX} 'underlay_routing_protocol: ibgp' is not supported with MLAG; set 'mlag: false'."
            raise AristaAvdInvalidInputsError(msg, host=self.shared_utils.hostname)

        if self.shared_utils.is_wan_router:
            msg = (
                f"{MSG_PREFIX} 'underlay_routing_protocol: ibgp' is not supported on WAN routers; "
                "use a supported 'underlay_routing_protocol' or a non-WAN node type without 'wan_role'."
            )
            raise AristaAvdInvalidInputsError(msg, host=self.shared_utils.hostname)

        if self.shared_utils.l3_bgp_neighbors:
            msg = (
                f"{MSG_PREFIX} 'underlay_routing_protocol: ibgp' does not support BGP peers on 'l3_interfaces' or 'l3_port_channels'; "
                "remove their 'bgp' settings."
            )
            raise AristaAvdInvalidInputsError(msg, host=self.shared_utils.hostname)

        for tenant in self.shared_utils.filtered_tenants:
            if tenant.vrfs or tenant.l2vlans:
                msg = (
                    f"{MSG_PREFIX} 'underlay_routing_protocol: ibgp' does not support network services, but tenant '{tenant.name}' has VRFs or L2 VLANs "
                    "on this node; remove them or exclude the tenant with 'filter.tenants'."
                )
                raise AristaAvdInvalidInputsError(msg, host=self.shared_utils.hostname)

        if (
            self.shared_utils.configure_inband_mgmt
            or self.shared_utils.configure_inband_mgmt_ipv6
            or self.shared_utils.node_config.inband_ztp
            # Inband management of downlink switches.
            or self.shared_utils.inband_management_parent_vlans
        ):
            msg = (
                f"{MSG_PREFIX} 'underlay_routing_protocol: ibgp' does not support inband management or 'inband_ztp'; "
                "remove the inband management settings from this node and its downlink switches."
            )
            raise AristaAvdInvalidInputsError(msg, host=self.shared_utils.hostname)

        if self.shared_utils.any_multicast_enabled:
            msg = (
                f"{MSG_PREFIX} 'underlay_routing_protocol: ibgp' does not support underlay multicast; "
                "disable 'underlay_multicast_pim_sm', 'underlay_multicast_static' and the node 'underlay_multicast' settings."
            )
            raise AristaAvdInvalidInputsError(msg, host=self.shared_utils.hostname)

        if self.shared_utils.node_config.uplink_bfd:
            msg = f"{MSG_PREFIX} 'underlay_routing_protocol: ibgp' does not support 'uplink_bfd: true'; use 'bgp_peer_groups.ipv4_underlay_peers.bfd' instead."
            raise AristaAvdInvalidInputsError(msg, host=self.shared_utils.hostname)

        if self.inputs.underlay_filter_peer_as:
            msg = f"{MSG_PREFIX} 'underlay_routing_protocol: ibgp' does not support 'underlay_filter_peer_as: true'; set it to false."
            raise AristaAvdInvalidInputsError(msg, host=self.shared_utils.hostname)

        if self.shared_utils.node_config.bgp_cluster_id is not None and not self.shared_utils.switch_facts.downlink_switches:
            msg = (
                f"{MSG_PREFIX} 'underlay_routing_protocol: ibgp' only uses 'bgp_cluster_id' on route reflectors, "
                "but this node has no downlink switches, so it is not a route reflector; remove 'bgp_cluster_id'."
            )
            raise AristaAvdInvalidInputsError(msg, host=self.shared_utils.hostname)

        if (ipv4_underlay_peers_name := self.inputs.bgp_peer_groups.ipv4_underlay_peers.name) == self.inputs.bgp_peer_groups.rr_clients_underlay_peers.name:
            msg = (
                f"{MSG_PREFIX} 'underlay_routing_protocol: ibgp' requires different names for 'bgp_peer_groups.ipv4_underlay_peers' "
                f"and 'bgp_peer_groups.rr_clients_underlay_peers', but both are '{ipv4_underlay_peers_name}'."
            )
            raise AristaAvdInvalidInputsError(msg, host=self.shared_utils.hostname)

    @run_once_method
    def set_once_peer_group_ipv4_underlay_peers_ibgp(self: StructuredConfigUtilsProtocol) -> None:
        """Add the 'ipv4_underlay_peers' peer group for 'underlay_routing_protocol: ibgp', towards uplink switches (route reflectors)."""
        ipv4_underlay_peers = self.inputs.bgp_peer_groups.ipv4_underlay_peers
        self._set_underlay_ibgp_peer_group(
            ipv4_underlay_peers.name,
            self.shared_utils.get_bgp_password(ipv4_underlay_peers),
            ipv4_underlay_peers.maximum_routes,
            ipv4_underlay_peers.structured_config,
            route_reflector_client=False,
        )

    @run_once_method
    def set_once_peer_group_rr_clients_underlay_peers(self: StructuredConfigUtilsProtocol) -> None:
        """Add the iBGP underlay peer group towards downlink switches (route reflector clients) to structured_config."""
        rr_clients_underlay_peers = self.inputs.bgp_peer_groups.rr_clients_underlay_peers
        self._set_underlay_ibgp_peer_group(
            rr_clients_underlay_peers.name,
            self._underlay_ibgp_rr_clients_password(),
            rr_clients_underlay_peers.maximum_routes,
            rr_clients_underlay_peers.structured_config,
            route_reflector_client=True,
        )

    def _underlay_ibgp_rr_clients_password(self: StructuredConfigUtilsProtocol) -> str | None:
        """
        Type 7 password of 'rr_clients_underlay_peers', derived from the password of 'ipv4_underlay_peers'.

        EOS encrypts BGP type 7 passwords with the peer group name, so the same password renders a different type 7 string on each peer group.
        """
        ipv4_underlay_peers = self.inputs.bgp_peer_groups.ipv4_underlay_peers
        if ipv4_underlay_peers.password is not None:
            try:
                cleartext_password = bgp_decrypt(ipv4_underlay_peers.password, key=ipv4_underlay_peers.name)
            except ValueError as e:
                msg = (
                    f"{MSG_PREFIX} 'underlay_routing_protocol: ibgp' encrypts 'bgp_peer_groups.ipv4_underlay_peers.password' again for "
                    f"'bgp_peer_groups.rr_clients_underlay_peers', but it could not be decrypted with the peer group name '{ipv4_underlay_peers.name}'; "
                    "use 'cleartext_password' or a type 7 password encrypted with this name."
                )
                raise AristaAvdInvalidInputsError(msg, host=self.shared_utils.hostname) from e
        elif (cleartext_password := ipv4_underlay_peers.cleartext_password) is None:
            return None

        return bgp_encrypt(cleartext_password, key=self.inputs.bgp_peer_groups.rr_clients_underlay_peers.name)

    def _set_underlay_ibgp_peer_group(
        self: StructuredConfigUtilsProtocol,
        name: str,
        password: str | None,
        maximum_routes: int,
        structured_config: EosCliConfigGen.RouterBgp.PeerGroupsItem,
        *,
        route_reflector_client: bool,
    ) -> None:
        """
        Add an iBGP underlay peer group and its IPv4 address-family config to structured_config. Only RFC5549 is supported.

        The 'bfd' of 'ipv4_underlay_peers' applies to both groups, since every session uses one group on each end.
        """
        peer_group = EosCliConfigGen.RouterBgp.PeerGroupsItem(
            name=name,
            password=password,
            bfd=self.inputs.bgp_peer_groups.ipv4_underlay_peers.bfd or None,
            maximum_routes=maximum_routes,
            send_community="all",
            next_hop_self=True,
            route_reflector_client=route_reflector_client or None,
        )
        peer_group.metadata.type = "ipv4"
        if structured_config:
            self.custom_structured_configs.nested.router_bgp.peer_groups.obtain(name)._deepmerge(
                structured_config, list_merge=self.custom_structured_configs.list_merge_strategy
            )
        self.structured_config.router_bgp.peer_groups.append(peer_group)

        address_family_ipv4_peer_group = EosCliConfigGen.RouterBgp.AddressFamilyIpv4.PeerGroupsItem(name=name, activate=True)
        address_family_ipv4_peer_group.next_hop.address_family_ipv6._update(enabled=True, originate=True)
        self.structured_config.router_bgp.address_family_ipv4.peer_groups.append(address_family_ipv4_peer_group)

    def set_route_map_bgp_underlay_peers_in(self: StructuredConfigUtilsProtocol) -> None:
        """Set route-map RM-BGP-UNDERLAY-PEERS-IN."""
        # RM-BGP-UNDERLAY-PEERS-IN
        sequence_numbers = EosCliConfigGen.RouteMapsItem.SequenceNumbers()
        sequence_numbers.append_new(
            sequence=40,
            type="permit",
            set=EosCliConfigGen.RouteMapsItem.SequenceNumbersItem.Set([f"extcommunity soo {self.shared_utils.evpn_soo} additive"]),
            description="Mark prefixes originated from the LAN",
        )
        if self.shared_utils.wan_ha and self.shared_utils.use_uplinks_for_wan_ha:
            sequence_numbers.append_new(
                sequence=10,
                type="permit",
                match=EosCliConfigGen.RouteMapsItem.SequenceNumbersItem.Match(["ip address prefix-list PL-WAN-HA-PEER-PREFIXES"]),
                description="Allow WAN HA peer interface prefixes",
            )
            # Create the prefix-list.
            self.set_prefix_list_wan_ha_peer_prefixes()

            sequence_numbers.append_new(
                sequence=20,
                type="deny",
                match=EosCliConfigGen.RouteMapsItem.SequenceNumbersItem.Match(["as-path ASPATH-WAN"]),
                description="Deny other routes from the HA peer",
            )
            # Create AS Path ACL
            self.set_as_path_acl_aspath_wan()

        self.structured_config.route_maps.append_new(name="RM-BGP-UNDERLAY-PEERS-IN", sequence_numbers=sequence_numbers)

    def set_route_map_bgp_underlay_peers_out(self: StructuredConfigUtilsProtocol) -> None:
        """Set route-map RM-BGP-UNDERLAY-PEERS-OUT."""
        sequence_numbers = EosCliConfigGen.RouteMapsItem.SequenceNumbers()
        sequence_numbers.append_new(
            sequence=10,
            type="permit",
            match=EosCliConfigGen.RouteMapsItem.SequenceNumbersItem.Match(["tag 50", "route-type internal"]),
            description="Make routes learned from WAN HA peer less preferred on LAN routers",
            set=EosCliConfigGen.RouteMapsItem.SequenceNumbersItem.Set(["metric 50"]),
        )
        sequence_numbers.append_new(sequence=20, type="permit")

        self.structured_config.route_maps.append_new(name="RM-BGP-UNDERLAY-PEERS-OUT", sequence_numbers=sequence_numbers)

    def set_prefix_list_wan_ha_peer_prefixes(self: StructuredConfigUtilsProtocol) -> None:
        """Set prefix-list PL-WAN-HA-PEER-PREFIXES."""
        sequence_numbers = EosCliConfigGen.PrefixListsItem.SequenceNumbers()
        for index, ip_address in enumerate(self.shared_utils.wan_ha_peer_ip_addresses, start=1):
            sequence_numbers.append_new(sequence=10 * index, action=f"permit {ipaddress.ip_network(ip_address, strict=False)}")
        self.structured_config.prefix_lists.append_new(name="PL-WAN-HA-PEER-PREFIXES", sequence_numbers=sequence_numbers)

    def set_as_path_acl_aspath_wan(self: StructuredConfigUtilsProtocol) -> None:
        """Set as-path access-list ASPATH-WAN."""
        entries = EosCliConfigGen.AsPath.AccessListsItem.Entries()
        entries.append_new(type="permit", match=as_path_list_match_from_bgp_asns((self.shared_utils.bgp_as,)))  # pyright: ignore[reportArgumentType]
        self.structured_config.as_path.access_lists.append_new(name="ASPATH-WAN", entries=entries)
