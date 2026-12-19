# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from pathlib import Path

import pytest

from pyavd._eos_designs.schema import EosDesigns
from pyavd._eos_designs.shared_utils import SharedUtils
from pyavd._errors import AristaAvdHostError
from pyavd.api.pool_manager import RegisteringPoolManager
from pyavd.api.pool_manager.base_classes import DeferredPoolAssignment
from tests.pyavd.api.test_avdpoolmanager import DUMMYDIR, _facts_inputs, _mock_node_id_pool


def _shared_utils(hostname: str) -> SharedUtils:
    inputs = EosDesigns._from_dict(_facts_inputs({hostname: None})[hostname])
    return SharedUtils(hostname=hostname, hostvars={}, inputs=inputs, templar=None, peer_facts={})


def test_unchanged_registration_returns_loaded_assignment() -> None:
    with _mock_node_id_pool({"testhost1": 1}):
        manager = RegisteringPoolManager(Path(DUMMYDIR))
        device = _shared_utils("testhost1")
        pool = manager.get_pool("node_id_pools", device)
        assignments = pool.assignments

        manager.begin_registration()
        assignment = manager.register_assignment("node_id_pools", device, requested_value=1)

        assert assignment is assignments["hostname=testhost1"]
        assert not assignment.accessed
        assert not manager._assignment_requests
        manager.resolve_assignments()
        assert pool.assignments is assignments
        assert pool._available_values is None
        assert manager.save_updated_pools() is False


def test_automatic_misses_are_allocated_only_when_consumed() -> None:
    with _mock_node_id_pool({}):
        manager = RegisteringPoolManager(Path(DUMMYDIR))
        first = _shared_utils("testhost1")
        manager.begin_registration()
        allocation = manager.register_assignment("node_id_pools", first)
        manager.register_assignment("node_id_pools", _shared_utils("testhost2"))
        manager.resolve_assignments()

        assert isinstance(allocation, DeferredPoolAssignment)
        assert not allocation.pool.assignments
        assert allocation.value == 1
        assert allocation.value == 1
        assert set(allocation.pool.assignments) == {"hostname=testhost1"}
        assert manager.save_updated_pools() is True
        assert set(allocation.pool.assignments) == {"hostname=testhost1"}


def test_deferred_exhaustion_has_host_context_and_allows_a_new_run() -> None:
    with _mock_node_id_pool({}):
        manager = RegisteringPoolManager(Path(DUMMYDIR))
        first, second = _shared_utils("testhost1"), _shared_utils("testhost2")
        manager.get_pool("node_id_pools", first).collection.max_value = 1
        manager.begin_registration()
        first_allocation = manager.register_assignment("node_id_pools", first)
        second_allocation = manager.register_assignment("node_id_pools", second)
        manager.resolve_assignments()

        assert first_allocation.value == 1
        with pytest.raises(AristaAvdHostError, match="No available values") as exc_info:
            _ = second_allocation.value
        assert exc_info.value.host == "testhost2"
        assert isinstance(exc_info.value.__cause__, ValueError)

        manager.begin_registration()
        replacement = manager.register_assignment("node_id_pools", second)
        manager.resolve_assignments()
        assert replacement.value == 1
