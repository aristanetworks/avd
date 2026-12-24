# Copyright (c) 2023-2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

import warnings
from hashlib import sha1
from typing import TYPE_CHECKING, Protocol

from pyavd_utils.passwords import simple_7_encrypt

from pyavd._eos_cli_config_gen.schema import EosCliConfigGen
from pyavd._eos_designs.structured_config.structured_config_generator import structured_config_contributor
from pyavd._errors import AristaAvdFutureBehaviorWarning, AristaAvdHostDuplicateDataError, AristaAvdInvalidInputsError
from pyavd._utils.default import default
from pyavd._utils.format_string import AvdStringFormatter
from pyavd._utils.strip_empties import strip_null_from_data
from pyavd.j2filters import natural_sort, snmp_hash

if TYPE_CHECKING:
    from pyavd._eos_designs.schema import EosDesigns

    from . import AvdStructuredConfigBaseProtocol


class SnmpServerMixin(Protocol):
    """
    Mixin Class used to generate structured config for one key.

    Class should only be used as Mixin to a AvdStructuredConfig class.
    """

    @structured_config_contributor
    def snmp_server(self: AvdStructuredConfigBaseProtocol) -> None:
        """
        snmp_server set based on snmp_settings data-model, using various snmp_settings information.

        if snmp_settings.compute_local_engineid is True we will use sha1 to create a
        unique local_engine_id value based on hostname and mgmt_ip facts.

        If user.version is set to 'v3', compute_local_engineid and compute_v3_user_localized_key are set to 'True'
        we will use snmp_hash filter to create an instance of hashlib HASH corresponding to the auth_type
        value based on various snmp_settings.users information.
        """
        snmp_settings = self.inputs.snmp_settings

        if not snmp_settings:
            return

        self.set_snmp_local_engine_id()
        self.set_snmp_location()
        self.set_snmp_users()
        self.set_snmp_vrfs_and_acls()
        self.set_snmp_hosts()

        self.structured_config.snmp_server._update(
            contact=snmp_settings.contact,
            views=snmp_settings.views._cast_as(EosCliConfigGen.SnmpServer.Views),
            groups=snmp_settings.groups._cast_as(EosCliConfigGen.SnmpServer.Groups),
            traps=snmp_settings.traps,
        )
        for community in snmp_settings.communities:
            community_item = EosCliConfigGen.SnmpServer.CommunitiesItem(
                name=community.name,
                access=community.access,
                access_list_ipv6=community.access_list_ipv6._cast_as(EosCliConfigGen.SnmpServer.CommunitiesItem.AccessListIpv6),
                view=community.view,
            )
            if acl_name := community.ipv4_standard_acl:
                community_item.access_list_ipv4.name = acl_name
                self.structured_config_utils._set_ipv4_standard_acl(acl_name)
            # Deprecated key snmp_settings.communities[].access_list_ipv4.name.
            elif acl_name := community.access_list_ipv4.name:
                community_item.access_list_ipv4.name = acl_name
            self.structured_config.snmp_server.communities.append(community_item)

    def _get_snmp_engine_id_ip(self: AvdStructuredConfigBaseProtocol) -> str | None:
        """
        Return the IP address to use for computing the SNMP engine ID.

        This is only used in the case when 'compute_local_engineid_source: rfc3411'.
        """
        local_engineid_ip = self.inputs.snmp_settings.local_engineid_ip
        if self.inputs.snmp_settings.local_engineid_ip == "use_default_mgmt_method_interface":
            match self.inputs.default_mgmt_method:
                case "oob":
                    local_engineid_ip = "use_mgmt_interface"
                case "inband":
                    local_engineid_ip = "use_inband_mgmt_interface"
                case "none" | _:
                    msg = "The key 'snmp_settings.local_engineid_ip' must be set when 'default_mgmt_method' is set to 'none'."
                    raise AristaAvdInvalidInputsError(msg)

        match local_engineid_ip:
            case "use_mgmt_interface":
                has_mgmt_ip = (self.shared_utils.oob_mgmt_ip is not None) or (self.shared_utils.ipv6_mgmt_ip is not None)
                if not has_mgmt_ip:
                    msg = "'snmp_settings.local_engineid_ip' is set to 'use_mgmt_interface' but this node is missing 'mgmt_ip' or 'ipv6_mgmt_ip'."
                    raise AristaAvdInvalidInputsError(msg)
                return default(self.shared_utils.oob_mgmt_ip, self.shared_utils.ipv6_mgmt_ip)
            case "use_inband_mgmt_interface":
                if self.shared_utils.inband_mgmt_interface is None:
                    msg = (
                        "'snmp_settings.local_engineid_ip' is set to 'use_inband_mgmt_interface' but this node is missing configuration for inband management."
                    )
                    raise AristaAvdInvalidInputsError(msg)
                return self.shared_utils.inband_mgmt_ip
            case _:
                return self.inputs.snmp_settings.local_engineid_ip

    def _get_sha1_digest(self: AvdStructuredConfigBaseProtocol, ip: str | None) -> str:
        """
        Returns the sha1 digest of hostname + ip.

        `ip` may be done to support the legacy behavior for inband mgmt IPs. This is done
        so that users can control the upgrade to 6.0.0 without having to re do their SNMP engine IDs.
        """
        # Accepting SonarLint issue: The weak sha1 is not used for encryption. Just to create a unique engine id.
        return sha1(f"{self.shared_utils.hostname}{ip}".encode(), usedforsecurity=False).hexdigest()  # NOSONAR

    def set_snmp_local_engine_id(self: AvdStructuredConfigBaseProtocol) -> None:
        """Set SNMP local engine ID when 'snmp_settings.compute_local_engineid: true'."""
        if not self.inputs.snmp_settings.compute_local_engineid:
            return

        match self.inputs.snmp_settings.compute_local_engineid_source:
            case "rfc3411_type5":
                # prefix with Enterprise Id + 05 to adhere to RCF3411 and RFC5343
                # Arista Enterprise ID = 30065 (7571 in hex)
                # 5th octet = 05 , meaning engine id is based on custom octet
                digest = self._get_sha1_digest(self._get_snmp_engine_id_ip())
                local_engine_id = f"8000757105{digest}"
            case "hostname_and_ip":
                # This is the default value in AVD 5.x.
                # This does not handle well inband mgmt cases as it uses None for the management IP
                # This is kept for legacy purposes.
                local_engine_id = self._get_sha1_digest(self.shared_utils.oob_mgmt_ip)
            case "rfc3411_type3":
                # prefix with Enterprise Id + 05 to adhere to RCF3411 and RFC5343
                # Arista Enterprise ID = 30065 (7571 in hex)
                # 5th octet = 05 , meaning engine id is based on custom octet
                if self.structured_config_utils.system_mac_address is None:
                    msg = "'compute_local_engineid_source: rfc3411_type3' requires 'system_mac_address' to be set."
                    raise AristaAvdInvalidInputsError(msg)
                local_engine_id = f"8000757103{str(self.structured_config_utils.system_mac_address).replace(':', '').lower()}"
            case "system_mac" | _:
                # This is the default value of the engine ID on EOS. Note that is is not RFC3411 compliant.
                if self.structured_config_utils.system_mac_address is None:
                    msg = "'compute_local_engineid_source: system_mac' requires 'system_mac_address' to be set."
                    raise AristaAvdInvalidInputsError(msg)
                local_engine_id = f"f5717f{str(self.structured_config_utils.system_mac_address).replace(':', '').lower()}00"

        self.structured_config.snmp_server.engine_ids.local = local_engine_id

    def set_snmp_location(self: AvdStructuredConfigBaseProtocol) -> None:
        """
        Set location when "snmp_settings.location: true.".

        Use snmp_settings.location_template to generate the location.
        """
        if not self.inputs.snmp_settings.location:
            return

        self.structured_config.snmp_server.location = AvdStringFormatter().format(
            self.inputs.snmp_settings.location_template,
            **strip_null_from_data(
                {
                    "fabric_name": self.shared_utils.fabric_name,
                    "dc_name": self.inputs.dc_name,
                    "pod_name": self.inputs.pod_name,
                    "rack": self.shared_utils.node_config.rack,
                    "hostname": self.shared_utils.hostname,
                }
            ),
        )

    def set_snmp_users(self: AvdStructuredConfigBaseProtocol) -> None:
        """
        Set users if "snmp_settings.users" is set.

        Users will have computed localized keys if configured.
        """
        if not (users := self.inputs.snmp_settings.users):
            # Empty list or None
            return

        engine_ids = self.structured_config.snmp_server.engine_ids
        compute_v3_user_localized_key = engine_ids and engine_ids.local and self.inputs.snmp_settings.compute_v3_user_localized_key
        for user in users:
            version = user.version
            user_dict = EosCliConfigGen.SnmpServer.UsersItem(
                name=user.name,
                group=user.group,
                version=version,
            )
            if version == "v3":
                if compute_v3_user_localized_key:
                    user_dict.localized = engine_ids.local

                if user.auth is not None and user.auth_passphrase is not None:
                    user_dict.auth = user.auth
                    if compute_v3_user_localized_key:
                        local_engine_id: str = engine_ids.local  # type: ignore[assignment]  # non-None guaranteed by compute_v3_user_localized_key check above
                        key_type = user.key_type
                        auth_hash = snmp_hash({"passphrase": user.auth_passphrase, "auth": user.auth, "engine_id": local_engine_id})
                        if key_type == "7":
                            user_dict.auth_key_type = "7"
                            user_dict.auth_key = simple_7_encrypt(auth_hash, 7)
                        else:
                            user_dict.auth_passphrase = auth_hash

                        if user.priv is not None and user.priv_passphrase is not None:
                            user_dict.priv = user.priv
                            priv_hash = snmp_hash({"passphrase": user.priv_passphrase, "auth": user.auth, "priv": user.priv, "engine_id": local_engine_id})
                            if key_type == "7":
                                user_dict.priv_key_type = "7"
                                user_dict.priv_key = simple_7_encrypt(priv_hash, 7)
                            else:
                                user_dict.priv_passphrase = priv_hash
                    else:
                        user_dict.auth_passphrase = user.auth_passphrase
                        if user.priv is not None and user.priv_passphrase is not None:
                            user_dict.priv = user.priv
                            user_dict.priv_passphrase = user.priv_passphrase

            self.structured_config.snmp_server.users.append(user_dict)

    def set_snmp_hosts(self: AvdStructuredConfigBaseProtocol) -> None:
        """
        Set hosts if "snmp_settings.hosts" is set.

        Hosts may have management VRFs dynamically set.
        """
        snmp_hosts = EosCliConfigGen.SnmpServer.Hosts()
        if not (hosts := self.inputs.snmp_settings.hosts):
            return

        source_interfaces_by_vrf: dict[str, str] = {}
        for host in natural_sort(hosts, "host"):
            host: EosDesigns.SnmpSettings.HostsItem
            vrfs = set()
            if vrf := host.vrf:
                host_vrf, source_interface = self.shared_utils.get_vrf_and_source_interface(
                    vrf_input=vrf,
                    vrfs=self.inputs.snmp_settings.vrfs,
                    set_source_interfaces=True,
                    context=f"snmp_settings.hosts[host={host.host}].vrf",
                )
                vrfs.add(host_vrf)

                if source_interface:
                    if self.inputs.avd_design_future.sort_snmp_acls_and_local_interfaces_by_vrf:
                        if host_vrf == "default":
                            configured_source_interface = self.structured_config.snmp_server.local_interface
                        else:
                            configured_source_interface = self.structured_config.snmp_server.vrfs.obtain(host_vrf).local_interface

                        if configured_source_interface and configured_source_interface != source_interface:
                            raise AristaAvdHostDuplicateDataError(
                                context="snmp_settings.hosts",
                                context_item_a=str({"vrf": host_vrf, "source_interface": source_interface}),
                                context_item_b=str({"vrf": host_vrf, "source_interface": configured_source_interface}),
                                host=self.shared_utils.hostname,
                            )

                        if host_vrf == "default":
                            self.structured_config.snmp_server.local_interface = source_interface
                        else:
                            self.structured_config.snmp_server.vrfs.obtain(host_vrf).local_interface = source_interface
                    else:
                        self.structured_config.snmp_server.local_interfaces.append_new(
                            name=source_interface,
                            vrf=host_vrf if host_vrf != "default" else None,
                        )
                        configured_source_interface = source_interfaces_by_vrf.setdefault(host_vrf, source_interface)
                        if configured_source_interface != source_interface:
                            msg = (
                                f"SNMP hosts in VRF '{host_vrf}' resolve to different source interfaces: "
                                f"'{configured_source_interface}' and '{source_interface}'. "
                                f"Set 'snmp_settings.vrfs[name={host_vrf}].source_interface' to use one source interface for this VRF."
                            )
                            warnings.warn(
                                AristaAvdFutureBehaviorWarning(f"Host '{self.shared_utils.hostname}': {msg}", version="7.0.0"),
                                stacklevel=2,
                            )

            if not vrfs:
                # If no VRFs are defined
                vrfs.add("default")

            output_host = host._cast_as(EosCliConfigGen.SnmpServer.HostsItem, ignore_extra_keys=True)

            # Ensure default VRF is added first
            if "default" in vrfs:
                vrfs.remove("default")
                # Add host without VRF field
                add_host = output_host._deepcopy()
                delattr(add_host, "vrf")
                snmp_hosts.append(add_host)

            # Add host with VRF field.
            for vrf in natural_sort(vrfs):
                add_host = output_host._deepcopy()
                add_host.vrf = vrf
                snmp_hosts.append(add_host)

        self.structured_config.snmp_server.hosts = snmp_hosts

    def set_snmp_vrfs_and_acls(self: AvdStructuredConfigBaseProtocol) -> None:
        """
        Set ACLs (ipv4 and ipv6) and a list of dicts for enabling/disabling SNMP for VRFs.

        Requires snmp_settings.vrfs to be set
        """
        vrfs = EosCliConfigGen.SnmpServer.Vrfs()
        sort_snmp_acls_and_local_interfaces_by_vrf = self.inputs.avd_design_future.sort_snmp_acls_and_local_interfaces_by_vrf

        for vrf in self.inputs.snmp_settings.vrfs:
            context = f"snmp_settings.vrfs[name={vrf.name}]"
            self.structured_config_utils._validate_ipv4_acl_exclusion(vrf.ipv4_acl, vrf.ipv4_standard_acl, "ipv4_acl", "ipv4_standard_acl", context)
            if vrf.enable is None:
                continue

            vrf_name = self.shared_utils.get_vrf(vrf.name, context=context)

            ipv4_acl = None
            if vrf.ipv4_acl:
                ipv4_acl = vrf.ipv4_acl
                if self.inputs.avd_design_future.configure_snmp_settings_vrfs_ipv4_acl_from_catalog:
                    acl = self.shared_utils.get_ipv4_acl(name=vrf.ipv4_acl, context=f"{context}.ipv4_acl")
                    self.structured_config_utils._set_ipv4_acl(acl)
                else:
                    self.structured_config_utils._warn_for_future_acl_catalog_error(vrf.ipv4_acl, "ip", f"{context}.ipv4_acl")
            elif vrf.ipv4_standard_acl:
                ipv4_acl = vrf.ipv4_standard_acl
                self.structured_config_utils._set_ipv4_standard_acl(vrf.ipv4_standard_acl)

            if sort_snmp_acls_and_local_interfaces_by_vrf:
                vrf_item = EosCliConfigGen.SnmpServer.VrfsItem(name=vrf_name, enable=vrf.enable)

                if ipv4_acl:
                    if vrf_name == "default":
                        self.structured_config.snmp_server.ipv4_acl = ipv4_acl
                    else:
                        vrf_item.ipv4_acl = ipv4_acl

                if vrf.ipv6_acl:
                    if vrf_name == "default":
                        self.structured_config.snmp_server.ipv6_acl = vrf.ipv6_acl
                    else:
                        vrf_item.ipv6_acl = vrf.ipv6_acl

                vrfs.append(vrf_item)
            else:
                vrfs.append_new(name=vrf_name, enable=vrf.enable)

                if ipv4_acl:
                    self.structured_config.snmp_server.ipv4_acls.append_new(name=ipv4_acl, vrf=vrf_name if vrf_name != "default" else None)

                if vrf.ipv6_acl:
                    self.structured_config.snmp_server.ipv6_acls.append_new(name=vrf.ipv6_acl, vrf=vrf_name if vrf_name != "default" else None)

        self.structured_config.snmp_server.vrfs = vrfs._natural_sorted()
