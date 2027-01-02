# Copyright (c) 2023-2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

from functools import cached_property
from ipaddress import IPv4Interface, IPv6Interface
from logging import getLogger
from typing import TYPE_CHECKING, Protocol

from pyavd._errors import AristaAvdInvalidInputsError
from pyavd._utils.default import default

if TYPE_CHECKING:
    from . import SharedUtilsProtocol

LOGGER = getLogger(__name__)


def is_interface_address(value: str, interface_type: type[IPv4Interface | IPv6Interface]) -> bool:
    """Whether the value is an address of the given type with a mask. The ipaddress module also accepts an address without one, but EOS does not."""
    try:
        interface_type(value)
    except ValueError:
        return False
    return "/" in value


class MgmtMixin(Protocol):
    """
    Mixin Class providing a subset of SharedUtils.

    Class should only be used as Mixin to the SharedUtils class.
    Using type-hint on self to get proper type-hints on attributes across all Mixins.
    """

    @cached_property
    def mgmt_interface(self: SharedUtilsProtocol) -> str:
        """
        Resolve the OOB management interface name.

        Use the first configured value from the node, platform settings, resolved management interface settings,
        deprecated global `mgmt_interface`, or CloudVision topology. Default to `Management1`.
        For ACT Digital Twin vEOS and CloudEOS nodes, always use `Management1`.
        """
        mgmt_interface = default(
            self.node_config.mgmt_interface,
            # Notice that we actually have a default value for the next three, but the precedence order would break if we use it.
            # TODO: Evaluate if we should remove the default values from them.
            self.platform_settings._get("management_interface", None),
            self.mgmt_interface_settings._get("interface", None),
            self.inputs._get("mgmt_interface", None),
            self.cv_topology_config.mgmt_interface,
            "Management1",
        )

        # Adjust OOB management interface for ACT Digital Twin "veos" and "cloudeos" node types
        if self.is_act_digital_twin and self.platform_settings.digital_twin.act_node_type in ["veos", "cloudeos"]:
            act_mgmt_interface = "Management1"
            if mgmt_interface != act_mgmt_interface:
                LOGGER.info(
                    "OOB management interface for node '%s' changed from '%s' to '%s' for its ACT Digital Twin copy.",
                    self.hostname,
                    mgmt_interface,
                    act_mgmt_interface,
                )
            return act_mgmt_interface

        return mgmt_interface

    @cached_property
    def mgmt_interface_description(self: SharedUtilsProtocol) -> str:
        if self.mgmt_interface_settings._get_defined_attr("description"):
            return self.mgmt_interface_settings.description
        return self.inputs.mgmt_interface_description

    @cached_property
    def mgmt_interface_vrf(self: SharedUtilsProtocol) -> str:
        if self.mgmt_interface_settings._get_defined_attr("vrf"):
            return self.mgmt_interface_settings.vrf
        return self.inputs.mgmt_interface_vrf

    @cached_property
    def mgmt_ip(self: SharedUtilsProtocol) -> str | None:
        """
        Management IPv4 address.

        Returns an IPv4 address, or "dhcp", or None if not configured
        """
        if self.node_config.mgmt_ip:
            if self.node_config.mgmt_ip != "dhcp" and not is_interface_address(self.node_config.mgmt_ip, IPv4Interface):
                msg = (
                    f"Invalid 'mgmt_ip' value '{self.node_config.mgmt_ip}'. "
                    "It must be an IPv4 address with a prefix length, such as '192.0.2.10/24', or 'dhcp'."
                )
                raise AristaAvdInvalidInputsError(msg)
            return self.node_config.mgmt_ip

        if self.mgmt_interface_settings.ipv4.default_dhcp:
            return "dhcp"

        # Both address helpers preserve the original value when fallback is disabled for compatibility with legacy consumers (#7728).
        return self.node_config.mgmt_ip

    @cached_property
    def oob_mgmt_ip(self: SharedUtilsProtocol) -> str | None:
        """
        Management IPv4 address used for the generated OOB management interface.

        In ACT Digital Twin mode, `digital_twin.mgmt_ip` takes precedence over the regular node `mgmt_ip`.
        """
        if self.is_act_digital_twin and self.mgmt_ip is not None:
            digital_twin_mgmt_ip = self.node_config.digital_twin.mgmt_ip
            # DHCP is rejected with a more specific error when generating the Digital Twin metadata.
            if digital_twin_mgmt_ip and digital_twin_mgmt_ip != "dhcp" and not is_interface_address(digital_twin_mgmt_ip, IPv4Interface):
                msg = (
                    f"Invalid 'digital_twin.mgmt_ip' value '{digital_twin_mgmt_ip}'. It must be an IPv4 address with a prefix length, such as '192.0.2.10/24'."
                )
                raise AristaAvdInvalidInputsError(msg)
            return default(digital_twin_mgmt_ip, self.mgmt_ip)

        return self.mgmt_ip

    @cached_property
    def ipv6_mgmt_ip(self: SharedUtilsProtocol) -> str | None:
        """
        Management IPv6 address.

        Returns an IPv6 address, or "auto-config", or None if not configured
        """
        if self.node_config.ipv6_mgmt_ip:
            if self.node_config.ipv6_mgmt_ip != "auto-config" and not is_interface_address(self.node_config.ipv6_mgmt_ip, IPv6Interface):
                msg = (
                    f"Invalid 'ipv6_mgmt_ip' value '{self.node_config.ipv6_mgmt_ip}'. "
                    "It must be an IPv6 address with a prefix length, such as '2001:db8::10/64', or 'auto-config'."
                )
                raise AristaAvdInvalidInputsError(msg)
            return self.node_config.ipv6_mgmt_ip

        if self.mgmt_interface_settings.ipv6.default_auto_config:
            return "auto-config"

        return self.node_config.ipv6_mgmt_ip

    @cached_property
    def mgmt_ip_dhcp_accept_default_route(self: SharedUtilsProtocol) -> bool:
        """Whether to accept the DHCP-provided default route for the generated OOB management interface."""
        if self.node_config.mgmt_ip and not self.inputs.avd_design_future.accept_dhcp_default_route_for_mgmt_ip_dhcp:
            return False

        return self.mgmt_interface_settings.ipv4.dhcp_accept_default_route

    @cached_property
    def ipv6_mgmt_ip_auto_config_accept_default_route(self: SharedUtilsProtocol) -> bool:
        """Whether to accept the router advertisement default route for the generated OOB management interface."""
        if self.node_config.ipv6_mgmt_ip and not self.inputs.avd_design_future.accept_ra_default_route_for_ipv6_mgmt_ip_auto_config:
            return False

        return self.mgmt_interface_settings.ipv6.auto_config_accept_default_route

    @cached_property
    def mgmt_vrf_routing(self: SharedUtilsProtocol) -> bool:
        if (vrf_routing := self.mgmt_interface_settings._get("vrf_routing")) is not None:
            return vrf_routing
        return self.inputs.mgmt_vrf_routing

    @cached_property
    def oob_mgmt_gateway(self: SharedUtilsProtocol) -> str | None:
        """
        Management IPv4 gateway used for the generated OOB management interface.

        In ACT Digital Twin mode, `digital_twin.mgmt_gateway` takes precedence over the regular management gateway.
        """
        regular_mgmt_gateway = default(self.node_config.mgmt_gateway, self.mgmt_interface_settings.ipv4.gateway, self.inputs.mgmt_gateway)

        if self.is_act_digital_twin and self.mgmt_ip is not None:
            return default(self.node_config.digital_twin.mgmt_gateway, regular_mgmt_gateway)

        return regular_mgmt_gateway

    @cached_property
    def ipv6_mgmt_gateway(self: SharedUtilsProtocol) -> str | None:
        return default(self.node_config.ipv6_mgmt_gateway, self.mgmt_interface_settings.ipv6.gateway, self.inputs.ipv6_mgmt_gateway)

    @cached_property
    def default_mgmt_method(self: SharedUtilsProtocol) -> str | None:
        """
        This is only executed if some protocol looks for the default value, so we can raise here to ensure a working config.

        The check for 'inband_mgmt_interface' relies on other indirect checks done in that code.
        """
        default_mgmt_method = self.inputs.default_mgmt_method
        if default_mgmt_method == "oob":
            if self.oob_mgmt_ip is None and self.ipv6_mgmt_ip is None:
                msg = (
                    "'default_mgmt_method: oob' requires IPv4 or IPv6 management addressing. "
                    "Configure a static management address or enable DHCP/SLAAC through 'mgmt_interface_settings'."
                )
                raise AristaAvdInvalidInputsError(msg)

            return default_mgmt_method

        if default_mgmt_method == "inband":
            # Check for missing interface
            if self.inband_mgmt_interface is None:
                msg = "'default_mgmt_method: inband' requires 'inband_mgmt_interface' to be set."
                raise AristaAvdInvalidInputsError(msg)

            return default_mgmt_method

        return None

    @cached_property
    def default_mgmt_protocol_interface(self: SharedUtilsProtocol) -> str | None:
        if self.default_mgmt_method == "oob":
            return self.mgmt_interface
        if self.default_mgmt_method == "inband":
            return self.inband_mgmt_interface

        return None
