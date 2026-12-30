# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

from copy import copy
from typing import TYPE_CHECKING

from pyavd._utils.future_settings import resolve_future_flags
from pyavd._utils.undefined import Undefined, UndefinedType

if TYPE_CHECKING:
    from pyavd._eos_designs.schema import EosDesigns


def resolve_design_future_flags(inputs: EosDesigns) -> EosDesigns:
    """Prepare design flags for a build, copying only the root and future settings to preserve the caller's flags."""
    settings = inputs._get_defined_attr("avd_design_future")
    if isinstance(settings, UndefinedType) or settings is None or settings._created_from_null:
        return inputs
    if (version := settings._get_defined_attr("opt_in_through")) is Undefined or version is None:
        return inputs
    # Resolve schema fields only; the copy below preserves private data separately.
    resolved = resolve_future_flags(dict(settings.items()), "avd_design_future")
    settings = settings._deepcopy()
    settings._update(**resolved)
    resolved_inputs = copy(inputs)
    resolved_inputs.avd_design_future = settings
    return resolved_inputs
