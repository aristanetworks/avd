<!--
  ~ Copyright (c) 2026 Arista Networks, Inc.
  ~ Use of this source code is governed by the Apache License 2.0
  ~ that can be found in the LICENSE file.
  -->
=== "Table"

    | Variable | Type | Required | Default | Value Restrictions | Description |
    | -------- | ---- | -------- | ------- | ------------------ | ----------- |
    | [<samp>mgmt_interface_settings_profiles</samp>](## "mgmt_interface_settings_profiles") | List, items: Dictionary |  |  |  | OOB management interface settings profiles selected with `mgmt_interface_settings_profile`.<br>Profiles inherit unset settings from their parent profile and the global `mgmt_interface_settings`. |
    | [<samp>&nbsp;&nbsp;-&nbsp;profile</samp>](## "mgmt_interface_settings_profiles.[].profile") | String | Required, Unique |  | Min Length: 1 | Management interface settings profile name. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;parent_profile</samp>](## "mgmt_interface_settings_profiles.[].parent_profile") | String |  |  | Min Length: 1 | Inherit settings from a parent profile defined under `mgmt_interface_settings_profiles`.<br>The settings from this profile override settings inherited from the parent profile. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;description</samp>](## "mgmt_interface_settings_profiles.[].description") | String |  | `OOB_MANAGEMENT` |  | Interface description configured on the management interface. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;vrf</samp>](## "mgmt_interface_settings_profiles.[].vrf") | String |  | `MGMT` |  | VRF name used for the management interface. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;vrf_routing</samp>](## "mgmt_interface_settings_profiles.[].vrf_routing") | Boolean |  | `False` |  | Enable IP routing in the management VRF. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;interface</samp>](## "mgmt_interface_settings_profiles.[].interface") | String |  | `Management1` |  | Name of the management interface (e.g. Management0, Management1). |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;shutdown</samp>](## "mgmt_interface_settings_profiles.[].shutdown") | String |  | `false` | Value is converted to lower case.<br>Valid Values:<br>- <code>true</code><br>- <code>false</code><br>- <code>auto</code> | Control the management interface shutdown state.<br>- "true": Always shut down the interface, even when management addressing is configured.<br>- "false": Configure "no shutdown" when management addressing is configured; otherwise, generate no interface configuration.<br>- "auto": Configure "no shutdown" when management addressing is configured; otherwise, shut down the interface.<br>Management addressing is determined by node `mgmt_ip` or `ipv6_mgmt_ip`, including DHCP and SLAAC.<br>When shutting down an interface without node management addressing, only its name and shutdown state are configured. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;lldp</samp>](## "mgmt_interface_settings_profiles.[].lldp") | Dictionary |  |  |  | LLDP settings for the management interface. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;transmit</samp>](## "mgmt_interface_settings_profiles.[].lldp.transmit") | Boolean |  |  |  | Enable LLDP transmission on the management interface. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;receive</samp>](## "mgmt_interface_settings_profiles.[].lldp.receive") | Boolean |  |  |  | Enable LLDP reception on the management interface. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ztp_vlan</samp>](## "mgmt_interface_settings_profiles.[].lldp.ztp_vlan") | Integer |  |  |  | VLAN ID advertised via LLDP for Zero Touch Provisioning (ZTP). |

=== "YAML"

    ```yaml
    # OOB management interface settings profiles selected with `mgmt_interface_settings_profile`.
    # Profiles inherit unset settings from their parent profile and the global `mgmt_interface_settings`.
    mgmt_interface_settings_profiles:

        # Management interface settings profile name.
      - profile: <str; length >=1; required; unique>

        # Inherit settings from a parent profile defined under `mgmt_interface_settings_profiles`.
        # The settings from this profile override settings inherited from the parent profile.
        parent_profile: <str; length >=1>

        # Interface description configured on the management interface.
        description: <str; default="OOB_MANAGEMENT">

        # VRF name used for the management interface.
        vrf: <str; default="MGMT">

        # Enable IP routing in the management VRF.
        vrf_routing: <bool; default=False>

        # Name of the management interface (e.g. Management0, Management1).
        interface: <str; default="Management1">

        # Control the management interface shutdown state.
        # - "true": Always shut down the interface, even when management addressing is configured.
        # - "false": Configure "no shutdown" when management addressing is configured; otherwise, generate no interface configuration.
        # - "auto": Configure "no shutdown" when management addressing is configured; otherwise, shut down the interface.
        # Management addressing is determined by node `mgmt_ip` or `ipv6_mgmt_ip`, including DHCP and SLAAC.
        # When shutting down an interface without node management addressing, only its name and shutdown state are configured.
        shutdown: <str; "true" | "false" | "auto"; default="false">

        # LLDP settings for the management interface.
        lldp:

          # Enable LLDP transmission on the management interface.
          transmit: <bool>

          # Enable LLDP reception on the management interface.
          receive: <bool>

          # VLAN ID advertised via LLDP for Zero Touch Provisioning (ZTP).
          ztp_vlan: <int>
    ```
