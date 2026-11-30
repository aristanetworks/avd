<!--
  ~ Copyright (c) 2026 Arista Networks, Inc.
  ~ Use of this source code is governed by the Apache License 2.0
  ~ that can be found in the LICENSE file.
  -->
=== "Table"

    | Variable | Type | Required | Default | Value Restrictions | Description |
    | -------- | ---- | -------- | ------- | ------------------ | ----------- |
    | [<samp>digital_twin</samp>](## "digital_twin") | Dictionary |  |  |  | PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.<br>Global settings to configure the Digital Twin of the Fabric. |
    | [<samp>&nbsp;&nbsp;environment</samp>](## "digital_twin.environment") | String |  | `act` | Valid Values:<br>- <code>act</code><br>- <code>containerlab</code> | Targeted Digital Twin environment. |
    | [<samp>&nbsp;&nbsp;fabric</samp>](## "digital_twin.fabric") | Dictionary | Required |  |  | Settings for Digital Twin fabric devices. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;act_os_version</samp>](## "digital_twin.fabric.act_os_version") | String |  |  |  | OS version for ACT Digital Twin fabric devices. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;act_username</samp>](## "digital_twin.fabric.act_username") | String |  | `cvpadmin` |  | Username for ACT Digital Twin fabric devices. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;act_password</samp>](## "digital_twin.fabric.act_password") | String |  | `cvp123!` |  | Cleartext password for ACT Digital Twin fabric devices. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;act_internet_access</samp>](## "digital_twin.fabric.act_internet_access") | Boolean |  | `False` |  | Specifies if the ACT Digital Twin device is deployed with direct access to the Internet.<br>This option applies only to the 'cloudeos' and 'veos' node types and will be ignored for all other ACT node types.<br>ACT does not provide direct Internet access to cloudeos or veos devices by default. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;act_ensure_eapi_access</samp>](## "digital_twin.fabric.act_ensure_eapi_access") | Boolean |  | `False` |  | Ensures eAPI remains accessible for automation and testing via ACT.<br>Clients connecting to device eAPI through ACT rely on access in the default VRF. If eAPI is reconfigured for a dedicated management VRF, this primary eAPI connectivity can be unintentionally broken.<br>Set this to `true` to enforce the required EOS configuration, guaranteeing eAPI over HTTPS is always enabled in the default VRF and preserving this connectivity.<br>Any IPv4 ACL applied to eAPI in the default VRF is removed. IPv6 ACLs and eAPI configuration for non-default VRFs are preserved. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;act_ensure_ssh_access</samp>](## "digital_twin.fabric.act_ensure_ssh_access") | Boolean |  | `False` |  | Ensures SSH remains accessible for automation and testing via ACT.<br>Clients connecting to device SSH through ACT rely on access in the default VRF. If SSH is disabled globally or in the default VRF (takes precedence over global setting), this primary SSH connectivity can be unintentionally broken.<br>Set this to `true` to enforce the required EOS configuration, guaranteeing SSH is enabled in the default VRF and preserving this connectivity.<br>Any IPv4 ACL applied to SSH in the default VRF is removed. IPv6 ACLs and SSH configuration for non-default VRFs are preserved. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;serial_number_template</samp>](## "digital_twin.fabric.serial_number_template") | String |  |  | Min Length: 1 | AVD string formatter template for generating the serial number of ACT Digital Twin devices.<br>When set, the rendered value is written into the device metadata and provided as the serial number in the ACT topology.<br>Can be overridden per device with `digital_twin.serial_number` at node level.<br>Supported template variables: `serial_number` (production serial number), `system_mac_address` (resolved production system MAC address), `hostname`, `device_id`, `fabric_name`.<br>The rendered value should be unique across all devices in the fabric. AVD does not enforce uniqueness automatically.<br>If unset, no serial number is included in the metadata or the ACT topology.<br>Applies only to `veos` and `cloudeos` node types. Ignored for all other ACT node types.<br>Ignored when `digital_twin.environment` is `containerlab`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;system_mac_address_template</samp>](## "digital_twin.fabric.system_mac_address_template") | String |  |  | Min Length: 1 | AVD string formatter template for generating the system MAC address of ACT Digital Twin devices.<br>When set, the rendered value is used throughout the device's EOS configuration (e.g., SNMPv3 engine ID), written into the device metadata, and provided as the system MAC address in the ACT topology.<br>Can be overridden per device with `digital_twin.system_mac_address` at node level.<br>Supported template variables: `serial_number` (production serial number), `system_mac_address` (production system MAC address), `hostname`, `device_id`, `fabric_name`.<br>The rendered value must be a unicast MAC address in `hhhh.hhhh.hhhh`, `hh:hh:hh:hh:hh:hh` or `hhhhhhhhhhhh` format (where `h` is a hexadecimal digit). The all-zero address is reserved and not accepted by EOS.<br>Regardless of the input format, the MAC address is normalized to `hh:hh:hh:hh:hh:hh` format.<br>The rendered value should be unique across all devices in the fabric. AVD does not enforce uniqueness automatically.<br>If unset, no system MAC address is included in the metadata or the ACT topology, and the production `system_mac_address` is used for EOS configuration.<br>Applies only to `veos` and `cloudeos` node types. Ignored for all other ACT node types.<br>Ignored when `digital_twin.environment` is `containerlab`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;ztp</samp>](## "digital_twin.fabric.ztp") | Boolean |  | `False` |  | Enable ZTP (Zero Touch Provisioning) mode for all Digital Twin devices.<br>Can be overridden by `digital_twin.ztp` at node level.<br>Supported Digital Twin environments:<br>- `act`: Applies only to `veos` and `cloudeos` node types. Ignored for all other node types. |
    | [<samp>&nbsp;&nbsp;use_default_interfaces_of_digital_twin_platform</samp>](## "digital_twin.use_default_interfaces_of_digital_twin_platform") | Boolean |  | `False` |  | In Digital Twin mode, AVD can either use the default interfaces of the original or the digital twin platform (as set in `platform_settings.[].digital_twin.platform`). |
    | [<samp>&nbsp;&nbsp;act_custom_configuration</samp>](## "digital_twin.act_custom_configuration") | Dictionary |  |  |  | Custom configuration that will be deep-merged into the AVD-produced ACT topology file.<br>Define this configuration at the fabric group level and keep its resolved value consistent across all fabric devices.<br>AVD reads this configuration from the validated inputs of the host running the fabric documentation task.<br>Host or subgroup overrides of `digital_twin` must preserve `act_custom_configuration`.<br>Custom settings override native ACT settings, preserving other settings and allowing additional keys. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;settings</samp>](## "digital_twin.act_custom_configuration.settings") | Dictionary |  |  |  | General ACT settings. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;legacy_eos_versioning</samp>](## "digital_twin.act_custom_configuration.settings.legacy_eos_versioning") | Boolean |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;veos</samp>](## "digital_twin.act_custom_configuration.veos") | Dictionary |  |  |  | Common settings for all nodes of `veos` type. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;username</samp>](## "digital_twin.act_custom_configuration.veos.username") | String | Required |  | Min Length: 1<br>Pattern: `(?!root$).+` | Username of the user created at deployment time on all `veos` nodes. Can not be set to `root`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;password</samp>](## "digital_twin.act_custom_configuration.veos.password") | String | Required |  | Min Length: 1 | Password of the user created at deployment time on all `veos` nodes. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;version</samp>](## "digital_twin.act_custom_configuration.veos.version") | String |  |  | Min Length: 1 | EOS version. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;switchport_default_mode_routed</samp>](## "digital_twin.act_custom_configuration.veos.switchport_default_mode_routed") | Boolean |  |  |  | Set `switchport default mode` for all ports to `routed` by default.<br>Defaults to "False" on ACT. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;internet_access</samp>](## "digital_twin.act_custom_configuration.veos.internet_access") | Boolean |  |  |  | Deploy all `veos` nodes with direct access to the Internet via an internal `cloud` network interface.<br>Enabling internet access reserves the IP address range 100.127.255.252/30 for internal usage.<br>Defaults to "False" on ACT. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;cloudeos</samp>](## "digital_twin.act_custom_configuration.cloudeos") | Dictionary |  |  |  | Common settings for nodes of `cloudeos` type. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;username</samp>](## "digital_twin.act_custom_configuration.cloudeos.username") | String | Required |  | Min Length: 1<br>Pattern: `(?!root$).+` | Username of the user created at deployment time on all `cloudeos` nodes. Can not be set to `root`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;password</samp>](## "digital_twin.act_custom_configuration.cloudeos.password") | String | Required |  | Min Length: 1 | Password of the user created at deployment time on all `cloudeos` nodes. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;version</samp>](## "digital_twin.act_custom_configuration.cloudeos.version") | String |  |  | Min Length: 1 | EOS version. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;internet_access</samp>](## "digital_twin.act_custom_configuration.cloudeos.internet_access") | Boolean |  |  |  | Deploy all `cloudeos` nodes with direct access to the Internet via an internal `cloud` network interface.<br>Enabling internet access reserves the IP address range 100.127.255.252/30 for internal usage.<br>Defaults to "False" on ACT. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;cvp</samp>](## "digital_twin.act_custom_configuration.cvp") | Dictionary |  |  |  | Common settings for all nodes of `cvp` type. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;username</samp>](## "digital_twin.act_custom_configuration.cvp.username") | String | Required |  | Min Length: 1<br>Pattern: `(?!cvpadmin$).+` | Username of the user created at deployment time on all `cvp` nodes. Can not be set to `cvpadmin`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;password</samp>](## "digital_twin.act_custom_configuration.cvp.password") | String | Required |  | Min Length: 1 | Password of the user created at deployment time on all `cvp` nodes. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;version</samp>](## "digital_twin.act_custom_configuration.cvp.version") | String |  |  | Min Length: 1 | CVP version. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;instance</samp>](## "digital_twin.act_custom_configuration.cvp.instance") | String |  |  | Valid Values:<br>- <code>singlenode</code> | CVP deployment mode.<br>Defaults to "singlenode" on ACT. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;generic</samp>](## "digital_twin.act_custom_configuration.generic") | Dictionary |  |  |  | Common settings for all nodes of `generic` (Linux) type. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;username</samp>](## "digital_twin.act_custom_configuration.generic.username") | String | Required |  | Min Length: 1<br>Pattern: `(?!root$).+` | Username of the user created at deployment time on all `generic` nodes. Can not be set to `root`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;password</samp>](## "digital_twin.act_custom_configuration.generic.password") | String | Required |  | Min Length: 1 | Password of the user created at deployment time on all `generic` nodes. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;version</samp>](## "digital_twin.act_custom_configuration.generic.version") | String |  |  | Min Length: 1 | Release version. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;third_party</samp>](## "digital_twin.act_custom_configuration.third_party") | Dictionary |  |  |  | Common settings for all nodes of `third-party` type. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;username</samp>](## "digital_twin.act_custom_configuration.third_party.username") | String | Required |  | Min Length: 1<br>Pattern: `(?!root$).+` | Username of the user created at deployment time on all `third-party` nodes. Can not be set to `root`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;password</samp>](## "digital_twin.act_custom_configuration.third_party.password") | String | Required |  | Min Length: 1 | Password of the user created at deployment time on all `third-party` nodes. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;version</samp>](## "digital_twin.act_custom_configuration.third_party.version") | String |  |  | Min Length: 1 | Release version. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;tools_server</samp>](## "digital_twin.act_custom_configuration.tools_server") | Dictionary |  |  |  | Common settings for all nodes of `tools-server` type. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;username</samp>](## "digital_twin.act_custom_configuration.tools_server.username") | String | Required |  | Min Length: 1<br>Pattern: `(?!root$).+` | Username of the user created at deployment time on all `tools-server` nodes. Can not be set to `root`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;password</samp>](## "digital_twin.act_custom_configuration.tools_server.password") | String | Required |  | Min Length: 1 | Password of the user created at deployment time on all `tools-server` nodes. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;version</samp>](## "digital_twin.act_custom_configuration.tools_server.version") | String |  |  | Min Length: 1 | Release version. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;dmf</samp>](## "digital_twin.act_custom_configuration.dmf") | Dictionary |  |  |  | Common settings for all nodes of `dmf` type. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;password</samp>](## "digital_twin.act_custom_configuration.dmf.password") | String | Required |  | Min Length: 1 | Password of the `admin` user created at deployment time on all DMF controller nodes. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;version</samp>](## "digital_twin.act_custom_configuration.dmf.version") | String |  |  | Min Length: 1 | DMF release version. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;nodes</samp>](## "digital_twin.act_custom_configuration.nodes") | Dictionary |  |  |  | Individual definitions of the ACT nodes. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;veos</samp>](## "digital_twin.act_custom_configuration.nodes.veos") | List, items: Dictionary |  |  | Min Length: 1 |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;-&nbsp;name</samp>](## "digital_twin.act_custom_configuration.nodes.veos.[].name") | String | Required, Unique |  | Min Length: 1 | Name of the node. Must be unique across all nodes (of all types). |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;device_model</samp>](## "digital_twin.act_custom_configuration.nodes.veos.[].device_model") | String |  |  | Min Length: 1 | Device model (SKU). |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;version</samp>](## "digital_twin.act_custom_configuration.nodes.veos.[].version") | String |  |  | Min Length: 1 | EOS version.<br>Overrides node-type version set by `veos.version`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ip_addr</samp>](## "digital_twin.act_custom_configuration.nodes.veos.[].ip_addr") | String |  |  | Pattern: `((25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)(\/([1-2]?[0-9]|3[0-2]))?` | IPv4 management address to be assigned to the node at deployment time. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;system_mac_address</samp>](## "digital_twin.act_custom_configuration.nodes.veos.[].system_mac_address") | String |  |  | Pattern: `([0-9A-Fa-f]{2}[:]){5}[0-9A-Fa-f]{2}|([0-9A-Fa-f]{2}[-]){5}[0-9A-Fa-f]{2}` | Node's system MAC address (defaults on ACT to a randomly generated value).<br>Must be defined as Colon-hexadecimal notation (e.g. ab:cd:ef:12:34:56). |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;serial_number</samp>](## "digital_twin.act_custom_configuration.nodes.veos.[].serial_number") | String |  |  | Min Length: 1<br>Max Length: 32 | Node's serial number (defaults on ACT to a randomly generated value). |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ztp</samp>](## "digital_twin.act_custom_configuration.nodes.veos.[].ztp") | Boolean |  |  |  | Deploy node in ZTP mode. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;internet_access</samp>](## "digital_twin.act_custom_configuration.nodes.veos.[].internet_access") | Boolean |  |  |  | Grant direct access to the Internet via an internal `cloud` network interface.<br>Overrides node-type version set by `veos.internet_access`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ports</samp>](## "digital_twin.act_custom_configuration.nodes.veos.[].ports") | List, items: String |  |  | Min Length: 1 | List of interfaces/ports, or interface ranges, defined for the veos node. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;-&nbsp;&lt;str&gt;</samp>](## "digital_twin.act_custom_configuration.nodes.veos.[].ports.[]") | String |  |  | Min Length: 1 |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;instance_type</samp>](## "digital_twin.act_custom_configuration.nodes.veos.[].instance_type") | String |  |  | Valid Values:<br>- <code>medium</code><br>- <code>large</code><br>- <code>xlarge</code> | Instance size of the node. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;cloudeos</samp>](## "digital_twin.act_custom_configuration.nodes.cloudeos") | List, items: Dictionary |  |  | Min Length: 1 |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;-&nbsp;name</samp>](## "digital_twin.act_custom_configuration.nodes.cloudeos.[].name") | String | Required, Unique |  | Min Length: 1 | Name of the node. Must be unique across all nodes (of all types). |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;device_model</samp>](## "digital_twin.act_custom_configuration.nodes.cloudeos.[].device_model") | String |  |  | Min Length: 1 | Device model (SKU). |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;version</samp>](## "digital_twin.act_custom_configuration.nodes.cloudeos.[].version") | String |  |  | Min Length: 1 | EOS version.<br>Overrides node-type version set by `cloudeos.version`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ip_addr</samp>](## "digital_twin.act_custom_configuration.nodes.cloudeos.[].ip_addr") | String |  |  | Pattern: `((25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)(\/([1-2]?[0-9]|3[0-2]))?` | IPv4 management address to be assigned to the node at deployment time. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;system_mac_address</samp>](## "digital_twin.act_custom_configuration.nodes.cloudeos.[].system_mac_address") | String |  |  | Pattern: `([0-9A-Fa-f]{2}[:]){5}[0-9A-Fa-f]{2}|([0-9A-Fa-f]{2}[-]){5}[0-9A-Fa-f]{2}` | Node's system MAC address (defaults on ACT to a randomly generated value).<br>Must be defined as Colon-hexadecimal notation (e.g. ab:cd:ef:12:34:56). |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;serial_number</samp>](## "digital_twin.act_custom_configuration.nodes.cloudeos.[].serial_number") | String |  |  | Min Length: 1<br>Max Length: 32 | Node's serial number (defaults on ACT to a randomly generated value). |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ztp</samp>](## "digital_twin.act_custom_configuration.nodes.cloudeos.[].ztp") | Boolean |  |  |  | Deploy node in ZTP mode. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ztx_mode</samp>](## "digital_twin.act_custom_configuration.nodes.cloudeos.[].ztx_mode") | Boolean |  |  |  | Enable ZTX commands on cloudeos node. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;internet_access</samp>](## "digital_twin.act_custom_configuration.nodes.cloudeos.[].internet_access") | Boolean |  |  |  | Grant direct access to the Internet via an internal `cloud` network interface.<br>Overrides node-type version set by `cloudeos.internet_access`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;instance_type</samp>](## "digital_twin.act_custom_configuration.nodes.cloudeos.[].instance_type") | String |  |  | Valid Values:<br>- <code>medium</code><br>- <code>large</code><br>- <code>xlarge</code> | Instance size of the node. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;cvp</samp>](## "digital_twin.act_custom_configuration.nodes.cvp") | List, items: Dictionary |  |  | Min Length: 1 |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;-&nbsp;name</samp>](## "digital_twin.act_custom_configuration.nodes.cvp.[].name") | String | Required, Unique |  | Min Length: 1 | Name of the node. Must be unique across all nodes (of all types). |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;version</samp>](## "digital_twin.act_custom_configuration.nodes.cvp.[].version") | String |  |  | Min Length: 1 | EOS version.<br>Overrides node-type version set by `cvp.version`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ip_addr</samp>](## "digital_twin.act_custom_configuration.nodes.cvp.[].ip_addr") | String |  |  | Pattern: `((25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)(\/([1-2]?[0-9]|3[0-2]))?` | IPv4 management address to be assigned to the node at deployment time. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ztp_dhcp</samp>](## "digital_twin.act_custom_configuration.nodes.cvp.[].ztp_dhcp") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "digital_twin.act_custom_configuration.nodes.cvp.[].ztp_dhcp.enabled") | Boolean |  |  |  | Configure CVP as the DHCP server for automatic onboarding of switches in ZTP mode. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;auto_configuration</samp>](## "digital_twin.act_custom_configuration.nodes.cvp.[].auto_configuration") | Boolean |  |  |  | Autoconfigure CVP during the initial provisioning. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;onboard_device</samp>](## "digital_twin.act_custom_configuration.nodes.cvp.[].onboard_device") | Boolean |  |  |  | Onboard veos devices to the CVP during the initial provisioning.<br>Defaults to `True` on ACT. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ntp_ip</samp>](## "digital_twin.act_custom_configuration.nodes.cvp.[].ntp_ip") | String |  |  |  | QFDN of the NTP server used by CVP. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;firstname</samp>](## "digital_twin.act_custom_configuration.nodes.cvp.[].firstname") | String |  |  |  | First name of user created for login account in CVP.<br>Defaults to `Act` on ACT. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;lastname</samp>](## "digital_twin.act_custom_configuration.nodes.cvp.[].lastname") | String |  |  |  | Last name of user created for login account in CVP.<br>Defaults to `AutoConfig` on ACT. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;email</samp>](## "digital_twin.act_custom_configuration.nodes.cvp.[].email") | String |  |  |  | Email address of user created for login account in CVP.<br>Defaults to 'auto_config_act@arista.com' on ACT. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;instance_type</samp>](## "digital_twin.act_custom_configuration.nodes.cvp.[].instance_type") | String |  |  | Valid Values:<br>- <code>medium</code><br>- <code>large</code><br>- <code>xlarge</code> | Instance size of the node. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;generic</samp>](## "digital_twin.act_custom_configuration.nodes.generic") | List, items: Dictionary |  |  | Min Length: 1 |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;-&nbsp;name</samp>](## "digital_twin.act_custom_configuration.nodes.generic.[].name") | String | Required, Unique |  | Min Length: 1 | Name of the node. Must be unique across all nodes (of all types). |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;version</samp>](## "digital_twin.act_custom_configuration.nodes.generic.[].version") | String |  |  | Min Length: 1 | Release version.<br>Overrides node-type version set by `generic.version`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ip_addr</samp>](## "digital_twin.act_custom_configuration.nodes.generic.[].ip_addr") | String | Required |  | Pattern: `((25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)(\/([1-2]?[0-9]|3[0-2]))?` | IPv4 management address to be assigned to the node at deployment time. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;instance_type</samp>](## "digital_twin.act_custom_configuration.nodes.generic.[].instance_type") | String |  |  | Valid Values:<br>- <code>medium</code><br>- <code>large</code><br>- <code>xlarge</code> | Instance size of the node. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;third_party</samp>](## "digital_twin.act_custom_configuration.nodes.third_party") | List, items: Dictionary |  |  | Min Length: 1 |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;-&nbsp;name</samp>](## "digital_twin.act_custom_configuration.nodes.third_party.[].name") | String | Required, Unique |  | Min Length: 1 | Name of the node. Must be unique across all nodes (of all types). |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;version</samp>](## "digital_twin.act_custom_configuration.nodes.third_party.[].version") | String |  |  | Min Length: 1 | Release version.<br>Overrides node-type version set by `third-party.version`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ip_addr</samp>](## "digital_twin.act_custom_configuration.nodes.third_party.[].ip_addr") | String | Required |  | Pattern: `((25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)(\/([1-2]?[0-9]|3[0-2]))?` | IPv4 management address to be assigned to the node at deployment time. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;instance_type</samp>](## "digital_twin.act_custom_configuration.nodes.third_party.[].instance_type") | String |  |  | Valid Values:<br>- <code>medium</code><br>- <code>large</code><br>- <code>xlarge</code> | Instance size of the node. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;tools_server</samp>](## "digital_twin.act_custom_configuration.nodes.tools_server") | List, items: Dictionary |  |  | Min Length: 1 |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;-&nbsp;name</samp>](## "digital_twin.act_custom_configuration.nodes.tools_server.[].name") | String | Required, Unique |  | Min Length: 1 | Name of the node. Must be unique across all nodes (of all types). |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;version</samp>](## "digital_twin.act_custom_configuration.nodes.tools_server.[].version") | String |  |  | Min Length: 1 | Release version.<br>Overrides node-type version set by `tools-server.version`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ip_addr</samp>](## "digital_twin.act_custom_configuration.nodes.tools_server.[].ip_addr") | String | Required |  | Pattern: `((25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)(\/([1-2]?[0-9]|3[0-2]))?` | IPv4 management address to be assigned to the node at deployment time. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;instance_type</samp>](## "digital_twin.act_custom_configuration.nodes.tools_server.[].instance_type") | String |  |  | Valid Values:<br>- <code>medium</code><br>- <code>large</code><br>- <code>xlarge</code> | Instance size of the node. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;dmf</samp>](## "digital_twin.act_custom_configuration.nodes.dmf") | List, items: Dictionary |  |  | Min Length: 1 |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;-&nbsp;name</samp>](## "digital_twin.act_custom_configuration.nodes.dmf.[].name") | String | Required, Unique |  | Min Length: 1 | Name of the node. Must be unique across all nodes (of all types). |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;version</samp>](## "digital_twin.act_custom_configuration.nodes.dmf.[].version") | String |  |  | Min Length: 1 | Release version.<br>Overrides node-type version set by `dmf.version`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ip_addr</samp>](## "digital_twin.act_custom_configuration.nodes.dmf.[].ip_addr") | String | Required |  | Pattern: `((25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)(\/([1-2]?[0-9]|3[0-2]))?` | IPv4 management address to be assigned to the node at deployment time. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;fabric</samp>](## "digital_twin.act_custom_configuration.nodes.dmf.[].fabric") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;core</samp>](## "digital_twin.act_custom_configuration.nodes.dmf.[].fabric.core") | String | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;filter</samp>](## "digital_twin.act_custom_configuration.nodes.dmf.[].fabric.filter") | String | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;delivery</samp>](## "digital_twin.act_custom_configuration.nodes.dmf.[].fabric.delivery") | String | Required |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;cluster</samp>](## "digital_twin.act_custom_configuration.nodes.dmf.[].cluster") | String |  |  | Pattern: `[a-zA-Z][-.0-9a-zA-Z_]*` |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;links</samp>](## "digital_twin.act_custom_configuration.links") | List, items: Dictionary |  |  | Min Length: 1 | Inter-node links. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;-&nbsp;connection</samp>](## "digital_twin.act_custom_configuration.links.[].connection") | List, items: String | Required |  | Min Length: 2<br>Max Length: 2 |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;-&nbsp;&lt;str&gt;</samp>](## "digital_twin.act_custom_configuration.links.[].connection.[]") | String |  |  | Min Length: 1 |  |

=== "YAML"

    ```yaml
    # PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.
    # Global settings to configure the Digital Twin of the Fabric.
    digital_twin:

      # Targeted Digital Twin environment.
      environment: <str; "act" | "containerlab"; default="act">

      # Settings for Digital Twin fabric devices.
      fabric: # required

        # OS version for ACT Digital Twin fabric devices.
        act_os_version: <str>

        # Username for ACT Digital Twin fabric devices.
        act_username: <str; default="cvpadmin">

        # Cleartext password for ACT Digital Twin fabric devices.
        act_password: <str; default="cvp123!">

        # Specifies if the ACT Digital Twin device is deployed with direct access to the Internet.
        # This option applies only to the 'cloudeos' and 'veos' node types and will be ignored for all other ACT node types.
        # ACT does not provide direct Internet access to cloudeos or veos devices by default.
        act_internet_access: <bool; default=False>

        # Ensures eAPI remains accessible for automation and testing via ACT.
        # Clients connecting to device eAPI through ACT rely on access in the default VRF. If eAPI is reconfigured for a dedicated management VRF, this primary eAPI connectivity can be unintentionally broken.
        # Set this to `true` to enforce the required EOS configuration, guaranteeing eAPI over HTTPS is always enabled in the default VRF and preserving this connectivity.
        # Any IPv4 ACL applied to eAPI in the default VRF is removed. IPv6 ACLs and eAPI configuration for non-default VRFs are preserved.
        act_ensure_eapi_access: <bool; default=False>

        # Ensures SSH remains accessible for automation and testing via ACT.
        # Clients connecting to device SSH through ACT rely on access in the default VRF. If SSH is disabled globally or in the default VRF (takes precedence over global setting), this primary SSH connectivity can be unintentionally broken.
        # Set this to `true` to enforce the required EOS configuration, guaranteeing SSH is enabled in the default VRF and preserving this connectivity.
        # Any IPv4 ACL applied to SSH in the default VRF is removed. IPv6 ACLs and SSH configuration for non-default VRFs are preserved.
        act_ensure_ssh_access: <bool; default=False>

        # AVD string formatter template for generating the serial number of ACT Digital Twin devices.
        # When set, the rendered value is written into the device metadata and provided as the serial number in the ACT topology.
        # Can be overridden per device with `digital_twin.serial_number` at node level.
        # Supported template variables: `serial_number` (production serial number), `system_mac_address` (resolved production system MAC address), `hostname`, `device_id`, `fabric_name`.
        # The rendered value should be unique across all devices in the fabric. AVD does not enforce uniqueness automatically.
        # If unset, no serial number is included in the metadata or the ACT topology.
        # Applies only to `veos` and `cloudeos` node types. Ignored for all other ACT node types.
        # Ignored when `digital_twin.environment` is `containerlab`.
        serial_number_template: <str; length >=1>

        # AVD string formatter template for generating the system MAC address of ACT Digital Twin devices.
        # When set, the rendered value is used throughout the device's EOS configuration (e.g., SNMPv3 engine ID), written into the device metadata, and provided as the system MAC address in the ACT topology.
        # Can be overridden per device with `digital_twin.system_mac_address` at node level.
        # Supported template variables: `serial_number` (production serial number), `system_mac_address` (production system MAC address), `hostname`, `device_id`, `fabric_name`.
        # The rendered value must be a unicast MAC address in `hhhh.hhhh.hhhh`, `hh:hh:hh:hh:hh:hh` or `hhhhhhhhhhhh` format (where `h` is a hexadecimal digit). The all-zero address is reserved and not accepted by EOS.
        # Regardless of the input format, the MAC address is normalized to `hh:hh:hh:hh:hh:hh` format.
        # The rendered value should be unique across all devices in the fabric. AVD does not enforce uniqueness automatically.
        # If unset, no system MAC address is included in the metadata or the ACT topology, and the production `system_mac_address` is used for EOS configuration.
        # Applies only to `veos` and `cloudeos` node types. Ignored for all other ACT node types.
        # Ignored when `digital_twin.environment` is `containerlab`.
        system_mac_address_template: <str; length >=1>

        # Enable ZTP (Zero Touch Provisioning) mode for all Digital Twin devices.
        # Can be overridden by `digital_twin.ztp` at node level.
        # Supported Digital Twin environments:
        # - `act`: Applies only to `veos` and `cloudeos` node types. Ignored for all other node types.
        ztp: <bool; default=False>

      # In Digital Twin mode, AVD can either use the default interfaces of the original or the digital twin platform (as set in `platform_settings.[].digital_twin.platform`).
      use_default_interfaces_of_digital_twin_platform: <bool; default=False>

      # Custom configuration that will be deep-merged into the AVD-produced ACT topology file.
      # Define this configuration at the fabric group level and keep its resolved value consistent across all fabric devices.
      # AVD reads this configuration from the validated inputs of the host running the fabric documentation task.
      # Host or subgroup overrides of `digital_twin` must preserve `act_custom_configuration`.
      # Custom settings override native ACT settings, preserving other settings and allowing additional keys.
      act_custom_configuration:

        # General ACT settings.
        settings:
          legacy_eos_versioning: <bool>

        # Common settings for all nodes of `veos` type.
        veos:

          # Username of the user created at deployment time on all `veos` nodes. Can not be set to `root`.
          username: <str; length >=1; required>

          # Password of the user created at deployment time on all `veos` nodes.
          password: <str; length >=1; required>

          # EOS version.
          version: <str; length >=1>

          # Set `switchport default mode` for all ports to `routed` by default.
          # Defaults to "False" on ACT.
          switchport_default_mode_routed: <bool>

          # Deploy all `veos` nodes with direct access to the Internet via an internal `cloud` network interface.
          # Enabling internet access reserves the IP address range 100.127.255.252/30 for internal usage.
          # Defaults to "False" on ACT.
          internet_access: <bool>

        # Common settings for nodes of `cloudeos` type.
        cloudeos:

          # Username of the user created at deployment time on all `cloudeos` nodes. Can not be set to `root`.
          username: <str; length >=1; required>

          # Password of the user created at deployment time on all `cloudeos` nodes.
          password: <str; length >=1; required>

          # EOS version.
          version: <str; length >=1>

          # Deploy all `cloudeos` nodes with direct access to the Internet via an internal `cloud` network interface.
          # Enabling internet access reserves the IP address range 100.127.255.252/30 for internal usage.
          # Defaults to "False" on ACT.
          internet_access: <bool>

        # Common settings for all nodes of `cvp` type.
        cvp:

          # Username of the user created at deployment time on all `cvp` nodes. Can not be set to `cvpadmin`.
          username: <str; length >=1; required>

          # Password of the user created at deployment time on all `cvp` nodes.
          password: <str; length >=1; required>

          # CVP version.
          version: <str; length >=1>

          # CVP deployment mode.
          # Defaults to "singlenode" on ACT.
          instance: <str; "singlenode">

        # Common settings for all nodes of `generic` (Linux) type.
        generic:

          # Username of the user created at deployment time on all `generic` nodes. Can not be set to `root`.
          username: <str; length >=1; required>

          # Password of the user created at deployment time on all `generic` nodes.
          password: <str; length >=1; required>

          # Release version.
          version: <str; length >=1>

        # Common settings for all nodes of `third-party` type.
        third_party:

          # Username of the user created at deployment time on all `third-party` nodes. Can not be set to `root`.
          username: <str; length >=1; required>

          # Password of the user created at deployment time on all `third-party` nodes.
          password: <str; length >=1; required>

          # Release version.
          version: <str; length >=1>

        # Common settings for all nodes of `tools-server` type.
        tools_server:

          # Username of the user created at deployment time on all `tools-server` nodes. Can not be set to `root`.
          username: <str; length >=1; required>

          # Password of the user created at deployment time on all `tools-server` nodes.
          password: <str; length >=1; required>

          # Release version.
          version: <str; length >=1>

        # Common settings for all nodes of `dmf` type.
        dmf:

          # Password of the `admin` user created at deployment time on all DMF controller nodes.
          password: <str; length >=1; required>

          # DMF release version.
          version: <str; length >=1>

        # Individual definitions of the ACT nodes.
        nodes:
          veos: # >=1 items

              # Name of the node. Must be unique across all nodes (of all types).
            - name: <str; length >=1; required; unique>

              # Device model (SKU).
              device_model: <str; length >=1>

              # EOS version.
              # Overrides node-type version set by `veos.version`.
              version: <str; length >=1>

              # IPv4 management address to be assigned to the node at deployment time.
              ip_addr: <str>

              # Node's system MAC address (defaults on ACT to a randomly generated value).
              # Must be defined as Colon-hexadecimal notation (e.g. ab:cd:ef:12:34:56).
              system_mac_address: <str>

              # Node's serial number (defaults on ACT to a randomly generated value).
              serial_number: <str; length 1-32>

              # Deploy node in ZTP mode.
              ztp: <bool>

              # Grant direct access to the Internet via an internal `cloud` network interface.
              # Overrides node-type version set by `veos.internet_access`.
              internet_access: <bool>

              # List of interfaces/ports, or interface ranges, defined for the veos node.
              ports: # >=1 items
                - <str; length >=1>

              # Instance size of the node.
              instance_type: <str; "medium" | "large" | "xlarge">
          cloudeos: # >=1 items

              # Name of the node. Must be unique across all nodes (of all types).
            - name: <str; length >=1; required; unique>

              # Device model (SKU).
              device_model: <str; length >=1>

              # EOS version.
              # Overrides node-type version set by `cloudeos.version`.
              version: <str; length >=1>

              # IPv4 management address to be assigned to the node at deployment time.
              ip_addr: <str>

              # Node's system MAC address (defaults on ACT to a randomly generated value).
              # Must be defined as Colon-hexadecimal notation (e.g. ab:cd:ef:12:34:56).
              system_mac_address: <str>

              # Node's serial number (defaults on ACT to a randomly generated value).
              serial_number: <str; length 1-32>

              # Deploy node in ZTP mode.
              ztp: <bool>

              # Enable ZTX commands on cloudeos node.
              ztx_mode: <bool>

              # Grant direct access to the Internet via an internal `cloud` network interface.
              # Overrides node-type version set by `cloudeos.internet_access`.
              internet_access: <bool>

              # Instance size of the node.
              instance_type: <str; "medium" | "large" | "xlarge">
          cvp: # >=1 items

              # Name of the node. Must be unique across all nodes (of all types).
            - name: <str; length >=1; required; unique>

              # EOS version.
              # Overrides node-type version set by `cvp.version`.
              version: <str; length >=1>

              # IPv4 management address to be assigned to the node at deployment time.
              ip_addr: <str>
              ztp_dhcp:

                # Configure CVP as the DHCP server for automatic onboarding of switches in ZTP mode.
                enabled: <bool>

              # Autoconfigure CVP during the initial provisioning.
              auto_configuration: <bool>

              # Onboard veos devices to the CVP during the initial provisioning.
              # Defaults to `True` on ACT.
              onboard_device: <bool>

              # QFDN of the NTP server used by CVP.
              ntp_ip: <str>

              # First name of user created for login account in CVP.
              # Defaults to `Act` on ACT.
              firstname: <str>

              # Last name of user created for login account in CVP.
              # Defaults to `AutoConfig` on ACT.
              lastname: <str>

              # Email address of user created for login account in CVP.
              # Defaults to 'auto_config_act@arista.com' on ACT.
              email: <str>

              # Instance size of the node.
              instance_type: <str; "medium" | "large" | "xlarge">
          generic: # >=1 items

              # Name of the node. Must be unique across all nodes (of all types).
            - name: <str; length >=1; required; unique>

              # Release version.
              # Overrides node-type version set by `generic.version`.
              version: <str; length >=1>

              # IPv4 management address to be assigned to the node at deployment time.
              ip_addr: <str; required>

              # Instance size of the node.
              instance_type: <str; "medium" | "large" | "xlarge">
          third_party: # >=1 items

              # Name of the node. Must be unique across all nodes (of all types).
            - name: <str; length >=1; required; unique>

              # Release version.
              # Overrides node-type version set by `third-party.version`.
              version: <str; length >=1>

              # IPv4 management address to be assigned to the node at deployment time.
              ip_addr: <str; required>

              # Instance size of the node.
              instance_type: <str; "medium" | "large" | "xlarge">
          tools_server: # >=1 items

              # Name of the node. Must be unique across all nodes (of all types).
            - name: <str; length >=1; required; unique>

              # Release version.
              # Overrides node-type version set by `tools-server.version`.
              version: <str; length >=1>

              # IPv4 management address to be assigned to the node at deployment time.
              ip_addr: <str; required>

              # Instance size of the node.
              instance_type: <str; "medium" | "large" | "xlarge">
          dmf: # >=1 items

              # Name of the node. Must be unique across all nodes (of all types).
            - name: <str; length >=1; required; unique>

              # Release version.
              # Overrides node-type version set by `dmf.version`.
              version: <str; length >=1>

              # IPv4 management address to be assigned to the node at deployment time.
              ip_addr: <str; required>
              fabric:
                core: <str; required>
                filter: <str; required>
                delivery: <str; required>
              cluster: <str>

        # Inter-node links.
        links: # >=1 items
          - connection: # 2-2 items; required
              - <str; length >=1>
    ```
