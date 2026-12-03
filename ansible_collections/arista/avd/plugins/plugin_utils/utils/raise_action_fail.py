# Copyright (c) 2025-2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
"""Utility function for raising AnsibleActionFail with proper exception chaining."""

from ansible.errors import AnsibleActionFail


def raise_action_fail(message: str, exception: Exception | None = None) -> None:
    """
    Raise AnsibleActionFail with a complete message and an unmodified exception chain.

    Ansible 2.19+ normally appends cause messages when rendering failures. Disable
    that augmentation on the outer error, since its message already contains the
    diagnostic. Older versions ignore this attribute and display the outer message.

    Args:
        message: The complete error message to display.
        exception: The original exception (optional). Its message, arguments, and
                   traceback chain will be preserved.

    Raises:
        AnsibleActionFail: Always raises with the provided message.

    References:
        https://docs.ansible.com/projects/ansible/latest/porting_guides/porting_guide_core_2.19.html#contextual-warnings-and-errors
    """
    failure = AnsibleActionFail(message)
    # Ansible's formatter retains cause events and tracebacks, but omits their text
    # from the summary when this flag is false. Do not mutate the source exceptions.
    failure._include_cause_message = False
    raise failure from exception
