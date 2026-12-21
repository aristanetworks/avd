# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

from functools import cached_property
from ipaddress import IPv4Address, IPv4Interface, IPv6Address, IPv6Interface
from typing import TYPE_CHECKING, Literal, Protocol

from pyavd._eos_cli_config_gen.schema import EosCliConfigGen
from pyavd._errors import AristaAvdHostInvalidInputsError, AristaAvdHostMissingVariableError, AristaAvdMissingVariableError
from pyavd._utils.default import default
from pyavd._utils.run_once import run_once_method
from pyavd._utils.undefined import Undefined, UndefinedType

if TYPE_CHECKING:
    from pyavd._eos_designs.schema import EosDesigns

    from . import StructuredConfigUtilsProtocol


class UtilsMixin(Protocol):
    @cached_property
    def oob_mgmt_gateway(self: StructuredConfigUtilsProtocol) -> str | None:
        """Use the ACT gateway override when facts contain an OOB IPv4 management address."""
        regular_mgmt_gateway = default(
            self.shared_utils.node_config.mgmt_gateway, self.shared_utils.mgmt_interface_settings.ipv4.gateway, self.inputs.mgmt_gateway
        )

        if self.shared_utils.is_act_digital_twin and self.shared_utils.switch_facts.mgmt_ip is not None:
            return default(self.shared_utils.node_config.digital_twin.mgmt_gateway, regular_mgmt_gateway)

        return regular_mgmt_gateway

    def validate_mgmt_ip_and_gateway(self: StructuredConfigUtilsProtocol, mgmt_ip: str | None, gateway: str | None, version: Literal[4, 6]) -> None:
        """Reject a static OOB management address that matches its effective gateway."""
        if not mgmt_ip or mgmt_ip in ("dhcp", "auto-config") or gateway is None:
            return

        try:
            address = (IPv4Interface(mgmt_ip) if version == 4 else IPv6Interface(mgmt_ip)).ip
        except (TypeError, ValueError) as error:
            msg = f"Invalid OOB IPv{version} management address '{mgmt_ip}': Must be a valid IPv{version} address with optional prefix length."
            raise AristaAvdHostInvalidInputsError(msg, host=self.shared_utils.hostname) from error

        try:
            gateway_address = IPv4Address(gateway) if version == 4 else IPv6Address(gateway)
        except (TypeError, ValueError) as error:
            msg = f"Invalid OOB IPv{version} management gateway '{gateway}': Must be a valid IPv{version} address."
            raise AristaAvdHostInvalidInputsError(msg, host=self.shared_utils.hostname) from error

        if int(address) == int(gateway_address):
            msg = f"Management IPv{version} address '{mgmt_ip}' conflicts with gateway '{gateway}'."
            raise AristaAvdHostInvalidInputsError(msg, host=self.shared_utils.hostname)

    def get_interface_speed(
        self: StructuredConfigUtilsProtocol, configured_speed: EosCliConfigGen.EthernetInterfacesItem.Speed | None
    ) -> EosCliConfigGen.EthernetInterfacesItem.Speed | None:
        """Omit explicit auto speed modes on platforms where they are not supported."""
        if configured_speed is None:
            return None
        if not self.shared_utils.platform_settings.feature_support.explicit_interface_speed_auto_mode and "auto " in configured_speed:
            return None
        return configured_speed

    def get_interface_validate_state(self: StructuredConfigUtilsProtocol, user_input: bool | None = None, peer_in_fabric: bool = False) -> bool | UndefinedType:
        """
        Checks if validate_state flag should be set or not.

        Args:
            user_input: Boolean value of the `validate_state` from the inputs of the interface. `None` if not set in inputs.
            peer_in_fabric: Flag indicating if the interface peer is a known AVD fabric device.

        Returns:
            True: If `validate_state` should be enabled (set to True) for the interface.
            False: If `validate_state` should be disabled (set to False) for the interface.
            UndefinedType: If `validate_state` should not be set/changed for the interface.
        """
        if self.shared_utils.digital_twin:
            # Peer is not deployed in Digital Twin - interface will be down, so disable state validation.
            if not peer_in_fabric:
                return False
            # Peer is in the fabric - only respect an explicit False from user input; never force True in Digital Twin.
            return False if user_input is False else Undefined
        # Non-Digital-Twin: follow the user input if set, otherwise leave unset.
        return Undefined if user_input is None else user_input

    def _set_ipv4_acl(self: StructuredConfigUtilsProtocol, ipv4_acl: EosDesigns.Ipv4AclsItem) -> None:
        """Append an IPv4 ACL to structured config ip_access_lists."""
        self.structured_config.ip_access_lists.append(ipv4_acl._cast_as(EosCliConfigGen.IpAccessListsItem))

    def _set_ipv6_acl(self: StructuredConfigUtilsProtocol, ipv6_acl: EosDesigns.Ipv6AclsItem) -> None:
        """Append an IPv6 ACL to structured config ipv6_access_lists."""
        self.structured_config.ipv6_access_lists.append(ipv6_acl._cast_as(EosCliConfigGen.Ipv6AccessListsItem))

    def _set_mac_acl(self: StructuredConfigUtilsProtocol, acl_name: str) -> None:
        """Append a MAC ACL to structured config mac_access_lists."""
        if acl_name not in self.inputs.mac_acls:
            msg = f"mac_acls[name={acl_name}]"
            raise AristaAvdHostMissingVariableError(msg, host=self.shared_utils.hostname)

        if acl_name in self.structured_config.mac_access_lists:
            return

        acl = EosCliConfigGen.MacAccessListsItem(name=acl_name)
        mac_acl = self.inputs.mac_acls[acl_name]
        acl.counters_per_entry = mac_acl.counters_per_entry
        for index, acl_entry in enumerate(mac_acl.entries):
            action = ""
            if acl_entry.remark:
                action += f"remark {acl_entry.remark}"
            elif acl_entry.action:
                if not acl_entry.source:
                    msg = f"mac_acls[name={acl_name}].entries[{index}].source"
                    raise AristaAvdHostMissingVariableError(msg, host=self.shared_utils.hostname)

                if acl_entry.source != "any" and not acl_entry.source_wildcard:
                    msg = f"mac_acls[name={acl_name}].entries[{index}].source_wildcard"
                    raise AristaAvdHostMissingVariableError(msg, host=self.shared_utils.hostname)

                if not acl_entry.destination:
                    msg = f"mac_acls[name={acl_name}].entries[{index}].destination"
                    raise AristaAvdHostMissingVariableError(msg, host=self.shared_utils.hostname)

                if acl_entry.destination != "any" and not acl_entry.destination_wildcard:
                    msg = f"mac_acls[name={acl_name}].entries[{index}].destination_wildcard"
                    raise AristaAvdHostMissingVariableError(msg, host=self.shared_utils.hostname)

                if acl_entry.source == "any" and acl_entry.source_wildcard:
                    msg = f"Can not set 'mac_acls[name={acl_name}].entries[{index}].source_wildcard' when source is 'any'."
                    raise AristaAvdHostInvalidInputsError(msg, host=self.shared_utils.hostname)

                if acl_entry.destination == "any" and acl_entry.destination_wildcard:
                    msg = f"Can not set 'mac_acls[name={acl_name}].entries[{index}].destination_wildcard' when destination is 'any'."
                    raise AristaAvdHostInvalidInputsError(msg, host=self.shared_utils.hostname)

                action += acl_entry.action
                action = action + " " + acl_entry.source
                if acl_entry.source_wildcard:
                    action = action + " " + acl_entry.source_wildcard

                action = action + " " + acl_entry.destination
                if acl_entry.destination_wildcard:
                    action = action + " " + acl_entry.destination_wildcard
            else:
                msg = f"mac_acls[name={acl_name}].entries[{index}].action or mac_acls[name={acl_name}].entries[{index}].remark"
                raise AristaAvdMissingVariableError(msg)

            entry = EosCliConfigGen.MacAccessListsItem.EntriesItem(sequence=acl_entry.sequence, action=action)
            acl.entries.append(entry)

        self.structured_config.mac_access_lists.append(acl)

    @run_once_method
    def set_once_ip_extcommunity_list_evpn_soo(self: StructuredConfigUtilsProtocol) -> None:
        """Set ip extcommunity-list ECL-EVPN-SOO."""
        ip_extcommunity_list = EosCliConfigGen.IpExtcommunityListsItem(name="ECL-EVPN-SOO")
        ip_extcommunity_list.entries.append_new(type="permit", extcommunities=f"soo {self.shared_utils.evpn_soo}")
        self.structured_config.ip_extcommunity_lists.append(ip_extcommunity_list)

    @run_once_method
    def set_once_oob_mgmt_vrf(self: StructuredConfigUtilsProtocol) -> None:
        """Set OOB management VRF once when required."""
        vrf_settings = EosCliConfigGen.VrfsItem(name=self.shared_utils.mgmt_interface_vrf, ip_routing=self.shared_utils.mgmt_vrf_routing)

        if self.shared_utils.switch_facts.ipv6_mgmt_ip is not None:
            vrf_settings.ipv6_routing = self.shared_utils.mgmt_vrf_routing
        self.structured_config.vrfs.append(vrf_settings)

    def _validate_ipv4_acl_exclusion(
        self: StructuredConfigUtilsProtocol,
        ipv4_acl: str | None,
        ipv4_standard_acl: str | None,
        ipv4_acl_key_name: str,
        ipv4_standard_acl_key_name: str,
        context: str,
    ) -> None:
        """Raise if both extended and standard IPv4 ACLs are configured together."""
        if not (ipv4_acl and ipv4_standard_acl):
            return
        if ipv4_acl_key_name.endswith("_in"):
            acl_direction = "ingress"
            interface_context = " on the interface"
        elif ipv4_acl_key_name.endswith("_out"):
            acl_direction = "egress"
            interface_context = " on the interface"
        else:
            acl_direction = ""
            interface_context = ""
        direction_context = f"{acl_direction} " if acl_direction else ""
        msg = (
            f"'{ipv4_acl_key_name}' and '{ipv4_standard_acl_key_name}' are mutually exclusive on '{context}'. "
            f"Only one {direction_context}IPv4 ACL can be configured{interface_context}."
        )
        raise AristaAvdHostInvalidInputsError(msg, host=self.shared_utils.hostname)

    def _set_ipv4_standard_acl(self: StructuredConfigUtilsProtocol, acl_name: str) -> None:
        """Validate and append an IPv4 standard ACL from the catalog."""
        if acl_name not in self.inputs.ipv4_standard_acls:
            msg = f"ipv4_standard_acls[name={acl_name}]"
            raise AristaAvdHostMissingVariableError(msg, host=self.shared_utils.hostname)
        self.structured_config.standard_access_lists.append(self.inputs.ipv4_standard_acls[acl_name]._cast_as(EosCliConfigGen.StandardAccessListsItem))
