<!--
  ~ Copyright (c) 2026 Arista Networks, Inc.
  ~ Use of this source code is governed by the Apache License 2.0
  ~ that can be found in the LICENSE file.
  -->
=== "Table"

    | Variable | Type | Required | Default | Value Restrictions | Description |
    | -------- | ---- | -------- | ------- | ------------------ | ----------- |
    | [<samp>mac_acls</samp>](## "mac_acls") | List, items: Dictionary |  |  |  | MAC access-lists.<br>These can be referenced under `network_ports/connected_endpoints`.<br>Monitor sessions can also reference MAC access-lists via `source_settings.access_group` or `session_settings.access_group` when `avd_design_future.configure_monitor_session_mac_acl_from_catalog` is enabled and the access-group `type` is `mac`.<br>A MAC ACL is only configured when it is referenced. |
    | [<samp>&nbsp;&nbsp;-&nbsp;name</samp>](## "mac_acls.[].name") | String | Required, Unique |  |  | Access-list name. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;counters_per_entry</samp>](## "mac_acls.[].counters_per_entry") | Boolean |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;entries</samp>](## "mac_acls.[].entries") | List, items: Dictionary |  |  |  | For each entry action or remark must be set. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;-&nbsp;sequence</samp>](## "mac_acls.[].entries.[].sequence") | Integer |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;action</samp>](## "mac_acls.[].entries.[].action") | String |  |  | Valid Values:<br>- <code>permit</code><br>- <code>deny</code> |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;remark</samp>](## "mac_acls.[].entries.[].remark") | String |  |  |  | Remark.<br>Fields `source`, `source_wildcard`, `destination` and `destination_wildcard`<br>are ignored when `remark` is set. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;source</samp>](## "mac_acls.[].entries.[].source") | String |  |  |  | Source mac-address.<br>This can be `any` or a MAC address. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;source_wildcard</samp>](## "mac_acls.[].entries.[].source_wildcard") | String |  |  |  | Wildcard bits for source MAC address.<br>Required when `source` is not `any`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;destination</samp>](## "mac_acls.[].entries.[].destination") | String |  |  |  | Destination MAC address.<br>This can be `any` or a MAC address. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;destination_wildcard</samp>](## "mac_acls.[].entries.[].destination_wildcard") | String |  |  |  | Wildcard bits for destination MAC address.<br>Required when `destination` is not `any`. |

=== "YAML"

    ```yaml
    # MAC access-lists.
    # These can be referenced under `network_ports/connected_endpoints`.
    # Monitor sessions can also reference MAC access-lists via `source_settings.access_group` or `session_settings.access_group` when `avd_design_future.configure_monitor_session_mac_acl_from_catalog` is enabled and the access-group `type` is `mac`.
    # A MAC ACL is only configured when it is referenced.
    mac_acls:

        # Access-list name.
      - name: <str; required; unique>
        counters_per_entry: <bool>

        # For each entry action or remark must be set.
        entries:
          - sequence: <int>
            action: <str; "permit" | "deny">

            # Remark.
            # Fields `source`, `source_wildcard`, `destination` and `destination_wildcard`
            # are ignored when `remark` is set.
            remark: <str>

            # Source mac-address.
            # This can be `any` or a MAC address.
            source: <str>

            # Wildcard bits for source MAC address.
            # Required when `source` is not `any`.
            source_wildcard: <str>

            # Destination MAC address.
            # This can be `any` or a MAC address.
            destination: <str>

            # Wildcard bits for destination MAC address.
            # Required when `destination` is not `any`.
            destination_wildcard: <str>
    ```
