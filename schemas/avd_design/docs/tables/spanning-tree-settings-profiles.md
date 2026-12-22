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
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;mst</samp>](## "spanning_tree_settings_profiles.[].mst") | Dictionary |  |  |  | MST region and instance settings applied in MSTP mode. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;name</samp>](## "spanning_tree_settings_profiles.[].mst.name") | String |  |  | Min Length: 1 | MST region name. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;revision</samp>](## "spanning_tree_settings_profiles.[].mst.revision") | Integer |  |  | Min: 0<br>Max: 65535 | MST region revision. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;instances</samp>](## "spanning_tree_settings_profiles.[].mst.instances") | List, items: Dictionary |  |  |  | MST instances with VLAN mappings and per-device priorities. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;-&nbsp;id</samp>](## "spanning_tree_settings_profiles.[].mst.instances.[].id") | Integer | Required, Unique |  | Min: 1<br>Max: 4094 | MST instance ID. Instance 0 uses the effective device priority. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;vlans</samp>](## "spanning_tree_settings_profiles.[].mst.instances.[].vlans") | String |  |  | Pattern: `[ \t]*[0-9]{1,4}(?:[ \t]*-[ \t]*[0-9]{1,4})?(?:[ \t]*,[ \t]*[0-9]{1,4}(?:[ \t]*-[ \t]*[0-9]{1,4})?)*[ \t]*` | Comma-separated VLAN IDs or inclusive ranges within 1-4094, such as '10-19,30'.<br>VLANs must be unique across instances. Each instance must have a mapping after profile inheritance. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;priority</samp>](## "spanning_tree_settings_profiles.[].mst.instances.[].priority") | Integer |  |  | Valid Values:<br>- <code>0</code><br>- <code>4096</code><br>- <code>8192</code><br>- <code>12288</code><br>- <code>16384</code><br>- <code>20480</code><br>- <code>24576</code><br>- <code>28672</code><br>- <code>32768</code><br>- <code>36864</code><br>- <code>40960</code><br>- <code>45056</code><br>- <code>49152</code><br>- <code>53248</code><br>- <code>57344</code><br>- <code>61440</code> | MST instance priority in increments of 4096. Defaults to the effective device spanning-tree priority. |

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

        # MST region and instance settings applied in MSTP mode.
        mst:

          # MST region name.
          name: <str; length >=1>

          # MST region revision.
          revision: <int; 0-65535>

          # MST instances with VLAN mappings and per-device priorities.
          instances:

              # MST instance ID. Instance 0 uses the effective device priority.
            - id: <int; 1-4094; required; unique>

              # Comma-separated VLAN IDs or inclusive ranges within 1-4094, such as '10-19,30'.
              # VLANs must be unique across instances. Each instance must have a mapping after profile inheritance.
              vlans: <str>

              # MST instance priority in increments of 4096. Defaults to the effective device spanning-tree priority.
              priority: <int; 0 | 4096 | 8192 | 12288 | 16384 | 20480 | 24576 | 28672 | 32768 | 36864 | 40960 | 45056 | 49152 | 53248 | 57344 | 61440>
    ```
