<!--
  ~ Copyright (c) 2026 Arista Networks, Inc.
  ~ Use of this source code is governed by the Apache License 2.0
  ~ that can be found in the LICENSE file.
  -->
=== "Table"

    | Variable | Type | Required | Default | Value Restrictions | Description |
    | -------- | ---- | -------- | ------- | ------------------ | ----------- |
    | [<samp>spanning_tree_settings_profiles</samp>](## "spanning_tree_settings_profiles") | List, items: Dictionary |  |  |  | List of spanning-tree settings profiles that can be applied to devices using `spanning_tree_settings_profile` under node type settings.<br>Profiles inherit from global `spanning_tree_settings` and can override settings inherited from a `parent_profile`. |
    | [<samp>&nbsp;&nbsp;-&nbsp;profile</samp>](## "spanning_tree_settings_profiles.[].profile") | String | Required, Unique |  | Min Length: 1 | Spanning-tree settings profile name. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;parent_profile</samp>](## "spanning_tree_settings_profiles.[].parent_profile") | String |  |  | Min Length: 1 | Inherit settings from a parent profile defined under `spanning_tree_settings_profiles`.<br>The settings from this profile override settings inherited from the parent profile. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;mode</samp>](## "spanning_tree_settings_profiles.[].mode") | String |  |  | Valid Values:<br>- <code>mstp</code><br>- <code>rstp</code><br>- <code>rapid-pvst</code><br>- <code>none</code> | Spanning tree operating mode.<br>'spanning_tree_mode' can also be set under node type settings.<br>If both are set, the setting under node type settings takes precedence. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;priority</samp>](## "spanning_tree_settings_profiles.[].priority") | Integer |  | `32768` |  | Spanning-tree priority configured for the selected mode.<br>For 'rapid-pvst' the priority can also be set per VLAN under network services.<br>'spanning_tree_priority' can also be set under node type settings.<br>If both are set, the setting under node type settings takes precedence. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;port_id_allocation_port_channel_range</samp>](## "spanning_tree_settings_profiles.[].port_id_allocation_port_channel_range") | Dictionary |  |  |  | Specify range of port-ids to reserve for port-channels.<br>'spanning_tree_port_id_allocation_port_channel_range' can also be set under node type settings.<br>If both are set, the setting under node type settings takes precedence. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;minimum</samp>](## "spanning_tree_settings_profiles.[].port_id_allocation_port_channel_range.minimum") | Integer | Required |  | Min: 1<br>Max: 2048 | Specify minimum value for reserved range. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;maximum</samp>](## "spanning_tree_settings_profiles.[].port_id_allocation_port_channel_range.maximum") | Integer | Required |  | Min: 1<br>Max: 2048 | Specify maximum value for reserved range. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;loop_guard_default</samp>](## "spanning_tree_settings_profiles.[].loop_guard_default") | Boolean |  | `False` |  | Enable loopguard by default on all ports. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;edge_port_bpduguard_default</samp>](## "spanning_tree_settings_profiles.[].edge_port_bpduguard_default") | Boolean |  | `False` |  | Enable BPDU Guard on portfast interfaces. |

=== "YAML"

    ```yaml
    # List of spanning-tree settings profiles that can be applied to devices using `spanning_tree_settings_profile` under node type settings.
    # Profiles inherit from global `spanning_tree_settings` and can override settings inherited from a `parent_profile`.
    spanning_tree_settings_profiles:

        # Spanning-tree settings profile name.
      - profile: <str; length >=1; required; unique>

        # Inherit settings from a parent profile defined under `spanning_tree_settings_profiles`.
        # The settings from this profile override settings inherited from the parent profile.
        parent_profile: <str; length >=1>

        # Spanning tree operating mode.
        # 'spanning_tree_mode' can also be set under node type settings.
        # If both are set, the setting under node type settings takes precedence.
        mode: <str; "mstp" | "rstp" | "rapid-pvst" | "none">

        # Spanning-tree priority configured for the selected mode.
        # For 'rapid-pvst' the priority can also be set per VLAN under network services.
        # 'spanning_tree_priority' can also be set under node type settings.
        # If both are set, the setting under node type settings takes precedence.
        priority: <int; default=32768>

        # Specify range of port-ids to reserve for port-channels.
        # 'spanning_tree_port_id_allocation_port_channel_range' can also be set under node type settings.
        # If both are set, the setting under node type settings takes precedence.
        port_id_allocation_port_channel_range:

          # Specify minimum value for reserved range.
          minimum: <int; 1-2048; required>

          # Specify maximum value for reserved range.
          maximum: <int; 1-2048; required>

        # Enable loopguard by default on all ports.
        loop_guard_default: <bool; default=False>

        # Enable BPDU Guard on portfast interfaces.
        edge_port_bpduguard_default: <bool; default=False>
    ```
