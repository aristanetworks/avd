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
    Empty custom values are stripped before merging so native defaults are retained.
    Custom root keys use hyphens in place of underscores. Colliding spellings raise an error.
    Settings come first, followed by sections in ACT dataclass field order.
    Sections absent from the dataclass follow in input order. Nested keys retain their names and order.
    """
    normalized_custom_configuration: dict[str, Any] = {}
    original_root_keys: dict[str, str] = {}
    for key, value in strip_empties_from_dict(custom_configuration or {}).items():
        normalized_key = key.replace("_", "-")
        if normalized_key in original_root_keys:
            msg = (
                f"'digital_twin_act_custom_configuration' contains both '{original_root_keys[normalized_key]}' and '{key}', "
                f"which normalize to '{normalized_key}'. Define the section once."
            )
            raise AristaAvdInvalidInputsError(msg)
        original_root_keys[normalized_key] = key
        normalized_custom_configuration[normalized_key] = value

    if custom_nodes := normalized_custom_configuration.get("nodes"):
        normalized_custom_configuration["nodes"] = _normalize_act_custom_nodes(custom_nodes)
        # Index native nodes by name so custom attributes merge into matching nodes
        topology = {**topology, "nodes": {name: attributes for node in topology.get("nodes") or [] for name, attributes in node.items()}}

    result = merge(topology, normalized_custom_configuration, list_merge="append", destructive_merge=False) if normalized_custom_configuration else topology
    if custom_nodes:
        # Restore ACT's list of dictionaries keyed by node name
        result["nodes"] = [{name: attributes} for name, attributes in result["nodes"].items()]

    root_key_order = [
        "settings",
        *(dataclass_field.name.replace("_", "-") for dataclass_field in fields(ACTDigitalTwin) if dataclass_field.name != "settings"),
    ]
    return {**{key: result[key] for key in root_key_order if key in result}, **result}


def _normalize_act_custom_nodes(custom_nodes: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Index nodes by name so the regular dictionary merge can combine native and custom attributes."""
    nodes: dict[str, dict[str, Any]] = {}
    for node_type, node_definitions in custom_nodes.items():
        if not isinstance(node_definitions, list):
            msg = f"Expected a list of nodes under 'digital_twin_act_custom_configuration.nodes.{node_type}'."
            raise AristaAvdInvalidInputsError(msg)
        for node in node_definitions:
            if not isinstance(node, dict) or not isinstance(name := node.get("name"), str) or not name:
                msg = f"Each node under 'digital_twin_act_custom_configuration.nodes.{node_type}' must be a dictionary with a non-empty string 'name'."
                raise AristaAvdInvalidInputsError(msg)
            if name in nodes:
                msg = f"Custom ACT node '{name}' is defined more than once under 'digital_twin_act_custom_configuration.nodes'."
                raise AristaAvdInvalidInputsError(msg)
            nodes[name] = {
                "node_type": node_type.replace("_", "-"),
                **{key: value for key, value in node.items() if key not in ("name", "node_type")},
            }
    return nodes


def validate_act_topology(topology: dict[str, Any]) -> None:
    """Check the merged topology against the full schema after partial overrides have been applied."""
    from pyavd_utils.validation import validate_json_with_adhoc_schema  # noqa: PLC0415

    # Present ACT's node list in the grouped input format expected by the schema
    validation_data = {key.replace("-", "_"): value for key, value in topology.items() if key != "nodes"}
    if topology.get("nodes"):
        nodes: dict[str, list[dict[str, Any]]] = {}
        for node in topology["nodes"]:
            for name, attributes in node.items():
                node_type = attributes.get("node_type")
                if not isinstance(node_type, str) or not node_type:
                    msg = f"Node '{name}' in the merged ACT topology must have a non-empty string 'node_type'."
                    raise AristaAvdInvalidInputsError(msg)
                nodes.setdefault(node_type.replace("-", "_"), []).append({**attributes, "name": name})
        validation_data["nodes"] = nodes

    validation_result = validate_json_with_adhoc_schema(data_as_json=json.dumps(validation_data), schema_as_json=_get_act_validation_schema_json())
    if validation_result.violations:
        details = "\n".join(str(AvdValidationError.from_violation(violation)) for violation in validation_result.violations)
        msg = f"Invalid ACT topology after merging 'digital_twin_act_custom_configuration':\n{details}"
        raise AristaAvdInvalidInputsError(msg)


def _get_act_validation_schema_json() -> str:
    """Serialize the resolved ACT schema with required-key checks enabled for the merged result."""
    from pyavd._schema.store import create_store  # noqa: PLC0415

    schema = create_store()["eos_designs"]["keys"]["digital_twin_act_custom_configuration"]
    return json.dumps({key: value for key, value in schema.items() if key != "relaxed_validation"})
