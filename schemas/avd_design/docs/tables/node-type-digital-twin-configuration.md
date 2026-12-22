<!--
  ~ Copyright (c) 2026 Arista Networks, Inc.
  ~ Use of this source code is governed by the Apache License 2.0
  ~ that can be found in the LICENSE file.
  -->
=== "Table"

    | Variable | Type | Required | Default | Value Restrictions | Description |
    | -------- | ---- | -------- | ------- | ------------------ | ----------- |
    | [<samp>&lt;node_type_keys.key&gt;</samp>](## "<node_type_keys.key>") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;defaults</samp>](## "<node_type_keys.key>.defaults") | Dictionary |  |  |  | Define variables for all nodes of this type. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;digital_twin</samp>](## "<node_type_keys.key>.defaults.digital_twin") | Dictionary |  |  |  | PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.<br>Set the OS version, management IP address, and management gateway for the digital twin of the associated node(s). |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;act_os_version</samp>](## "<node_type_keys.key>.defaults.digital_twin.act_os_version") | String |  |  |  | Desired ACT Digital Twin OS version.<br>Overrides global `digital_twin.fabric.act_os_version` flag. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;mgmt_ip</samp>](## "<node_type_keys.key>.defaults.digital_twin.mgmt_ip") | String |  |  | Format: cidr | Desired management interface IPv4 address for the Digital Twin.<br>In ACT Digital Twin mode, this address is used in the ACT topology.<br>When IPv4 management addressing is configured for production, this address is also used for the generated OOB management interface. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;mgmt_gateway</samp>](## "<node_type_keys.key>.defaults.digital_twin.mgmt_gateway") | String |  |  |  | Desired OOB management gateway for the Digital Twin.<br>In ACT Digital Twin mode, when IPv4 management addressing is configured for production, this gateway takes precedence over the regular management gateway for the generated OOB management interface. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;act_internet_access</samp>](## "<node_type_keys.key>.defaults.digital_twin.act_internet_access") | Boolean |  |  |  | Specifies if the ACT Digital Twin device is deployed with direct access to the Internet.<br>This option applies only to the 'cloudeos' and 'veos' node types and will be ignored for all other ACT node types.<br>ACT does not provide direct Internet access to cloudeos or veos devices by default.<br>Overrides global `digital_twin.fabric.act_internet_access` flag. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;serial_number</samp>](## "<node_type_keys.key>.defaults.digital_twin.serial_number") | String |  |  | Min Length: 1 | Serial number or AVD string formatter template for this Digital Twin device.<br>Overrides the global `digital_twin.fabric.serial_number_template` for this device.<br>When set, the rendered value is written into the device metadata and provided as the serial number in the Digital Twin environment.<br>Supports the same AVD string formatter template syntax and variables as `digital_twin.fabric.serial_number_template`.<br>The rendered value should be unique across all devices in the fabric. AVD does not enforce uniqueness automatically.<br>For ACT, applies only to `veos` and `cloudeos` node types. Ignored for all other ACT node types.<br>For Containerlab, generates an `sn/<hostname>.txt` file next to the topology file and binds it read-only to `/mnt/flash/ceos-config`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;system_mac_address</samp>](## "<node_type_keys.key>.defaults.digital_twin.system_mac_address") | String |  |  | Min Length: 1 | System MAC address or AVD string formatter template for this Digital Twin device.<br>Overrides the global `digital_twin.fabric.system_mac_address_template` for this device.<br>When set, the rendered value is used throughout the device's EOS configuration (e.g., SNMPv3 engine ID), written into the device metadata, and provided as the system MAC address in the Digital Twin environment.<br>Supports the same AVD string formatter template syntax, variables, MAC address formats, and normalization as `digital_twin.fabric.system_mac_address_template`.<br>The rendered value must be a unicast MAC address in `hhhh.hhhh.hhhh`, `hh:hh:hh:hh:hh:hh` or `hhhhhhhhhhhh` format (where `h` is a hexadecimal digit). The all-zero address is reserved and not accepted by EOS.<br>Regardless of the input format, the MAC address is normalized to `hh:hh:hh:hh:hh:hh` format.<br>The rendered value should be unique across all devices in the fabric. AVD does not enforce uniqueness automatically.<br>For ACT, applies only to `veos` and `cloudeos` node types. Ignored for all other ACT node types.<br>For Containerlab, generates an `sn/<hostname>.txt` file next to the topology file and binds it read-only to `/mnt/flash/ceos-config`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ztp</samp>](## "<node_type_keys.key>.defaults.digital_twin.ztp") | Boolean |  |  |  | Enable ZTP (Zero Touch Provisioning) mode for this Digital Twin device.<br>Supported Digital Twin environments:<br>- `act`: Applies only to `veos` and `cloudeos` node types. Ignored for all other node types.<br>Overrides global `digital_twin.fabric.ztp` when defined. |
    | [<samp>&nbsp;&nbsp;node_groups</samp>](## "<node_type_keys.key>.node_groups") | List, items: Dictionary |  |  |  | Define variables related to all nodes part of this group. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;-&nbsp;group</samp>](## "<node_type_keys.key>.node_groups.[].group") | String | Required, Unique |  |  | The Node Group Name is used for MLAG domain unless set with 'mlag_domain_id'.<br>The Node Group Name is also used for peer description on downstream switches' uplinks.<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;nodes</samp>](## "<node_type_keys.key>.node_groups.[].nodes") | List, items: Dictionary |  |  |  | Define variables per node. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;-&nbsp;name</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].name") | String | Required, Unique |  | Min Length: 1 | The Node Name is used as "hostname". |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;digital_twin</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].digital_twin") | Dictionary |  |  |  | PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.<br>Set the OS version, management IP address, and management gateway for the digital twin of the associated node(s). |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;act_os_version</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].digital_twin.act_os_version") | String |  |  |  | Desired ACT Digital Twin OS version.<br>Overrides global `digital_twin.fabric.act_os_version` flag. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;mgmt_ip</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].digital_twin.mgmt_ip") | String |  |  | Format: cidr | Desired management interface IPv4 address for the Digital Twin.<br>In ACT Digital Twin mode, this address is used in the ACT topology.<br>When IPv4 management addressing is configured for production, this address is also used for the generated OOB management interface. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;mgmt_gateway</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].digital_twin.mgmt_gateway") | String |  |  |  | Desired OOB management gateway for the Digital Twin.<br>In ACT Digital Twin mode, when IPv4 management addressing is configured for production, this gateway takes precedence over the regular management gateway for the generated OOB management interface. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;act_internet_access</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].digital_twin.act_internet_access") | Boolean |  |  |  | Specifies if the ACT Digital Twin device is deployed with direct access to the Internet.<br>This option applies only to the 'cloudeos' and 'veos' node types and will be ignored for all other ACT node types.<br>ACT does not provide direct Internet access to cloudeos or veos devices by default.<br>Overrides global `digital_twin.fabric.act_internet_access` flag. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;serial_number</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].digital_twin.serial_number") | String |  |  | Min Length: 1 | Serial number or AVD string formatter template for this Digital Twin device.<br>Overrides the global `digital_twin.fabric.serial_number_template` for this device.<br>When set, the rendered value is written into the device metadata and provided as the serial number in the Digital Twin environment.<br>Supports the same AVD string formatter template syntax and variables as `digital_twin.fabric.serial_number_template`.<br>The rendered value should be unique across all devices in the fabric. AVD does not enforce uniqueness automatically.<br>For ACT, applies only to `veos` and `cloudeos` node types. Ignored for all other ACT node types.<br>For Containerlab, generates an `sn/<hostname>.txt` file next to the topology file and binds it read-only to `/mnt/flash/ceos-config`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;system_mac_address</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].digital_twin.system_mac_address") | String |  |  | Min Length: 1 | System MAC address or AVD string formatter template for this Digital Twin device.<br>Overrides the global `digital_twin.fabric.system_mac_address_template` for this device.<br>When set, the rendered value is used throughout the device's EOS configuration (e.g., SNMPv3 engine ID), written into the device metadata, and provided as the system MAC address in the Digital Twin environment.<br>Supports the same AVD string formatter template syntax, variables, MAC address formats, and normalization as `digital_twin.fabric.system_mac_address_template`.<br>The rendered value must be a unicast MAC address in `hhhh.hhhh.hhhh`, `hh:hh:hh:hh:hh:hh` or `hhhhhhhhhhhh` format (where `h` is a hexadecimal digit). The all-zero address is reserved and not accepted by EOS.<br>Regardless of the input format, the MAC address is normalized to `hh:hh:hh:hh:hh:hh` format.<br>The rendered value should be unique across all devices in the fabric. AVD does not enforce uniqueness automatically.<br>For ACT, applies only to `veos` and `cloudeos` node types. Ignored for all other ACT node types.<br>For Containerlab, generates an `sn/<hostname>.txt` file next to the topology file and binds it read-only to `/mnt/flash/ceos-config`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ztp</samp>](## "<node_type_keys.key>.node_groups.[].nodes.[].digital_twin.ztp") | Boolean |  |  |  | Enable ZTP (Zero Touch Provisioning) mode for this Digital Twin device.<br>Supported Digital Twin environments:<br>- `act`: Applies only to `veos` and `cloudeos` node types. Ignored for all other node types.<br>Overrides global `digital_twin.fabric.ztp` when defined. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;digital_twin</samp>](## "<node_type_keys.key>.node_groups.[].digital_twin") | Dictionary |  |  |  | PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.<br>Set the OS version, management IP address, and management gateway for the digital twin of the associated node(s). |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;act_os_version</samp>](## "<node_type_keys.key>.node_groups.[].digital_twin.act_os_version") | String |  |  |  | Desired ACT Digital Twin OS version.<br>Overrides global `digital_twin.fabric.act_os_version` flag. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;mgmt_ip</samp>](## "<node_type_keys.key>.node_groups.[].digital_twin.mgmt_ip") | String |  |  | Format: cidr | Desired management interface IPv4 address for the Digital Twin.<br>In ACT Digital Twin mode, this address is used in the ACT topology.<br>When IPv4 management addressing is configured for production, this address is also used for the generated OOB management interface. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;mgmt_gateway</samp>](## "<node_type_keys.key>.node_groups.[].digital_twin.mgmt_gateway") | String |  |  |  | Desired OOB management gateway for the Digital Twin.<br>In ACT Digital Twin mode, when IPv4 management addressing is configured for production, this gateway takes precedence over the regular management gateway for the generated OOB management interface. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;act_internet_access</samp>](## "<node_type_keys.key>.node_groups.[].digital_twin.act_internet_access") | Boolean |  |  |  | Specifies if the ACT Digital Twin device is deployed with direct access to the Internet.<br>This option applies only to the 'cloudeos' and 'veos' node types and will be ignored for all other ACT node types.<br>ACT does not provide direct Internet access to cloudeos or veos devices by default.<br>Overrides global `digital_twin.fabric.act_internet_access` flag. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;serial_number</samp>](## "<node_type_keys.key>.node_groups.[].digital_twin.serial_number") | String |  |  | Min Length: 1 | Serial number or AVD string formatter template for this Digital Twin device.<br>Overrides the global `digital_twin.fabric.serial_number_template` for this device.<br>When set, the rendered value is written into the device metadata and provided as the serial number in the Digital Twin environment.<br>Supports the same AVD string formatter template syntax and variables as `digital_twin.fabric.serial_number_template`.<br>The rendered value should be unique across all devices in the fabric. AVD does not enforce uniqueness automatically.<br>For ACT, applies only to `veos` and `cloudeos` node types. Ignored for all other ACT node types.<br>For Containerlab, generates an `sn/<hostname>.txt` file next to the topology file and binds it read-only to `/mnt/flash/ceos-config`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;system_mac_address</samp>](## "<node_type_keys.key>.node_groups.[].digital_twin.system_mac_address") | String |  |  | Min Length: 1 | System MAC address or AVD string formatter template for this Digital Twin device.<br>Overrides the global `digital_twin.fabric.system_mac_address_template` for this device.<br>When set, the rendered value is used throughout the device's EOS configuration (e.g., SNMPv3 engine ID), written into the device metadata, and provided as the system MAC address in the Digital Twin environment.<br>Supports the same AVD string formatter template syntax, variables, MAC address formats, and normalization as `digital_twin.fabric.system_mac_address_template`.<br>The rendered value must be a unicast MAC address in `hhhh.hhhh.hhhh`, `hh:hh:hh:hh:hh:hh` or `hhhhhhhhhhhh` format (where `h` is a hexadecimal digit). The all-zero address is reserved and not accepted by EOS.<br>Regardless of the input format, the MAC address is normalized to `hh:hh:hh:hh:hh:hh` format.<br>The rendered value should be unique across all devices in the fabric. AVD does not enforce uniqueness automatically.<br>For ACT, applies only to `veos` and `cloudeos` node types. Ignored for all other ACT node types.<br>For Containerlab, generates an `sn/<hostname>.txt` file next to the topology file and binds it read-only to `/mnt/flash/ceos-config`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ztp</samp>](## "<node_type_keys.key>.node_groups.[].digital_twin.ztp") | Boolean |  |  |  | Enable ZTP (Zero Touch Provisioning) mode for this Digital Twin device.<br>Supported Digital Twin environments:<br>- `act`: Applies only to `veos` and `cloudeos` node types. Ignored for all other node types.<br>Overrides global `digital_twin.fabric.ztp` when defined. |
    | [<samp>&nbsp;&nbsp;nodes</samp>](## "<node_type_keys.key>.nodes") | List, items: Dictionary |  |  |  | Define variables per node. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;-&nbsp;name</samp>](## "<node_type_keys.key>.nodes.[].name") | String | Required, Unique |  | Min Length: 1 | The Node Name is used as "hostname". |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;digital_twin</samp>](## "<node_type_keys.key>.nodes.[].digital_twin") | Dictionary |  |  |  | PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.<br>Set the OS version, management IP address, and management gateway for the digital twin of the associated node(s). |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;act_os_version</samp>](## "<node_type_keys.key>.nodes.[].digital_twin.act_os_version") | String |  |  |  | Desired ACT Digital Twin OS version.<br>Overrides global `digital_twin.fabric.act_os_version` flag. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;mgmt_ip</samp>](## "<node_type_keys.key>.nodes.[].digital_twin.mgmt_ip") | String |  |  | Format: cidr | Desired management interface IPv4 address for the Digital Twin.<br>In ACT Digital Twin mode, this address is used in the ACT topology.<br>When IPv4 management addressing is configured for production, this address is also used for the generated OOB management interface. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;mgmt_gateway</samp>](## "<node_type_keys.key>.nodes.[].digital_twin.mgmt_gateway") | String |  |  |  | Desired OOB management gateway for the Digital Twin.<br>In ACT Digital Twin mode, when IPv4 management addressing is configured for production, this gateway takes precedence over the regular management gateway for the generated OOB management interface. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;act_internet_access</samp>](## "<node_type_keys.key>.nodes.[].digital_twin.act_internet_access") | Boolean |  |  |  | Specifies if the ACT Digital Twin device is deployed with direct access to the Internet.<br>This option applies only to the 'cloudeos' and 'veos' node types and will be ignored for all other ACT node types.<br>ACT does not provide direct Internet access to cloudeos or veos devices by default.<br>Overrides global `digital_twin.fabric.act_internet_access` flag. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;serial_number</samp>](## "<node_type_keys.key>.nodes.[].digital_twin.serial_number") | String |  |  | Min Length: 1 | Serial number or AVD string formatter template for this Digital Twin device.<br>Overrides the global `digital_twin.fabric.serial_number_template` for this device.<br>When set, the rendered value is written into the device metadata and provided as the serial number in the Digital Twin environment.<br>Supports the same AVD string formatter template syntax and variables as `digital_twin.fabric.serial_number_template`.<br>The rendered value should be unique across all devices in the fabric. AVD does not enforce uniqueness automatically.<br>For ACT, applies only to `veos` and `cloudeos` node types. Ignored for all other ACT node types.<br>For Containerlab, generates an `sn/<hostname>.txt` file next to the topology file and binds it read-only to `/mnt/flash/ceos-config`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;system_mac_address</samp>](## "<node_type_keys.key>.nodes.[].digital_twin.system_mac_address") | String |  |  | Min Length: 1 | System MAC address or AVD string formatter template for this Digital Twin device.<br>Overrides the global `digital_twin.fabric.system_mac_address_template` for this device.<br>When set, the rendered value is used throughout the device's EOS configuration (e.g., SNMPv3 engine ID), written into the device metadata, and provided as the system MAC address in the Digital Twin environment.<br>Supports the same AVD string formatter template syntax, variables, MAC address formats, and normalization as `digital_twin.fabric.system_mac_address_template`.<br>The rendered value must be a unicast MAC address in `hhhh.hhhh.hhhh`, `hh:hh:hh:hh:hh:hh` or `hhhhhhhhhhhh` format (where `h` is a hexadecimal digit). The all-zero address is reserved and not accepted by EOS.<br>Regardless of the input format, the MAC address is normalized to `hh:hh:hh:hh:hh:hh` format.<br>The rendered value should be unique across all devices in the fabric. AVD does not enforce uniqueness automatically.<br>For ACT, applies only to `veos` and `cloudeos` node types. Ignored for all other ACT node types.<br>For Containerlab, generates an `sn/<hostname>.txt` file next to the topology file and binds it read-only to `/mnt/flash/ceos-config`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ztp</samp>](## "<node_type_keys.key>.nodes.[].digital_twin.ztp") | Boolean |  |  |  | Enable ZTP (Zero Touch Provisioning) mode for this Digital Twin device.<br>Supported Digital Twin environments:<br>- `act`: Applies only to `veos` and `cloudeos` node types. Ignored for all other node types.<br>Overrides global `digital_twin.fabric.ztp` when defined. |
    | [<samp>device_profiles</samp>](## "device_profiles") | List, items: Dictionary |  |  |  | PREVIEW - This datamodel is still under development and may change or get removed at any time. |
    | [<samp>&nbsp;&nbsp;-&nbsp;name</samp>](## "device_profiles.[].name") | String | Required, Unique |  |  | Profile Name |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;digital_twin</samp>](## "device_profiles.[].digital_twin") | Dictionary |  |  |  | PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.<br>Set the OS version, management IP address, and management gateway for the digital twin of the associated node(s). |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;act_os_version</samp>](## "device_profiles.[].digital_twin.act_os_version") | String |  |  |  | Desired ACT Digital Twin OS version.<br>Overrides global `digital_twin.fabric.act_os_version` flag. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;mgmt_ip</samp>](## "device_profiles.[].digital_twin.mgmt_ip") | String |  |  | Format: cidr | Desired management interface IPv4 address for the Digital Twin.<br>In ACT Digital Twin mode, this address is used in the ACT topology.<br>When IPv4 management addressing is configured for production, this address is also used for the generated OOB management interface. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;mgmt_gateway</samp>](## "device_profiles.[].digital_twin.mgmt_gateway") | String |  |  |  | Desired OOB management gateway for the Digital Twin.<br>In ACT Digital Twin mode, when IPv4 management addressing is configured for production, this gateway takes precedence over the regular management gateway for the generated OOB management interface. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;act_internet_access</samp>](## "device_profiles.[].digital_twin.act_internet_access") | Boolean |  |  |  | Specifies if the ACT Digital Twin device is deployed with direct access to the Internet.<br>This option applies only to the 'cloudeos' and 'veos' node types and will be ignored for all other ACT node types.<br>ACT does not provide direct Internet access to cloudeos or veos devices by default.<br>Overrides global `digital_twin.fabric.act_internet_access` flag. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;serial_number</samp>](## "device_profiles.[].digital_twin.serial_number") | String |  |  | Min Length: 1 | Serial number or AVD string formatter template for this Digital Twin device.<br>Overrides the global `digital_twin.fabric.serial_number_template` for this device.<br>When set, the rendered value is written into the device metadata and provided as the serial number in the Digital Twin environment.<br>Supports the same AVD string formatter template syntax and variables as `digital_twin.fabric.serial_number_template`.<br>The rendered value should be unique across all devices in the fabric. AVD does not enforce uniqueness automatically.<br>For ACT, applies only to `veos` and `cloudeos` node types. Ignored for all other ACT node types.<br>For Containerlab, generates an `sn/<hostname>.txt` file next to the topology file and binds it read-only to `/mnt/flash/ceos-config`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;system_mac_address</samp>](## "device_profiles.[].digital_twin.system_mac_address") | String |  |  | Min Length: 1 | System MAC address or AVD string formatter template for this Digital Twin device.<br>Overrides the global `digital_twin.fabric.system_mac_address_template` for this device.<br>When set, the rendered value is used throughout the device's EOS configuration (e.g., SNMPv3 engine ID), written into the device metadata, and provided as the system MAC address in the Digital Twin environment.<br>Supports the same AVD string formatter template syntax, variables, MAC address formats, and normalization as `digital_twin.fabric.system_mac_address_template`.<br>The rendered value must be a unicast MAC address in `hhhh.hhhh.hhhh`, `hh:hh:hh:hh:hh:hh` or `hhhhhhhhhhhh` format (where `h` is a hexadecimal digit). The all-zero address is reserved and not accepted by EOS.<br>Regardless of the input format, the MAC address is normalized to `hh:hh:hh:hh:hh:hh` format.<br>The rendered value should be unique across all devices in the fabric. AVD does not enforce uniqueness automatically.<br>For ACT, applies only to `veos` and `cloudeos` node types. Ignored for all other ACT node types.<br>For Containerlab, generates an `sn/<hostname>.txt` file next to the topology file and binds it read-only to `/mnt/flash/ceos-config`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ztp</samp>](## "device_profiles.[].digital_twin.ztp") | Boolean |  |  |  | Enable ZTP (Zero Touch Provisioning) mode for this Digital Twin device.<br>Supported Digital Twin environments:<br>- `act`: Applies only to `veos` and `cloudeos` node types. Ignored for all other node types.<br>Overrides global `digital_twin.fabric.ztp` when defined. |
    | [<samp>devices</samp>](## "devices") | List, items: Dictionary |  |  |  | PREVIEW - This datamodel is still under development and may change or get removed at any time. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;name</samp>](## "devices.[].name") | String | Required, Unique |  | Min Length: 1 | The Node Name is used as "hostname". |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;digital_twin</samp>](## "devices.[].digital_twin") | Dictionary |  |  |  | PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.<br>Set the OS version, management IP address, and management gateway for the digital twin of the associated node(s). |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;act_os_version</samp>](## "devices.[].digital_twin.act_os_version") | String |  |  |  | Desired ACT Digital Twin OS version.<br>Overrides global `digital_twin.fabric.act_os_version` flag. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;mgmt_ip</samp>](## "devices.[].digital_twin.mgmt_ip") | String |  |  | Format: cidr | Desired management interface IPv4 address for the Digital Twin.<br>In ACT Digital Twin mode, this address is used in the ACT topology.<br>When IPv4 management addressing is configured for production, this address is also used for the generated OOB management interface. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;mgmt_gateway</samp>](## "devices.[].digital_twin.mgmt_gateway") | String |  |  |  | Desired OOB management gateway for the Digital Twin.<br>In ACT Digital Twin mode, when IPv4 management addressing is configured for production, this gateway takes precedence over the regular management gateway for the generated OOB management interface. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;act_internet_access</samp>](## "devices.[].digital_twin.act_internet_access") | Boolean |  |  |  | Specifies if the ACT Digital Twin device is deployed with direct access to the Internet.<br>This option applies only to the 'cloudeos' and 'veos' node types and will be ignored for all other ACT node types.<br>ACT does not provide direct Internet access to cloudeos or veos devices by default.<br>Overrides global `digital_twin.fabric.act_internet_access` flag. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;serial_number</samp>](## "devices.[].digital_twin.serial_number") | String |  |  | Min Length: 1 | Serial number or AVD string formatter template for this Digital Twin device.<br>Overrides the global `digital_twin.fabric.serial_number_template` for this device.<br>When set, the rendered value is written into the device metadata and provided as the serial number in the Digital Twin environment.<br>Supports the same AVD string formatter template syntax and variables as `digital_twin.fabric.serial_number_template`.<br>The rendered value should be unique across all devices in the fabric. AVD does not enforce uniqueness automatically.<br>For ACT, applies only to `veos` and `cloudeos` node types. Ignored for all other ACT node types.<br>For Containerlab, generates an `sn/<hostname>.txt` file next to the topology file and binds it read-only to `/mnt/flash/ceos-config`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;system_mac_address</samp>](## "devices.[].digital_twin.system_mac_address") | String |  |  | Min Length: 1 | System MAC address or AVD string formatter template for this Digital Twin device.<br>Overrides the global `digital_twin.fabric.system_mac_address_template` for this device.<br>When set, the rendered value is used throughout the device's EOS configuration (e.g., SNMPv3 engine ID), written into the device metadata, and provided as the system MAC address in the Digital Twin environment.<br>Supports the same AVD string formatter template syntax, variables, MAC address formats, and normalization as `digital_twin.fabric.system_mac_address_template`.<br>The rendered value must be a unicast MAC address in `hhhh.hhhh.hhhh`, `hh:hh:hh:hh:hh:hh` or `hhhhhhhhhhhh` format (where `h` is a hexadecimal digit). The all-zero address is reserved and not accepted by EOS.<br>Regardless of the input format, the MAC address is normalized to `hh:hh:hh:hh:hh:hh` format.<br>The rendered value should be unique across all devices in the fabric. AVD does not enforce uniqueness automatically.<br>For ACT, applies only to `veos` and `cloudeos` node types. Ignored for all other ACT node types.<br>For Containerlab, generates an `sn/<hostname>.txt` file next to the topology file and binds it read-only to `/mnt/flash/ceos-config`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ztp</samp>](## "devices.[].digital_twin.ztp") | Boolean |  |  |  | Enable ZTP (Zero Touch Provisioning) mode for this Digital Twin device.<br>Supported Digital Twin environments:<br>- `act`: Applies only to `veos` and `cloudeos` node types. Ignored for all other node types.<br>Overrides global `digital_twin.fabric.ztp` when defined. |

=== "YAML"

    ```yaml
    <node_type_keys.key>:

      # Define variables for all nodes of this type.
      defaults:

        # PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.
        # Set the OS version, management IP address, and management gateway for the digital twin of the associated node(s).
        digital_twin:

          # Desired ACT Digital Twin OS version.
          # Overrides global `digital_twin.fabric.act_os_version` flag.
          act_os_version: <str>

          # Desired management interface IPv4 address for the Digital Twin.
          # In ACT Digital Twin mode, this address is used in the ACT topology.
          # When IPv4 management addressing is configured for production, this address is also used for the generated OOB management interface.
          mgmt_ip: <str>

          # Desired OOB management gateway for the Digital Twin.
          # In ACT Digital Twin mode, when IPv4 management addressing is configured for production, this gateway takes precedence over the regular management gateway for the generated OOB management interface.
          mgmt_gateway: <str>

          # Specifies if the ACT Digital Twin device is deployed with direct access to the Internet.
          # This option applies only to the 'cloudeos' and 'veos' node types and will be ignored for all other ACT node types.
          # ACT does not provide direct Internet access to cloudeos or veos devices by default.
          # Overrides global `digital_twin.fabric.act_internet_access` flag.
          act_internet_access: <bool>

          # Serial number or AVD string formatter template for this Digital Twin device.
          # Overrides the global `digital_twin.fabric.serial_number_template` for this device.
          # When set, the rendered value is written into the device metadata and provided as the serial number in the Digital Twin environment.
          # Supports the same AVD string formatter template syntax and variables as `digital_twin.fabric.serial_number_template`.
          # The rendered value should be unique across all devices in the fabric. AVD does not enforce uniqueness automatically.
          # For ACT, applies only to `veos` and `cloudeos` node types. Ignored for all other ACT node types.
          # For Containerlab, generates an `sn/<hostname>.txt` file next to the topology file and binds it read-only to `/mnt/flash/ceos-config`.
          serial_number: <str; length >=1>

          # System MAC address or AVD string formatter template for this Digital Twin device.
          # Overrides the global `digital_twin.fabric.system_mac_address_template` for this device.
          # When set, the rendered value is used throughout the device's EOS configuration (e.g., SNMPv3 engine ID), written into the device metadata, and provided as the system MAC address in the Digital Twin environment.
          # Supports the same AVD string formatter template syntax, variables, MAC address formats, and normalization as `digital_twin.fabric.system_mac_address_template`.
          # The rendered value must be a unicast MAC address in `hhhh.hhhh.hhhh`, `hh:hh:hh:hh:hh:hh` or `hhhhhhhhhhhh` format (where `h` is a hexadecimal digit). The all-zero address is reserved and not accepted by EOS.
          # Regardless of the input format, the MAC address is normalized to `hh:hh:hh:hh:hh:hh` format.
          # The rendered value should be unique across all devices in the fabric. AVD does not enforce uniqueness automatically.
          # For ACT, applies only to `veos` and `cloudeos` node types. Ignored for all other ACT node types.
          # For Containerlab, generates an `sn/<hostname>.txt` file next to the topology file and binds it read-only to `/mnt/flash/ceos-config`.
          system_mac_address: <str; length >=1>

          # Enable ZTP (Zero Touch Provisioning) mode for this Digital Twin device.
          # Supported Digital Twin environments:
          # - `act`: Applies only to `veos` and `cloudeos` node types. Ignored for all other node types.
          # Overrides global `digital_twin.fabric.ztp` when defined.
          ztp: <bool>

      # Define variables related to all nodes part of this group.
      node_groups:

          # The Node Group Name is used for MLAG domain unless set with 'mlag_domain_id'.
          # The Node Group Name is also used for peer description on downstream switches' uplinks.
        - group: <str; required; unique>

          # Define variables per node.
          nodes:

              # The Node Name is used as "hostname".
            - name: <str; length >=1; required; unique>

              # PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.
              # Set the OS version, management IP address, and management gateway for the digital twin of the associated node(s).
              digital_twin:

                # Desired ACT Digital Twin OS version.
                # Overrides global `digital_twin.fabric.act_os_version` flag.
                act_os_version: <str>

                # Desired management interface IPv4 address for the Digital Twin.
                # In ACT Digital Twin mode, this address is used in the ACT topology.
                # When IPv4 management addressing is configured for production, this address is also used for the generated OOB management interface.
                mgmt_ip: <str>

                # Desired OOB management gateway for the Digital Twin.
                # In ACT Digital Twin mode, when IPv4 management addressing is configured for production, this gateway takes precedence over the regular management gateway for the generated OOB management interface.
                mgmt_gateway: <str>

                # Specifies if the ACT Digital Twin device is deployed with direct access to the Internet.
                # This option applies only to the 'cloudeos' and 'veos' node types and will be ignored for all other ACT node types.
                # ACT does not provide direct Internet access to cloudeos or veos devices by default.
                # Overrides global `digital_twin.fabric.act_internet_access` flag.
                act_internet_access: <bool>

                # Serial number or AVD string formatter template for this Digital Twin device.
                # Overrides the global `digital_twin.fabric.serial_number_template` for this device.
                # When set, the rendered value is written into the device metadata and provided as the serial number in the Digital Twin environment.
                # Supports the same AVD string formatter template syntax and variables as `digital_twin.fabric.serial_number_template`.
                # The rendered value should be unique across all devices in the fabric. AVD does not enforce uniqueness automatically.
                # For ACT, applies only to `veos` and `cloudeos` node types. Ignored for all other ACT node types.
                # For Containerlab, generates an `sn/<hostname>.txt` file next to the topology file and binds it read-only to `/mnt/flash/ceos-config`.
                serial_number: <str; length >=1>

                # System MAC address or AVD string formatter template for this Digital Twin device.
                # Overrides the global `digital_twin.fabric.system_mac_address_template` for this device.
                # When set, the rendered value is used throughout the device's EOS configuration (e.g., SNMPv3 engine ID), written into the device metadata, and provided as the system MAC address in the Digital Twin environment.
                # Supports the same AVD string formatter template syntax, variables, MAC address formats, and normalization as `digital_twin.fabric.system_mac_address_template`.
                # The rendered value must be a unicast MAC address in `hhhh.hhhh.hhhh`, `hh:hh:hh:hh:hh:hh` or `hhhhhhhhhhhh` format (where `h` is a hexadecimal digit). The all-zero address is reserved and not accepted by EOS.
                # Regardless of the input format, the MAC address is normalized to `hh:hh:hh:hh:hh:hh` format.
                # The rendered value should be unique across all devices in the fabric. AVD does not enforce uniqueness automatically.
                # For ACT, applies only to `veos` and `cloudeos` node types. Ignored for all other ACT node types.
                # For Containerlab, generates an `sn/<hostname>.txt` file next to the topology file and binds it read-only to `/mnt/flash/ceos-config`.
                system_mac_address: <str; length >=1>

                # Enable ZTP (Zero Touch Provisioning) mode for this Digital Twin device.
                # Supported Digital Twin environments:
                # - `act`: Applies only to `veos` and `cloudeos` node types. Ignored for all other node types.
                # Overrides global `digital_twin.fabric.ztp` when defined.
                ztp: <bool>

          # PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.
          # Set the OS version, management IP address, and management gateway for the digital twin of the associated node(s).
          digital_twin:

            # Desired ACT Digital Twin OS version.
            # Overrides global `digital_twin.fabric.act_os_version` flag.
            act_os_version: <str>

            # Desired management interface IPv4 address for the Digital Twin.
            # In ACT Digital Twin mode, this address is used in the ACT topology.
            # When IPv4 management addressing is configured for production, this address is also used for the generated OOB management interface.
            mgmt_ip: <str>

            # Desired OOB management gateway for the Digital Twin.
            # In ACT Digital Twin mode, when IPv4 management addressing is configured for production, this gateway takes precedence over the regular management gateway for the generated OOB management interface.
            mgmt_gateway: <str>

            # Specifies if the ACT Digital Twin device is deployed with direct access to the Internet.
            # This option applies only to the 'cloudeos' and 'veos' node types and will be ignored for all other ACT node types.
            # ACT does not provide direct Internet access to cloudeos or veos devices by default.
            # Overrides global `digital_twin.fabric.act_internet_access` flag.
            act_internet_access: <bool>

            # Serial number or AVD string formatter template for this Digital Twin device.
            # Overrides the global `digital_twin.fabric.serial_number_template` for this device.
            # When set, the rendered value is written into the device metadata and provided as the serial number in the Digital Twin environment.
            # Supports the same AVD string formatter template syntax and variables as `digital_twin.fabric.serial_number_template`.
            # The rendered value should be unique across all devices in the fabric. AVD does not enforce uniqueness automatically.
            # For ACT, applies only to `veos` and `cloudeos` node types. Ignored for all other ACT node types.
            # For Containerlab, generates an `sn/<hostname>.txt` file next to the topology file and binds it read-only to `/mnt/flash/ceos-config`.
            serial_number: <str; length >=1>

            # System MAC address or AVD string formatter template for this Digital Twin device.
            # Overrides the global `digital_twin.fabric.system_mac_address_template` for this device.
            # When set, the rendered value is used throughout the device's EOS configuration (e.g., SNMPv3 engine ID), written into the device metadata, and provided as the system MAC address in the Digital Twin environment.
            # Supports the same AVD string formatter template syntax, variables, MAC address formats, and normalization as `digital_twin.fabric.system_mac_address_template`.
            # The rendered value must be a unicast MAC address in `hhhh.hhhh.hhhh`, `hh:hh:hh:hh:hh:hh` or `hhhhhhhhhhhh` format (where `h` is a hexadecimal digit). The all-zero address is reserved and not accepted by EOS.
            # Regardless of the input format, the MAC address is normalized to `hh:hh:hh:hh:hh:hh` format.
            # The rendered value should be unique across all devices in the fabric. AVD does not enforce uniqueness automatically.
            # For ACT, applies only to `veos` and `cloudeos` node types. Ignored for all other ACT node types.
            # For Containerlab, generates an `sn/<hostname>.txt` file next to the topology file and binds it read-only to `/mnt/flash/ceos-config`.
            system_mac_address: <str; length >=1>

            # Enable ZTP (Zero Touch Provisioning) mode for this Digital Twin device.
            # Supported Digital Twin environments:
            # - `act`: Applies only to `veos` and `cloudeos` node types. Ignored for all other node types.
            # Overrides global `digital_twin.fabric.ztp` when defined.
            ztp: <bool>

      # Define variables per node.
      nodes:

          # The Node Name is used as "hostname".
        - name: <str; length >=1; required; unique>

          # PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.
          # Set the OS version, management IP address, and management gateway for the digital twin of the associated node(s).
          digital_twin:

            # Desired ACT Digital Twin OS version.
            # Overrides global `digital_twin.fabric.act_os_version` flag.
            act_os_version: <str>

            # Desired management interface IPv4 address for the Digital Twin.
            # In ACT Digital Twin mode, this address is used in the ACT topology.
            # When IPv4 management addressing is configured for production, this address is also used for the generated OOB management interface.
            mgmt_ip: <str>

            # Desired OOB management gateway for the Digital Twin.
            # In ACT Digital Twin mode, when IPv4 management addressing is configured for production, this gateway takes precedence over the regular management gateway for the generated OOB management interface.
            mgmt_gateway: <str>

            # Specifies if the ACT Digital Twin device is deployed with direct access to the Internet.
            # This option applies only to the 'cloudeos' and 'veos' node types and will be ignored for all other ACT node types.
            # ACT does not provide direct Internet access to cloudeos or veos devices by default.
            # Overrides global `digital_twin.fabric.act_internet_access` flag.
            act_internet_access: <bool>

            # Serial number or AVD string formatter template for this Digital Twin device.
            # Overrides the global `digital_twin.fabric.serial_number_template` for this device.
            # When set, the rendered value is written into the device metadata and provided as the serial number in the Digital Twin environment.
            # Supports the same AVD string formatter template syntax and variables as `digital_twin.fabric.serial_number_template`.
            # The rendered value should be unique across all devices in the fabric. AVD does not enforce uniqueness automatically.
            # For ACT, applies only to `veos` and `cloudeos` node types. Ignored for all other ACT node types.
            # For Containerlab, generates an `sn/<hostname>.txt` file next to the topology file and binds it read-only to `/mnt/flash/ceos-config`.
            serial_number: <str; length >=1>

            # System MAC address or AVD string formatter template for this Digital Twin device.
            # Overrides the global `digital_twin.fabric.system_mac_address_template` for this device.
            # When set, the rendered value is used throughout the device's EOS configuration (e.g., SNMPv3 engine ID), written into the device metadata, and provided as the system MAC address in the Digital Twin environment.
            # Supports the same AVD string formatter template syntax, variables, MAC address formats, and normalization as `digital_twin.fabric.system_mac_address_template`.
            # The rendered value must be a unicast MAC address in `hhhh.hhhh.hhhh`, `hh:hh:hh:hh:hh:hh` or `hhhhhhhhhhhh` format (where `h` is a hexadecimal digit). The all-zero address is reserved and not accepted by EOS.
            # Regardless of the input format, the MAC address is normalized to `hh:hh:hh:hh:hh:hh` format.
            # The rendered value should be unique across all devices in the fabric. AVD does not enforce uniqueness automatically.
            # For ACT, applies only to `veos` and `cloudeos` node types. Ignored for all other ACT node types.
            # For Containerlab, generates an `sn/<hostname>.txt` file next to the topology file and binds it read-only to `/mnt/flash/ceos-config`.
            system_mac_address: <str; length >=1>

            # Enable ZTP (Zero Touch Provisioning) mode for this Digital Twin device.
            # Supported Digital Twin environments:
            # - `act`: Applies only to `veos` and `cloudeos` node types. Ignored for all other node types.
            # Overrides global `digital_twin.fabric.ztp` when defined.
            ztp: <bool>

    # PREVIEW - This datamodel is still under development and may change or get removed at any time.
    device_profiles:

        # Profile Name
      - name: <str; required; unique>

        # PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.
        # Set the OS version, management IP address, and management gateway for the digital twin of the associated node(s).
        digital_twin:

          # Desired ACT Digital Twin OS version.
          # Overrides global `digital_twin.fabric.act_os_version` flag.
          act_os_version: <str>

          # Desired management interface IPv4 address for the Digital Twin.
          # In ACT Digital Twin mode, this address is used in the ACT topology.
          # When IPv4 management addressing is configured for production, this address is also used for the generated OOB management interface.
          mgmt_ip: <str>

          # Desired OOB management gateway for the Digital Twin.
          # In ACT Digital Twin mode, when IPv4 management addressing is configured for production, this gateway takes precedence over the regular management gateway for the generated OOB management interface.
          mgmt_gateway: <str>

          # Specifies if the ACT Digital Twin device is deployed with direct access to the Internet.
          # This option applies only to the 'cloudeos' and 'veos' node types and will be ignored for all other ACT node types.
          # ACT does not provide direct Internet access to cloudeos or veos devices by default.
          # Overrides global `digital_twin.fabric.act_internet_access` flag.
          act_internet_access: <bool>

          # Serial number or AVD string formatter template for this Digital Twin device.
          # Overrides the global `digital_twin.fabric.serial_number_template` for this device.
          # When set, the rendered value is written into the device metadata and provided as the serial number in the Digital Twin environment.
          # Supports the same AVD string formatter template syntax and variables as `digital_twin.fabric.serial_number_template`.
          # The rendered value should be unique across all devices in the fabric. AVD does not enforce uniqueness automatically.
          # For ACT, applies only to `veos` and `cloudeos` node types. Ignored for all other ACT node types.
          # For Containerlab, generates an `sn/<hostname>.txt` file next to the topology file and binds it read-only to `/mnt/flash/ceos-config`.
          serial_number: <str; length >=1>

          # System MAC address or AVD string formatter template for this Digital Twin device.
          # Overrides the global `digital_twin.fabric.system_mac_address_template` for this device.
          # When set, the rendered value is used throughout the device's EOS configuration (e.g., SNMPv3 engine ID), written into the device metadata, and provided as the system MAC address in the Digital Twin environment.
          # Supports the same AVD string formatter template syntax, variables, MAC address formats, and normalization as `digital_twin.fabric.system_mac_address_template`.
          # The rendered value must be a unicast MAC address in `hhhh.hhhh.hhhh`, `hh:hh:hh:hh:hh:hh` or `hhhhhhhhhhhh` format (where `h` is a hexadecimal digit). The all-zero address is reserved and not accepted by EOS.
          # Regardless of the input format, the MAC address is normalized to `hh:hh:hh:hh:hh:hh` format.
          # The rendered value should be unique across all devices in the fabric. AVD does not enforce uniqueness automatically.
          # For ACT, applies only to `veos` and `cloudeos` node types. Ignored for all other ACT node types.
          # For Containerlab, generates an `sn/<hostname>.txt` file next to the topology file and binds it read-only to `/mnt/flash/ceos-config`.
          system_mac_address: <str; length >=1>

          # Enable ZTP (Zero Touch Provisioning) mode for this Digital Twin device.
          # Supported Digital Twin environments:
          # - `act`: Applies only to `veos` and `cloudeos` node types. Ignored for all other node types.
          # Overrides global `digital_twin.fabric.ztp` when defined.
          ztp: <bool>

    # PREVIEW - This datamodel is still under development and may change or get removed at any time.
    devices:

        # The Node Name is used as "hostname".
        name: <str; length >=1; required; unique>

        # PREVIEW: This option is marked as "preview", meaning the data models or generated configuration can change at any time.
        # Set the OS version, management IP address, and management gateway for the digital twin of the associated node(s).
        digital_twin:

          # Desired ACT Digital Twin OS version.
          # Overrides global `digital_twin.fabric.act_os_version` flag.
          act_os_version: <str>

          # Desired management interface IPv4 address for the Digital Twin.
          # In ACT Digital Twin mode, this address is used in the ACT topology.
          # When IPv4 management addressing is configured for production, this address is also used for the generated OOB management interface.
          mgmt_ip: <str>

          # Desired OOB management gateway for the Digital Twin.
          # In ACT Digital Twin mode, when IPv4 management addressing is configured for production, this gateway takes precedence over the regular management gateway for the generated OOB management interface.
          mgmt_gateway: <str>

          # Specifies if the ACT Digital Twin device is deployed with direct access to the Internet.
          # This option applies only to the 'cloudeos' and 'veos' node types and will be ignored for all other ACT node types.
          # ACT does not provide direct Internet access to cloudeos or veos devices by default.
          # Overrides global `digital_twin.fabric.act_internet_access` flag.
          act_internet_access: <bool>

          # Serial number or AVD string formatter template for this Digital Twin device.
          # Overrides the global `digital_twin.fabric.serial_number_template` for this device.
          # When set, the rendered value is written into the device metadata and provided as the serial number in the Digital Twin environment.
          # Supports the same AVD string formatter template syntax and variables as `digital_twin.fabric.serial_number_template`.
          # The rendered value should be unique across all devices in the fabric. AVD does not enforce uniqueness automatically.
          # For ACT, applies only to `veos` and `cloudeos` node types. Ignored for all other ACT node types.
          # For Containerlab, generates an `sn/<hostname>.txt` file next to the topology file and binds it read-only to `/mnt/flash/ceos-config`.
          serial_number: <str; length >=1>

          # System MAC address or AVD string formatter template for this Digital Twin device.
          # Overrides the global `digital_twin.fabric.system_mac_address_template` for this device.
          # When set, the rendered value is used throughout the device's EOS configuration (e.g., SNMPv3 engine ID), written into the device metadata, and provided as the system MAC address in the Digital Twin environment.
          # Supports the same AVD string formatter template syntax, variables, MAC address formats, and normalization as `digital_twin.fabric.system_mac_address_template`.
          # The rendered value must be a unicast MAC address in `hhhh.hhhh.hhhh`, `hh:hh:hh:hh:hh:hh` or `hhhhhhhhhhhh` format (where `h` is a hexadecimal digit). The all-zero address is reserved and not accepted by EOS.
          # Regardless of the input format, the MAC address is normalized to `hh:hh:hh:hh:hh:hh` format.
          # The rendered value should be unique across all devices in the fabric. AVD does not enforce uniqueness automatically.
          # For ACT, applies only to `veos` and `cloudeos` node types. Ignored for all other ACT node types.
          # For Containerlab, generates an `sn/<hostname>.txt` file next to the topology file and binds it read-only to `/mnt/flash/ceos-config`.
          system_mac_address: <str; length >=1>

          # Enable ZTP (Zero Touch Provisioning) mode for this Digital Twin device.
          # Supported Digital Twin environments:
          # - `act`: Applies only to `veos` and `cloudeos` node types. Ignored for all other node types.
          # Overrides global `digital_twin.fabric.ztp` when defined.
          ztp: <bool>
    ```
