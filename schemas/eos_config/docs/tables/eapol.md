<!--
  ~ Copyright (c) 2026 Arista Networks, Inc.
  ~ Use of this source code is governed by the Apache License 2.0
  ~ that can be found in the LICENSE file.
  -->
=== "Table"

    | Variable | Type | Required | Default | Value Restrictions | Description |
    | -------- | ---- | -------- | ------- | ------------------ | ----------- |
    | [<samp>eapol</samp>](## "eapol") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;mac_destination_rx_physical</samp>](## "eapol.mac_destination_rx_physical") | Boolean |  |  |  | Enable receiving EAPoL frames addressed to the physical interface MAC address.<br>Configure the profile receive setting separately with `mac_security.profiles[].eapol.mac_destination_rx_physical_only`.<br> |

=== "YAML"

    ```yaml
    eapol:

      # Enable receiving EAPoL frames addressed to the physical interface MAC address.
      # Configure the profile receive setting separately with `mac_security.profiles[].eapol.mac_destination_rx_physical_only`.
      mac_destination_rx_physical: <bool>
    ```
