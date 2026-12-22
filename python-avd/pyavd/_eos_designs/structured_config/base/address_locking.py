# Copyright (c) 2023-2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

import warnings
from typing import TYPE_CHECKING, Protocol

from pyavd._eos_cli_config_gen.schema import EosCliConfigGen
from pyavd._eos_designs.structured_config.structured_config_generator import structured_config_contributor
from pyavd._errors import AristaAvdFutureBehaviorWarning, AristaAvdHostInvalidInputsError
from pyavd._utils.undefined import Undefined

if TYPE_CHECKING:
    from pyavd._eos_designs.schema import EosDesigns

    from . import AvdStructuredConfigBaseProtocol


class AddressLockingMixin(Protocol):
    """
    Mixin Class used to generate structured config for one key.

    Class should only be used as Mixin to a AvdStructuredConfig class.
    """

    @structured_config_contributor
    def address_locking(self: AvdStructuredConfigBaseProtocol) -> None:
        feature_support = self.shared_utils.platform_settings.feature_support
        if not (address_locking_settings := self.inputs.address_locking_settings) or not feature_support.address_locking.supported:
            return

        if not self.inputs.avd_design_future.fix_address_locking_dhcp_server_interfaces:
            local_interface = self.shared_utils.get_local_interface(address_locking_settings.local_interface)
            dhcp_server_interfaces = Undefined
            try:
                self._get_address_locking_dhcp_server_interfaces(address_locking_settings)
            except AristaAvdHostInvalidInputsError as error:
                warnings.warn(
                    AristaAvdFutureBehaviorWarning(f"Host '{self.shared_utils.hostname}': {error.message}", version="7.0.0"),
                    stacklevel=2,
                )
        else:
            dhcp_server_interfaces = self._get_address_locking_dhcp_server_interfaces(address_locking_settings)
            if not dhcp_server_interfaces:
                dhcp_server_interfaces = Undefined
                local_interface = self.shared_utils.get_local_interface(address_locking_settings.local_interface)
            else:
                local_interface = None

        locked_address = address_locking_settings.locked_address._cast_as(EosCliConfigGen.AddressLocking.LockedAddress)
        if not feature_support.address_locking.ipv4_enforcement_disabled:
            del locked_address.ipv4_enforcement_disabled
        if not feature_support.address_locking.ipv6_enforcement_disabled:
            del locked_address.ipv6_enforcement_disabled

        self.structured_config.address_locking._update(
            dhcp_server_interfaces=dhcp_server_interfaces,
            dhcp_servers_ipv4=address_locking_settings.dhcp_servers_ipv4._cast_as(EosCliConfigGen.AddressLocking.DhcpServersIpv4),
            local_interface=local_interface,
            locked_address=locked_address,
            disabled=address_locking_settings.disabled,
            leases=address_locking_settings.leases._cast_as(EosCliConfigGen.AddressLocking.Leases),
            logging=address_locking_settings.logging._cast_as(EosCliConfigGen.AddressLocking.Logging),
        )

    def _get_address_locking_dhcp_server_interfaces(
        self: AvdStructuredConfigBaseProtocol, address_locking_settings: EosDesigns.AddressLockingSettings
    ) -> EosCliConfigGen.AddressLocking.DhcpServerInterfaces:
        """Validate and resolve DHCP server interfaces for the future behavior."""
        if address_locking_settings.local_interface and (
            address_locking_settings.dhcp_server_interfaces or address_locking_settings.auto_dhcp_server_interfaces
        ):
            msg = (
                "'address_locking_settings.local_interface' and "
                "'address_locking_settings.dhcp_server_interfaces'/'auto_dhcp_server_interfaces' are mutually exclusive."
            )
            raise AristaAvdHostInvalidInputsError(msg, host=self.shared_utils.hostname)

        dhcp_server_interfaces = EosCliConfigGen.AddressLocking.DhcpServerInterfaces()
        if address_locking_settings.auto_dhcp_server_interfaces:
            for uplink in self.facts.uplinks:
                if uplink.channel_group_id:
                    dhcp_server_interfaces.append_unique(f"Port-Channel{uplink.channel_group_id}")
                elif uplink.type == "underlay_l2":
                    dhcp_server_interfaces.append_unique(uplink.interface)
            if self.shared_utils.mlag:
                dhcp_server_interfaces.append_unique(f"Port-Channel{self.shared_utils.mlag_port_channel_id}")

        for interface in address_locking_settings.dhcp_server_interfaces:
            dhcp_server_interfaces.append_unique(interface)

        if address_locking_settings.auto_dhcp_server_interfaces and not dhcp_server_interfaces:
            msg = (
                "'address_locking_settings.auto_dhcp_server_interfaces' is enabled "
                "but no DHCP server interfaces were found (no L2 uplinks or MLAG). "
                "Set 'address_locking_settings.dhcp_server_interfaces' manually."
            )
            raise AristaAvdHostInvalidInputsError(msg, host=self.shared_utils.hostname)

        return dhcp_server_interfaces
