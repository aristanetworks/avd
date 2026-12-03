# Copyright (c) 2025-2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
"""Utility function for raising AnsibleActionFail with proper exception chaining."""

from ansible.errors import AnsibleActionFail

from ansible_collections.arista.avd.plugins.plugin_utils.constants import ANSIBLE_ABOVE_2_19


def raise_action_fail(message: str, exception: Exception | None = None) -> None:
    """
    Raise AnsibleActionFail with context and an unmodified exception chain.

    Ansible 2.19+ includes cause messages when rendering the failure. Older versions
    require the immediate exception's message to be included in the outer message.

    Args:
        message: Context for the failure, without the original exception's message.
        exception: The original exception (optional). Its message, arguments, and
                   traceback chain will be preserved.

    Raises:
        AnsibleActionFail: Always raises with the provided message.

    References:
        https://docs.ansible.com/projects/ansible/latest/porting_guides/porting_guide_core_2.19.html#contextual-warnings-and-errors
    """
    if not ANSIBLE_ABOVE_2_19 and exception is not None and (detail := str(exception)):
        message = f"{message.rstrip('. ')}: {detail}"
    raise AnsibleActionFail(message) from exception
