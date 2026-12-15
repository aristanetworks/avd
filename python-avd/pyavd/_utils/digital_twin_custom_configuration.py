# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

import json
from dataclasses import fields
from typing import Any

from pyavd._errors import AristaAvdInvalidInputsError, AvdValidationError
from pyavd.api.fabric_documentation import ACTDigitalTwin

from .merge import merge
from .strip_empties import strip_empties_from_dict


def merge_act_custom_configuration(topology: dict[str, Any], custom_configuration: dict[str, Any] | None) -> dict[str, Any]:
    """
    Preserve extensible ACT configuration outside the typed topology models.

    Custom values take precedence, and dictionaries merge recursively.
    Nodes merge by name, preserving native node order and appending new nodes.
    Other lists, including links and per-node lists, append without deduplication.
    Null custom values clear native values. Empty values are stripped after merging.
    Custom root keys use hyphens in place of underscores. Colliding spellings raise an error.
    Settings come first, followed by sections in ACT dataclass field order.
    Sections absent from the dataclass follow in input order. Nested keys retain their names and order.
    """
    normalized_custom_configuration: dict[str, Any] = {}
    # Track original root names by their normalized variant
    original_keys_by_normalized_key: dict[str, str] = {}
    for root_key, root_value in (custom_configuration or {}).items():
        normalized_root_key = root_key.replace("-", "_")
        if normalized_root_key in original_keys_by_normalized_key:
            msg = (
                f"'digital_twin_act_custom_configuration' contains both '{original_keys_by_normalized_key[normalized_root_key]}' and '{root_key}', "
                f"which normalize to '{normalized_root_key.replace('_', '-')}'. Define the section once."
            )
            raise AristaAvdInvalidInputsError(msg)
        original_keys_by_normalized_key[normalized_root_key] = root_key
        normalized_custom_configuration[normalized_root_key] = root_value

    # Preserve native node order, then append new custom node names
    ordered_node_names = dict.fromkeys(node_name for node_entry in topology.get("nodes") or [] for node_name in node_entry)
    # Record the requested type for each custom node
    custom_node_types_by_name: dict[str, str] = {}
    if (custom_nodes := normalized_custom_configuration.get("nodes")) is not None:
        prepared_custom_nodes = _prepare_act_custom_node_groups(custom_nodes)
        normalized_custom_configuration["nodes"] = prepared_custom_nodes
        custom_node_types_by_name = {
            node_definition["name"]: normalized_node_type
            for normalized_node_type, node_definitions in prepared_custom_nodes.items()
            for node_definition in node_definitions or []
        }
        ordered_node_names.update(dict.fromkeys(custom_node_types_by_name))

    # Normalize root keys and group nodes by type for schema-aware merging
    normalized_topology = _act_topology_to_schema_format(topology, custom_node_types_by_name)

    # Unknown node types have no schema primary key, so use dictionary keys to match their names
    # Example: veos1 node re-typed from veos to custom-veos
    node_group_schemas = _get_act_custom_configuration_schema()["keys"]["nodes"]["keys"]
    for merge_data in (normalized_topology, normalized_custom_configuration):
        for normalized_node_type, node_definitions in (merge_data.get("nodes") or {}).items():
            if normalized_node_type not in node_group_schemas and node_definitions is not None:
                merge_data["nodes"][normalized_node_type] = {node_definition["name"]: node_definition for node_definition in node_definitions}

    # Merge resolving primary keys in the eos_designs schema
    merged_configuration = merge(
        {"digital_twin_act_custom_configuration": normalized_topology},
        {"digital_twin_act_custom_configuration": normalized_custom_configuration},
        schema_name="avd_design",
        list_merge="append",
        destructive_merge=False,
    ).pop("digital_twin_act_custom_configuration")

    # Convert grouped nodes back to ACT format
    if merged_configuration.get("nodes") is not None:
        merged_nodes_by_name = {
            node_definition["name"]: {
                "node_type": normalized_node_type.replace("_", "-"),
                **{field_name: field_value for field_name, field_value in node_definition.items() if field_name != "name"},
            }
            for normalized_node_type, node_group in merged_configuration["nodes"].items()
            for node_definition in (node_group.values() if isinstance(node_group, dict) else node_group or [])
        }
        # Restore ACT's node format and the original order across node types
        merged_configuration["nodes"] = [{node_name: merged_nodes_by_name[node_name]} for node_name in ordered_node_names if node_name in merged_nodes_by_name]

    # Restore ACT root names and remove empty values after merging
    merged_topology = strip_empties_from_dict({root_key.replace("_", "-"): root_value for root_key, root_value in merged_configuration.items()})

    # Put settings first, then follow the topology dataclass field order
    root_key_order = [
        "settings",
        *(dataclass_field.name.replace("_", "-") for dataclass_field in fields(ACTDigitalTwin) if dataclass_field.name != "settings"),
    ]
    return {**{root_key: merged_topology[root_key] for root_key in root_key_order if root_key in merged_topology}, **merged_topology}


def _prepare_act_custom_node_groups(custom_nodes: dict[str, Any]) -> dict[str, list[dict[str, Any]] | None]:
    """Normalize group keys and check node names without modifying the custom input."""
    if not isinstance(custom_nodes, dict):
        msg = "Expected a dictionary of node types under 'digital_twin_act_custom_configuration.nodes'."
        raise AristaAvdInvalidInputsError(msg)

    # Normalize type names and reject duplicate groups
    node_groups: dict[str, list[dict[str, Any]] | None] = {}
    original_types_by_normalized_type: dict[str, str] = {}
    # Global tracker of node names
    seen_node_names: set[str] = set()
    for node_type, node_definitions in custom_nodes.items():
        normalized_node_type = node_type.replace("-", "_")
        if normalized_node_type in original_types_by_normalized_type:
            msg = (
                f"Node types '{original_types_by_normalized_type[normalized_node_type]}' and '{node_type}' both normalize to "
                f"'{normalized_node_type}' under 'digital_twin_act_custom_configuration.nodes'. Define the section once."
            )
            raise AristaAvdInvalidInputsError(msg)
        original_types_by_normalized_type[normalized_node_type] = node_type

        # Preserve null groups so the merge can clear that node type
        if node_definitions is None:
            node_groups[normalized_node_type] = None
            continue

        # Require a list of nodes with globally unique names
        if not isinstance(node_definitions, list):
            msg = f"Expected a list of nodes under 'digital_twin_act_custom_configuration.nodes.{node_type}'."
            raise AristaAvdInvalidInputsError(msg)
        prepared_node_definitions: list[dict[str, Any]] = []
        node_groups[normalized_node_type] = prepared_node_definitions
        for node_definition in node_definitions:
            if not isinstance(node_definition, dict) or not isinstance(node_name := node_definition.get("name"), str) or not node_name:
                msg = f"Each node under 'digital_twin_act_custom_configuration.nodes.{node_type}' must be a dictionary with a non-empty string 'name'."
                raise AristaAvdInvalidInputsError(msg)
            if node_name in seen_node_names:
                msg = f"Custom ACT node '{node_name}' is defined more than once under 'digital_twin_act_custom_configuration.nodes'."
                raise AristaAvdInvalidInputsError(msg)
            seen_node_names.add(node_name)
            prepared_node_definitions.append({field_name: field_value for field_name, field_value in node_definition.items() if field_name != "node_type"})
    return node_groups


def _act_topology_to_schema_format(topology: dict[str, Any], custom_node_types_by_name: dict[str, str] | None = None) -> dict[str, Any]:
    """Present ACT topology in the grouped input format used by schema merging and validation."""
    # Normalize root keys (except nodes) to the schema's variants
    topology_in_schema_format = {root_key.replace("-", "_"): root_value for root_key, root_value in topology.items() if root_key != "nodes"}
    custom_node_types_by_name = custom_node_types_by_name or {}

    # Present ACT topology's node list in the grouped format matching the schema
    if "nodes" in topology:
        node_groups: dict[str, list[dict[str, Any]]] = {}
        for node_entry in topology["nodes"] or []:
            for node_name, node_attributes in node_entry.items():
                node_type = node_attributes.get("node_type")
                if not isinstance(node_type, str) or not node_type:
                    msg = f"Node '{node_name}' in the ACT topology must have a non-empty string 'node_type'."
                    raise AristaAvdInvalidInputsError(msg)
                # Move native nodes to their custom type before merging so their existing attributes are retained.
                # This is used in cases where custom data overrides/changes native node_type of the node
                normalized_node_type = custom_node_types_by_name.get(node_name, node_type).replace("-", "_")
                node_groups.setdefault(normalized_node_type, []).append(
                    {field_name: field_value for field_name, field_value in {**node_attributes, "name": node_name}.items() if field_name != "node_type"}
                )
        topology_in_schema_format["nodes"] = node_groups if topology["nodes"] is not None else None
    return topology_in_schema_format


def validate_act_topology(topology: dict[str, Any]) -> None:
    """Check the merged topology against the full schema after partial overrides have been applied."""
    from pyavd_utils.validation import validate_json_with_adhoc_schema  # noqa: PLC0415

    # Convert ACT output to the input schema
    validation_data = _act_topology_to_schema_format(topology)

    # Validate the complete topology with required fields enforced
    validation_result = validate_json_with_adhoc_schema(data_as_json=json.dumps(validation_data), schema_as_json=_get_act_validation_schema_json())

    # Report all violations
    if validation_result.violations:
        violation_details = "\n".join(str(AvdValidationError.from_violation(violation)) for violation in validation_result.violations)
        msg = f"Invalid ACT topology after merging 'digital_twin_act_custom_configuration':\n{violation_details}"
        raise AristaAvdInvalidInputsError(msg)


def _get_act_validation_schema_json() -> str:
    """Serialize the resolved ACT schema with required-key checks enabled for the merged result."""
    return json.dumps(
        {schema_key: schema_value for schema_key, schema_value in _get_act_custom_configuration_schema().items() if schema_key != "relaxed_validation"}
    )


def _get_act_custom_configuration_schema() -> dict[str, Any]:
    """Reuse the resolved input schema until a standalone ACT topology schema is available."""
    from pyavd._schema.store import create_store  # noqa: PLC0415

    return create_store()["eos_designs"]["keys"]["digital_twin_act_custom_configuration"]
