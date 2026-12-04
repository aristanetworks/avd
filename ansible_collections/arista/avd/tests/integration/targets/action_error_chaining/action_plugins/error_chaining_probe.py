# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

from typing import Any

from ansible_collections.arista.avd.plugins.plugin_utils.utils.avd_action_plugin import AVDActionPlugin
from pyavd._errors import AristaAvdHostError


class ActionModule(AVDActionPlugin):
    """Exercise the production action wrapper with controlled exception chains."""

    def main(self, task_vars: dict[str, Any]) -> None:
        _task_vars = task_vars
        case = self._task.args["case"]
        if case == "rendered":
            msg = "CHAIN_VISIBLE_DIAGNOSTIC."
            raise AristaAvdHostError(msg, host="leaf1")
        if case == "empty":
            raise ValueError
        if case == "simple":
            msg = "CHAIN_VISIBLE_DIAGNOSTIC"
            raise ValueError(msg)

        root = ValueError("CHAIN_ROOT_DIAGNOSTIC")
        try:
            raise root
        except ValueError:
            msg = "CHAIN_VISIBLE_DIAGNOSTIC"
            if case == "explicit":
                raise RuntimeError(msg) from root
            if case == "suppressed":
                raise RuntimeError(msg) from None
            raise RuntimeError(msg)  # noqa: B904 - Exercise implicit exception context.
