# Copyright (c) 2023-2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

import gc

import pytest


@pytest.fixture(autouse=True)
def collect_cyclic_garbage() -> None:
    """
    Reduce the risk of Jinja module proxies expiring during coverage startup.

    Rendered environments can retain modules in reference cycles. Collecting cycles
    left by earlier tests runs their weakref callbacks before coverage.start()
    inspects sys.modules.
    """
    gc.collect()
