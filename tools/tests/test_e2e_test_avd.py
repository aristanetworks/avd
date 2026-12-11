# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.

from __future__ import annotations

from typing import TYPE_CHECKING
from unittest.mock import call, create_autospec, patch

import pytest

from tools import e2e_test_avd

if TYPE_CHECKING:
    from pathlib import Path


@pytest.mark.parametrize(
    ("validation_results", "allow_partial_build", "builds_first_fabric"),
    [
        pytest.param((True, False), False, False, id="mixed-results-stop-by-default"),
        pytest.param((True, False), True, True, id="mixed-results-continue-with-opt-in"),
        pytest.param((False, False), True, False, id="all-invalid-stop-even-with-opt-in"),
        pytest.param((True, True), False, True, id="all-valid-continue-by-default"),
    ],
)
def test_build_gates_fabric_stages_on_input_validation(
    tmp_path: Path, validation_results: tuple[bool, ...], allow_partial_build: bool, builds_first_fabric: bool
) -> None:
    project_config = e2e_test_avd.ProjectConfig(project_dir=tmp_path, clean=False)
    scenario_config = e2e_test_avd.ScenarioConfig.from_project("default", project_config, e2e_test_avd.ScenarioConfigOverrides())
    fabric_overrides = {"FIRST": e2e_test_avd.FabricConfigOverrides(continue_on_input_errors=True)} if allow_partial_build else {}
    scenario = e2e_test_avd.Scenario(config=scenario_config, fabric_overrides=fabric_overrides)

    first_build = create_autospec(e2e_test_avd.AvdV6Build, instance=True)
    first_build.validation_stage.return_value = iter(validation_results)
    first_build.common_build_stage.return_value = True
    first_build.device_build_stage.return_value = iter((True,))
    next_build = create_autospec(e2e_test_avd.AvdV6Build, instance=True)
    next_build.validation_stage.return_value = iter((True,))
    next_build.common_build_stage.return_value = True
    next_build.device_build_stage.return_value = iter((True,))

    with (
        patch.object(e2e_test_avd, "AvdBuildContext", autospec=True) as build_context,
        patch.object(e2e_test_avd, "group_devices_per_fabric", return_value={"FIRST": ["first", "second"], "NEXT": ["third"]}),
        patch.object(e2e_test_avd, "AvdV6Build", side_effect=[first_build, next_build]),
    ):
        e2e_test_avd.build(scenario)

    build_stages = [call.common_build_stage(), call.device_build_stage(), call.common_documentation_stage()]
    expected_first_calls = [call.validation_stage()]
    if builds_first_fabric:
        expected_first_calls.extend(build_stages)
    expected_first_calls.append(call.close())

    assert first_build.mock_calls == expected_first_calls
    assert next_build.mock_calls == [call.validation_stage(), *build_stages, call.close()]
    build_context.return_value.close.assert_called_once_with()
