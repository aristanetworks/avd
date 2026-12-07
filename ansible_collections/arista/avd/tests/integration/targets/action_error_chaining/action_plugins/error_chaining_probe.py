# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

from typing import Any

from ansible_collections.arista.avd.plugins.plugin_utils.utils.avd_action_plugin import AVDActionPlugin


class RenderedError(Exception):
    """Render a diagnostic without using exception arguments."""

    def __str__(self) -> str:
        return "CHAIN_VISIBLE_DIAGNOSTIC for host 'leaf1'."


class ActionModule(AVDActionPlugin):
    """Exercise the production action wrapper with controlled exception chains."""

    def main(self, task_vars: dict[str, Any]) -> None:
        _task_vars = task_vars
        case = self._task.args["case"]
        if case == "rendered":
            msg = "raw argument"
            raise RenderedError(msg)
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
