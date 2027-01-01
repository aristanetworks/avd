# Copyright (c) 2023-2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any, cast
from unittest import mock

import pytest
from yaml import safe_dump

from pyavd import get_avd_facts
from pyavd._eos_designs.schema import EosDesigns
from pyavd._eos_designs.shared_utils import SharedUtils
from pyavd._errors import AristaAvdHostError, AristaAvdHostInvalidInputsError, AristaAvdHostMissingVariableError, AristaAvdInvalidInputsError
from pyavd._schema.store import create_store
from pyavd.api.pool_manager import PoolManager, PoolManagerRegistrationProtocol, RegisteringPoolManager
from pyavd.api.pool_manager._errors import InvalidPoolValueError, PoolAssignmentConflictError
from pyavd.api.pool_manager.base_classes import FILE_HEADER, Pool, PoolAssignmentRequest
from pyavd.api.pool_manager.node_id_pools import NodeIdPoolCollection

if TYPE_CHECKING:
    from collections.abc import Generator

    from pyavd.api.pool_manager import PoolType

# Load schema from pickled file into lru_cache before we start mocking the file open.
create_store(load_from_yaml=False)

DUMMYDIR = "mydir"
""" Files will be mocked throughout. This will be the fake directory under which the data folder holding the pool files will be created. """

TESTHOST1 = {"inventory_hostname": "testhost1", "fabric_name": "pool_manager_tests", "type": "l2leaf", "l2leaf": {"defaults": {}}}
TESTHOST2 = {"inventory_hostname": "testhost2", "fabric_name": "pool_manager_tests", "type": "l2leaf", "l2leaf": {"defaults": {}}}
TESTHOST3 = {"inventory_hostname": "testhost3", "fabric_name": "pool_manager_tests", "type": "l2leaf", "pod_name": "POD1", "l2leaf": {"defaults": {}}}
TESTHOST4 = {
    "inventory_hostname": "testhost4",
    "fabric_name": "pool_manager_tests",
    "type": "l2leaf",
    "pod_name": "POD1",
    "dc_name": "DC1",
    "l2leaf": {"defaults": {}},
}


def get_assignment(hostvars: dict, node_id: int) -> dict[str, int]:
    return {f"hostname={hostvars['inventory_hostname']}": node_id}


def get_pool(hostvars: dict, assignments: list[dict[str, int]] | None = None) -> dict[str, dict[str, int]]:
    pool_key = f"fabric_name={hostvars['fabric_name']}"
    if "dc_name" in hostvars:
        pool_key += f"/dc_name={hostvars['dc_name']}"
    if "pod_name" in hostvars:
        pool_key += f"/pod_name={hostvars['pod_name']}"
    pool_key += f"/type={hostvars['type']}"
    return {
        pool_key: {key: value for assignment in assignments or [] for key, value in assignment.items()},
    }


def get_data(pools: list[dict[str, dict[str, int]]] | None = None) -> dict[str, dict[str, dict[str, int]]]:
    return {"node_id_pools": {key: value for pool in pools or {} for key, value in pool.items()}}


BASIC_DATA = get_data([get_pool(TESTHOST1, [get_assignment(TESTHOST1, 1)])])
""" Basic data set. Works for simple scenarios with one host. """


def get_file_content(data: dict) -> str:
    """Computed file content either to be used for mock_file_content or expected file content."""
    return f"{FILE_HEADER}{safe_dump(data, sort_keys=False)}"


@pytest.mark.parametrize(
    ("hostvars_list", "expected_ids", "mock_file_data", "expected_data", "requested_ids"),
    [
        pytest.param(
            # File exists but is empty. Request id for testhost1, get 1 back.
            # After saving the file contains BASIC_DATA.
            [TESTHOST1],
            [1],
            "",
            BASIC_DATA,
            None,  # requested_ids
            id="empty_file_add_testhost1",
        ),
        pytest.param(
            # File does not exist. Request id for testhost1, get 1 back.
            # After saving the file contains BASIC_DATA.
            [TESTHOST1],
            [1],
            None,
            BASIC_DATA,
            None,  # requested_ids
            id="no_file_add_testhost1",
        ),
        pytest.param(
            # File has BASIC_DATA. Request id for testhost1, get 1 back.
            # After saving the file contains BASIC_DATA.
            [TESTHOST1],
            [1],
            BASIC_DATA,
            BASIC_DATA,
            None,  # requested_ids
            id="keep_testhost1",
        ),
        pytest.param(
            # File has BASIC_DATA. Request ids for testhost1 & 2, get 1 & 2 back.
            # After saving the file contains both IDs since both were active.
            [TESTHOST1, TESTHOST2],
            [1, 2],
            BASIC_DATA,
            get_data([get_pool(TESTHOST1, [get_assignment(TESTHOST1, 1), get_assignment(TESTHOST2, 2)])]),
            None,  # requested_ids
            id="keep_testhost1_add_testhost2",
        ),
        pytest.param(
            # File has BASIC_DATA. Request ids for testhost2 & 1 (reversed order), get 2 & 1 back.
            # After saving the file contains both IDs since both were active.
            [TESTHOST2, TESTHOST1],
            [2, 1],
            BASIC_DATA,
            get_data([get_pool(TESTHOST1, [get_assignment(TESTHOST1, 1), get_assignment(TESTHOST2, 2)])]),
            None,  # requested_ids
            id="add_testhost2_keep_testhost1",
        ),
        pytest.param(
            # File has BASIC_DATA. Request id for testhost2, get 2 back.
            # After saving the file contains only id 2 since id 1 was never requested, so it is deemed stale.
            [TESTHOST2],
            [2],
            BASIC_DATA,
            get_data([get_pool(TESTHOST2, [get_assignment(TESTHOST2, 2)])]),
            None,  # requested_ids
            id="add_testhost2_remove_testhost1",
        ),
        pytest.param(
            # File has id2 only. Request id for testhost2 get 2 back.
            # After saving the file contains id 2.
            [TESTHOST2],
            [2],
            get_data([get_pool(TESTHOST2, [get_assignment(TESTHOST2, 2)])]),
            get_data([get_pool(TESTHOST2, [get_assignment(TESTHOST2, 2)])]),
            None,  # requested_ids
            id="keep_testhost2",
        ),
        pytest.param(
            # File has id2 only. Request id for testhost1 & 2, get 1 & 2 back.
            # After saving the file contains id 1 and 2.
            [TESTHOST1, TESTHOST2],
            [1, 2],
            get_data([get_pool(TESTHOST2, [get_assignment(TESTHOST2, 2)])]),
            get_data([get_pool(TESTHOST1, [get_assignment(TESTHOST1, 1), get_assignment(TESTHOST2, 2)])]),
            None,  # requested_ids
            id="add_testhost1_remove_testhost2",
        ),
        pytest.param(
            # File has BASIC_DATA. Request id for testhost3 get 1 back.
            # After saving the file contains a new pool with id 1 for testhost3 since id 1 was never requested, so it is deemed stale.
            [TESTHOST3],
            [1],
            BASIC_DATA,
            get_data([get_pool(TESTHOST3, [get_assignment(TESTHOST3, 1)])]),
            None,  # requested_ids
            id="add_pool_with_testhost2_remove_pool_with_testhost1",
        ),
        pytest.param(
            # File has pool for testhost3 with id 1. Request id for testhost1 & 3, get 1 & 1 back.
            # After saving the file contains two pools with id 1 in each.
            [TESTHOST1, TESTHOST3],
            [1, 1],
            get_data([get_pool(TESTHOST3, [get_assignment(TESTHOST3, 1)])]),
            get_data([get_pool(TESTHOST3, [get_assignment(TESTHOST3, 1)]), get_pool(TESTHOST1, [get_assignment(TESTHOST1, 1)])]),
            None,  # requested_ids
            id="add_pool_with_testhost1_keep_pool_with_testhost3",
        ),
        pytest.param(
            # No file. Request id for testhost4-1 (reversed) and get 1,1,1,2 back.
            # After saving the file contains three pools. First one with 1-2 and 1 in the other two.
            # Notice input is reversed but output is sorted on pool keys (DC1 before None).
            # Also notice testhost2 has id 1 and testhost1 has id 2
            [TESTHOST4, TESTHOST3, TESTHOST2, TESTHOST1],
            [1, 1, 1, 2],
            None,
            get_data(
                [
                    get_pool(TESTHOST4, [get_assignment(TESTHOST4, 1)]),
                    get_pool(TESTHOST3, [get_assignment(TESTHOST3, 1)]),
                    get_pool(TESTHOST1, [get_assignment(TESTHOST2, 1), get_assignment(TESTHOST1, 2)]),
                ]
            ),
            None,  # requested_ids
            id="no_file_add_three_pools_and_four_hosts",
        ),
        pytest.param(
            # File has BASIC_DATA where testhost has id 1. Request the specific id 1 for testhost1, get 1 back.
            # After saving the file contains BASIC_DATA.
            [TESTHOST1],
            [1],
            BASIC_DATA,
            BASIC_DATA,
            [1],  # requested_ids
            id="keep_testhost1",
        ),
        pytest.param(
            # File has BASIC_DATA where testhost has id 1. Request the specific id 66 for testhost1, get 66 back.
            # After saving the file contains testhost1 with id 66.
            [TESTHOST1],
            [66],
            BASIC_DATA,
            get_data([get_pool(TESTHOST1, [get_assignment(TESTHOST1, 66)])]),
            [66],  # requested_ids
            id="keep_testhost1",
        ),
        pytest.param(
            # File has BASIC_DATA where testhost has id 1. Request the specific id 1 for testhost2, get 2 back.
            # After saving the file contains testhost1 with id 1 and testhost2 with 2.
            [TESTHOST1, TESTHOST2],
            [1, 2],
            BASIC_DATA,
            get_data([get_pool(TESTHOST1, [get_assignment(TESTHOST1, 1), get_assignment(TESTHOST2, 2)])]),
            [None, 1],  # requested_ids
            id="keep_testhost1",
        ),
    ],
)
def test_avdpoolmanager_pool(
    hostvars_list: list[dict], expected_ids: list[int], mock_file_data: dict, expected_data: dict, requested_ids: list[int | None] | None
) -> None:
    """
    Test PoolManager.

    Args:
        hostvars_list: Request ID for each host in this list.
        expected_ids: Expected answer on get_id for each host.
        mock_file_data: Initial file data. None for missing file.
        expected_data: File data after saving to file.
        requested_ids: Request this specific ID per host. Index must match hostvars_list.
    """
    file_exists = mock_file_data is not None
    expected_write = mock_file_data != expected_data
    with (
        mock.patch.object(Path, "exists", mock.Mock(return_value=file_exists)) as mocked_exists,
        mock.patch.object(Path, "open", mock.mock_open(read_data=get_file_content(mock_file_data))) as mocked_open,
        mock.patch.object(Path, "parent", mock.PropertyMock(mkdir=mock.MagicMock())) as mocked_parent,
        mock.patch.object(Path, "touch", mock.Mock()) as mocked_touch,
    ):
        mocked_open: mock.MagicMock
        mocked_file_write: mock.MagicMock = mocked_open.return_value.write

        # Initialize pool_manager and feed to shared_utils.
        pool_manager = PoolManager(Path(DUMMYDIR))

        for index, hostvars in enumerate(hostvars_list):
            requested_id = requested_ids[index] if requested_ids else None
            _hostvars = hostvars.copy()
            hostname = _hostvars.pop("inventory_hostname")
            shared_utils = SharedUtils(hostname=hostname, hostvars=_hostvars, inputs=EosDesigns._from_dict(hostvars), templar=object(), peer_facts={})
            # Get the id of the host from hostvars. If not, a new data set will be created.
            assert pool_manager.get_assignment("node_id_pools", shared_utils, requested_id) == expected_ids[index]

        mocked_exists.assert_called_once()
        if file_exists:
            mocked_open.assert_called_once()
            _args, kwargs = mocked_open.call_args
            assert "mode" in kwargs
            assert kwargs["mode"] == "r"
        else:
            mocked_open.assert_not_called()

        assert pool_manager.save_updated_pools() is expected_write

        if not file_exists:
            # If the mocked file does not exists check that it was created together with the parent dir.
            mocked_mkdir: mock.MagicMock = mocked_parent.return_value.mkdir
            mocked_mkdir.assert_called_once_with(exist_ok=True, mode=509, parents=True)
            mocked_touch.assert_called_once()

        if expected_write:
            mocked_open.assert_called()
            _args, kwargs = mocked_open.call_args_list[-1]
            assert "mode" in kwargs
            assert kwargs["mode"] == "w"
            mocked_file_write.assert_called_once_with(get_file_content(expected_data))
        else:
            mocked_open.assert_called_once()
            _args, kwargs = mocked_open.call_args
            assert "mode" in kwargs
            assert kwargs["mode"] == "r"
            mocked_file_write.assert_not_called()


@dataclass
class DummySharedUtils:
    fabric_name: str
    type: str
    dc_name: str | None = None
    pod_name: str | None = None
    inputs: object | None = None


@pytest.mark.parametrize(
    ("mock_file_data", "shared_utils", "expected_exception"),
    [
        pytest.param(
            {"node_id_pools": "test"},
            DummySharedUtils(fabric_name="Test", type="test"),
            TypeError("Invalid type '<class 'str'>'. Expected a dict."),
            id="invalid_pools_type",
        ),
        pytest.param(
            {"node_id_pools": {123: {}}},
            DummySharedUtils(fabric_name="Test", type="test"),
            TypeError("Invalid type for pool key '<class 'int'>'. Expected a str."),
            id="invalid_pool_key_type",
        ),
        pytest.param(
            {"node_id_pools": {"fabric_name=fabric/dc_name=dc/pod_name=pod/type=mytype": None}},
            DummySharedUtils(fabric_name="Test", type="test"),
            TypeError("assignments"),
            id="missing_pool_assignments",
        ),
        pytest.param(
            {"node_id_pools": {"fabric_name=fabric/dc_name=dc/pod_name=pod/type=mytype": "foo"}},
            DummySharedUtils(fabric_name="Test", type="test"),
            TypeError("Invalid type for pool assignments '<class 'str'>'. Expected a dict."),
            id="invalid_pool_assignments_type",
        ),
        pytest.param(
            {"node_id_pools": {"fabric_name=fabric/dc_name=dc/pod_name=pod/type=mytype": ["foo"]}},
            DummySharedUtils(fabric_name="Test", type="test"),
            TypeError("Invalid type for pool assignments '<class 'list'>'. Expected a dict."),
            id="invalid_pool_assignment_type",
        ),
        pytest.param(
            {"node_id_pools": {"fabric_name=fabric/dc_name=dc/pod_name=pod/type=mytype": {123: 123}}},
            DummySharedUtils(fabric_name="Test", type="test"),
            TypeError("Invalid type for assignment key '<class 'int'>'. Expected a str."),
            id="invalid_pool_assignment_key",
        ),
        pytest.param(
            {
                "node_id_pools": {
                    "fabric_name=fabric/dc_name=dc/pod_name=pod/type=mytype": {"hostname=myhost": "foo"},
                }
            },
            DummySharedUtils(fabric_name="Test", type="test"),
            TypeError("Invalid type for assignment 'value' '<class 'str'>'. Expected a int."),
            id="invalid_pool_assignment_value",
        ),
    ],
)
def test_avdpoolmanager_load_data_negative(mock_file_data: dict, shared_utils: DummySharedUtils, expected_exception: Exception) -> None:
    with (
        mock.patch.object(Path, "exists", mock.Mock()),
        mock.patch.object(Path, "open", mock.mock_open(read_data=get_file_content(mock_file_data))),
        mock.patch.object(Path, "parent", mock.PropertyMock(mkdir=mock.MagicMock())),
        mock.patch.object(Path, "touch", mock.Mock()),
    ):
        shared_utils.inputs = mock.MagicMock()
        pool_manager = PoolManager(Path(DUMMYDIR))
        with pytest.raises(type(expected_exception), match=str(expected_exception)):
            pool_manager.get_pool("node_id_pools", shared_utils)


@pytest.mark.parametrize(
    ("mock_file_data", "expected_exception"),
    [
        pytest.param("not_a_dict", TypeError("Invalid type for 'pool' '<class 'str'>'. Expected a dict."), id="Wrong data format"),
        pytest.param(
            {"pool_key": "pool_key_not_a_dict"}, TypeError("Invalid type for 'pool_key' '<class 'str'>'. Expected a dict."), id="Wrong data format for pool_key"
        ),
        pytest.param(
            {"pool_key": {}, "assignments": "not_a_list"},
            TypeError("Invalid type for 'assignments' '<class 'str'>'. Expected a list."),
            id="Wrong data format for assignments",
        ),
        pytest.param(
            {"pool_key": {}, "assignments": ["not_a_dict"]},
            TypeError("Invalid assignment type '<class 'str'>'. Expected a dict."),
            id="Wrong data format for one assignment",
        ),
        pytest.param(
            {"pool_key": {}, "assignments": [{"key": "not_a_dict"}]},
            TypeError("Invalid type for assignment 'key' '<class 'str'>'. Expected a dict."),
            id="Wrong data format for one assignment key",
        ),
        pytest.param(
            {"pool_key": {}, "assignments": [{"key": {}, "value": "not_an_int"}]},
            TypeError("Invalid type for assignment 'value' '<class 'str'>'. Expected a int."),
            id="Wrong data format for one assignment value",
        ),
    ],
)
def test_avdpoolmanager_load_old_format_negative(mock_file_data: dict[str, Any] | str, expected_exception: Exception) -> None:
    # mocking value_type for collection for the last test
    mocked_collection = mock.MagicMock()
    mocked_collection.value_type = int
    with pytest.raises(type(expected_exception), match=str(expected_exception)):
        Pool.load_old_format(mock_file_data, mocked_collection)


def test_avdpoolmanager_upgrade_old_data() -> None:
    hostvars = TESTHOST3.copy()
    hostname = hostvars.pop("inventory_hostname")

    file_data_in_old_format = {
        "node_id_pools": [
            {
                "pool_key": {"fabric_name": hostvars["fabric_name"], "dc_name": None, "pod_name": hostvars["pod_name"], "type": hostvars["type"]},
                "assignments": [{"key": {"hostname": hostname}, "value": 123}],
            }
        ]
    }
    expected_data_in_new_format = get_data([get_pool(TESTHOST3, [get_assignment(TESTHOST3, 123)])])

    with (
        mock.patch.object(Path, "exists", mock.Mock(return_value=True)) as mocked_exists,
        mock.patch.object(Path, "open", mock.mock_open(read_data=get_file_content(file_data_in_old_format))) as mocked_open,
        mock.patch.object(Path, "parent", mock.PropertyMock(mkdir=mock.MagicMock())) as _mocked_parent,
        mock.patch.object(Path, "touch", mock.Mock()) as _mocked_touch,
    ):
        mocked_open: mock.MagicMock
        mocked_file_write: mock.MagicMock = mocked_open.return_value.write

        # Initialize pool_manager and feed to shared_utils.
        pool_manager = PoolManager(Path(DUMMYDIR))

        shared_utils = SharedUtils(hostname=hostname, hostvars=hostvars, inputs=EosDesigns._from_dict(hostvars), templar=None, peer_facts={})
        # Get the id of the host from hostvars. If not, a new data set will be created.
        assert pool_manager.get_assignment("node_id_pools", shared_utils) == 123

        mocked_exists.assert_called_once()
        mocked_open.assert_called_once()
        _args, kwargs = mocked_open.call_args
        assert "mode" in kwargs
        assert kwargs["mode"] == "r"

        assert pool_manager.save_updated_pools() is True

        mocked_open.assert_called()
        _args, kwargs = mocked_open.call_args_list[-1]
        assert "mode" in kwargs
        assert kwargs["mode"] == "w"
        mocked_file_write.assert_called_once_with(get_file_content(expected_data_in_new_format))


def _node_id_pool_content(assignments: dict[str, int]) -> str:
    return get_file_content(get_data([get_pool(TESTHOST1, [{f"hostname={hostname}": node_id for hostname, node_id in assignments.items()}])]))


@contextmanager
def _mock_node_id_pool(assignments: dict[str, int]) -> Generator[mock.MagicMock, None, None]:
    with (
        mock.patch.object(Path, "exists", return_value=True),
        mock.patch.object(Path, "open", mock.mock_open(read_data=_node_id_pool_content(assignments))) as mocked_open,
    ):
        yield mocked_open


def _facts_inputs(node_ids: dict[str, int | None]) -> dict[str, dict]:
    """Build minimal inputs in the supplied host order, omitting IDs for dynamically numbered nodes."""
    return {
        hostname: {
            "fabric_name": "pool_manager_tests",
            "fabric_numbering": {"node_id": {"algorithm": "pool_manager"}},
            "devices": [{"name": hostname, "type": "l2leaf", **({"id": node_id} if node_id is not None else {})}],
        }
        for hostname, node_id in node_ids.items()
    }


def test_explicit_ids_swap_existing_allocations() -> None:
    with _mock_node_id_pool({"testhost1": 2, "testhost2": 1}) as mocked_open:
        pool_manager = RegisteringPoolManager(Path(DUMMYDIR))

        facts = get_avd_facts(_facts_inputs({"testhost1": 1, "testhost2": 2}), pool_manager=pool_manager)

        assert {hostname: fact.id for hostname, fact in facts.items()} == {"testhost1": 1, "testhost2": 2}
        assert pool_manager.save_updated_pools() is True
        mocked_open().write.assert_called_once_with(_node_id_pool_content({"testhost1": 1, "testhost2": 2}))


def test_explicit_ids_swap_existing_allocations_in_reverse_host_order() -> None:
    with _mock_node_id_pool({"testhost1": 2, "testhost2": 1}) as mocked_open:
        pool_manager = RegisteringPoolManager(Path(DUMMYDIR))

        facts = get_avd_facts(_facts_inputs({"testhost2": 2, "testhost1": 1}), pool_manager=pool_manager)

        assert {hostname: fact.id for hostname, fact in facts.items()} == {"testhost1": 1, "testhost2": 2}
        assert pool_manager.save_updated_pools() is True
        mocked_open().write.assert_called_once_with(_node_id_pool_content({"testhost1": 1, "testhost2": 2}))


def test_explicit_id_cycle_preserves_unaffected_dynamic_allocation() -> None:
    with _mock_node_id_pool({"testhost1": 1, "testhost2": 2, "testhost3": 3, "testhost4": 7}) as mocked_open:
        pool_manager = RegisteringPoolManager(Path(DUMMYDIR))

        facts = get_avd_facts(_facts_inputs({"testhost1": 2, "testhost2": 3, "testhost3": 1, "testhost4": None}), pool_manager=pool_manager)

        expected = {"testhost3": 1, "testhost1": 2, "testhost2": 3, "testhost4": 7}
        assert {hostname: fact.id for hostname, fact in facts.items()} == expected
        assert pool_manager.save_updated_pools() is True
        mocked_open().write.assert_called_once_with(_node_id_pool_content(expected))


def test_explicit_id_is_reserved_before_new_dynamic_allocation() -> None:
    with _mock_node_id_pool({}) as mocked_open:
        pool_manager = RegisteringPoolManager(Path(DUMMYDIR))

        # The dynamic node is evaluated first, but must leave ID 1 for the explicit request.
        facts = get_avd_facts(_facts_inputs({"testhost1": None, "testhost2": 1}), pool_manager=pool_manager)

        assert {hostname: fact.id for hostname, fact in facts.items()} == {"testhost1": 2, "testhost2": 1}
        assert pool_manager.save_updated_pools() is True
        mocked_open().write.assert_called_once_with(_node_id_pool_content({"testhost2": 1, "testhost1": 2}))


def test_new_dynamic_allocation_after_explicit_id() -> None:
    with _mock_node_id_pool({}) as mocked_open:
        pool_manager = RegisteringPoolManager(Path(DUMMYDIR))

        facts = get_avd_facts(_facts_inputs({"testhost2": 1, "testhost1": None}), pool_manager=pool_manager)

        assert {hostname: fact.id for hostname, fact in facts.items()} == {"testhost1": 2, "testhost2": 1}
        assert pool_manager.save_updated_pools() is True
        mocked_open().write.assert_called_once_with(_node_id_pool_content({"testhost2": 1, "testhost1": 2}))


def test_registration_allocates_multiple_dynamic_ids_with_one_scan() -> None:
    with (
        _mock_node_id_pool({"testhost1": 2}),
        mock.patch.object(Pool, "_next_available_iter", autospec=True, side_effect=Pool._next_available_iter) as available_iter,
    ):
        pool_manager = RegisteringPoolManager(Path(DUMMYDIR))

        facts = get_avd_facts(
            _facts_inputs({"testhost2": None, "testhost1": None, "testhost3": None, "testhost4": None, "testhost5": 4, "testhost6": None, "testhost7": None}),
            pool_manager=pool_manager,
        )

        assert {hostname: fact.id for hostname, fact in facts.items()} == {
            "testhost2": 1,
            "testhost1": 2,
            "testhost3": 3,
            "testhost4": 5,
            "testhost5": 4,
            "testhost6": 6,
            "testhost7": 7,
        }
        available_iter.assert_called_once()


def test_next_available_iter_respects_pool_bounds() -> None:
    with _mock_node_id_pool({"testhost1": 4}):
        collection = NodeIdPoolCollection(pools_file=Path(DUMMYDIR) / "ids.yml")
        collection.min_value = 3
        collection.max_value = 6
        pool = collection.get_pool("fabric_name=pool_manager_tests/type=l2leaf")

        assert pool._next_available() == 3
        available_ids = pool._next_available_iter()
        assert [next(available_ids) for _ in range(3)] == [3, 5, 6]
        with pytest.raises(ValueError, match=r"No available values found .* range 3-6\."):
            next(available_ids)
        for value in (3, 5, 6):
            pool.get_assignment(f"hostname=testhost{value}", requested_value=value)
        with pytest.raises(ValueError, match=r"No available values found .* range 3-6\."):
            pool._next_available()


def test_explicit_id_move_releases_previous_id_for_new_dynamic_node() -> None:
    with _mock_node_id_pool({"testhost1": 1}) as mocked_open:
        pool_manager = RegisteringPoolManager(Path(DUMMYDIR))

        facts = get_avd_facts(_facts_inputs({"testhost2": None, "testhost1": 2}), pool_manager=pool_manager)

        assert {hostname: fact.id for hostname, fact in facts.items()} == {"testhost1": 2, "testhost2": 1}
        assert pool_manager.save_updated_pools() is True
        mocked_open().write.assert_called_once_with(_node_id_pool_content({"testhost2": 1, "testhost1": 2}))


def test_explicit_id_cannot_displace_existing_dynamic_allocation() -> None:
    with _mock_node_id_pool({"testhost1": 1, "testhost2": 2}) as mocked_open:
        pool_manager = RegisteringPoolManager(Path(DUMMYDIR))

        # The existing dynamic owner must be protected even though it has not been evaluated yet.
        with pytest.raises(AristaAvdInvalidInputsError, match="testhost2"):
            get_avd_facts(_facts_inputs({"testhost1": 2, "testhost2": None}), pool_manager=pool_manager)

        mocked_open().write.assert_not_called()


def test_retry_after_failed_preparation_discards_pending_requests() -> None:
    with _mock_node_id_pool({}):
        pool_manager = RegisteringPoolManager(Path(DUMMYDIR))

        inputs = _facts_inputs({"testhost1": 1, "testhost2": 1})
        with pytest.raises(AristaAvdHostInvalidInputsError, match="testhost1") as exc_info:
            get_avd_facts(inputs, pool_manager=pool_manager)

        error = exc_info.value
        assert str(error).count(f"for host '{error.host}'") == 1
        assert error.message == error.args[0]
        assert "for host" not in error.message

        # Neither device requests an explicit ID on retry, so the failed requests must not carry over.
        facts = get_avd_facts(_facts_inputs({"testhost1": None, "testhost2": None}), pool_manager=pool_manager)

        assert {hostname: fact.id for hostname, fact in facts.items()} == {"testhost1": 1, "testhost2": 2}


def test_prepare_assignments_preserves_dictionary_identity_when_unchanged() -> None:
    with _mock_node_id_pool({"testhost1": 1}):
        collection = NodeIdPoolCollection(pools_file=Path(DUMMYDIR) / "ids.yml")
        pool = collection.get_pool("fabric_name=pool_manager_tests/type=l2leaf")
        original_assignments = pool.assignments

        assert pool.prepare_assignments({}, registered_keys={"hostname=testhost1"}) is original_assignments


def test_registration_reuses_removed_allocations_across_runs() -> None:
    with (
        _mock_node_id_pool({"testhost1": 1, "testhost2": 2}) as mocked_open,
        mock.patch.object(Pool, "_remove_stale_assignments") as stale_cleanup,
    ):
        pool_manager = RegisteringPoolManager(Path(DUMMYDIR))

        get_avd_facts(_facts_inputs({"testhost1": None, "testhost2": None}), pool_manager=pool_manager)
        assert pool_manager.registration_complete

        facts = get_avd_facts(_facts_inputs({"testhost2": None, "testhost3": None}), pool_manager=pool_manager)

        assert {hostname: fact.id for hostname, fact in facts.items()} == {"testhost2": 2, "testhost3": 1}
        assert pool_manager.save_updated_pools() is True
        mocked_open().write.assert_called_once_with(_node_id_pool_content({"testhost3": 1, "testhost2": 2}))

        mocked_open().write.reset_mock()
        get_avd_facts({}, pool_manager=pool_manager)
        assert pool_manager.save_updated_pools() is True
        mocked_open().write.assert_called_once_with(get_file_content(get_data()))
        stale_cleanup.assert_not_called()


def test_legacy_pool_manager_subclass_receives_explicit_and_automatic_requests() -> None:
    class LegacyPoolManager(PoolManager):
        def __init__(self) -> None:  # pylint: disable=super-init-not-called
            # An external allocator does not require the built-in pool files or initialization.
            self.requests: list[tuple[str, int | str | None]] = []

        def get_assignment(self, pool_type: str, shared_utils: SharedUtils, requested_value: int | str | None = None) -> int:  # noqa: ARG002
            self.requests.append((shared_utils.hostname, requested_value))
            return requested_value if isinstance(requested_value, int) else 7

    pool_manager = LegacyPoolManager()
    assert not isinstance(pool_manager, PoolManagerRegistrationProtocol)

    facts = get_avd_facts(_facts_inputs({"testhost1": 3, "testhost2": None}), pool_manager=pool_manager)

    assert {hostname: fact.id for hostname, fact in facts.items()} == {"testhost1": 3, "testhost2": 7}
    assert pool_manager.requests == [("testhost1", 3), ("testhost2", None)]


def test_registration_returns_allocations_for_each_pool_type() -> None:
    @dataclass
    class OtherPoolCollection(NodeIdPoolCollection):
        pools_key: str = "other_pools"
        min_value: int = 100

        @staticmethod
        def _pools_file_from_shared_utils(output_dir: Path, shared_utils: SharedUtils) -> Path:  # noqa: ARG004
            return output_dir / "other.yml"

    with _mock_node_id_pool({"testhost1": 1}):
        inputs = _facts_inputs({"testhost1": None})["testhost1"]
        shared_utils = SharedUtils(hostname="testhost1", hostvars=inputs, inputs=EosDesigns._from_dict(inputs), templar=None, peer_facts={})
        pool_manager = RegisteringPoolManager(Path(DUMMYDIR))
        other_pool_type = cast("PoolType", "other_pools")
        with (
            mock.patch.object(pool_manager, "_pool_collection_types", {"node_id_pools": NodeIdPoolCollection, "other_pools": OtherPoolCollection}),
            mock.patch.object(PoolManager, "get_pool", autospec=True, side_effect=PoolManager.get_pool) as get_pool_mock,
        ):
            pool_manager.begin_registration()
            node_id_allocation = pool_manager.register_assignment("node_id_pools", shared_utils)
            other_allocation = pool_manager.register_assignment(other_pool_type, shared_utils)
            pool_manager.resolve_assignments()

            assert node_id_allocation.value == 1
            assert other_allocation.value == 100
            assert get_pool_mock.call_count == 2
            for collections in pool_manager._pool_collections.values():
                for collection in collections.values():
                    assert all(not assignment.accessed for pool in collection._pools.values() for assignment in pool.assignments.values())

            # The immediate API still honors changed requests after registration.
            assert pool_manager.get_assignment("node_id_pools", shared_utils, requested_value=3) == 3
            assert pool_manager.get_assignment("node_id_pools", shared_utils) == 3
            assert get_pool_mock.call_count == 4

            # The inherited immediate API still works before a new registration has completed.
            pool_manager.begin_registration()
            assert pool_manager.get_assignment("node_id_pools", shared_utils) == 3
            assert get_pool_mock.call_count == 5


def test_invalid_pool_request_uses_host_independent_of_assignment_key() -> None:
    with _mock_node_id_pool({}):
        pool = NodeIdPoolCollection(pools_file=Path(DUMMYDIR) / "ids.yml").get_pool("arbitrary_pool")
        with pytest.raises(InvalidPoolValueError) as exc_info:
            pool.prepare_assignments({"opaque-key": PoolAssignmentRequest(value=0, host="requesting-host")}, registered_keys={"opaque-key"})

        assert isinstance(exc_info.value, AristaAvdHostError)
        assert exc_info.value.host == "requesting-host"
        assert not pool.assignments


def test_conflicting_pool_request_uses_host_independent_of_assignment_key() -> None:
    with _mock_node_id_pool({}):
        pool = NodeIdPoolCollection(pools_file=Path(DUMMYDIR) / "ids.yml").get_pool("arbitrary_pool")
        with pytest.raises(PoolAssignmentConflictError) as exc_info:
            pool.prepare_assignments(
                {"first-key": PoolAssignmentRequest(value=1, host="first-host"), "second-key": PoolAssignmentRequest(value=1, host="second-host")},
                registered_keys={"first-key", "second-key"},
            )

        assert exc_info.value.host == "second-host"
        assert exc_info.value.assigned_key == "first-key"
        assert not pool.assignments


def test_registration_missing_fabric_name_has_host_context() -> None:
    inputs = _facts_inputs({"testhost1": None})
    del inputs["testhost1"]["fabric_name"]

    with _mock_node_id_pool({}), pytest.raises(AristaAvdHostMissingVariableError, match="fabric_name") as exc_info:
        get_avd_facts(inputs, pool_manager=RegisteringPoolManager(Path(DUMMYDIR)))

    assert exc_info.value.host == "testhost1"
    assert str(exc_info.value).count("for host 'testhost1'") == 1


@pytest.mark.parametrize(
    ("initial_pool", "requested_id", "expected_next_available", "max_value"),
    [
        pytest.param({"testhost1": 1, "testhost2": 5}, 1, 2, None, id="existing_owner_conflict_with_lower_free_id"),
        pytest.param({"testhost1": 1, "testhost2": 5}, 0, 2, None, id="existing_owner_invalid_id_with_lower_free_id"),
        pytest.param({"testhost1": 1, "testhost3": 2, "testhost2": 3}, 1, 3, 3, id="existing_owner_keeps_own_id_when_lower_ids_taken"),
        pytest.param({"testhost1": 1}, 1, 2, None, id="new_host_conflict"),
    ],
)
def test_pool_manager_conflict_reports_next_available_id(
    initial_pool: dict[str, int],
    requested_id: int,
    expected_next_available: int,
    max_value: int | None,
) -> None:
    with _mock_node_id_pool(initial_pool):
        pool_manager = PoolManager(Path(DUMMYDIR))
        if max_value is not None:
            hostvars = TESTHOST2.copy()
            hostname = hostvars.pop("inventory_hostname")
            shared_utils = SharedUtils(hostname=hostname, hostvars=hostvars, inputs=EosDesigns._from_dict(TESTHOST2), templar=None, peer_facts={})
            pool_manager.get_pool("node_id_pools", shared_utils).collection.max_value = max_value

        with pytest.raises(AristaAvdHostInvalidInputsError, match=rf"the next available value is {expected_next_available} for host 'testhost2'\."):
            get_avd_facts(_facts_inputs({"testhost2": requested_id}), pool_manager=pool_manager)
