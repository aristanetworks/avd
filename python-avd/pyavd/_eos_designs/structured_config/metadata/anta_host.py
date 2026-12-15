# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

from ipaddress import IPv4Interface

from pyavd._eos_designs.structured_config.structured_config_generator import StructuredConfigGenerator, structured_config_contributor
from pyavd._errors import AristaAvdInvalidInputsError
from pyavd._utils.undefined import Undefined

from .utils import UtilsMixin


class AvdStructuredConfigMetadataAntaHost(StructuredConfigGenerator, UtilsMixin):
    """Generate ANTA connection metadata after custom structured configuration is applied."""

    @structured_config_contributor
    def anta_host(self) -> None:
        """
        Set the ANTA connection IPv4 address while preserving custom metadata overrides.

        Outside Digital Twin mode, out-of-band selection can fall back to the final management interface IPv4 addresses.
        In Digital Twin mode, out-of-band selection requires node `mgmt_ip` or an ACT `digital_twin.mgmt_ip` override.

        Raises:
            AristaAvdInvalidInputsError: If the selected source cannot provide a static IPv4 address.
        """
        node_config = self.shared_utils.node_config
        if not node_config.validation_profile:
            return

        validation_profile = self.get_resolved_validation_profile(node_config.validation_profile)
        anta_host = validation_profile.anta_host
        if anta_host == "use_ansible_host":
            return

        metadata = self.structured_config.metadata
        # Preserve custom metadata overrides, including explicit null values.
        if metadata._created_from_null or metadata._get_defined_attr("anta_host") is not Undefined:
            return

        context = f"validation_profiles[name={validation_profile.name}].anta_host"
        management_method = self.inputs.default_mgmt_method if anta_host == "use_default_mgmt_method_ip" else None
        # Only ACT uses digital_twin.mgmt_ip to assign the Digital Twin node's management address.
        if self.shared_utils.is_act_digital_twin and node_config.digital_twin.mgmt_ip is not None:
            ip_prefix = node_config.digital_twin.mgmt_ip
            missing_variable = "digital_twin.mgmt_ip"
        elif anta_host == "use_mgmt_ip" or management_method == "oob":
            ip_prefix = self.shared_utils.oob_mgmt_ip
            missing_variable = "mgmt_ip"
            if ip_prefix is None and self.shared_utils.digital_twin:
                required_input = "'mgmt_ip' or 'digital_twin.mgmt_ip'" if self.shared_utils.is_act_digital_twin else "'mgmt_ip'"
                msg = (
                    f"'{context}' is set to '{anta_host}' but the '{self.inputs.digital_twin.environment}' Digital Twin management address cannot be resolved. "
                    f"Set {required_input}; custom management interface addresses do not define the topology management address."
                )
                raise AristaAvdInvalidInputsError(msg, host=self.shared_utils.hostname)
            if ip_prefix is None:
                for management_interface in self.structured_config.management_interfaces:
                    # Read without applying defaults so IPv6-only interfaces keep their original fields.
                    if (ip_address := management_interface._get("ip_address")) is not None:
                        ip_prefix = ip_address
                        missing_variable = f"management_interfaces[name={management_interface.name}].ip_address"
                        break
        elif anta_host == "use_inband_mgmt_ip" or management_method == "inband":
            ip_prefix = self.shared_utils.inband_mgmt_ip
            missing_variable = "inband_mgmt_ip"
        else:
            msg = (
                f"'{context}' is set to '{anta_host}' but 'default_mgmt_method' is set to 'none'. "
                "Select 'oob' or 'inband' to resolve the ANTA connection address."
            )
            raise AristaAvdInvalidInputsError(msg, host=self.shared_utils.hostname)

        if ip_prefix is None:
            msg = f"'{context}' is set to '{anta_host}' but this node is missing '{missing_variable}'."
            raise AristaAvdInvalidInputsError(msg, host=self.shared_utils.hostname)

        if ip_prefix == "dhcp":
            msg = f"'{context}' is set to '{anta_host}' but '{missing_variable}' is set to 'dhcp'. A static IPv4 address is required for the ANTA connection."
            raise AristaAvdInvalidInputsError(msg, host=self.shared_utils.hostname)

        try:
            resolved_ip = str(IPv4Interface(ip_prefix).ip)
        except ValueError as error:
            msg = f"'{context}' is set to '{anta_host}' but '{missing_variable}' is set to '{ip_prefix}', which is not a valid static IPv4 address."
            raise AristaAvdInvalidInputsError(msg, host=self.shared_utils.hostname) from error

        metadata.anta_host = resolved_ip
