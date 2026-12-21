# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

import warnings
from pathlib import Path
from typing import Any
from unittest.mock import Mock, patch

from ansible_collections.arista.avd.plugins.plugin_utils.constants import ANSIBLE_ABOVE_2_19
from ansible_collections.arista.avd.plugins.plugin_utils.utils.avd_action_plugin import AVDActionPlugin
from pyavd._eos_designs.eos_designs_facts.get_facts import get_facts
from pyavd._errors import AristaAvdDuplicateDataError, AristaAvdError, AristaAvdHostError
from pyavd._utils.avd_templar import AVDTemplar
from pyavd._utils.deprecated_dict import DeprecatedDict
from pyavd.api.schemas import AVDDesign


def _raise_duplicate() -> None:
    source = AristaAvdDuplicateDataError("CHAIN_DUPLICATE_CONTEXT", "CHAIN_ITEM_A", "CHAIN_ITEM_B")
    underlying = ValueError("CHAIN_ROOT_DIAGNOSTIC")
    raise source from underlying


def _raise_generic() -> None:
    source = AristaAvdError("CHAIN_VISIBLE_DIAGNOSTIC")
    underlying = ValueError("CHAIN_ROOT_DIAGNOSTIC")
    raise source from underlying


def _raise_deprecation() -> None:
    legacy = DeprecatedDict({"old_key": "value"}, _deprecated_dict_key="link", _new_keys={"old_key": "new_key"}, _remove_in_version="7.0.0")
    with warnings.catch_warnings():
        warnings.simplefilter("error", DeprecationWarning)
        legacy.get("old_key")


class ActionModule(AVDActionPlugin):
    """Exercise the production action wrapper with controlled exception chains."""

    def main(self, task_vars: dict[str, Any]) -> None:
        _task_vars = task_vars
        case = self._task.args["case"]
        if case == "template":
            inputs = {
                "fabric_name": "CHAIN_FABRIC",
                "devices": [{"name": "leaf1", "type": "l3leaf", "id": 1, "bgp_as": "65001"}],
                "custom_node_type_keys": [
                    {"key": "l3leaf", "type": "l3leaf", "underlay_router": True, "ip_addressing": {"router_id": "undefined_router_id.j2"}}
                ],
            }
            templar = AVDTemplar(self._templar, self._loader, [str(Path(__file__).parents[1] / "templates")], ANSIBLE_ABOVE_2_19)
            get_facts({"leaf1": AVDDesign._from_dict(inputs)}, templar=templar)
            return
        if case == "rendered":
            msg = "CHAIN_VISIBLE_DIAGNOSTIC."
            raise AristaAvdHostError(msg, host="leaf1")
        if case == "empty":
            raise ValueError
        if case == "simple":
            msg = "CHAIN_VISIBLE_DIAGNOSTIC"
            raise ValueError(msg)
        if case in ("converted", "converted_generic", "converted_deprecation"):
            generator = Mock()
            generator.render.side_effect = {
                "converted": _raise_duplicate,
                "converted_generic": _raise_generic,
                "converted_deprecation": _raise_deprecation,
            }[case]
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
