# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

import pytest

from pyavd import get_avd_facts, get_device_config, get_device_structured_config, validate_inputs, validate_structured_config
from pyavd.api.schemas import AVDDesign


@pytest.mark.parametrize(
    ("inputs", "path"),
    [
        ({"fabric_name": "FABRIC", "devices": [{"name": "", "type": "l2leaf"}]}, ["devices", "0", "name"]),
        ({"fabric_name": "FABRIC", "type": "l2leaf", "l2leaf": {"nodes": [{"name": ""}]}}, ["l2leaf", "nodes", "0", "name"]),
        (
            {"fabric_name": "FABRIC", "type": "l2leaf", "l2leaf": {"node_groups": [{"group": "GROUP", "nodes": [{"name": ""}]}]}},
            ["l2leaf", "node_groups", "0", "nodes", "0", "name"],
        ),
    ],
)
def test_design_rejects_empty_node_names(inputs: dict, path: list[str]) -> None:
    result = validate_inputs(inputs)

    assert result.validated_data is None
    assert len(result.validation_result.violations) == 1
    assert result.validation_result.violations[0].path == path


def test_eos_config_rejects_empty_hostname() -> None:
    result = validate_structured_config({"hostname": ""})

    assert result.validated_data is None
    assert len(result.validation_result.violations) == 1
    assert result.validation_result.violations[0].path == ["hostname"]


@pytest.mark.parametrize("hostname", ["a", "leaf1"])
def test_nonempty_hostname_validates_and_renders(hostname: str) -> None:
    """Keep the one-character boundary and ordinary names working through the full pipeline."""
    design = {"fabric_name": "FABRIC", "devices": [{"name": hostname, "type": "l2leaf"}]}
    validated_design = validate_inputs(design)
    assert validated_design.validation_result.violations == []
    assert validated_design.validated_data is not None
    model = AVDDesign._from_dict(validated_design.validated_data)
    facts = get_avd_facts({hostname: model})
    structured = get_device_structured_config(hostname, model, facts)
    validated_eos = validate_structured_config(structured._as_dict())

    assert validated_eos.validation_result.violations == []
    assert validated_eos.validated_data is not None
    assert f"hostname {hostname}" in get_device_config(validated_eos.validated_data).splitlines()


@pytest.mark.parametrize("structured", [{}, {"hostname": None}])
def test_omitted_or_null_hostname_still_omits_cli(structured: dict) -> None:
    result = validate_structured_config(structured)

    assert result.validation_result.violations == []
    assert result.validated_data is not None
    assert not any(line.startswith("hostname") for line in get_device_config(result.validated_data).splitlines())
