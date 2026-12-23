# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.

DOCUMENTATION = r"""
---
module: _get_check_mode
author: Arista Ansible Team (@aristanetworks)
short_description: Get the effective check mode of the current task.
description:
  - Get the effective check mode of the current task.
  - The effective check mode includes task and role overrides.
  - Used internally by the eos_config_deploy_eapi role.
options: {}
"""

EXAMPLES = r"""
- name: Get effective check mode
  arista.avd._get_check_mode:
  register: _eos_config_deploy_eapi_check_mode
"""

RETURN = r"""
check_mode:
  description: Effective check mode of the current task.
  returned: always
  type: bool
  sample: false
"""
