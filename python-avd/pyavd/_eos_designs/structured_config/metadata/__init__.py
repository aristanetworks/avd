# Copyright (c) 2023-2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

from ipaddress import IPv4Interface
from typing import TYPE_CHECKING, Protocol

from pyavd._eos_designs.schema import EosCliConfigGen
from pyavd._eos_designs.structured_config.structured_config_generator import (
    StructuredConfigGenerator,
    StructuredConfigGeneratorProtocol,
    structured_config_contributor,
)
from pyavd._errors import AristaAvdHostInvalidInputsError
from pyavd._utils.default import default

from .cv_pathfinder import CvPathfinderMixin
from .cv_tags import CvTagsMixin
from .digital_twin import DigitalTwinMixin
from .utils import UtilsMixin

if TYPE_CHECKING:
    from pyavd._eos_designs.schema import EosDesigns


class AvdStructuredConfigMetadataProtocol(CvTagsMixin, CvPathfinderMixin, DigitalTwinMixin, UtilsMixin, StructuredConfigGeneratorProtocol, Protocol):
    """Protocol for the AvdStructuredConfigMetadata Class."""

    @structured_config_contributor
    def metadata(self) -> None:
        self.structured_config.metadata._update(
            platform=self.shared_utils.platform,
            is_deployed=self.inputs.is_deployed,
            system_mac_address=self.structured_config_utils.metadata_system_mac_address,
            rack=self.shared_utils.node_config.rack,
            pod_name=self.inputs.pod_name,
            dc_name=self.inputs.dc_name,
            fabric_name=self.shared_utils.fabric_name,
            serial_number=self.structured_config_utils.metadata_serial_number,
        )
        self._set_cv_tags()
        self._set_cv_pathfinder()
        if self.shared_utils.digital_twin:
            self._set_digital_twin()

        # Logic for validate hardware
        if not self.shared_utils.platform_settings.feature_support.hardware_validation:
            self.structured_config.metadata.validate_hardware.enabled = False
        if not self.shared_utils.node_config.validation_profile:
            return
        resolved_profile = self.get_resolved_validation_profile(self.shared_utils.node_config.validation_profile)
        self._set_anta_host(resolved_profile)
        if self.shared_utils.platform_settings.feature_support.hardware_validation:
            self.structured_config.metadata.validate_hardware = resolved_profile.hardware._cast_as(
                EosCliConfigGen.Metadata.ValidateHardware, ignore_extra_keys=True
            )
        self.structured_config.metadata.validate_no_errors_period = resolved_profile.logging.validate_no_errors_period
        if resolved_profile.exclude_as_extra_fabric_validation_target:
            self.structured_config.metadata.exclude_as_extra_fabric_validation_target = resolved_profile.exclude_as_extra_fabric_validation_target
        if resolved_profile.interfaces.errdisable.only_avd_interfaces:
            self.structured_config.metadata.interfaces.errdisable.only_avd_interfaces = True
        self.structured_config.metadata.bgp = resolved_profile.bgp

    def _set_anta_host(self, validation_profile: EosDesigns.ValidationProfilesItem) -> None:
        """Set the ANTA connection IPv4 address from the selected management address."""
        anta_host = default(validation_profile.anta_host, "use_ansible_host")
        if anta_host == "use_ansible_host":
            return

        context = f"validation_profiles[name={validation_profile.name}].anta_host"
        node_config = self.shared_utils.node_config
        management_method = self.inputs.default_mgmt_method if anta_host == "use_default_mgmt_method_ip" else None
        if anta_host == "use_mgmt_ip" or management_method == "oob":
            if self.shared_utils.is_act_digital_twin and node_config.digital_twin.mgmt_ip is not None:
                ip_prefix = node_config.digital_twin.mgmt_ip
                address_source = "digital_twin.mgmt_ip"
            else:
                ip_prefix = self.shared_utils.oob_mgmt_ip
                address_source = "mgmt_ip"
        elif anta_host == "use_inband_mgmt_ip" or management_method == "inband":
            ip_prefix = self.shared_utils.inband_mgmt_ip
            address_source = "inband_mgmt_ip"
        else:
            msg = (
                f"'{context}' is set to '{anta_host}' but 'default_mgmt_method' is set to 'none'. "
                "Select 'oob' or 'inband' to resolve the ANTA connection address."
            )
            raise AristaAvdHostInvalidInputsError(msg, host=self.shared_utils.hostname)

        if ip_prefix is None:
            msg = f"'{context}' is set to '{anta_host}' but this node is missing '{address_source}'."
            raise AristaAvdHostInvalidInputsError(msg, host=self.shared_utils.hostname)

        if ip_prefix == "dhcp":
            msg = f"'{context}' is set to '{anta_host}' but '{address_source}' is set to 'dhcp'. A static IPv4 address is required for the ANTA connection."
            raise AristaAvdHostInvalidInputsError(msg, host=self.shared_utils.hostname)

        try:
            resolved_ip = str(IPv4Interface(ip_prefix).ip)
        except ValueError as error:
            msg = f"'{context}' is set to '{anta_host}' but '{address_source}' is set to '{ip_prefix}', which is not a valid static IPv4 address."
            raise AristaAvdHostInvalidInputsError(msg, host=self.shared_utils.hostname) from error

        self.structured_config.metadata.anta_host = resolved_ip


class AvdStructuredConfigMetadata(StructuredConfigGenerator, AvdStructuredConfigMetadataProtocol):
    """
    This returns the metadata data structure as per the below example.

    {
        "metadata": {
            "platform": "7050X3",
            "cv_tags": {
                "device_tags": [
                    {"name": "topology_hint_type", "value": <topology_hint_type taken from node_type_keys.[].cvp_tags.topology_hint_type> },
                    {"name: "topology_hint_dc", "value": <taken from the dc_name> },
                    {"name": "topology_hint_fabric", "value": <value copied from fabric_name>},
                    {"name": "topology_hint_pod", "value": <value copied from pod_name>},
                    {"name": "topolgoy_hint_rack", "value": <value copied from rack field if it is defined for the node>},
                    {"name": "<custom_tag_name>", "value": "custom tag value"},
                    {"name": "<custom_tag_name>", "value": "<value extracted from structured_config>"},
                    {"name": "Region", "value": <value copied from cv_pathfinder_region>},
                    {"name": "Zone", "value": <"<region-name>-ZONE" for pathfinder clients>},
                    {"name": "Site", "value": <value copied from cv_pathfinder_site for pathfinder clients>},
                    {"name": "PathfinderSet", "value": <value copied from node group or default "PATHFINDERS" for pathfinder servers>},
                    {"name": "Role", "value": <'pathfinder', 'edge', 'transit region' or 'transit zone'>}
                },
                "interface_tags": [
                    {
                        "interface": "Ethernet1",
                        "tags":[
                            {"name": "peer", "value": "leaf1a"}
                            {"name": "Type", <"lan" or "wan">},
                            {"name": "Carrier", <value copied from wan_carrier if this is a wan interface>},
                            {"name": "Circuit", <value copied from wan_circuit_id if this is a wan interface>}
                        ]
                    }
                ]
            },
            "cv_pathfinder": {<see schema for model>},
            "digital_twin": {<see schema for model>}
        }
    }.
    """
