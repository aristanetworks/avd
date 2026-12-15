# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

from typing import Any
from unittest.mock import Mock, patch

from ansible_collections.arista.avd.plugins.plugin_utils.utils.avd_action_plugin import AVDActionPlugin
from pyavd._eos_designs.eos_designs_facts.get_facts import get_facts
from pyavd._errors import AristaAvdDuplicateDataError, AristaAvdError, AristaAvdHostError
from pyavd.api.schemas import AVDDesign


def _raise_duplicate() -> None:
    source = AristaAvdDuplicateDataError("CHAIN_DUPLICATE_CONTEXT", "CHAIN_ITEM_A", "CHAIN_ITEM_B")
    underlying = ValueError("CHAIN_ROOT_DIAGNOSTIC")
    raise source from underlying


def _raise_generic() -> None:
    source = AristaAvdError("CHAIN_VISIBLE_DIAGNOSTIC")
    underlying = ValueError("CHAIN_ROOT_DIAGNOSTIC")
    raise source from underlying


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
        if case in ("converted", "converted_generic"):
            generator = Mock()
            generator.render.side_effect = _raise_generic if case == "converted_generic" else _raise_duplicate
            inputs = {"leaf1": AVDDesign._from_dict({})}
            with patch("pyavd._eos_designs.eos_designs_facts.get_facts._create_generator_instance", return_value=generator):
                get_facts(inputs)
            return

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
