<!--
  ~ Copyright (c) 2026 Arista Networks, Inc.
  ~ Use of this source code is governed by the Apache License 2.0
  ~ that can be found in the LICENSE file.
  -->
=== "Table"

    | Variable | Type | Required | Default | Value Restrictions | Description |
    | -------- | ---- | -------- | ------- | ------------------ | ----------- |
    | [<samp>ssh_settings</samp>](## "ssh_settings") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;enabled</samp>](## "ssh_settings.enabled") | Boolean |  |  |  | Explicitly enable or disable management ssh for all VRFs. By default EOS enables management ssh for all VRFs. |
    | [<samp>&nbsp;&nbsp;vrfs</samp>](## "ssh_settings.vrfs") | List, items: Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;-&nbsp;name</samp>](## "ssh_settings.vrfs.[].name") | String | Required, Unique |  |  | VRF name.<br>The value will be interpreted according to these rules:<br>- `use_mgmt_interface_vrf` will configure SSH for the VRF set with `mgmt_interface_vrf`.<br>  An error will be raised if `mgmt_ip` or `ipv6_mgmt_ip` are not configured for the device.<br>- `use_inband_mgmt_vrf` will configure SSH for the VRF set with `inband_mgmt_vrf`.<br>  An error will be raised if inband management is not configured for the device.<br>- `use_default_mgmt_method_vrf` will configure the VRF for one of the two options above depending on the value of `default_mgmt_method`.<br>- Any other string will be used directly as the VRF name. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "ssh_settings.vrfs.[].enabled") | Boolean | Required |  |  | Enable SSH in VRF. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ipv4_acl</samp>](## "ssh_settings.vrfs.[].ipv4_acl") | String |  |  |  | IPv4 extended access-list name.<br>For an enabled SSH VRF, when `avd_design_future.configure_ssh_settings_vrfs_ipv4_acl_from_catalog` is enabled, the access-list must be defined under `ipv4_acls`.<br>Otherwise, no catalog entry is required.<br>An error will be raised if both `ipv4_acl` and `ipv4_standard_acl` are set.<br>Field substitution is not supported for SSH references. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ipv4_standard_acl</samp>](## "ssh_settings.vrfs.[].ipv4_standard_acl") | String |  |  |  | IPv4 standard access-list name. For an enabled SSH VRF, the access-list must be defined under `ipv4_standard_acls`.<br>An error will be raised if both `ipv4_acl` and `ipv4_standard_acl` are set. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ipv6_acl</samp>](## "ssh_settings.vrfs.[].ipv6_acl") | String |  |  |  | IPv6 access-list name. |
    | [<samp>&nbsp;&nbsp;idle_timeout</samp>](## "ssh_settings.idle_timeout") | Integer |  |  | Min: 0<br>Max: 86400 | Idle timeout in minutes. |
    | [<samp>&nbsp;&nbsp;login_timeout</samp>](## "ssh_settings.login_timeout") | Integer |  |  | Min: 0<br>Max: 600 | Time in seconds allowed for a user to complete the SSH login before the connection is closed.<br>`0` disables the login timeout and renders `no login timeout`. |
    | [<samp>&nbsp;&nbsp;client_vrfs</samp>](## "ssh_settings.client_vrfs") | List, items: Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;-&nbsp;name</samp>](## "ssh_settings.client_vrfs.[].name") | String | Required, Unique |  |  | VRF name.<br>The value will be interpreted according to these rules:<br>- `use_mgmt_interface_vrf` will configure SSH for the VRF set with `mgmt_interface_vrf`.<br>  An error will be raised if `mgmt_ip` or `ipv6_mgmt_ip` are not configured for the device.<br>- `use_inband_mgmt_vrf` will configure SSH for the VRF set with `inband_mgmt_vrf`.<br>  An error will be raised if inband management is not configured for the device.<br>- `use_default_mgmt_method_vrf` will configure the VRF for one of the two options above depending on the value of `default_mgmt_method`.<br>- Any other string will be used directly as the VRF name. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;source_interface</samp>](## "ssh_settings.client_vrfs.[].source_interface") | String |  |  |  | Source interface to use for IP SSH Client in this VRF.<br>If set, the value is used directly as the source interface name.<br>If not set, the source interface is derived automatically when `name` is set to `use_mgmt_interface_vrf`, `use_inband_mgmt_vrf` or `use_default_mgmt_method_vrf`.<br>For any other `name` value, `source_interface` must be set. |

=== "YAML"

    ```yaml
    ssh_settings:

      # Explicitly enable or disable management ssh for all VRFs. By default EOS enables management ssh for all VRFs.
      enabled: <bool>
      vrfs:

          # VRF name.
          # The value will be interpreted according to these rules:
          # - `use_mgmt_interface_vrf` will configure SSH for the VRF set with `mgmt_interface_vrf`.
          #   An error will be raised if `mgmt_ip` or `ipv6_mgmt_ip` are not configured for the device.
          # - `use_inband_mgmt_vrf` will configure SSH for the VRF set with `inband_mgmt_vrf`.
          #   An error will be raised if inband management is not configured for the device.
          # - `use_default_mgmt_method_vrf` will configure the VRF for one of the two options above depending on the value of `default_mgmt_method`.
          # - Any other string will be used directly as the VRF name.
        - name: <str; required; unique>

          # Enable SSH in VRF.
          enabled: <bool; required>

          # IPv4 extended access-list name.
          # For an enabled SSH VRF, when `avd_design_future.configure_ssh_settings_vrfs_ipv4_acl_from_catalog` is enabled, the access-list must be defined under `ipv4_acls`.
          # Otherwise, no catalog entry is required.
          # An error will be raised if both `ipv4_acl` and `ipv4_standard_acl` are set.
          # Field substitution is not supported for SSH references.
          ipv4_acl: <str>

          # IPv4 standard access-list name. For an enabled SSH VRF, the access-list must be defined under `ipv4_standard_acls`.
          # An error will be raised if both `ipv4_acl` and `ipv4_standard_acl` are set.
          ipv4_standard_acl: <str>

          # IPv6 access-list name.
          ipv6_acl: <str>

      # Idle timeout in minutes.
      idle_timeout: <int; 0-86400>

      # Time in seconds allowed for a user to complete the SSH login before the connection is closed.
      # `0` disables the login timeout and renders `no login timeout`.
      login_timeout: <int; 0-600>
      client_vrfs:

          # VRF name.
          # The value will be interpreted according to these rules:
          # - `use_mgmt_interface_vrf` will configure SSH for the VRF set with `mgmt_interface_vrf`.
          #   An error will be raised if `mgmt_ip` or `ipv6_mgmt_ip` are not configured for the device.
          # - `use_inband_mgmt_vrf` will configure SSH for the VRF set with `inband_mgmt_vrf`.
          #   An error will be raised if inband management is not configured for the device.
          # - `use_default_mgmt_method_vrf` will configure the VRF for one of the two options above depending on the value of `default_mgmt_method`.
          # - Any other string will be used directly as the VRF name.
        - name: <str; required; unique>

          # Source interface to use for IP SSH Client in this VRF.
          # If set, the value is used directly as the source interface name.
          # If not set, the source interface is derived automatically when `name` is set to `use_mgmt_interface_vrf`, `use_inband_mgmt_vrf` or `use_default_mgmt_method_vrf`.
          # For any other `name` value, `source_interface` must be set.
          source_interface: <str>
    ```
