<!--
  ~ Copyright (c) 2026 Arista Networks, Inc.
  ~ Use of this source code is governed by the Apache License 2.0
  ~ that can be found in the LICENSE file.
  -->
=== "Table"

    | Variable | Type | Required | Default | Value Restrictions | Description |
    | -------- | ---- | -------- | ------- | ------------------ | ----------- |
    | [<samp>site</samp>](## "site") | String |  |  |  | Physical building or data center facility where the switch is located.<br>Can also be defined in node configuration. The node configuration value takes precedence when both values are set. |
    | [<samp>location</samp>](## "location") | String |  |  |  | Room, floor, data hall, or cage within the site where the switch is located.<br>Can also be defined in node configuration. The node configuration value takes precedence when both values are set. |
    | [<samp>row</samp>](## "row") | String |  |  |  | Row within the location where the switch is located.<br>Can also be defined in node configuration. The node configuration value takes precedence when both values are set. |
    | [<samp>rack</samp>](## "rack") | String |  |  |  | Rack within the row where the switch is located.<br>Can also be defined in node configuration. The node configuration value takes precedence when both values are set.<br>Used for CloudVision topology tags, SNMP location settings, and node ID pool templates that reference `rack`. |
    | [<samp>rack_unit</samp>](## "rack_unit") | String |  |  |  | Rack unit or range of rack units occupied by the switch.<br>Can also be defined in node configuration. The node configuration value takes precedence when both values are set. |

=== "YAML"

    ```yaml
    # Physical building or data center facility where the switch is located.
    # Can also be defined in node configuration. The node configuration value takes precedence when both values are set.
    site: <str>

    # Room, floor, data hall, or cage within the site where the switch is located.
    # Can also be defined in node configuration. The node configuration value takes precedence when both values are set.
    location: <str>

    # Row within the location where the switch is located.
    # Can also be defined in node configuration. The node configuration value takes precedence when both values are set.
    row: <str>

    # Rack within the row where the switch is located.
    # Can also be defined in node configuration. The node configuration value takes precedence when both values are set.
    # Used for CloudVision topology tags, SNMP location settings, and node ID pool templates that reference `rack`.
    rack: <str>

    # Rack unit or range of rack units occupied by the switch.
    # Can also be defined in node configuration. The node configuration value takes precedence when both values are set.
    rack_unit: <str>
    ```
