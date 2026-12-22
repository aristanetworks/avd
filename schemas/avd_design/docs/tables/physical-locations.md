<!--
  ~ Copyright (c) 2026 Arista Networks, Inc.
  ~ Use of this source code is governed by the Apache License 2.0
  ~ that can be found in the LICENSE file.
  -->
=== "Table"

    | Variable | Type | Required | Default | Value Restrictions | Description |
    | -------- | ---- | -------- | ------- | ------------------ | ----------- |
    | [<samp>physical_locations</samp>](## "physical_locations") | List, items: Dictionary |  |  |  | List of physical locations applied to fabric devices using `physical_location`.<br>Physical locations support inheritance using `parent_location`, allowing common physical location settings to be shared and selectively overridden. |
    | [<samp>&nbsp;&nbsp;-&nbsp;name</samp>](## "physical_locations.[].name") | String | Required, Unique |  | Min Length: 1 | Physical location name referenced by `physical_location` or `parent_location`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;parent_location</samp>](## "physical_locations.[].parent_location") | String |  |  | Min Length: 1 | Name of a physical location to inherit settings from. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;site</samp>](## "physical_locations.[].site") | String |  |  | Min Length: 1 | Physical building or data center facility.<br>Used in device metadata, documentation, SNMP location templates and custom CloudVision tags. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;location</samp>](## "physical_locations.[].location") | String |  |  | Min Length: 1 | Room, floor, data hall, or cage within the site.<br>Used in device metadata, documentation, SNMP location templates and custom CloudVision tags. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;row</samp>](## "physical_locations.[].row") | String |  |  | Min Length: 1 | Row within the location.<br>Used in device metadata, documentation, SNMP location templates and custom CloudVision tags. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;rack</samp>](## "physical_locations.[].rack") | String |  |  | Min Length: 1 | Rack within the row, unless overridden on the device.<br>Used in device metadata, documentation, SNMP location templates, CloudVision tags and node ID pool templates. |

=== "YAML"

    ```yaml
    # List of physical locations applied to fabric devices using `physical_location`.
    # Physical locations support inheritance using `parent_location`, allowing common physical location settings to be shared and selectively overridden.
    physical_locations:

        # Physical location name referenced by `physical_location` or `parent_location`.
      - name: <str; length >=1; required; unique>

        # Name of a physical location to inherit settings from.
        parent_location: <str; length >=1>

        # Physical building or data center facility.
        # Used in device metadata, documentation, SNMP location templates and custom CloudVision tags.
        site: <str; length >=1>

        # Room, floor, data hall, or cage within the site.
        # Used in device metadata, documentation, SNMP location templates and custom CloudVision tags.
        location: <str; length >=1>

        # Row within the location.
        # Used in device metadata, documentation, SNMP location templates and custom CloudVision tags.
        row: <str; length >=1>

        # Rack within the row, unless overridden on the device.
        # Used in device metadata, documentation, SNMP location templates, CloudVision tags and node ID pool templates.
        rack: <str; length >=1>
    ```
