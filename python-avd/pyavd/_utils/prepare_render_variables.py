# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

from collections import ChainMap
from typing import TYPE_CHECKING, Any

from pyavd._eos_cli_config_gen.schema import EosCliConfigGen

from .future_settings import resolve_future_flags

if TYPE_CHECKING:
    from pyavd.api.eos_cli_config_gen import RenderConfiguration


def prepare_render_variables(structured_config: EosCliConfigGen | dict[str, Any], *, configuration: RenderConfiguration | None = None) -> ChainMap[str, Any]:
    """Prepare per-render variables, resolving future settings and overlaying options without changing the caller's settings."""
    if isinstance(structured_config, EosCliConfigGen):
        structured_config = structured_config._as_dict()

    eos_config_future = structured_config.get("eos_config_future") or {}
    if eos_config_future.get("opt_in_through") is not None:
        eos_config_future = resolve_future_flags(eos_config_future, "eos_config_future")
    template_vars: ChainMap[str, Any] = ChainMap({"eos_config_future": eos_config_future}, structured_config)
    if configuration is not None and configuration.hide_passwords is not None:
        # Keep structured_config ahead of render options. This means a caller-provided
        # internal _eos_cli_config_gen_hide_passwords key takes precedence over the render option.
        template_vars.maps.append({"_eos_cli_config_gen_hide_passwords": configuration.hide_passwords})

    return template_vars
