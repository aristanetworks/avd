# Copyright (c) 2023-2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

from collections import ChainMap
from ipaddress import IPv4Address, IPv4Network, IPv6Address, IPv6Network
from typing import Any, Literal, Protocol, overload

from pyavd._eos_designs.avdfacts import AvdFacts, AvdFactsProtocol
from pyavd._errors import AristaAvdHostInvalidInputsError, AristaAvdInvalidInputsError, AristaAvdMissingVariableError
from pyavd._utils.get_ip_from_pool import get_ip_from_pool
from pyavd._utils.undefined import Undefined, UndefinedType

from .utils import UtilsMixin


class AvdIpAddressingProtocol(UtilsMixin, AvdFactsProtocol, Protocol):
    """
    Protocol for the AvdIpAddressing Class which is used to render IP addresses either from custom Jinja2 templates or using default Python Logic.

    This class is imported adhoc based on the variable `templates.ip_addressing.python_module` so it can
    be overridden by a custom python class.
    """

    def _ip(self, pool: str, prefixlen: int, subnet_offset: int, ip_offset: int) -> str:
        """Shortcut to get_ip_from_pool in case any custom subclasses are using this."""
        return get_ip_from_pool(pool, prefixlen, subnet_offset, ip_offset)

    def _template(self, template_path: str, **kwargs: Any) -> str:
        template_vars = ChainMap(kwargs, self._hostvars)
        return self.shared_utils.template_var(template_path, template_vars)

    def mgmt_ip(self) -> str | None:
        """Resolve the effective OOB management IPv4 address. Overrides replace the complete resolution policy."""
        node_config = self.shared_utils.node_config
        mgmt_settings = self.shared_utils.mgmt_interface_settings.ipv4
        if (
            self.shared_utils.is_act_digital_twin
            and (node_config.mgmt_ip is not None or self._mgmt_subnet is not None or mgmt_settings.default_dhcp)
            and node_config.digital_twin.mgmt_ip is not None
        ):
            return node_config.digital_twin.mgmt_ip
        if node_config.mgmt_ip:
            return node_config.mgmt_ip
        if self._mgmt_subnet is not None:
            return self._mgmt_ip(self._mgmt_subnet, self._mgmt_ip_offset, 4)
        if mgmt_settings.default_dhcp:
            return "dhcp"
        # Preserve legacy empty values when no fallback is enabled (#7728).
        return node_config.mgmt_ip

    def ipv6_mgmt_ip(self) -> str | None:
        """Resolve the effective OOB management IPv6 address. Overrides replace the complete resolution policy."""
        node_config = self.shared_utils.node_config
        if node_config.ipv6_mgmt_ip:
            return node_config.ipv6_mgmt_ip
        if self._ipv6_mgmt_subnet is not None:
            return self._mgmt_ip(self._ipv6_mgmt_subnet, self._ipv6_mgmt_ip_offset, 6)
        if self.shared_utils.mgmt_interface_settings.ipv6.default_auto_config:
            return "auto-config"
        return node_config.ipv6_mgmt_ip

    def mgmt_gateway(self, *, apply_act_override: bool) -> IPv4Address | None:
        """Resolve the OOB IPv4 gateway, applying ACT overrides only when an OOB management IP exists."""
        return self._mgmt_gateway(4, apply_act_override=apply_act_override)

    def ipv6_mgmt_gateway(self) -> IPv6Address | None:
        """Resolve the OOB IPv6 gateway from node overrides or management settings."""
        return self._mgmt_gateway(6)

    @overload
    def _mgmt_gateway(
        self, version: Literal[4], network: IPv4Network | IPv6Network | None = None, *, apply_act_override: bool = False
    ) -> IPv4Address | None: ...

    @overload
    def _mgmt_gateway(
        self, version: Literal[6], network: IPv4Network | IPv6Network | None = None, *, apply_act_override: bool = False
    ) -> IPv6Address | None: ...

    def _mgmt_gateway(
        self, version: Literal[4, 6], network: IPv4Network | IPv6Network | None = None, *, apply_act_override: bool = False
    ) -> IPv4Address | IPv6Address | None:
        """Use an explicit gateway or infer the first usable address of the configured management subnet."""
        node_config = self.shared_utils.node_config
        if version == 4 and apply_act_override and self.shared_utils.is_act_digital_twin and node_config.digital_twin.mgmt_gateway is not None:
            gateway = node_config.digital_twin.mgmt_gateway
        else:
            settings = self.shared_utils.mgmt_interface_settings.ipv4 if version == 4 else self.shared_utils.mgmt_interface_settings.ipv6
            gateway = node_config.mgmt_gateway if version == 4 else node_config.ipv6_mgmt_gateway
            if gateway is None:
                gateway = self.inputs.mgmt_gateway if version == 4 else self.inputs.ipv6_mgmt_gateway
            if gateway is None:
                gateway = settings._get("gateway", Undefined)
            if isinstance(gateway, UndefinedType):
                if (subnet := settings.subnet) is None:
                    return None
                if network is None:
                    try:
                        network = IPv4Network(subnet, strict=False) if version == 4 else IPv6Network(subnet, strict=False)
                    except (TypeError, ValueError) as error:
                        msg = f"Invalid 'mgmt_interface_settings.ipv{version}.subnet: {subnet}': Must be a valid IPv{version} subnet with mask."
                        raise AristaAvdHostInvalidInputsError(msg, host=self.shared_utils.hostname) from error
                return network[int(network.prefixlen < network.max_prefixlen - 1)]
        if gateway is None:
            return None
        try:
            return IPv4Address(gateway) if version == 4 else IPv6Address(gateway)
        except (TypeError, ValueError) as error:
            msg = f"Invalid OOB IPv{version} management gateway '{gateway}': Must be a valid IPv{version} address."
            raise AristaAvdHostInvalidInputsError(msg, host=self.shared_utils.hostname) from error

    def _mgmt_ip(self, subnet: str | None, offset: int, version: Literal[4, 6]) -> str:
        """Calculate one management address without enumerating hosts or changing node numbering."""
        subnet_key = f"mgmt_interface_settings.ipv{version}.subnet"
        offset_key = f"mgmt_interface_settings.ipv{version}.ip_offset"
        if subnet is None:
            msg = f"'{subnet_key}' is required to calculate the OOB IPv{version} management address."
            raise AristaAvdHostInvalidInputsError(msg, host=self.shared_utils.hostname)
        try:
            network = IPv4Network(subnet, strict=False) if version == 4 else IPv6Network(subnet, strict=False)
        except (TypeError, ValueError) as error:
            msg = f"Invalid '{subnet_key}: {subnet}': Must be a valid IPv{version} subnet with mask."
            raise AristaAvdHostInvalidInputsError(msg, host=self.shared_utils.hostname) from error

        mgmt_id = self._mgmt_id
        id_key = "mgmt_id"
        if mgmt_id is None:
            mgmt_id = self.shared_utils.id
            id_key = "id"
        if type(mgmt_id) is not int or mgmt_id < 1:
            msg = f"A positive 'mgmt_id' or resolved node 'id' is required to calculate '{subnet_key}: {subnet}'. Got '{id_key}: {mgmt_id}'."
            raise AristaAvdHostInvalidInputsError(msg, host=self.shared_utils.hostname)
        if type(offset) is not int or offset < 0:
            msg = f"'{offset_key}' must be a non-negative integer. Got {offset!r}."
            raise AristaAvdHostInvalidInputsError(msg, host=self.shared_utils.hostname)

        # IPv4 network/broadcast and IPv6 subnet-router anycast addresses are excluded, except on host/link prefixes.
        first_offset = int(network.prefixlen < network.max_prefixlen - 1)
        last_offset = network.num_addresses - 1 - int(version == 4 and network.prefixlen < 31)
        address_offset = first_offset + mgmt_id - 1 + offset
        if address_offset > last_offset:
            msg = f"OOB IPv{version} management address out of range: '{subnet_key}: {subnet}', '{id_key}: {mgmt_id}', '{offset_key}: {offset}'."
            raise AristaAvdHostInvalidInputsError(msg, host=self.shared_utils.hostname)
        address = network[address_offset]
        gateway = self._mgmt_gateway(version, network, apply_act_override=True)
        if address == gateway:
            msg = f"Allocated OOB IPv{version} management address '{address}/{network.prefixlen}' conflicts with gateway '{gateway}'."
            raise AristaAvdHostInvalidInputsError(msg, host=self.shared_utils.hostname)
        return f"{address}/{network.prefixlen}"

    def _mlag_ip(self, pool: str, ip_offset: int, address_family: str = "ipv4") -> str:
        """
        Different addressing algorithms.

            - first_id: offset from pool is `(mlag_primary_id - 1) * 2`
            - odd_id: offset from pool is `(odd_id - 1) * 2`. Requires MLAG pair to have a node with odd and a node with an even ID
            - same_subnet: offset from pool is always 0. All MLAG peer links will use the first subnet of the pool.
        """
        prefixlen = (
            self.inputs.fabric_ip_addressing.mlag.ipv6_prefix_length if address_family == "ipv6" else self.inputs.fabric_ip_addressing.mlag.ipv4_prefix_length
        )
        if self.inputs.fabric_ip_addressing.mlag.algorithm == "odd_id":
            offset = self._mlag_odd_id_based_offset
            return get_ip_from_pool(pool, prefixlen, offset, ip_offset)

        if self.inputs.fabric_ip_addressing.mlag.algorithm == "same_subnet":
            return get_ip_from_pool(pool, prefixlen, 0, ip_offset)

        # Use default first_id
        offset = self._mlag_primary_id - 1
        return get_ip_from_pool(pool, prefixlen, offset, ip_offset)

    def mlag_ibgp_peering_ip_primary(self, mlag_ibgp_peering_ipv4_pool: str) -> str:
        """Return IP for L3 Peerings in VRFs for MLAG Primary."""
        if template_path := self.shared_utils.node_type_key_data.ip_addressing.mlag_ibgp_peering_ip_primary:
            return self._template(
                template_path,
                mlag_primary_id=self._mlag_primary_id,
                mlag_secondary_id=self._mlag_secondary_id,
                vrf={"mlag_ibgp_peering_ipv4_pool": mlag_ibgp_peering_ipv4_pool},
            )

        return self._mlag_ip(mlag_ibgp_peering_ipv4_pool, 0)

    def mlag_ibgp_peering_ip_secondary(self, mlag_ibgp_peering_ipv4_pool: str) -> str:
        """Return IP for L3 Peerings in VRFs for MLAG Secondary."""
        if template_path := self.shared_utils.node_type_key_data.ip_addressing.mlag_ibgp_peering_ip_secondary:
            return self._template(
                template_path,
                mlag_primary_id=self._mlag_primary_id,
                mlag_secondary_id=self._mlag_secondary_id,
                vrf={"mlag_ibgp_peering_ipv4_pool": mlag_ibgp_peering_ipv4_pool},
            )

        return self._mlag_ip(mlag_ibgp_peering_ipv4_pool, 1)

    def mlag_ibgp_peering_ipv6_primary(self, mlag_ibgp_peering_ipv6_pool: str) -> str:
        """Return IP for L3 Peerings in VRFs for MLAG Primary."""
        return self._mlag_ip(mlag_ibgp_peering_ipv6_pool, 0, address_family="ipv6")

    def mlag_ibgp_peering_ipv6_secondary(self, mlag_ibgp_peering_ipv6_pool: str) -> str:
        """Return IP for L3 Peerings in VRFs for MLAG Secondary."""
        return self._mlag_ip(mlag_ibgp_peering_ipv6_pool, 1, address_family="ipv6")

    def mlag_ip_primary(self) -> str:
        """
        Return IP for MLAG Primary.

        Default pool is "mlag_peer_ipv4_pool"
        """
        if self.shared_utils.node_config.mlag_peer_address_family == "ipv6":
            if template_path := self.shared_utils.node_type_key_data.ip_addressing.mlag_ip_primary:
                return self._template(
                    template_path,
                    mlag_primary_id=self._mlag_primary_id,
                    mlag_secondary_id=self._mlag_secondary_id,
                    switch_data={"combined": {"mlag_peer_ipv6_pool": self._mlag_peer_ipv6_pool}},
                )

            return self._mlag_ip(self._mlag_peer_ipv6_pool, 0, self.shared_utils.node_config.mlag_peer_address_family)

        if template_path := self.shared_utils.node_type_key_data.ip_addressing.mlag_ip_primary:
            return self._template(
                template_path,
                mlag_primary_id=self._mlag_primary_id,
                mlag_secondary_id=self._mlag_secondary_id,
                switch_data={"combined": {"mlag_peer_ipv4_pool": self._mlag_peer_ipv4_pool}},
            )

        return self._mlag_ip(self._mlag_peer_ipv4_pool, 0)

    def mlag_ip_secondary(self) -> str:
        """
        Return IP for MLAG Secondary.

        Default pool is "mlag_peer_ipv4_pool"
        """
        if self.shared_utils.node_config.mlag_peer_address_family == "ipv6":
            if template_path := self.shared_utils.node_type_key_data.ip_addressing.mlag_ip_secondary:
                return self._template(
                    template_path,
                    mlag_primary_id=self._mlag_primary_id,
                    mlag_secondary_id=self._mlag_secondary_id,
                    switch_data={"combined": {"mlag_peer_ipv6_pool": self._mlag_peer_ipv6_pool}},
                )

            return self._mlag_ip(self._mlag_peer_ipv6_pool, 1, self.shared_utils.node_config.mlag_peer_address_family)

        if template_path := self.shared_utils.node_type_key_data.ip_addressing.mlag_ip_secondary:
            return self._template(
                template_path,
                mlag_primary_id=self._mlag_primary_id,
                mlag_secondary_id=self._mlag_secondary_id,
                switch_data={"combined": {"mlag_peer_ipv4_pool": self._mlag_peer_ipv4_pool}},
            )

        return self._mlag_ip(self._mlag_peer_ipv4_pool, 1)

    def mlag_l3_ip_primary(self) -> str:
        """
        Return IP for L3 Peerings for MLAG Primary.

        Default pool is "mlag_peer_l3_ipv4_pool"
        """
        if template_path := self.shared_utils.node_type_key_data.ip_addressing.mlag_l3_ip_primary:
            return self._template(
                template_path,
                mlag_primary_id=self._mlag_primary_id,
                mlag_secondary_id=self._mlag_secondary_id,
                switch_data={"combined": {"mlag_peer_l3_ipv4_pool": self._mlag_peer_l3_ipv4_pool}},
            )

        return self._mlag_ip(self._mlag_peer_l3_ipv4_pool, 0)

    def mlag_l3_ipv6_primary(self) -> str:
        """
        Return IPv6 for L3 Peerings for MLAG Primary.

        Default pool is "mlag_peer_l3_ipv6_pool"
        """
        return self._mlag_ip(self._mlag_peer_l3_ipv6_pool, 0, address_family="ipv6")

    def mlag_l3_ip_secondary(self) -> str:
        """
        Return IP for L3 Peerings for MLAG Secondary.

        Default pool is "mlag_peer_l3_ipv4_pool"
        """
        if template_path := self.shared_utils.node_type_key_data.ip_addressing.mlag_l3_ip_secondary:
            return self._template(
                template_path,
                mlag_primary_id=self._mlag_primary_id,
                mlag_secondary_id=self._mlag_secondary_id,
                switch_data={"combined": {"mlag_peer_l3_ipv4_pool": self._mlag_peer_l3_ipv4_pool}},
            )

        return self._mlag_ip(self._mlag_peer_l3_ipv4_pool, 1)

    def mlag_l3_ipv6_secondary(self) -> str:
        """
        Return IPv6 for L3 Peerings for MLAG Secondary.

        Default pool is "mlag_peer_l3_ipv6_pool"
        """
        return self._mlag_ip(self._mlag_peer_l3_ipv6_pool, 1, address_family="ipv6")

    def p2p_uplinks_ip(self, uplink_switch_index: int) -> str:
        """Return Child IP for P2P Uplinks."""
        uplink_switch_index = int(uplink_switch_index)
        if template_path := self.shared_utils.node_type_key_data.ip_addressing.p2p_uplinks_ip:
            return self._template(
                template_path,
                uplink_switch_index=uplink_switch_index,
                switch={
                    "uplink_ipv4_pool": self._uplink_ipv4_pool,
                    "id": self._id,
                    "max_uplink_switches": self._max_uplink_switches,
                    "max_parallel_uplinks": self._max_parallel_uplinks,
                },
            )

        prefixlen = self.inputs.fabric_ip_addressing.p2p_uplinks.ipv4_prefix_length
        p2p_ipv4_pool, offset = self._get_p2p_ipv4_pool_and_offset(uplink_switch_index)

        return get_ip_from_pool(p2p_ipv4_pool, prefixlen, offset, 1)

    def p2p_uplinks_ipv6(self, uplink_switch_index: int) -> str:
        """Return Child IP for P2P Uplinks."""
        uplink_switch_index = int(uplink_switch_index)
        prefixlen = self.inputs.fabric_ip_addressing.p2p_uplinks.ipv6_prefix_length
        p2p_ipv6_pool, offset = self._get_p2p_ipv6_pool_and_offset(uplink_switch_index)

        return get_ip_from_pool(p2p_ipv6_pool, prefixlen, offset, 1)

    def p2p_uplinks_peer_ip(self, uplink_switch_index: int) -> str:
        """Return Parent IP for P2P Uplinks."""
        uplink_switch_index = int(uplink_switch_index)
        if template_path := self.shared_utils.node_type_key_data.ip_addressing.p2p_uplinks_peer_ip:
            return self._template(
                template_path,
                uplink_switch_index=uplink_switch_index,
                switch={
                    "uplink_ipv4_pool": self._uplink_ipv4_pool,
                    "id": self._id,
                    "max_uplink_switches": self._max_uplink_switches,
                    "max_parallel_uplinks": self._max_parallel_uplinks,
                },
            )

        prefixlen = self.inputs.fabric_ip_addressing.p2p_uplinks.ipv4_prefix_length
        p2p_ipv4_pool, offset = self._get_p2p_ipv4_pool_and_offset(uplink_switch_index)

        return get_ip_from_pool(p2p_ipv4_pool, prefixlen, offset, 0)

    def p2p_uplinks_peer_ipv6(self, uplink_switch_index: int) -> str:
        """Return Parent IP for P2P Uplinks."""
        uplink_switch_index = int(uplink_switch_index)
        prefixlen = self.inputs.fabric_ip_addressing.p2p_uplinks.ipv6_prefix_length
        p2p_ipv6_pool, offset = self._get_p2p_ipv6_pool_and_offset(uplink_switch_index)

        return get_ip_from_pool(p2p_ipv6_pool, prefixlen, offset, 0)

    def p2p_vrfs_uplinks_ip(
        self,
        uplink_switch_index: int,
        vrf: str,  # pylint: disable=unused-argument # NOSONAR # noqa: ARG002
    ) -> str:
        """
        Return Child IP for P2P-VRFs Uplinks.

        Unless overridden in a custom IP addressing module, this will just reuse the regular ip addressing logic.
        """
        return self.p2p_uplinks_ip(uplink_switch_index)

    def p2p_vrfs_uplinks_ipv6(
        self,
        uplink_switch_index: int,
        vrf: str,  # pylint: disable=unused-argument # NOSONAR # noqa: ARG002
    ) -> str:
        """
        Return Child IP for P2P-VRFs Uplinks.

        Unless overridden in a custom IP addressing module, this will just reuse the regular ip addressing logic.
        """
        return self.p2p_uplinks_ipv6(uplink_switch_index)

    def p2p_vrfs_uplinks_peer_ip(
        self,
        uplink_switch_index: int,
        vrf: str,  # pylint: disable=unused-argument # NOSONAR # noqa: ARG002
    ) -> str:
        """
        Return Parent IP for P2P-VRFs Uplinks.

        Unless overridden in a custom IP addressing module, this will just reuse the regular ip addressing logic.
        """
        return self.p2p_uplinks_peer_ip(uplink_switch_index)

    def p2p_vrfs_uplinks_peer_ipv6(
        self,
        uplink_switch_index: int,
        vrf: str,  # pylint: disable=unused-argument # NOSONAR # noqa: ARG002
    ) -> str:
        """
        Return Parent IP for P2P-VRFs Uplinks.

        Unless overridden in a custom IP addressing module, this will just reuse the regular ip addressing logic.
        """
        return self.p2p_uplinks_peer_ipv6(uplink_switch_index)

    def router_id(self) -> str:
        """
        Return IP address for Router ID.

        If "loopback_ipv4_address" is set, it is used.
        Default pool is "loopback_ipv4_pool"
        Default offset from pool is `id + loopback_ipv4_offset`
        """
        if self._loopback_ipv4_address:
            return self._loopback_ipv4_address

        if template_path := self.shared_utils.node_type_key_data.ip_addressing.router_id:
            return self._template(
                template_path,
                switch_id=self._id,
                loopback_ipv4_pool=self.shared_utils.node_config.loopback_ipv4_pool,
                router_id_pool=self.shared_utils.node_config.router_id_pool,
                loopback_ipv4_offset=self._loopback_ipv4_offset,
            )

        underlay_ipv6_numbered = self.shared_utils.underlay_ipv6_numbered
        pool_name = "loopback_ipv4_pool"
        try:
            if underlay_ipv6_numbered:
                pool_name = "router_id_pool"
                loopback_pool = self._router_id_pool
            else:
                loopback_pool = self._loopback_ipv4_pool
        except AristaAvdMissingVariableError as exc:
            if exc.variable != pool_name:
                raise
            msg = f"Cannot determine router_id: configure '{pool_name}' or set 'loopback_ipv4_address' explicitly."
            raise AristaAvdInvalidInputsError(msg) from exc

        offset = self._id + self._loopback_ipv4_offset
        return get_ip_from_pool(loopback_pool, 32, offset, 0)

    def ipv6_router_id(self) -> str:
        """
        Return IPv6 address for Router ID.

        Default pool is "loopback_ipv6_pool"
        Default offset from pool is `id + loopback_ipv6_offset`
        """
        offset = self._id + self._loopback_ipv6_offset
        return get_ip_from_pool(self._loopback_ipv6_pool, self.inputs.fabric_ip_addressing.loopback.ipv6_prefix_length, offset, 0)

    def vtep_ip_mlag(self) -> str:
        """
        Return IP address for VTEP for MLAG Leaf.

        If "vtep_loopback_ipv4_address" is set, it is used.
        Default pool is "vtep_loopback_ipv4_pool"
        Default offset from pool is `mlag_primary_id + loopback_ipv4_offset`
        """
        if self._vtep_loopback_ipv4_address:
            return self._vtep_loopback_ipv4_address

        if template_path := self.shared_utils.node_type_key_data.ip_addressing.vtep_ip_mlag:
            return self._template(
                template_path,
                switch_id=self._id,
                switch_vtep_loopback_ipv4_pool=self._vtep_loopback_ipv4_pool,
                loopback_ipv4_offset=self._loopback_ipv4_offset,
                mlag_primary_id=self._mlag_primary_id,
                mlag_secondary_id=self._mlag_secondary_id,
            )

        offset = self._mlag_primary_id + self._loopback_ipv4_offset
        return get_ip_from_pool(self._vtep_loopback_ipv4_pool, 32, offset, 0)

    def vtep_ipv6_mlag(self) -> str:
        """
        Return IP address for VTEP for MLAG Leaf.

        If "vtep_loopback_ipv6_address" is set, it is used.
        Default pool is "vtep_loopback_ipv6_pool"
        Default offset from pool is `mlag_primary_id + loopback_ipv6_offset`
        """
        if self._vtep_loopback_ipv6_address:
            return self._vtep_loopback_ipv6_address

        offset = self._mlag_primary_id + self._loopback_ipv6_offset
        return get_ip_from_pool(self._vtep_loopback_ipv6_pool, 64, offset, 0)

    def vtep_ip(self) -> str:
        """
        Return IP address for VTEP.

        If "vtep_loopback_ipv4_address" is set, it is used.
        Default pool is "vtep_loopback_ipv4_pool"
        Default offset from pool is `id + loopback_ipv4_offset`
        """
        if self._vtep_loopback_ipv4_address:
            return self._vtep_loopback_ipv4_address

        if template_path := self.shared_utils.node_type_key_data.ip_addressing.vtep_ip:
            return self._template(
                template_path,
                switch_id=self._id,
                switch_vtep_loopback_ipv4_pool=self._vtep_loopback_ipv4_pool,
                loopback_ipv4_offset=self._loopback_ipv4_offset,
            )

        offset = self._id + self._loopback_ipv4_offset
        return get_ip_from_pool(self._vtep_loopback_ipv4_pool, 32, offset, 0)

    def vtep_ipv6(self) -> str:
        """
        Return IP address for VTEP.

        If "vtep_loopback_ipv6_address" is set, it is used.
        Default pool is "vtep_loopback_ipv6_pool"
        Default offset from pool is `id + loopback_ipv6_offset`
        """
        if self._vtep_loopback_ipv6_address:
            return self._vtep_loopback_ipv6_address

        offset = self._id + self._loopback_ipv6_offset
        return get_ip_from_pool(self._vtep_loopback_ipv6_pool, self.inputs.fabric_ip_addressing.loopback.ipv6_prefix_length, offset, 0)

    def vrf_loopback_ip(self, pool: str) -> str:
        """
        Return IP address for a Loopback interface based on the given pool.

        Default offset from pool is `id + loopback_ipv4_offset`.

        Used for "vtep_diagnostic.loopback".
        """
        if (switch_id := self.shared_utils.id) is None:
            msg = f"'id' is not set on '{self.shared_utils.hostname}' to get IP address for a vrf loopback interface"
            raise AristaAvdInvalidInputsError(msg)
        offset = switch_id + self.shared_utils.node_config.loopback_ipv4_offset
        return get_ip_from_pool(pool, 32, offset, 0)

    def vrf_loopback_ipv6(self, pool: str) -> str:
        """
        Return IPv6 address for a Loopback interface based on the given pool.

        Default offset from pool is `id + loopback_ipv6_offset`.

        Used for "vtep_diagnostic.loopback".
        """
        if (switch_id := self.shared_utils.id) is None:
            msg = f"'id' is not set on '{self.shared_utils.hostname}' to get IPv6 address for a vrf loopback interface"
            raise AristaAvdInvalidInputsError(msg)
        offset = switch_id + self.shared_utils.node_config.loopback_ipv6_offset
        return get_ip_from_pool(pool, 128, offset, 0)

    def evpn_underlay_l3_multicast_group(
        self,
        underlay_l3_multicast_group_ipv4_pool: str,
        vrf_vni: int,  # pylint: disable=unused-argument # noqa: ARG002
        vrf_id: int,
        evpn_underlay_l3_multicast_group_ipv4_pool_offset: int,
    ) -> str:
        """Return IP address to be used for EVPN underlay L3 multicast group."""
        offset = vrf_id - 1 + evpn_underlay_l3_multicast_group_ipv4_pool_offset
        return get_ip_from_pool(underlay_l3_multicast_group_ipv4_pool, 32, offset, 0)

    def evpn_underlay_l2_multicast_group(
        self,
        underlay_l2_multicast_group_ipv4_pool: str,
        vlan_id: int,
        underlay_l2_multicast_group_ipv4_pool_offset: int,
    ) -> str:
        """Return IP address to be used for EVPN underlay L2 multicast group."""
        offset = vlan_id - 1 + underlay_l2_multicast_group_ipv4_pool_offset
        return get_ip_from_pool(underlay_l2_multicast_group_ipv4_pool, 32, offset, 0)

    def evpn_underlay_l2_flood_group(
        self,
        underlay_l2_flood_ipv4_pool: str,
        vlan_id: int,
        underlay_l2_flood_ipv4_pool_offset: int,
    ) -> str:
        """Return IP address to be used for EVPN underlay L2 flood group."""
        offset = vlan_id - 1 + underlay_l2_flood_ipv4_pool_offset
        return get_ip_from_pool(underlay_l2_flood_ipv4_pool, 32, offset, 0)

    def wan_ha_ip(self) -> str:
        """Return the WAN HA local IP address."""
        wan_ha_ipv4_pool = self.shared_utils.wan_ha_ipv4_pool
        prefixlen = self.inputs.fabric_ip_addressing.wan_ha.ipv4_prefix_length

        if self.shared_utils.is_first_ha_peer:
            ip_address = get_ip_from_pool(wan_ha_ipv4_pool, prefixlen, 0, 0)
        else:
            ip_address = get_ip_from_pool(wan_ha_ipv4_pool, prefixlen, 0, 1)

        return f"{ip_address}/{prefixlen}"

    def wan_ha_peer_ip(self) -> str:
        """Return the WAN HA peer IP."""
        wan_ha_ipv4_pool = self.shared_utils.wan_ha_ipv4_pool
        prefixlen = self.inputs.fabric_ip_addressing.wan_ha.ipv4_prefix_length

        if self.shared_utils.is_first_ha_peer:
            ip_address = get_ip_from_pool(wan_ha_ipv4_pool, prefixlen, 0, 1)
        else:
            ip_address = get_ip_from_pool(wan_ha_ipv4_pool, prefixlen, 0, 0)

        return f"{ip_address}/{prefixlen}"


class AvdIpAddressing(AvdFacts, AvdIpAddressingProtocol):
    """
    Class used to render IP addresses either from custom Jinja2 templates or using default Python Logic.

    This class is imported adhoc based on the variable `templates.ip_addressing.python_module` so it can
    be overridden by a custom python class.
    """
