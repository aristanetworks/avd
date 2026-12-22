# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.

from __future__ import annotations

from typing import TYPE_CHECKING
from unittest.mock import call, create_autospec, patch

import pytest
import yaml

from pyavd._eos_designs.eos_designs_facts.schema import EosDesignsFacts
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


@pytest.mark.parametrize(
    ("valid_devices", "allow_partial_build", "builds_facts"),
    [
        pytest.param(("first",), False, False, id="mixed-results-stop-by-default"),
        pytest.param(("first",), True, True, id="mixed-results-continue-with-opt-in"),
        pytest.param((), True, False, id="all-fail-stop-even-with-opt-in"),
    ],
)
def test_common_build_gates_facts_on_model_loading(tmp_path: Path, valid_devices: tuple[str, ...], allow_partial_build: bool, builds_facts: bool) -> None:
    project_config = e2e_test_avd.ProjectConfig(project_dir=tmp_path, continue_on_input_errors=allow_partial_build)
    scenario_config = e2e_test_avd.ScenarioConfig.from_project("default", project_config, e2e_test_avd.ScenarioConfigOverrides())
    config = e2e_test_avd.FabricConfig.from_scenario("FABRIC", scenario_config, e2e_test_avd.FabricConfigOverrides())
    build = e2e_test_avd.AvdV6Build(config, create_autospec(e2e_test_avd.AvdBuildContext, instance=True), ["first", "second"])
    invalid_inputs = {"custom_structured_configuration_router_bgp": []}
    valid_inputs = {"fabric_name": "FABRIC"}
    build._validated_inputs_dict.update({device: valid_inputs if device in valid_devices else invalid_inputs for device in build.devices})

    try:
        with patch.object(e2e_test_avd, "get_avd_facts_for_fabric", return_value={}) as get_facts:
            assert build.common_build_stage() is builds_facts

        error_dir = config.full_error_dir / "FABRIC"
        errors = {path.parent.name: path.read_text() for path in error_dir.glob("*/model_load_error.txt")}
        assert errors.keys() == set(build.devices) - set(valid_devices)
        for error in errors.values():
            assert error.startswith("TypeError:")
            assert "RouterBgp" in error

        if builds_facts:
            get_facts.assert_called_once()
            assert set(get_facts.call_args.args[1]) == set(valid_devices)
            assert get_facts.call_args.args[2] == dict.fromkeys(valid_devices, valid_inputs)
        else:
            get_facts.assert_not_called()
    finally:
        build.close()


@pytest.mark.parametrize("dump_tracebacks", [False, True])
def test_fabric_documentation_exception_is_captured(tmp_path: Path, dump_tracebacks: bool) -> None:
    """A documentation API failure must produce a contextual diagnostic rather than aborting the runner."""
    project = e2e_test_avd.ProjectConfig(project_dir=tmp_path, dump_tracebacks=dump_tracebacks)
    scenario = e2e_test_avd.ScenarioConfig.from_project("default", project, e2e_test_avd.ScenarioConfigOverrides())
    config = e2e_test_avd.FabricConfig.from_scenario("TEST_FABRIC", scenario, e2e_test_avd.FabricConfigOverrides())
    context = create_autospec(e2e_test_avd.AvdBuildContext, instance=True)
    build = e2e_test_avd.AvdV6Build(config, context, [])
    build._avd_facts_shm_info = e2e_test_avd.SharedMemoryMetadata(name="unused", size=0)

    with (
        patch.object(e2e_test_avd, "_load_avd_facts_from_shm", return_value={}),
        patch.object(build, "read_structured_configs", return_value={}),
        patch("pyavd.get_fabric_documentation", side_effect=ValueError("documentation failed")),
    ):
        assert build.common_documentation_stage() is False

    diagnostic = (tmp_path / "errors/TEST_FABRIC/fabric_documentation_error.txt").read_text()
    assert "ValueError: documentation failed" in diagnostic
    assert ("Traceback (most recent call last):" in diagnostic) == dump_tracebacks
    assert not config.full_docs_dir.exists()


def test_containerlab_removes_obsolete_identity_files(tmp_path: Path) -> None:
    """Repeated builds update partial identities and delete files only for nodes losing all identity settings."""
    project = e2e_test_avd.ProjectConfig(
        project_dir=tmp_path,
        clean=False,
        digital_twin=True,
        documentation=e2e_test_avd.ProjectDocumentationConfig(fabric_doc=False),
    )
    scenario = e2e_test_avd.ScenarioConfig.from_project("default", project, e2e_test_avd.ScenarioConfigOverrides())
    config = e2e_test_avd.FabricConfig.from_scenario("TEST_FABRIC", scenario, e2e_test_avd.FabricConfigOverrides())
    build = e2e_test_avd.AvdV6Build(config, create_autospec(e2e_test_avd.AvdBuildContext, instance=True), ["leaf1", "leaf2"])
    build._avd_facts_shm_info = e2e_test_avd.SharedMemoryMetadata(name="unused", size=0)
    facts = {
        "leaf1": EosDesignsFacts._from_dict({"mgmt_ip": "192.0.2.1/24"}),
        "leaf2": EosDesignsFacts._from_dict({"mgmt_ip": "192.0.2.2/24"}),
    }
    metadata = {"digital_twin": {"environment": "containerlab"}, "serial_number": "DTLEAF1", "system_mac_address": "02:1c:73:00:00:01"}
    structured_configs = {
        "leaf1": {"metadata": metadata},
        "leaf2": {"metadata": {"digital_twin": {"environment": "containerlab"}, "serial_number": "DTLEAF2"}},
    }
    identity_file = tmp_path / "sn" / "leaf1.txt"
    other_identity_file = tmp_path / "sn" / "leaf2.txt"
    topology_file = tmp_path / "TEST_FABRIC-topology.clab.yml"

    with (
        patch.object(e2e_test_avd, "_load_avd_facts_from_shm", return_value=facts),
        patch.object(build, "read_structured_configs", return_value=structured_configs),
    ):
        assert build.common_documentation_stage() is True
        assert identity_file.read_text() == "SERIALNUMBER=DTLEAF1\nSYSTEMMACADDR=02:1c:73:00:00:01\n"

        metadata.pop("serial_number")
        assert build.common_documentation_stage() is True
        assert identity_file.read_text() == "SYSTEMMACADDR=02:1c:73:00:00:01\n"

        metadata.pop("system_mac_address")
        for _ in range(2):
            assert build.common_documentation_stage() is True
            assert not identity_file.exists()
            assert other_identity_file.read_text() == "SERIALNUMBER=DTLEAF2\n"
            assert "binds" not in yaml.safe_load(topology_file.read_text())["topology"]["nodes"]["leaf1"]
