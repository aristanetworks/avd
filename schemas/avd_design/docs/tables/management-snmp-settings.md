<!--
  ~ Copyright (c) 2026 Arista Networks, Inc.
  ~ Use of this source code is governed by the Apache License 2.0
  ~ that can be found in the LICENSE file.
  -->
=== "Table"

    | Variable | Type | Required | Default | Value Restrictions | Description |
    | -------- | ---- | -------- | ------- | ------------------ | ----------- |
    | [<samp>snmp_settings</samp>](## "snmp_settings") | Dictionary |  |  |  | SNMP settings.<br>Configuration of remote SNMP engine IDs are currently only possible using `structured_config`. |
    | [<samp>&nbsp;&nbsp;contact</samp>](## "snmp_settings.contact") | String |  |  |  | SNMP contact. |
    | [<samp>&nbsp;&nbsp;location</samp>](## "snmp_settings.location") | Boolean |  | `False` |  | Enables SNMP location using `location_template` value. |
    | [<samp>&nbsp;&nbsp;location_template</samp>](## "snmp_settings.location_template") | String |  | `{fabric_name} {dc_name?> }{pod_name?> }{rack?> }{hostname}` |  | Customize the SNMP location description.<br>The available template fields are:<br>  - fabric_name: The logical name of the fabric.<br>  - dc_name: The name of the data center associated with the fabric.<br>  - pod_name: The pod or cluster grouping within the data center.<br>  - site: Physical building or data center facility where the switch is located.<br>  - location: Room, floor, data hall, or cage within the site where the switch is located.<br>  - row: Row within the location where the switch is located.<br>  - rack: Physical rack location of switch.<br>  - rack_unit: Rack unit or range of rack units occupied by the switch.<br>  - hostname: Hostname used in inventory.<br>The `site`, `location`, `row`, and `rack` values are inherited from the device's `physical_location`.<br>Local node configuration overrides the inherited `rack` and supplies `rack_unit`. |
    | [<samp>&nbsp;&nbsp;vrfs</samp>](## "snmp_settings.vrfs") | List, items: Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;-&nbsp;name</samp>](## "snmp_settings.vrfs.[].name") | String | Required, Unique |  |  | VRF name.<br>The value will be interpreted according to these rules:<br>- `use_mgmt_interface_vrf` will configure the SNMP ACL under the VRF set with `mgmt_interface_vrf`.<br>  An error will be raised if `mgmt_ip` or `ipv6_mgmt_ip` are not configured for the device.<br>- `use_inband_mgmt_vrf` will configure the SNMP ACL under the VRF set with `inband_mgmt_vrf`.<br>  An error will be raised if inband management is not configured for the device.<br>- `use_default_mgmt_method_vrf` will configure the SNMP ACL under the VRF for one of the two options above depending on the value of `default_mgmt_method`.<br>- Any other string will be used directly as the VRF name. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enable</samp>](## "snmp_settings.vrfs.[].enable") | Boolean |  |  |  | Enable/disable SNMP for this VRF. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;source_interface</samp>](## "snmp_settings.vrfs.[].source_interface") | String |  |  |  | Source interface to use for SNMP hosts in this VRF.<br>If not set, the source interface may be set automatically when VRF is set to `use_mgmt_interface_vrf`, `use_inband_mgmt_vrf` or `use_default_mgmt_method_vrf`.<br>If set for the VRFs defined by `mgmt_interface_vrf` or `inband_mgmt_vrf`, this setting will take precedence. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ipv4_acl</samp>](## "snmp_settings.vrfs.[].ipv4_acl") | String |  |  |  | IPv4 extended access-list name.<br>Requires `enable` to be explicitly set to `true` or `false`, otherwise this ACL is not configured.<br>When `avd_design_future.configure_snmp_settings_vrfs_ipv4_acl_from_catalog` is enabled, the access-list must be defined under `ipv4_acls`.<br>Otherwise, no catalog entry is required.<br>An error will be raised if both `ipv4_acl` and `ipv4_standard_acl` are set.<br>Field substitution is not supported for SNMP references. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ipv4_standard_acl</samp>](## "snmp_settings.vrfs.[].ipv4_standard_acl") | String |  |  |  | IPv4 standard access-list name. The access-list must be defined under `ipv4_standard_acls`.<br>Requires `enable` to be explicitly set to `true` or `false`, otherwise this ACL is not configured.<br>An error will be raised if both `ipv4_acl` and `ipv4_standard_acl` are set. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ipv6_acl</samp>](## "snmp_settings.vrfs.[].ipv6_acl") | String |  |  |  | IPv6 access-list name. |
    | [<samp>&nbsp;&nbsp;compute_local_engineid</samp>](## "snmp_settings.compute_local_engineid") | Boolean |  | `False` |  | Generate a local engineId for SNMP using the 'compute_local_engineid_source' method.<br> |
    | [<samp>&nbsp;&nbsp;compute_local_engineid_source</samp>](## "snmp_settings.compute_local_engineid_source") | String |  | `rfc3411_type5` | Valid Values:<br>- <code>rfc3411_type5</code><br>- <code>rfc3411_type3</code><br>- <code>system_mac</code><br>- <code>hostname_and_ip</code> | `compute_local_engineid_source` supports:<br>- `rfc3411_type5` use the value of `local_engineid_ip` to find the mgmt ip and calculate an RFC3411 compliant Engine ID based on 8000757105 + sha1(hostname + local_engineid_ip)<br>- `rfc3411_type3` generate an RFC3411 type 3 compliant Engine ID.<br>  To use this, `system_mac_address` MUST be set for the device.<br>  The formula is 8000757103 + system_mac_address.<br>- `system_mac` generate the Engine ID similar to the default EOS behavior.<br>  To use this, `system_mac_address` MUST be set for the device.<br>  The formula is f5717f + system_mac_address + 00.<br>- `hostname_and_ip` generate a local engineId for SNMP by hashing via SHA1 the string generated via the concatenation of the hostname plus the out-of-band management IP.<br>    sha1(hostname + mgmt_ip)<br>  `local_engineid_ip` does not have any effect when using `compute_local_engineid_source: hostname_and_ip`.<br>  Note that this is a legacy method kept for backward compatibility; it does not follow RFC 3411 and does not properly support in-band management. |
    | [<samp>&nbsp;&nbsp;local_engineid_ip</samp>](## "snmp_settings.local_engineid_ip") | String |  | `use_default_mgmt_method_interface` |  | The IP to use when computing the engine ID when `compute_local_engineid_source: rfc3411_type5`.<br>The value will be interpreted according to these rules:<br>- `use_mgmt_interface` will use the Out-of-band interface IP or IPv6.<br>  The order of preference is first `mgmt_ip` and then `ipv6_mgmt_ip`.<br>  An error will be raised if neither are configured for the device.<br>- `use_inband_mgmt_interface` will use the inband management IP.<br>  An error will be raised if inband management is not configured for the device.<br>- `use_default_mgmt_method_interface` will use the IP for one of the two options above depending on the value of `default_mgmt_method`.<br>- Any other string will be used directly as the IP (it can be IP or IPv6).<br> |
    | [<samp>&nbsp;&nbsp;compute_v3_user_localized_key</samp>](## "snmp_settings.compute_v3_user_localized_key") | Boolean |  | `False` |  | Requires compute_local_engineid to be `true`.<br>If enabled, the SNMPv3 passphrases for auth and priv are transformed using RFC 2574, matching the value they would take in EOS CLI.<br>The algorithm requires a local engineId, which is unknown to AVD, hence the necessity to generate one beforehand.<br> |
    | [<samp>&nbsp;&nbsp;users</samp>](## "snmp_settings.users") | List, items: Dictionary |  |  |  | Configuration of local SNMP users.<br>Configuration of remote SNMP users are currently only possible using `structured_config`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;-&nbsp;name</samp>](## "snmp_settings.users.[].name") | String |  |  |  | Username. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;group</samp>](## "snmp_settings.users.[].group") | String |  |  |  | Group name. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;version</samp>](## "snmp_settings.users.[].version") | String |  |  | Valid Values:<br>- <code>v1</code><br>- <code>v2c</code><br>- <code>v3</code> |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;auth</samp>](## "snmp_settings.users.[].auth") | String |  |  | Valid Values:<br>- <code>md5</code><br>- <code>sha</code><br>- <code>sha256</code><br>- <code>sha384</code><br>- <code>sha512</code> |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;auth_passphrase</samp>](## "snmp_settings.users.[].auth_passphrase") | String |  |  |  | Cleartext passphrase so the recommendation is to use vault. Requires 'auth' to be set. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;key_type</samp>](## "snmp_settings.users.[].key_type") | String |  | `disabled` | Valid Values:<br>- <code>disabled</code><br>- <code>7</code> | Key type for the computed localized SNMPv3 auth and priv keys.<br>Used only when `compute_v3_user_localized_key` is `true`.<br>Supported starting 4.33.10M, 4.34.8M, 4.35.6M, and 4.36.2F.<br>When set to `7`, AVD renders the computed localized keys using EOS `key <type> <key>` syntax for both auth and priv.<br>- `disabled`: Use legacy syntax without key type (auth_passphrase rendered directly). Default for backward compatibility.<br>- `7`: Type-7 encrypted (HIDDEN) key. AVD applies Type-7 obfuscation to the computed localized key before rendering. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;priv</samp>](## "snmp_settings.users.[].priv") | String |  |  | Valid Values:<br>- <code>des</code><br>- <code>aes</code><br>- <code>aes192</code><br>- <code>aes256</code> |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;priv_passphrase</samp>](## "snmp_settings.users.[].priv_passphrase") | String |  |  |  | Cleartext passphrase so the recommendation is to use vault. Requires 'priv' to be set. |
    | [<samp>&nbsp;&nbsp;hosts</samp>](## "snmp_settings.hosts") | List, items: Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;-&nbsp;host</samp>](## "snmp_settings.hosts.[].host") | String |  |  |  | Host IP address or name. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;vrf</samp>](## "snmp_settings.hosts.[].vrf") | String |  |  |  | VRF Name.<br>The value of `vrf` will be interpreted according to these rules:<br>- `use_mgmt_interface_vrf` will configure the SNMP host under the VRF set with `mgmt_interface_vrf` and set the `mgmt_interface` as SNMP source-interface.<br>  An error will be raised if `mgmt_ip` or `ipv6_mgmt_ip` are not configured for the device.<br>- `use_inband_mgmt_vrf` will configure the SNMP host under the VRF set with `inband_mgmt_vrf` and set the `inband_mgmt_interface` as SNMP source-interface.<br>  An error will be raised if inband management is not configured for the device.<br>- `use_default_mgmt_method_vrf` will configure the SNMP host under the VRF and set the source-interface for one of the two options above depending on the value of `default_mgmt_method`.<br>- Any other string will be used directly as the VRF name. Remember to set the `snmp_settings.vrfs[].source_interface` if needed. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;use_mgmt_interface_vrf</samp>](## "snmp_settings.hosts.[].use_mgmt_interface_vrf") <span style="color:red">removed</span> | Boolean |  |  |  | <span style="color:red">This key was removed. Support was removed in AVD version 6.0.0. Use <samp>vrf: "use_mgmt_interface_vrf"</samp> instead.</span> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;use_inband_mgmt_vrf</samp>](## "snmp_settings.hosts.[].use_inband_mgmt_vrf") <span style="color:red">removed</span> | Boolean |  |  |  | <span style="color:red">This key was removed. Support was removed in AVD version 6.0.0. Use <samp>vrf: "use_inband_mgmt_vrf"</samp> instead.</span> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;version</samp>](## "snmp_settings.hosts.[].version") | String |  |  | Valid Values:<br>- <code>1</code><br>- <code>2c</code><br>- <code>3</code> |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;community</samp>](## "snmp_settings.hosts.[].community") | String |  |  |  | Community name. Required with version "1" or "2c". |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;users</samp>](## "snmp_settings.hosts.[].users") | List, items: Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;-&nbsp;username</samp>](## "snmp_settings.hosts.[].users.[].username") | String |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;authentication_level</samp>](## "snmp_settings.hosts.[].users.[].authentication_level") | String |  |  | Valid Values:<br>- <code>auth</code><br>- <code>noauth</code><br>- <code>priv</code> |  |
    | [<samp>&nbsp;&nbsp;communities</samp>](## "snmp_settings.communities") | List, items: Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;-&nbsp;name</samp>](## "snmp_settings.communities.[].name") | String | Required, Unique |  |  | Community name. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;access</samp>](## "snmp_settings.communities.[].access") | String |  |  | Valid Values:<br>- <code>ro</code><br>- <code>rw</code> |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;access_list_ipv4</samp>](## "snmp_settings.communities.[].access_list_ipv4") <span style="color:red">deprecated</span> | Dictionary |  |  |  | <span style="color:red">This key is deprecated. Support will be removed in AVD version 7.0.0. Use <samp>ipv4_standard_acl</samp> instead.</span> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;name</samp>](## "snmp_settings.communities.[].access_list_ipv4.name") | String |  |  |  | IPv4 access list name. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ipv4_standard_acl</samp>](## "snmp_settings.communities.[].ipv4_standard_acl") | String |  |  |  | IPv4 standard access list name. The access-list must be defined under `ipv4_standard_acls`. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;access_list_ipv6</samp>](## "snmp_settings.communities.[].access_list_ipv6") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;name</samp>](## "snmp_settings.communities.[].access_list_ipv6.name") | String |  |  |  | IPv6 access list name. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;view</samp>](## "snmp_settings.communities.[].view") | String |  |  |  |  |
    | [<samp>&nbsp;&nbsp;views</samp>](## "snmp_settings.views") | List, items: Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;-&nbsp;name</samp>](## "snmp_settings.views.[].name") | String |  |  |  | SNMP view name. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;mib_family_name</samp>](## "snmp_settings.views.[].mib_family_name") | String |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;included</samp>](## "snmp_settings.views.[].included") | Boolean |  |  |  |  |
    | [<samp>&nbsp;&nbsp;groups</samp>](## "snmp_settings.groups") | List, items: Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;-&nbsp;name</samp>](## "snmp_settings.groups.[].name") | String |  |  |  | Group name. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;version</samp>](## "snmp_settings.groups.[].version") | String |  |  | Valid Values:<br>- <code>v1</code><br>- <code>v2c</code><br>- <code>v3</code> |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;authentication</samp>](## "snmp_settings.groups.[].authentication") | String |  |  | Valid Values:<br>- <code>auth</code><br>- <code>noauth</code><br>- <code>priv</code> |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;read</samp>](## "snmp_settings.groups.[].read") | String |  |  |  | Read view. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;write</samp>](## "snmp_settings.groups.[].write") | String |  |  |  | Write view. |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;notify</samp>](## "snmp_settings.groups.[].notify") | String |  |  |  | Notify view. |
    | [<samp>&nbsp;&nbsp;traps</samp>](## "snmp_settings.traps") | Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;enable</samp>](## "snmp_settings.traps.enable") | Boolean |  |  |  | Enable or disable all snmp-traps.<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;snmp_traps</samp>](## "snmp_settings.traps.snmp_traps") | List, items: Dictionary |  |  |  |  |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;-&nbsp;name</samp>](## "snmp_settings.traps.snmp_traps.[].name") | String |  |  |  | Enable or disable specific snmp-traps and their sub_traps.<br>Examples:<br>- "bgp"<br>- "bgp established"<br> |
    | [<samp>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;enabled</samp>](## "snmp_settings.traps.snmp_traps.[].enabled") | Boolean |  |  |  | The trap is enabled unless this is set to false. |
    | [<samp>&nbsp;&nbsp;enable_mgmt_interface_vrf</samp>](## "snmp_settings.enable_mgmt_interface_vrf") <span style="color:red">removed</span> | Boolean |  |  |  | <span style="color:red">This key was removed. Support was removed in AVD version 6.0.0. Use <samp>vrfs[name="use_mgmt_interface_vrf"].enable</samp> instead.</span> |
    | [<samp>&nbsp;&nbsp;enable_inband_mgmt_vrf</samp>](## "snmp_settings.enable_inband_mgmt_vrf") <span style="color:red">removed</span> | Boolean |  |  |  | <span style="color:red">This key was removed. Support was removed in AVD version 6.0.0. Use <samp>vrfs[name="use_inband_mgmt_vrf"].enable</samp> instead.</span> |
    | [<samp>&nbsp;&nbsp;ipv4_acls</samp>](## "snmp_settings.ipv4_acls") <span style="color:red">removed</span> | List |  |  |  | <span style="color:red">This key was removed. Support was removed in AVD version 6.0.0. Use <samp>vrfs[].ipv4_acl</samp> instead.</span> |
    | [<samp>&nbsp;&nbsp;ipv6_acls</samp>](## "snmp_settings.ipv6_acls") <span style="color:red">removed</span> | List |  |  |  | <span style="color:red">This key was removed. Support was removed in AVD version 6.0.0. Use <samp>vrfs[].ipv6_acl</samp> instead.</span> |

=== "YAML"

    ```yaml
    # SNMP settings.
    # Configuration of remote SNMP engine IDs are currently only possible using `structured_config`.
    snmp_settings:

      # SNMP contact.
      contact: <str>

      # Enables SNMP location using `location_template` value.
      location: <bool; default=False>

      # Customize the SNMP location description.
      # The available template fields are:
      #   - fabric_name: The logical name of the fabric.
      #   - dc_name: The name of the data center associated with the fabric.
      #   - pod_name: The pod or cluster grouping within the data center.
      #   - site: Physical building or data center facility where the switch is located.
      #   - location: Room, floor, data hall, or cage within the site where the switch is located.
      #   - row: Row within the location where the switch is located.
      #   - rack: Physical rack location of switch.
      #   - rack_unit: Rack unit or range of rack units occupied by the switch.
      #   - hostname: Hostname used in inventory.
      # The `site`, `location`, `row`, and `rack` values are inherited from the device's `physical_location`.
      # Local node configuration overrides the inherited `rack` and supplies `rack_unit`.
      location_template: <str; default="{fabric_name} {dc_name?> }{pod_name?> }{rack?> }{hostname}">
      vrfs:

          # VRF name.
          # The value will be interpreted according to these rules:
          # - `use_mgmt_interface_vrf` will configure the SNMP ACL under the VRF set with `mgmt_interface_vrf`.
          #   An error will be raised if `mgmt_ip` or `ipv6_mgmt_ip` are not configured for the device.
          # - `use_inband_mgmt_vrf` will configure the SNMP ACL under the VRF set with `inband_mgmt_vrf`.
          #   An error will be raised if inband management is not configured for the device.
          # - `use_default_mgmt_method_vrf` will configure the SNMP ACL under the VRF for one of the two options above depending on the value of `default_mgmt_method`.
          # - Any other string will be used directly as the VRF name.
        - name: <str; required; unique>

          # Enable/disable SNMP for this VRF.
          enable: <bool>

          # Source interface to use for SNMP hosts in this VRF.
          # If not set, the source interface may be set automatically when VRF is set to `use_mgmt_interface_vrf`, `use_inband_mgmt_vrf` or `use_default_mgmt_method_vrf`.
          # If set for the VRFs defined by `mgmt_interface_vrf` or `inband_mgmt_vrf`, this setting will take precedence.
          source_interface: <str>

          # IPv4 extended access-list name.
          # Requires `enable` to be explicitly set to `true` or `false`, otherwise this ACL is not configured.
          # When `avd_design_future.configure_snmp_settings_vrfs_ipv4_acl_from_catalog` is enabled, the access-list must be defined under `ipv4_acls`.
          # Otherwise, no catalog entry is required.
          # An error will be raised if both `ipv4_acl` and `ipv4_standard_acl` are set.
          # Field substitution is not supported for SNMP references.
          ipv4_acl: <str>

          # IPv4 standard access-list name. The access-list must be defined under `ipv4_standard_acls`.
          # Requires `enable` to be explicitly set to `true` or `false`, otherwise this ACL is not configured.
          # An error will be raised if both `ipv4_acl` and `ipv4_standard_acl` are set.
          ipv4_standard_acl: <str>

          # IPv6 access-list name.
          ipv6_acl: <str>

      # Generate a local engineId for SNMP using the 'compute_local_engineid_source' method.
      compute_local_engineid: <bool; default=False>

      # `compute_local_engineid_source` supports:
      # - `rfc3411_type5` use the value of `local_engineid_ip` to find the mgmt ip and calculate an RFC3411 compliant Engine ID based on 8000757105 + sha1(hostname + local_engineid_ip)
      # - `rfc3411_type3` generate an RFC3411 type 3 compliant Engine ID.
      #   To use this, `system_mac_address` MUST be set for the device.
      #   The formula is 8000757103 + system_mac_address.
      # - `system_mac` generate the Engine ID similar to the default EOS behavior.
      #   To use this, `system_mac_address` MUST be set for the device.
      #   The formula is f5717f + system_mac_address + 00.
      # - `hostname_and_ip` generate a local engineId for SNMP by hashing via SHA1 the string generated via the concatenation of the hostname plus the out-of-band management IP.
      #     sha1(hostname + mgmt_ip)
      #   `local_engineid_ip` does not have any effect when using `compute_local_engineid_source: hostname_and_ip`.
      #   Note that this is a legacy method kept for backward compatibility; it does not follow RFC 3411 and does not properly support in-band management.
      compute_local_engineid_source: <str; "rfc3411_type5" | "rfc3411_type3" | "system_mac" | "hostname_and_ip"; default="rfc3411_type5">

      # The IP to use when computing the engine ID when `compute_local_engineid_source: rfc3411_type5`.
      # The value will be interpreted according to these rules:
      # - `use_mgmt_interface` will use the Out-of-band interface IP or IPv6.
      #   The order of preference is first `mgmt_ip` and then `ipv6_mgmt_ip`.
      #   An error will be raised if neither are configured for the device.
      # - `use_inband_mgmt_interface` will use the inband management IP.
      #   An error will be raised if inband management is not configured for the device.
      # - `use_default_mgmt_method_interface` will use the IP for one of the two options above depending on the value of `default_mgmt_method`.
      # - Any other string will be used directly as the IP (it can be IP or IPv6).
      local_engineid_ip: <str; default="use_default_mgmt_method_interface">

      # Requires compute_local_engineid to be `true`.
      # If enabled, the SNMPv3 passphrases for auth and priv are transformed using RFC 2574, matching the value they would take in EOS CLI.
      # The algorithm requires a local engineId, which is unknown to AVD, hence the necessity to generate one beforehand.
      compute_v3_user_localized_key: <bool; default=False>

      # Configuration of local SNMP users.
      # Configuration of remote SNMP users are currently only possible using `structured_config`.
      users:

          # Username.
        - name: <str>

          # Group name.
          group: <str>
          version: <str; "v1" | "v2c" | "v3">
          auth: <str; "md5" | "sha" | "sha256" | "sha384" | "sha512">

          # Cleartext passphrase so the recommendation is to use vault. Requires 'auth' to be set.
          auth_passphrase: <str>

          # Key type for the computed localized SNMPv3 auth and priv keys.
          # Used only when `compute_v3_user_localized_key` is `true`.
          # Supported starting 4.33.10M, 4.34.8M, 4.35.6M, and 4.36.2F.
          # When set to `7`, AVD renders the computed localized keys using EOS `key <type> <key>` syntax for both auth and priv.
          # - `disabled`: Use legacy syntax without key type (auth_passphrase rendered directly). Default for backward compatibility.
          # - `7`: Type-7 encrypted (HIDDEN) key. AVD applies Type-7 obfuscation to the computed localized key before rendering.
          key_type: <str; "disabled" | "7"; default="disabled">
          priv: <str; "des" | "aes" | "aes192" | "aes256">

          # Cleartext passphrase so the recommendation is to use vault. Requires 'priv' to be set.
          priv_passphrase: <str>
      hosts:

          # Host IP address or name.
        - host: <str>

          # VRF Name.
          # The value of `vrf` will be interpreted according to these rules:
          # - `use_mgmt_interface_vrf` will configure the SNMP host under the VRF set with `mgmt_interface_vrf` and set the `mgmt_interface` as SNMP source-interface.
          #   An error will be raised if `mgmt_ip` or `ipv6_mgmt_ip` are not configured for the device.
          # - `use_inband_mgmt_vrf` will configure the SNMP host under the VRF set with `inband_mgmt_vrf` and set the `inband_mgmt_interface` as SNMP source-interface.
          #   An error will be raised if inband management is not configured for the device.
          # - `use_default_mgmt_method_vrf` will configure the SNMP host under the VRF and set the source-interface for one of the two options above depending on the value of `default_mgmt_method`.
          # - Any other string will be used directly as the VRF name. Remember to set the `snmp_settings.vrfs[].source_interface` if needed.
          vrf: <str>
          version: <str; "1" | "2c" | "3">

          # Community name. Required with version "1" or "2c".
          community: <str>
          users:
            - username: <str>
              authentication_level: <str; "auth" | "noauth" | "priv">
      communities:

          # Community name.
        - name: <str; required; unique>
          access: <str; "ro" | "rw">
          # This key is deprecated.
          # Support will be removed in AVD version 7.0.0.
          # Use `ipv4_standard_acl` instead.
          access_list_ipv4:

            # IPv4 access list name.
            name: <str>

          # IPv4 standard access list name. The access-list must be defined under `ipv4_standard_acls`.
          ipv4_standard_acl: <str>
          access_list_ipv6:

            # IPv6 access list name.
            name: <str>
          view: <str>
      views:

          # SNMP view name.
        - name: <str>
          mib_family_name: <str>
          included: <bool>
      groups:

          # Group name.
        - name: <str>
          version: <str; "v1" | "v2c" | "v3">
          authentication: <str; "auth" | "noauth" | "priv">

          # Read view.
          read: <str>

          # Write view.
          write: <str>

          # Notify view.
          notify: <str>
      traps:

        # Enable or disable all snmp-traps.
        enable: <bool>
        snmp_traps:

            # Enable or disable specific snmp-traps and their sub_traps.
            # Examples:
            # - "bgp"
            # - "bgp established"
          - name: <str>

            # The trap is enabled unless this is set to false.
            enabled: <bool>
    ```
