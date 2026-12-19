# Copyright (c) 2023-2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

from typing import TYPE_CHECKING, ClassVar, Literal, Protocol, runtime_checkable

from yaml import CSafeDumper

from ._errors import InvalidPoolValueError, PoolAssignmentConflictError
from .base_classes import PoolAssignmentContext, PoolAssignmentRequest
from .node_id_pools import NodeIdPoolCollection

if TYPE_CHECKING:
    from pathlib import Path

    from pyavd._eos_designs.shared_utils import SharedUtilsProtocol

    from .base_classes import Pool, PoolAssignment, PoolCollection

PoolType = Literal["node_id_pools"]


class PoolManager:
    """
    Class used to handle pooled resources.

    Allocations are obtained on demand. Subclasses can supply another allocation backend by
    overriding get_assignment. RegisteringPoolManager adds an optional full-run registration lifecycle.
    """

    _pool_collection_types: ClassVar[dict[PoolType, type[PoolCollection]]] = {"node_id_pools": NodeIdPoolCollection}
    _output_dir: Path
    _pool_collections: dict[PoolType, dict[Path, PoolCollection]]
    """PoolCollection collections keys by file path."""

    def __init__(self, output_dir: Path) -> None:
        self._output_dir = output_dir
        self._pool_collections = {}
        self._changed_pool_files = {}

    def save_updated_pools(self, dumper_cls: type = CSafeDumper) -> bool:
        """
        Save data if anything changed. Returns a boolean telling if anything was changed.

        Note that this will also prune any unused/stale allocations (not requested for since initialization) and remove empty pools.
        """
        any_changes = False
        for pools_files_map in self._pool_collections.values():
            changes_for_this_pool_type = [pool_collection.save_updates(dumper_cls) for pool_collection in pools_files_map.values()]
            any_changes = any_changes or any(changes_for_this_pool_type)
        return any_changes

    def get_pool(self, pool_type: PoolType, shared_utils: SharedUtilsProtocol) -> Pool:
        """Returns the pool of the given type for this device. Pool will be autocreated if missing."""
        if pool_type not in self._pool_collection_types:
            msg = f"Invalid pool type '{pool_type}'. Expected one of {', '.join(self._pool_collection_types.keys())}"
            raise ValueError(msg)

        pools_files_map = self._pool_collections.setdefault(pool_type, {})
        pools_cls = self._pool_collection_types[pool_type]
        pools_file = pools_cls._pools_file_from_shared_utils(self._output_dir, shared_utils)

        if pools_file not in pools_files_map:
            # Not using setdefault since initializing the pool will read from file.
            pools_files_map[pools_file] = pools_cls(pools_file=pools_file)
        pool_collection = pools_files_map[pools_file]

        pool_key = pools_cls._pool_key_from_shared_utils(shared_utils)
        return pool_collection.get_pool(pool_key)

    def get_assignment(self, pool_type: PoolType, shared_utils: SharedUtilsProtocol, requested_value: int | str | None = None) -> int:
        """
        Returns the assignment value for this device for the given pool type. Assignment and pool will be autocreated if missing.

        Args:
            pool_type: Currently only supports "node_id_pools".
            shared_utils: Instance of SharedUtils for the device.
            requested_value: A requested value to assign to the device if available. Existing assignment will be changed if possible.
                There are no guarantees that this value will be assigned, so the caller should check and handle accordingly.
        """
        pool = self.get_pool(pool_type, shared_utils)
        key = self._pool_collection_types[pool_type]._assignment_key_from_shared_utils(shared_utils)
        return pool.get_assignment(key, requested_value).value


@runtime_checkable
class PoolManagerRegistrationProtocol(Protocol):
    """Optional full-run registration lifecycle, implemented independently of the legacy allocation API."""

    @property
    def registration_complete(self) -> bool:
        """Whether registrations have been successfully resolved for the current run."""
        ...

    def begin_registration(self) -> None: ...

    def register_assignment(self, pool_type: PoolType, shared_utils: SharedUtilsProtocol, requested_value: int | str | None = None) -> None: ...

    def resolve_assignments(self) -> None: ...

    def discard_registration(self) -> None: ...


class RegisteringPoolManager(PoolManager):
    """
    Resolve all allocations before facts, immediately reusing allocations of removed devices.

    Each registration run is authoritative for this manager's loaded pool files. Register all devices
    in those files, including automatic requests, before resolving. Saving remains explicit and should
    follow successful facts generation. The inherited immediate allocation API remains available.
    """

    def __init__(self, output_dir: Path) -> None:
        super().__init__(output_dir)
        self.registration_complete = False
        self._assignment_requests: dict[tuple[PoolType, Path, str], dict[str, PoolAssignmentRequest[int | str]]] = {}
        self._registration_generation = object()

    def get_assignment(self, pool_type: PoolType, shared_utils: SharedUtilsProtocol, requested_value: int | str | None = None) -> int:
        """Retrieve resolved assignments without rebuilding their pool lookup context."""
        if self.registration_complete:
            contexts: dict[str, PoolAssignmentContext] | None = getattr(shared_utils, "_pool_manager_contexts", None)
            if contexts is not None and (context := contexts.get(pool_type)) is not None and context.generation is self._registration_generation:
                # Resolution can replace the assignments dictionary, so retain the pool/key rather than an assignment object.
                assignment = context.pool.assignments.get(context.key)
                if assignment is not None and (requested_value is None or requested_value == assignment.value):
                    return assignment.value
        return super().get_assignment(pool_type, shared_utils, requested_value)

    def save_updated_pools(self, dumper_cls: type = CSafeDumper) -> bool:
        """Persist resolved assignments without repeating accessed-based cleanup."""
        if not self.registration_complete:
            return super().save_updated_pools(dumper_cls)

        any_changes = False
        for collections in self._pool_collections.values():
            changes = [collection.save_updates(dumper_cls, prune_stale_assignments=False) for collection in collections.values()]
            any_changes = any_changes or any(changes)  # NOSONAR
        return any_changes

    def begin_registration(self) -> None:
        """Start a new run, discarding pending requests and resetting the completion flag."""
        self.registration_complete = False
        self._registration_generation = object()
        self.discard_registration()

    def register_assignment(self, pool_type: PoolType, shared_utils: SharedUtilsProtocol, requested_value: int | str | None = None) -> None:
        """
        Register a device's explicit value, or None for an automatic allocation.

        Call resolve_assignments after registering all devices and pool types, before generating facts.
        """
        pool = self.get_pool(pool_type, shared_utils)
        requests = self._assignment_requests.setdefault((pool_type, pool.collection.pools_file, pool.pool_key), {})
        key = self._pool_collection_types[pool_type]._assignment_key_from_shared_utils(shared_utils)
        requests[key] = PoolAssignmentRequest(value=requested_value, host=shared_utils.hostname)
        contexts: dict[str, PoolAssignmentContext] | None = getattr(shared_utils, "_pool_manager_contexts", None)
        if contexts is not None:
            contexts[pool_type] = PoolAssignmentContext(self._registration_generation, pool, key)

    def resolve_assignments(self) -> None:
        """Plan all pools before applying any changes, preserving active allocations and pruning omitted ones."""
        prepared_assignments: list[tuple[Pool, dict[str, PoolAssignment]]] = []
        for pool_type, collections in self._pool_collections.items():
            for pools_file, collection in collections.items():
                for pool in collection._pools.values():
                    requests = self._assignment_requests.get((pool_type, pools_file, pool.pool_key), {})
                    try:
                        assignments = pool.prepare_assignments(requests)
                    except (InvalidPoolValueError, PoolAssignmentConflictError) as e:
                        raise pool.collection._assignment_error(e) from e
                    prepared_assignments.append((pool, assignments))
        for pool, assignments in prepared_assignments:
            if pool.assignments is not assignments:
                pool.assignments = assignments
                pool.collection.changed = True
        self.registration_complete = True
        self.discard_registration()

    def discard_registration(self) -> None:
        """
        Discard pending requests without changing resolved allocations or the completion flag.

        Use this to clean up the registered requests if collection or resolution fails.
        """
        self._assignment_requests.clear()
