---
# This title is used for search results
title: arista.avd._get_check_mode
---
<!--
  ~ Copyright (c) 2023-2026 Arista Networks, Inc.
  ~ Use of this source code is governed by the Apache License 2.0
  ~ that can be found in the LICENSE file.
  -->

# _get_check_mode

!!! note
    Always use the FQCN (Fully Qualified Collection Name) `arista.avd._get_check_mode` when using this plugin.

Get the effective check mode of the current task.

## Synopsis

Get the effective check mode of the current task.

The effective check mode includes task and role overrides.

Used internally by the eos_config_deploy_eapi role.

## Examples

```yaml
- name: Get effective check mode
  arista.avd._get_check_mode:
  register: _eos_config_deploy_eapi_check_mode
```

## Return Values

| Name | Type | Description |
| ---- | ---- | ----------- |
| check_mode | bool | Effective check mode of the current task. |

## Authors

- Arista Ansible Team (@aristanetworks)
