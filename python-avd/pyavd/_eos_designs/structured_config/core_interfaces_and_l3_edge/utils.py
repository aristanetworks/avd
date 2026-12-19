# Copyright (c) 2023-2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

import re
from functools import cached_property
from ipaddress import IPv4Address, IPv4Interface, ip_interface, ip_network
from itertools import islice
from typing import TYPE_CHECKING, Literal, Protocol, TypeVar, cast

from pyavd._eos_cli_config_gen.schema import EosCliConfigGen
from pyavd._eos_designs.schema import EosDesigns
from pyavd._errors import AristaAvdInvalidInputsError, AristaAvdMissingVariableError
from pyavd._utils.default import default
from pyavd._utils.get_ip_from_pool import get_ip_from_pool
from pyavd._utils.password_utils.password import isis_encrypt, ospf_message_digest_encrypt
from pyavd._utils.undefined import UndefinedType

if TYPE_CHECKING:
    from . import AvdStructuredConfigCoreInterfacesAndL3EdgeProtocol

T_P2pLinksItem = TypeVar("T_P2pLinksItem", EosDesigns.CoreInterfaces.P2pLinksItem, EosDesigns.L3Edge.P2pLinksItem)
T_P2pLinksProfiles = TypeVar("T_P2pLinksProfiles", EosDesigns.CoreInterfaces.P2pLinksProfiles, EosDesigns.L3Edge.P2pLinksProfiles)
T_Ptp = TypeVar("T_Ptp", EosCliConfigGen.EthernetInterfacesItem.Ptp, EosCliConfigGen.PortChannelInterfacesItem.Ptp)

PHYSICAL_ETHERNET_INTERFACE_RE = re.compile(r"^eth(?:ernet)?\d+(?:/\d+)*$", re.IGNORECASE)


class UtilsMixin(Protocol):
    """
    Mixin Class with internal functions.

    Class should only be used as Mixin to a AvdStructuredConfig class.
    """

    @cached_property
    def _filtered_p2p_links(self: AvdStructuredConfigCoreInterfacesAndL3EdgeProtocol) -> list[tuple[T_P2pLinksItem, dict]]:
        """
        Returns a filtered list of p2p_links, which only contains links with our hostname.

        For each links any referenced profiles are applied and IP addresses are resolved
        from pools or subnets.
        """
        if not self.inputs_data.p2p_links:
            return []

        # Apply p2p_profiles if set. Silently ignoring missing profile.
        p2p_links: list[T_P2pLinksItem] = [self._apply_p2p_links_profile(p2p_link) for p2p_link in cast("list[T_P2pLinksItem]", self.inputs_data.p2p_links)]

        # Filter to only include p2p_links with our hostname under "nodes", preserving original index for error messages.
        p2p_links_with_index = [(idx, p2p_link) for idx, p2p_link in enumerate(p2p_links) if self.shared_utils.hostname in p2p_link.nodes]
        if not p2p_links_with_index:
            return []

        # Resolve IPs from subnet or p2p_pools.
        p2p_links_with_index = [(idx, self._resolve_p2p_ips(p2p_link, p2p_link_index=idx)) for idx, p2p_link in p2p_links_with_index]

        # Parse P2P data model and create simplified data
        return [(p2p_link, self._get_p2p_data(p2p_link, p2p_link_index=idx)) for idx, p2p_link in p2p_links_with_index]

    def _apply_p2p_links_profile(self: AvdStructuredConfigCoreInterfacesAndL3EdgeProtocol, p2p_link: T_P2pLinksItem) -> T_P2pLinksItem:
        """Apply a profile to a p2p_link. Always returns a new instance. TODO: Raise if profile is missing."""
        if not p2p_link.profile or p2p_link.profile not in self.inputs_data.p2p_links_profiles:
            # Nothing to do
            return p2p_link._deepcopy()

        profile_as_p2p_link_item = self.inputs_data.p2p_links_profiles[p2p_link.profile]._cast_as(type(p2p_link), ignore_extra_keys=True)
        return p2p_link._deepinherited(profile_as_p2p_link_item)

    def _resolve_p2p_ips(
        self: AvdStructuredConfigCoreInterfacesAndL3EdgeProtocol,
        p2p_link: T_P2pLinksItem,
        p2p_link_index: int | None = None,
    ) -> T_P2pLinksItem:
        """Resolve IPv4, IPv6, and tunnel source addresses for a p2p_link."""
        self._resolve_p2p_ipv4(p2p_link)
        self._resolve_p2p_ipv6(p2p_link)
        self._resolve_tunnel_source_ips(p2p_link, p2p_link_index=p2p_link_index)
        return p2p_link

    def _resolve_tunnel_source_ips(
        self: AvdStructuredConfigCoreInterfacesAndL3EdgeProtocol,
        p2p_link: T_P2pLinksItem,
        p2p_link_index: int | None = None,
    ) -> None:
        """Resolve tunnel source IPs from IP pool if not already set."""
        if not p2p_link.tunnel or not p2p_link.tunnel.mode or p2p_link.tunnel.source_ips or not p2p_link.tunnel.source_ip_pool:
            return

        if not p2p_link.id or p2p_link.id < 1:
            msg = f"'id' (>= 1) must be set for {self.data_model}.p2p_links[{p2p_link_index}] when 'tunnel.source_ip_pool' is configured."
            raise AristaAvdInvalidInputsError(msg)

        pool_name = p2p_link.tunnel.source_ip_pool
        if pool_name not in self.inputs_data.p2p_links_ip_pools:
            msg = (
                f"Tunnel source IP pool '{pool_name}' referenced under {self.data_model}.p2p_links[{p2p_link_index}] "
                f"does not exist in '{self.data_model}.p2p_links_ip_pools'."
            )
            raise AristaAvdInvalidInputsError(msg)

        ip_pool = self.inputs_data.p2p_links_ip_pools[pool_name]
        if not ip_pool.ipv4_pool:
            msg = f"Tunnel source IP pool '{pool_name}' under {self.data_model}.p2p_links_ip_pools must define 'ipv4_pool'."
            raise AristaAvdInvalidInputsError(msg)

        p2p_link.tunnel.source_ips.extend(
            [f"{get_ip_from_pool(ip_pool.ipv4_pool, ip_pool.prefix_size, p2p_link.id - 1, host_offset)}/{ip_pool.prefix_size}" for host_offset in [0, 1]]
        )

    def _resolve_p2p_ipv4(self: AvdStructuredConfigCoreInterfacesAndL3EdgeProtocol, p2p_link: T_P2pLinksItem) -> None:
        """Resolve IPv4 addresses from subnet or IP pool if not already set."""
        if p2p_link.ip:
            return

        if p2p_link.subnet:
            # Resolve IPs from subnet.
            network = ip_network(p2p_link.subnet, strict=False)
            p2p_link.ip.extend([f"{ip}/{network.prefixlen}" for ip in islice(network.hosts(), 2)])

        elif p2p_link.ip_pool and p2p_link.id and p2p_link.ip_pool in self.inputs_data.p2p_links_ip_pools:
            # Subnet not set but we have what we need to resolve IPs from pool.
            ip_pool = self.inputs_data.p2p_links_ip_pools[p2p_link.ip_pool]
            if ip_pool.ipv4_pool:
                p2p_link.ip.extend(
                    [
                        f"{get_ip_from_pool(ip_pool.ipv4_pool, ip_pool.prefix_size, p2p_link.id - 1, host_offset)}/{ip_pool.prefix_size}"
                        for host_offset in [0, 1]
                    ]
                )

    def _resolve_p2p_ipv6(self: AvdStructuredConfigCoreInterfacesAndL3EdgeProtocol, p2p_link: T_P2pLinksItem) -> None:
        """Resolve IPv6 addresses from prefix or IP pool if not already set."""
        if p2p_link.ipv6:
            return

        if p2p_link.ipv6_prefix:
            # Resolve IPv6 from prefix.
            v6_network = ip_network(p2p_link.ipv6_prefix, strict=False)
            p2p_link.ipv6.extend([f"{ip}/{v6_network.prefixlen}" for ip in islice(v6_network.hosts(), 2)])

        elif p2p_link.ip_pool and p2p_link.id and p2p_link.ip_pool in self.inputs_data.p2p_links_ip_pools:
            # Prefix not set but we have what we need to resolve IPv6 addresses from pool.
            ip_pool = self.inputs_data.p2p_links_ip_pools[p2p_link.ip_pool]
            if ip_pool.ipv6_pool:
                p2p_link.ipv6.extend(
                    [
                        f"{get_ip_from_pool(ip_pool.ipv6_pool, ip_pool.ipv6_prefix_size, p2p_link.id - 1, host_offset)}/{ip_pool.ipv6_prefix_size}"
                        for host_offset in [0, 1]
                    ]
                )

    def _get_p2p_data(self: AvdStructuredConfigCoreInterfacesAndL3EdgeProtocol, p2p_link: T_P2pLinksItem, p2p_link_index: int | None = None) -> dict:
        """
        Parses p2p_link data model and extracts information which is easier to parse.

        Returns:
        {
            peer: <peer name>
            peer_type: <type of peer>
            interface: <interface on this node>
            peer_interface: <interface on peer>
            port_channel_id: <id on this node | None>
            port_channel_members:
              - interface: <interface on this node>
                peer_interface: <interface on peer>
            ip: <ip if set | None>
            ipv6: <ipv6 if set | None>
            peer_ip: <peer ip if set | None>
            peer_ipv6: <peer ipv6 if set | None>
            bgp_as: <as if set | None>
            peer_bgp_as: <peer as if set | None>
            p2p_link_index: int | None
        }
        """
        if p2p_link.include_in_underlay_protocol and p2p_link.ipv6 and not (self.shared_utils.underlay_sr and self.shared_utils.underlay_ipv6):
            msg = f"{self.data_model}.p2p_links.[].include_in_underlay_protocol is currently not supported with IPv6 addresses except for ISIS-SR."
            raise AristaAvdInvalidInputsError(msg)

        if p2p_link.port_channel and p2p_link.macsec_profile:
            msg = f"'macsec_profile' is not supported for {self.data_model}.p2p_links[{p2p_link_index}] when 'port_channel' is configured."
            raise AristaAvdInvalidInputsError(msg)

        index = p2p_link.nodes.index(self.shared_utils.hostname)
        peer_index = (index + 1) % 2
        peer = p2p_link.nodes[peer_index]
        peer_facts = self.shared_utils.get_peer_facts(peer, required=False)
        peer_type = "other" if peer_facts is None else peer_facts.type

        # Set ip or fallback to list with None values
        ips = p2p_link.ip or [None, None]
        ipv6s = p2p_link.ipv6 or [None, None]
        # Set bgp_as or fallback to list with None values
        bgp_as = p2p_link.field_as or [None, None]
        # Set descriptions or fallback to list with None values
        descriptions = p2p_link.descriptions or [None, None]

        ip = ips[index]
        ipv6 = ipv6s[index]
        peer_ip = ips[peer_index]
        peer_ipv6 = ipv6s[peer_index]
        description = descriptions[index]

        data = {
            "p2p_link_index": p2p_link_index,
            "peer": peer,
            "peer_type": peer_type,
            "ip": ip,
            "ipv6": ipv6,
            "peer_ip": peer_ip,
            "peer_ipv6": peer_ipv6,
            "bgp_as": self.shared_utils.get_asn(str(bgp_as[index])) if index < len(bgp_as) and bgp_as[index] else None,
            "peer_bgp_as": self.shared_utils.get_asn(str(bgp_as[peer_index])) if peer_index < len(bgp_as) and bgp_as[peer_index] else None,
            "description": description,
        }

        if p2p_link.tunnel:
            data.update(self._get_tunnel_p2p_data(p2p_link, index, peer_index, p2p_link_index))
            return data

        if (
            self.shared_utils.hostname in p2p_link.port_channel.nodes_child_interfaces
            and p2p_link.port_channel.nodes_child_interfaces[self.shared_utils.hostname].interfaces
        ):
            data.update(self._get_port_channel_p2p_data(p2p_link, peer))
            return data

        if p2p_link.interfaces:
            # Ethernet
            data.update(
                {
                    "is_tunnel": False,
                    "interface": p2p_link.interfaces[index],
                    "peer_interface": p2p_link.interfaces[peer_index],
                    "port_channel_id": None,
                    "peer_port_channel_id": None,
                    "port_channel_description": None,
                    "port_channel_members": [],
                },
            )
            return data

        msg = f"{self.data_model}.p2p_links must have either 'interfaces' or 'port_channel' with correct members set."
        raise AristaAvdInvalidInputsError(msg)

    def _get_port_channel_p2p_data(
        self: AvdStructuredConfigCoreInterfacesAndL3EdgeProtocol,
        p2p_link: T_P2pLinksItem,
        peer: str,
    ) -> dict:
        """Extract port-channel specific data for a p2p_link."""
        node_data = p2p_link.port_channel.nodes_child_interfaces[self.shared_utils.hostname]
        portchannel_id = self._get_channel_id(p2p_link, node_data)

        if peer not in p2p_link.port_channel.nodes_child_interfaces:
            msg = f"{peer} under {self.data_model}.p2p_links.[].port_channel.nodes_child_interfaces"
            raise AristaAvdMissingVariableError(msg)

        peer_data = p2p_link.port_channel.nodes_child_interfaces[peer]
        default_peer_channel_id = int("".join(re.findall(r"\d", peer_data.interfaces[0])))
        peer_id = peer_data.channel_id or default_peer_channel_id

        return {
            "is_tunnel": False,
            "interface": f"Port-Channel{portchannel_id}",
            "peer_interface": f"Port-Channel{peer_id}",
            "port_channel_id": portchannel_id,
            "peer_port_channel_id": peer_id,
            "port_channel_description": p2p_link.port_channel.description,
            "port_channel_members": [
                {
                    "interface": interface,
                    "peer_interface": peer_data.interfaces[idx],
                }
                for idx, interface in enumerate(node_data.interfaces)
            ],
        }

    def _validate_tunnel_p2p_link(
        self: AvdStructuredConfigCoreInterfacesAndL3EdgeProtocol,
        p2p_link: T_P2pLinksItem,
        p2p_link_index: int | None,
    ) -> None:
        """Validate required fields and constraints for a tunnel p2p_link."""
        if p2p_link.port_channel.nodes_child_interfaces:
            msg = f"'tunnel' is not supported for {self.data_model}.p2p_links[{p2p_link_index}] when 'port_channel' is configured."
            raise AristaAvdInvalidInputsError(msg)
        if not p2p_link.tunnel.mode:
            msg = f"{self.data_model}.p2p_links[{p2p_link_index}].tunnel must have 'mode' set."
            raise AristaAvdInvalidInputsError(msg)
        if p2p_link.tunnel.ipsec_profile and p2p_link.tunnel.mode != "ipsec":
            msg = f"'tunnel.ipsec_profile' is only supported when 'tunnel.mode' is 'ipsec' for {self.data_model}.p2p_links[{p2p_link_index}]."
            raise AristaAvdInvalidInputsError(msg)
        if not p2p_link.interfaces:
            msg = f"{self.data_model}.p2p_links[{p2p_link_index}] must have 'interfaces' set for tunnel links."
            raise AristaAvdInvalidInputsError(msg)
        if not p2p_link.tunnel.source_interfaces:
            msg = f"{self.data_model}.p2p_links[{p2p_link_index}].tunnel must have 'source_interfaces' set."
            raise AristaAvdInvalidInputsError(msg)
        for source_intf in p2p_link.tunnel.source_interfaces:
            if not PHYSICAL_ETHERNET_INTERFACE_RE.match(source_intf):
                msg = (
                    f"Invalid tunnel source interface '{source_intf}' in {self.data_model}.p2p_links[{p2p_link_index}].tunnel.source_interfaces. "
                    "Only physical Ethernet interfaces (e.g., 'Ethernet1', 'Ethernet1/1') are supported; "
                    "subinterfaces and non-Ethernet interfaces are not allowed."
                )
                raise AristaAvdInvalidInputsError(msg)
        if not p2p_link.tunnel.source_ips:
            msg = f"{self.data_model}.p2p_links[{p2p_link_index}].tunnel must have either 'source_ips' or 'source_ip_pool' (with 'id') set."
            raise AristaAvdInvalidInputsError(msg)

    def _get_tunnel_p2p_data(
        self: AvdStructuredConfigCoreInterfacesAndL3EdgeProtocol,
        p2p_link: T_P2pLinksItem,
        index: int,
        peer_index: int,
        p2p_link_index: int | None,
    ) -> dict:
        """Validate tunnel p2p_link inputs and extract tunnel-specific data."""
        self._validate_tunnel_p2p_link(p2p_link, p2p_link_index)

        source_ip = p2p_link.tunnel.source_ips[index]
        peer_source_ip_cidr = p2p_link.tunnel.source_ips[peer_index]
        local_source_iface = self._parse_ipv4_interface(source_ip)
        peer_source_iface = self._parse_ipv4_interface(peer_source_ip_cidr)
        self._validate_slash30_host(local_source_iface)
        self._validate_slash30_host(peer_source_iface)

        if local_source_iface.ip == peer_source_iface.ip:
            msg = (
                f"Tunnel source IPs in {self.data_model}.p2p_links[{p2p_link_index}].tunnel.source_ips "
                f"must be distinct (both nodes resolved to '{local_source_iface.ip}')."
            )
            raise AristaAvdInvalidInputsError(msg)

        peer_source_ip = str(peer_source_iface.ip)

        # Only derive a crypto peer next-hop when the remote tunnel endpoint is outside the local source subnet.
        crypto_peer_ip = None if peer_source_iface.ip in local_source_iface.network else self._get_crypto_peer_ip(local_source_iface)

        return {
            "is_tunnel": True,
            "interface": p2p_link.interfaces[index],
            "peer_interface": p2p_link.interfaces[peer_index],
            "port_channel_id": None,
            "peer_port_channel_id": None,
            "port_channel_description": None,
            "port_channel_members": [],
            "tunnel_mode": p2p_link.tunnel.mode,
            "source_interface": p2p_link.tunnel.source_interfaces[index],
            "peer_source_interface": p2p_link.tunnel.source_interfaces[peer_index],
            "source_ip": source_ip,
            "peer_source_ip": peer_source_ip,
            "crypto_peer_ip": crypto_peer_ip,
        }

    def _get_ptp_config_interface(self: AvdStructuredConfigCoreInterfacesAndL3EdgeProtocol, p2p_link: T_P2pLinksItem, output_type: type[T_Ptp]) -> T_Ptp:
        """
        Return ptp config for one p2p_link.

        Covers common config that is applicable to both port-channels and ethernet interfaces.
        This config will only be used on the main interface - so not port-channel members.
        """
        ptp_config = output_type()

        # Early return if PTP is not enabled
        if not (p2p_link.ptp.enabled and self.shared_utils.platform_settings.feature_support.ptp):
            return ptp_config

        if self.shared_utils.ptp_enabled:
            # Apply PTP profile config from node settings when profile is not defined on p2p_link
            if not p2p_link.ptp.profile:
                ptp_config = self.shared_utils.ptp_profile._cast_as(output_type, ignore_extra_keys=True)

            # Apply PTP profile defined for the p2p_link
            elif p2p_link.ptp.profile not in self.inputs.ptp_profiles:
                msg = f"PTP Profile '{p2p_link.ptp.profile}' referenced under {self.data_model}.p2p_links does not exist in `ptp_profiles`."
                raise AristaAvdInvalidInputsError(msg)

            else:
                ptp_profile_config = self.inputs.ptp_profiles[p2p_link.ptp.profile]._deepcopy()
                if ptp_profile_config.profile:
                    delattr(ptp_profile_config, "profile")
                ptp_config = ptp_profile_config._cast_as(output_type, ignore_extra_keys=True)

        node_index = p2p_link.nodes._as_list().index(self.shared_utils.hostname)  # TODO: Implement .index() method on AvdList and AvdIndexedList class.
        if len(p2p_link.ptp.roles) > node_index and p2p_link.ptp.roles[node_index] == "master":
            ptp_config.role = "master"

        ptp_config.enable = True

        return ptp_config

    def _update_common_interface_cfg(
        self: AvdStructuredConfigCoreInterfacesAndL3EdgeProtocol,
        p2p_link: T_P2pLinksItem,
        p2p_link_data: dict,
        interface: EosCliConfigGen.EthernetInterfacesItem | EosCliConfigGen.PortChannelInterfacesItem,
    ) -> None:
        """
        Update the partial structured_config for one p2p_link under ethernet or port-channel interface.

        Covers common config that is applicable to both port-channels and ethernet interfaces.
        This config will only be used on the main interface - so not port-channel members.
        """
        interface._update(
            name=p2p_link_data["interface"],
            shutdown=False,
            mtu=self.shared_utils.get_interface_mtu(p2p_link_data["interface"], p2p_link._get("mtu", self.shared_utils.p2p_uplinks_mtu)),
            service_profile=p2p_link._get("qos_profile", self.inputs.p2p_uplinks_qos_profile),
            eos_cli=p2p_link.raw_eos_cli,
        )
        interface.metadata._update(peer_interface=p2p_link_data["peer_interface"], peer=p2p_link_data["peer"], peer_type=p2p_link_data["peer_type"])

        if not isinstance(
            (
                validate_status_result := self.structured_config_utils.get_interface_validate_state(
                    peer_in_fabric=p2p_link_data["peer"] in self.shared_utils.all_fabric_devices
                )
            ),
            UndefinedType,
        ):
            interface.metadata.validate_state = validate_status_result
            # Propagate validate_state to all port-channel member interfaces
            if isinstance(interface, EosCliConfigGen.PortChannelInterfacesItem):
                for port_channel_member in p2p_link_data.get("port_channel_members", []):
                    self.structured_config.ethernet_interfaces.obtain(port_channel_member["interface"]).metadata.validate_state = validate_status_result

        interface.switchport.enabled = False

        if p2p_link_data["ip"]:
            interface.ip_address = p2p_link_data["ip"]

        if p2p_link_data["ipv6"]:
            interface.ipv6_addresses.append(p2p_link_data["ipv6"])
            # Enable IPv6 unicast routing when IPv6 addresses are configured on p2p_links.
            self.structured_config.ipv6_unicast_routing = True

        self._update_interface_multicast_config(p2p_link, interface)

        if p2p_link.include_in_underlay_protocol:
            if (self.inputs.underlay_rfc5549 and p2p_link.routing_protocol != "ebgp") or p2p_link.ipv6_enable is True:
                interface.ipv6_enable = True

            self._apply_underlay_ospf_config(p2p_link, p2p_link_data, interface)
            self._apply_underlay_isis_config(p2p_link, interface)

        interface.sflow.enable = self.structured_config_utils.get_interface_sflow(
            interface.name,
            default(p2p_link.sflow, self.inputs.fabric_sflow.core_interfaces if self.data_model == "core_interfaces" else self.inputs.fabric_sflow.l3_edge),
        )

        if isinstance(interface, EosCliConfigGen.PortChannelInterfacesItem):  # NOSONAR(S3923)
            interface._update(flow_tracker=self.shared_utils.get_flow_tracker(p2p_link.flow_tracking, output_type=interface.FlowTracker))
        else:
            if p2p_link.macsec_profile:
                interface.mac_security.profile = p2p_link.macsec_profile
            interface._update(flow_tracker=self.shared_utils.get_flow_tracker(p2p_link.flow_tracking, output_type=interface.FlowTracker))

        self._apply_underlay_mpls_config(p2p_link, interface)

    def _apply_underlay_ospf_config(
        self: AvdStructuredConfigCoreInterfacesAndL3EdgeProtocol,
        p2p_link: T_P2pLinksItem,
        p2p_link_data: dict,
        interface: EosCliConfigGen.EthernetInterfacesItem | EosCliConfigGen.PortChannelInterfacesItem | EosCliConfigGen.TunnelInterfacesItem,
    ) -> None:
        """Apply OSPF underlay config to an interface. Shared by ethernet, port-channel, and tunnel interfaces."""
        if not self.shared_utils.underlay_ospf:
            return

        interface._update(ospf_network_point_to_point=True, ospf_area=self.inputs.underlay_ospf_area)
        if p2p_link.use_underlay_ospf_authentication is True:
            if not self.inputs.underlay_ospf_authentication.enabled:
                msg = (
                    f"'use_underlay_ospf_authentication' is set to true for {self.data_model}.p2p_links"
                    f"[{p2p_link_data['p2p_link_index']}] but 'underlay_ospf_authentication.enabled' is false. "
                    "Enable 'underlay_ospf_authentication.enabled'."
                )
                raise AristaAvdInvalidInputsError(msg)
            interface.ospf_authentication = "message-digest"
            for ospf_key in self.inputs.underlay_ospf_authentication.message_digest_keys:
                interface.ospf_message_digest_keys.append_new(
                    id=ospf_key.id,
                    hash_algorithm=ospf_key.hash_algorithm,
                    key=ospf_message_digest_encrypt(
                        password=ospf_key.cleartext_key,
                        key=interface.name,
                        hash_algorithm=ospf_key.hash_algorithm,
                        key_id=str(ospf_key.id),
                    ),
                )

    def _apply_underlay_isis_config(
        self: AvdStructuredConfigCoreInterfacesAndL3EdgeProtocol,
        p2p_link: T_P2pLinksItem,
        interface: EosCliConfigGen.EthernetInterfacesItem | EosCliConfigGen.PortChannelInterfacesItem | EosCliConfigGen.TunnelInterfacesItem,
    ) -> None:
        """Apply ISIS underlay config to an interface. Shared by ethernet, port-channel, and tunnel interfaces."""
        if not self.shared_utils.underlay_isis:
            return

        interface._update(
            isis_enable=self.shared_utils.isis_instance_name,
            isis_bfd=self.inputs.underlay_isis_bfd or None,
            isis_metric=default(p2p_link.isis_metric, self.inputs.isis_default_metric),
            isis_network_point_to_point=p2p_link.isis_network_type == "point-to-point",
            isis_hello_padding=p2p_link.isis_hello_padding,
        )
        isis_circuit_type: Literal["level-1", "level-2", "level-1-2"] = default(p2p_link.isis_circuit_type, self.inputs.isis_default_circuit_type)
        interface.isis_circuit_type = isis_circuit_type

        mode: Literal["md5", "text"] | None = default(p2p_link.isis_authentication_mode, self.inputs.underlay_isis_authentication_mode)
        interface.isis_authentication.both.mode = mode

        if p2p_link.isis_authentication_key is not None:
            interface.isis_authentication.both._update(key=p2p_link.isis_authentication_key, key_type="7")
        elif p2p_link.isis_authentication_cleartext_key is not None:
            interface.isis_authentication.both._update(
                key=isis_encrypt(
                    password=p2p_link.isis_authentication_cleartext_key,
                    key=cast("str", self.shared_utils.isis_instance_name),
                    mode=mode or "none",
                ),
                key_type="7",
            )
        elif (isis_authentication_key := self.shared_utils.underlay_isis_authentication_key) is not None:
            interface.isis_authentication.both._update(key=isis_authentication_key, key_type="7")

    def _apply_underlay_mpls_config(
        self: AvdStructuredConfigCoreInterfacesAndL3EdgeProtocol,
        p2p_link: T_P2pLinksItem,
        interface: EosCliConfigGen.EthernetInterfacesItem | EosCliConfigGen.PortChannelInterfacesItem | EosCliConfigGen.TunnelInterfacesItem,
    ) -> None:
        """Apply MPLS underlay config to an interface. Shared by ethernet, port-channel, and tunnel interfaces."""
        if not (self.shared_utils.mpls_lsr and default(p2p_link.mpls_ip, True)):  # noqa: FBT003
            return

        interface.mpls.ip = True
        if p2p_link.include_in_underlay_protocol is True and self.shared_utils.underlay_ldp and default(p2p_link.mpls_ldp, True):  # noqa: FBT003
            interface.mpls.ldp.interface = True
            interface.mpls.ldp.igp_sync = True

    def _get_channel_id(
        self: AvdStructuredConfigCoreInterfacesAndL3EdgeProtocol,
        p2p_link: T_P2pLinksItem,
        node_data: EosDesigns.CoreInterfaces.P2pLinksItem.PortChannel.NodesChildInterfacesItem
        | EosDesigns.L3Edge.P2pLinksItem.PortChannel.NodesChildInterfacesItem,
    ) -> int:
        """Returns a channel ID for one p2p_link."""
        if node_data.channel_id:
            return node_data.channel_id
        if p2p_link.port_channel.channel_id_algorithm == "p2p_link_id":
            if not p2p_link.id:
                msg = f"'id' is not set for p2p link on {self.shared_utils.hostname} but the selected 'channel_id_algorithm' is 'p2p_link_id'."
                raise AristaAvdInvalidInputsError(msg)
            return p2p_link.id + p2p_link.port_channel._get("channel_id_offset", 0)

        # channel_id_algorithm "first_port"
        return int("".join(re.findall(r"\d", node_data.interfaces[0])))

    @staticmethod
    def _parse_ipv4_interface(ip_cidr: str) -> IPv4Interface:
        """Parse an IPv4 CIDR string (e.g., '10.0.0.0/31') and return an IPv4Interface."""
        if "/" not in ip_cidr:
            msg = f"Tunnel source IP '{ip_cidr}' must include a subnet mask (e.g., '10.0.0.0/31')."
            raise AristaAvdInvalidInputsError(msg)
        try:
            iface = ip_interface(ip_cidr)
        except ValueError as e:
            msg = f"Invalid tunnel source IP '{ip_cidr}': {e}"
            raise AristaAvdInvalidInputsError(msg) from e
        if not isinstance(iface, IPv4Interface):
            msg = f"Tunnel source IP '{ip_cidr}' must be an IPv4 address with mask (IPv6 is not supported)."
            raise AristaAvdInvalidInputsError(msg)
        return iface

    @staticmethod
    def _validate_slash30_host(iface: IPv4Interface) -> None:
        """Ensure a /30 interface address is a usable host address (not network or broadcast)."""
        if iface.network.prefixlen == 30:
            host_offset = int(iface.ip) - int(iface.network.network_address)
            if host_offset not in (1, 2):
                msg = f"Source IP '{iface}' is not a usable host address in a /30 subnet."
                raise AristaAvdInvalidInputsError(msg)

    @staticmethod
    def _get_crypto_peer_ip(source_ip: IPv4Interface | str) -> str:
        """Given an IPv4 IP/mask like '10.0.0.0/31' (or IPv4Interface), return the other host in the subnet (e.g., '10.0.0.1')."""
        iface = source_ip if isinstance(source_ip, IPv4Interface) else UtilsMixin._parse_ipv4_interface(source_ip)
        prefixlen = iface.network.prefixlen
        if prefixlen == 31:
            return str(IPv4Address(int(iface.ip) ^ 1))
        if prefixlen == 30:
            UtilsMixin._validate_slash30_host(iface)
            host_offset = int(iface.ip) - int(iface.network.network_address)
            peer_offset = 3 - host_offset
            return str(iface.network.network_address + peer_offset)
        msg = f"Cannot derive crypto peer IP from '{source_ip}'. Only /30 and /31 subnets are supported."
        raise AristaAvdInvalidInputsError(msg)

    def _update_interface_multicast_config(
        self: AvdStructuredConfigCoreInterfacesAndL3EdgeProtocol,
        p2p_link: T_P2pLinksItem,
        interface: EosCliConfigGen.EthernetInterfacesItem | EosCliConfigGen.PortChannelInterfacesItem,
    ) -> None:
        if p2p_link.include_in_underlay_protocol:
            if self.shared_utils.underlay_multicast_pim_sm_enabled and p2p_link.multicast_pim_sm is not False:
                interface.pim.ipv4.sparse_mode = True

            # static multicast
            if self.shared_utils.underlay_multicast_static_enabled and p2p_link.multicast_static is not False:
                interface.multicast.ipv4.static = True
        else:
            # not included in underlay protocol
            if self.shared_utils.underlay_multicast_pim_sm_enabled and p2p_link.multicast_pim_sm:
                interface.pim.ipv4.sparse_mode = True
            if self.shared_utils.underlay_multicast_static_enabled and p2p_link.multicast_static:
                interface.multicast.ipv4.static = True
