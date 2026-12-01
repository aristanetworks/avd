# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

import pytest

from pyavd._schema.models.avd_list import AvdList


def test_natural_sort_rejects_key_for_scalar_items() -> None:
    with pytest.raises(TypeError) as exc_info:
        AvdList(["a1"])._natural_sorted(sort_key="name")

    assert str(exc_info.value) == "Cannot natural sort an item of type 'str' by key 'name'; expected an AvdModel or Mapping."
