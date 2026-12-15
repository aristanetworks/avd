# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

import asyncio
import json
import logging
import os
import re
import sys
from datetime import UTC, datetime
from types import SimpleNamespace
from typing import TYPE_CHECKING, ClassVar
from unittest.mock import MagicMock, mock_open, patch

import pytest
from ansible.errors import AnsibleActionFail

import ansible_collections.arista.avd.plugins.action.anta_workflow as anta_module
from ansible_collections.arista.avd.plugins.action.anta_workflow import (
    PLUGIN_NAME,
    ActionModule,
    build_anta_device,
    build_anta_runner_objects,
    build_reports,
    filter_devices_for_validation,
    get_ansible_vars,
    get_device_catalog_filters,
    load_one_structured_config,
    load_user_catalogs,
    run_anta,
    setup_anta_debug_mode,
    update_ansible_result,
)
from pyavd._anta.lib import AntaCatalog, AntaInventory, AntaTest, AntaTestDefinition, AsyncEOSDevice, ResultManager
from pyavd.api.anta import AVDFabricData

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path
    from typing import Any

    from ansible_collections.arista.avd.plugins.plugin_utils.utils.avd_action_plugin.log_handlers import LoggingOutcome

MODULE_PATH = "ansible_collections.arista.avd.plugins.action.anta_workflow"
AVD_LOGGER_NAME = "ansible_collections.arista.avd"
DEFAULT_RUN_OVERVIEW_DATA = anta_module.RunOverviewData(
    test_execution_start_time=datetime(2026, 1, 1, 0, 0, 0, tzinfo=UTC),
    test_execution_end_time=datetime(2026, 1, 1, 0, 0, 1, tzinfo=UTC),
)


def test_get_ansible_vars_logs_info_when_device_not_deployed(caplog: pytest.LogCaptureFixture) -> None:
    """An INFO log is emitted for each device skipped because is_deployed=False."""
    apv = MagicMock()
    apv.__getitem__.side_effect = lambda device: {"leaf1": {"inventory_hostname": "leaf1", "is_deployed": False}}[device]
    with caplog.at_level(logging.INFO, logger=AVD_LOGGER_NAME):
        get_ansible_vars(["leaf1"], apv)
    assert "<leaf1> Device marked as not deployed - Skipping all tests" in caplog.messages


@pytest.mark.parametrize(
    ("filter_key", "expected_msg"),
    [
        pytest.param(
            "run_tests",
            "<leaf1> run_tests overridden from ['TestBGP'] to ['TestMTU']",
            id="run_tests_overridden",
        ),
        pytest.param(
            "skip_tests",
            "<leaf1> skip_tests overridden from ['TestBGP'] to ['TestMTU']",
            id="skip_tests_overridden",
        ),
    ],
)
def test_get_device_catalog_filters_logs_debug_when_filter_overridden(
    caplog: pytest.LogCaptureFixture,
    *,
    filter_key: str,
    expected_msg: str,
) -> None:
    """A DEBUG log is emitted when a later filter overrides an already-set run_tests or skip_tests."""
    filters = [{filter_key: ["TestBGP"]}, {filter_key: ["TestMTU"]}]
    with caplog.at_level(logging.DEBUG, logger=AVD_LOGGER_NAME):
        get_device_catalog_filters("leaf1", filters)
    assert expected_msg in caplog.messages


def test_build_anta_runner_objects_logs_warning_when_eapi_not_enabled(monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture) -> None:
    """A WARNING is emitted when a device's structured config has neither enable_https nor enable_http."""
    monkeypatch.setattr(anta_module, "STRUCTURED_CONFIGS", {"leaf1": {"management_api_http": {}}})
    monkeypatch.setattr(anta_module, "FABRIC_DATA", MagicMock())
    monkeypatch.setattr(anta_module, "PLUGIN_ARGS", {"avd_catalogs": {"filters": []}})
    monkeypatch.setattr(anta_module, "USER_CATALOG", None)
    with (
        patch(f"{MODULE_PATH}.ResultManager"),
        patch(f"{MODULE_PATH}.AntaInventory"),
        patch(f"{MODULE_PATH}.AntaCatalog"),
        caplog.at_level(logging.WARNING, logger=AVD_LOGGER_NAME),
    ):
        build_anta_runner_objects(["leaf1"])
    assert "<leaf1> Device eAPI is not enabled in the structured configuration - Skipping all tests" in caplog.messages


def test_load_user_catalogs_logs_warning_for_unsupported_file_format(tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
    """A WARNING is emitted for each catalog file whose extension is not YAML or JSON."""
    catalog_file = tmp_path / "catalog.txt"
    catalog_file.touch()
    with (
        patch(f"{MODULE_PATH}.AntaCatalog") as mock_catalog,
        caplog.at_level(logging.WARNING, logger=AVD_LOGGER_NAME),
    ):
        mock_catalog.merge_catalogs.return_value = MagicMock()
        load_user_catalogs(str(tmp_path))
    assert f"Skipped user-defined ANTA catalog file {catalog_file} - unsupported format" in caplog.messages


def test_load_user_catalogs_logs_info_when_loading_catalog(tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
    """An INFO log naming the catalog file is emitted when a supported catalog is loaded."""
    catalog_file = tmp_path / "catalog.yml"
    catalog_file.touch()
    with (
        patch(f"{MODULE_PATH}.AntaCatalog") as mock_catalog,
        caplog.at_level(logging.INFO, logger=AVD_LOGGER_NAME),
    ):
        mock_catalog.parse.return_value = MagicMock()
        mock_catalog.merge_catalogs.return_value = MagicMock()
        load_user_catalogs(str(tmp_path))
    assert f"Loading user-defined ANTA catalog from {catalog_file}" in caplog.messages


def test_load_user_catalogs_logs_info_when_no_catalogs_found(tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
    """An INFO log is emitted when the catalog directory contains no supported files."""
    with (
        patch(f"{MODULE_PATH}.AntaCatalog") as mock_catalog,
        caplog.at_level(logging.INFO, logger=AVD_LOGGER_NAME),
    ):
        mock_catalog.merge_catalogs.return_value = MagicMock()
        load_user_catalogs(str(tmp_path))
    assert f"No user-defined ANTA catalogs found in directory: {tmp_path}" in caplog.messages


@pytest.mark.parametrize(
    ("debug_flag", "verbosity", "pythonasynciodebug", "expected_msg"),
    [
        pytest.param(
            True,
            2,
            False,
            "Initial ANTA_DEBUG value: True",
            id="initial_value_logged",
        ),
        pytest.param(
            True,
            2,
            False,
            "ANTA_DEBUG is True and Ansible verbosity (2) < 3. Overriding ANTA_DEBUG to False for this plugin run",
            id="overriding_flag",
        ),
        pytest.param(
            True,
            1,
            True,
            "ANTA_DEBUG was True (causing PYTHONASYNCIODEBUG=1). "
            "Since ANTA_DEBUG is now overridden to False by the plugin, deleting PYTHONASYNCIODEBUG environment variable",
            id="deleting_pythonasynciodebug",
        ),
        pytest.param(
            True,
            3,
            False,
            "ANTA_DEBUG is True and Ansible verbosity (3) >= 3. ANTA debug mode will remain active as per the environment variable",
            id="remaining_active_high_verbosity",
        ),
        pytest.param(
            False,
            0,
            False,
            "ANTA_DEBUG is False. Plugin will not change ANTA debug settings",
            id="flag_already_false",
        ),
    ],
)
def test_setup_anta_debug_mode_logs_debug_messages(
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
    *,
    debug_flag: bool,
    verbosity: int,
    pythonasynciodebug: bool,
    expected_msg: str,
) -> None:
    """Each setup_anta_debug_mode code path emits the expected DEBUG log message."""
    fake_mod = MagicMock()
    fake_mod.__DEBUG__ = debug_flag
    monkeypatch.setitem(sys.modules, "anta.logger", fake_mod)
    if pythonasynciodebug:
        monkeypatch.setenv("PYTHONASYNCIODEBUG", "1")
    with caplog.at_level(logging.DEBUG, logger=AVD_LOGGER_NAME):
        setup_anta_debug_mode(verbosity=verbosity)
    assert expected_msg in caplog.messages


def test_action_module_run_logs_warning_when_user_catalog_has_no_tests(action_module: Callable[..., ActionModule]) -> None:
    """A WARNING is emitted and the task exits early when user catalogs are empty and AVD catalogs are disabled."""
    module = action_module(ActionModule, task_args={"save_logs": True, "live_display": False})
    validated_args = {
        "device_list": ["leaf1"],
        "avd_catalogs": {"enabled": False},
        "user_catalogs": {"enabled": True, "input_dir": "/some/catalogs"},
    }
    empty_catalog = MagicMock()
    empty_catalog.tests = []
    with (
        patch(f"{MODULE_PATH}.HAS_PYAVD", new=True),
        patch(f"{MODULE_PATH}.setup_anta_debug_mode"),
        patch.object(module, "validate_argument_spec", return_value=(MagicMock(), validated_args)),
        patch(f"{MODULE_PATH}.strip_empties_from_dict", side_effect=lambda d: d),
        patch(f"{MODULE_PATH}.get_ansible_vars", return_value={"leaf1": {}}),
        patch(f"{MODULE_PATH}.ActionPluginVars"),
        patch(f"{MODULE_PATH}.load_user_catalogs", return_value=empty_catalog),
    ):
        result = module.run(task_vars={})
    assert result["logs"]["warnings"] == ["[anta-workflow] No tests found in the user-defined ANTA catalogs, exiting"]


@pytest.mark.parametrize(
    ("dry_run", "expected_run_mode"),
    [
        pytest.param(False, "run", id="normal_run"),
        pytest.param(True, "dry-run", id="dry_run"),
    ],
)
def test_run_anta_logs_info_for_start_and_completion(
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
    *,
    dry_run: bool,
    expected_run_mode: str,
) -> None:
    """INFO logs are emitted when ANTA starts and completes for the given devices and run mode."""
    monkeypatch.setattr(anta_module, "PLUGIN_ARGS", {"runner": {"dry_run": dry_run, "tags": []}})
    with (
        patch(f"{MODULE_PATH}.build_anta_runner_objects", return_value=(MagicMock(), MagicMock(), MagicMock())),
        # `run` is mocked below, so use a synchronous stub for the async runner to avoid creating an unawaited coroutine.
        patch(f"{MODULE_PATH}.AntaRunner"),
        patch(f"{MODULE_PATH}.run"),
        caplog.at_level(logging.INFO, logger=AVD_LOGGER_NAME),
    ):
        run_anta(["leaf1", "leaf2"])
    assert f"Starting ANTA {expected_run_mode} for devices: leaf1, leaf2" in caplog.messages
    assert f"ANTA {expected_run_mode} completed for devices: leaf1, leaf2" in caplog.messages


@pytest.mark.parametrize(
    "dry_run",
    [
        pytest.param(False, id="normal_run"),
        pytest.param(True, id="dry_run"),
    ],
)
@pytest.mark.parametrize(
    ("tags", "expected_tags"),
    [
        pytest.param([], None, id="no_tags"),
        pytest.param(["leaf", "spine"], {"leaf", "spine"}, id="with_tags"),
    ],
)
def test_run_anta_passes_arguments_to_runner(
    monkeypatch: pytest.MonkeyPatch,
    *,
    dry_run: bool,
    tags: list[str],
    expected_tags: set[str] | None,
) -> None:
    """The new runner receives the AVD objects, filters, and run options."""
    monkeypatch.setattr(anta_module, "PLUGIN_ARGS", {"runner": {"dry_run": dry_run, "tags": tags}})
    result_manager, inventory, catalog = object(), object(), object()
    runner_result = object()
    runner = MagicMock()
    runner.run.return_value = runner_result
    with (
        patch(f"{MODULE_PATH}.build_anta_runner_objects", return_value=(result_manager, inventory, catalog)) as build_objects,
        # `run` is mocked below, so use a synchronous stub for the async runner to avoid creating an unawaited coroutine.
        patch(f"{MODULE_PATH}.AntaRunner", return_value=runner) as anta_runner,
        patch(f"{MODULE_PATH}.run") as run_async,
    ):
        result = run_anta(["leaf1", "leaf2"])

    build_objects.assert_called_once_with(["leaf1", "leaf2"])
    anta_runner.assert_called_once_with()
    runner.run.assert_called_once_with(
        inventory=inventory,
        catalog=catalog,
        result_manager=result_manager,
        filters=anta_module.AntaRunFilters(tags=expected_tags),
        dry_run=dry_run,
        disconnect=True,
    )
    run_async.assert_called_once_with(runner_result)
    assert result is result_manager


def test_run_anta_filters_inventory_by_tags_with_anta_runner(monkeypatch: pytest.MonkeyPatch) -> None:
    """The real ANTA runner excludes untagged devices from its selected inventory."""
    monkeypatch.setattr(anta_module, "PLUGIN_ARGS", {"runner": {"dry_run": True, "tags": ["leaf"]}})

    class TaggedNoopTest(AntaTest):
        """A no-op test used to drive the runner through inventory and test selection in dry-run mode."""

        categories: ClassVar[list[str]] = ["unit"]
        commands: ClassVar[list[Any]] = []

        @AntaTest.anta_test
        def test(self) -> None:
            self.result.is_success()

    inventory = AntaInventory()
    inventory.add_device(
        AsyncEOSDevice(name="leaf1", host="127.0.0.1", username="test", password="", tags={"leaf"}, disable_cache=True),
    )
    inventory.add_device(
        AsyncEOSDevice(name="spine1", host="127.0.0.2", username="test", password="", tags={"spine"}, disable_cache=True),
    )
    run_contexts = []
    result_manager = ResultManager()
    catalog = AntaCatalog(tests=[AntaTestDefinition(test=TaggedNoopTest, inputs={"filters": {"tags": {"leaf"}}})])

    def run_async(awaitable: Any) -> Any:
        """Run ANTA's dry-run coroutine and retain its context for assertions."""
        run_context = asyncio.run(awaitable)
        run_contexts.append(run_context)
        return run_context

    with (
        patch(f"{MODULE_PATH}.build_anta_runner_objects", return_value=(result_manager, inventory, catalog)),
        patch(f"{MODULE_PATH}.run", side_effect=run_async),
    ):
        run_anta(["leaf1", "spine1"])

    assert len(run_contexts) == 1
    assert set(run_contexts[0].inventory) == {"leaf1", "spine1"}
    assert set(run_contexts[0].selected_inventory) == {"leaf1"}
    assert run_contexts[0].devices_filtered_at_setup == ["spine1"]
    assert [result.name for result in result_manager.results] == ["leaf1"]


def test_build_reports_logs_warning_when_all_results_hidden_by_filters(caplog: pytest.LogCaptureFixture) -> None:
    """A WARNING is emitted when exclude_statuses hides every result leaving an empty report."""
    mock_result_manager = MagicMock()
    mock_result_manager.results = [MagicMock()]
    mock_result_manager.get_total_results.return_value = 0
    mock_result_manager.device_stats = {}

    mock_filtered_manager = MagicMock()
    mock_filtered_manager.results = []
    mock_result_manager.filter.return_value = mock_filtered_manager

    batch_manager = MagicMock()
    batch_manager.results = [MagicMock()]

    report_settings = {
        "filters": {"exclude_statuses": ["success"]},
        "sorting": {
            "sort_fields": ["device", "test"],
            "status_priority": ["error", "failure", "skipped", "success", "unset"],
        },
    }

    with (
        patch(f"{MODULE_PATH}.ResultManager", return_value=mock_result_manager),
        patch(f"{MODULE_PATH}.sort_result_manager"),
        caplog.at_level(logging.WARNING, logger=AVD_LOGGER_NAME),
    ):
        build_reports(iter([batch_manager]), report_settings, run_overview_data=DEFAULT_RUN_OVERVIEW_DATA)

    assert "The report is empty because all results were hidden by the provided status filters: success" in caplog.messages


@pytest.mark.parametrize(
    ("report_settings_extra", "expected_log", "expect_markdown_report_call", "expect_run_overview_data"),
    [
        pytest.param({"csv_output": "/out/report.csv"}, "Generating CSV report at /out/report.csv", False, False, id="csv"),
        pytest.param(
            {"md_output": "/out/report.md"},
            "Generating Markdown report at /out/report.md",
            True,
            False,
            id="markdown-default-no-run-overview",
        ),
        pytest.param(
            {"md_output": "/out/report.md", "generate_run_overview": True},
            "Generating Markdown report at /out/report.md",
            True,
            True,
            id="markdown-run-overview",
        ),
        pytest.param({"json_output": "/out/report.json"}, "Generating JSON report at /out/report.json", False, False, id="json"),
    ],
)
def test_build_reports_logs_info_for_each_report_type(
    caplog: pytest.LogCaptureFixture,
    *,
    report_settings_extra: dict,
    expected_log: str,
    expect_markdown_report_call: bool,
    expect_run_overview_data: bool,
) -> None:
    """An INFO log naming the output path is emitted for each report format that is configured."""
    mock_result_manager = MagicMock()
    mock_result_manager.results = []
    mock_result_manager.get_total_results.return_value = 0
    mock_result_manager.device_stats = {}

    report_settings = {
        "sorting": {
            "sort_fields": ["device", "test"],
            "status_priority": ["error", "failure", "skipped", "success", "unset"],
        },
        **report_settings_extra,
    }

    with (
        patch(f"{MODULE_PATH}.ResultManager", return_value=mock_result_manager),
        patch(f"{MODULE_PATH}.sort_result_manager"),
        patch(f"{MODULE_PATH}.ReportCsv"),
        patch(f"{MODULE_PATH}.MDReportGenerator") as mock_md_report,
        patch("pathlib.Path.open", mock_open()),
        caplog.at_level(logging.INFO, logger=AVD_LOGGER_NAME),
    ):
        build_reports(iter([]), report_settings, run_overview_data=DEFAULT_RUN_OVERVIEW_DATA)

    assert expected_log in caplog.messages
    assert mock_md_report.return_value.generate.called is expect_markdown_report_call
    if expect_markdown_report_call:
        md_extra_data = mock_md_report.return_value.generate.call_args.kwargs["extra_data"]
        run_overview_keys = {"test_execution_start_time", "test_execution_end_time", "total_duration"}
        assert run_overview_keys.issubset(md_extra_data) is expect_run_overview_data


def test_build_reports_adds_markdown_run_overview_when_enabled() -> None:
    """The Markdown report includes start time, end time and duration in Run Overview when enabled."""
    mock_result_manager = MagicMock()
    mock_result_manager.results = []
    mock_result_manager.get_total_results.return_value = 0
    mock_result_manager.device_stats = {}
    test_execution_start_time = datetime(2026, 1, 1, 12, 30, 0, tzinfo=UTC)
    test_execution_end_time = datetime(2026, 1, 1, 12, 34, 56, tzinfo=UTC)
    report_settings = {
        "md_output": "/out/report.md",
        "generate_run_overview": True,
        "sorting": {
            "sort_fields": ["device", "test"],
            "status_priority": ["error", "failure", "skipped", "success", "unset"],
        },
    }
    with (
        patch(f"{MODULE_PATH}.ResultManager", return_value=mock_result_manager),
        patch(f"{MODULE_PATH}.sort_result_manager"),
        patch(f"{MODULE_PATH}.MDReportGenerator") as mock_md_report,
    ):
        build_reports(
            iter([]),
            report_settings,
            run_overview_data=anta_module.RunOverviewData(
                test_execution_start_time=test_execution_start_time,
                test_execution_end_time=test_execution_end_time,
            ),
        )

    md_extra_data = mock_md_report.return_value.generate.call_args.kwargs["extra_data"]
    assert md_extra_data["test_execution_start_time"] == test_execution_start_time
    assert md_extra_data["test_execution_end_time"] == test_execution_end_time
    assert md_extra_data["total_duration"] == test_execution_end_time - test_execution_start_time


def test_action_module_run_raises_when_pyavd_missing(action_module: Callable[..., ActionModule]) -> None:
    """run() raises AnsibleActionFail with the full message when HAS_PYAVD is False."""
    module = action_module(ActionModule, ansible_name=PLUGIN_NAME)
    with (
        patch(f"{MODULE_PATH}.HAS_PYAVD", new=False),
        pytest.raises(
            AnsibleActionFail,
            match=rf"Error during plugin '{PLUGIN_NAME}' execution: The {PLUGIN_NAME} plugin requires the 'pyavd' Python library. Got import error",
        ),
    ):
        module.run(task_vars={})


@pytest.mark.parametrize(
    ("validated_args", "error_match"),
    [
        pytest.param(
            {"device_list": []},
            r"'device_list' cannot be empty",
            id="empty_device_list",
        ),
        pytest.param(
            {"device_list": ["leaf1"], "avd_catalogs": {"enabled": False}, "user_catalogs": {"enabled": False}},
            r"At least one of 'avd_catalogs.enabled' or 'user_catalogs.enabled' must be set to True",
            id="both_catalogs_disabled",
        ),
        pytest.param(
            {"device_list": ["leaf1"], "avd_catalogs": {"enabled": True}},
            (
                r"When 'avd_catalogs.enabled' is True, a directory with device structured configurations "
                r"must be provided using the 'avd_catalogs.structured_config_dir' argument"
            ),
            id="avd_catalogs_without_structured_config_dir",
        ),
        pytest.param(
            {"device_list": ["leaf1"], "avd_catalogs": {"enabled": False}, "user_catalogs": {"enabled": True}},
            (
                r"When 'user_catalogs.enabled' is True, a directory with user-defined ANTA catalogs "
                r"must be provided using the 'user_catalogs.input_dir' argument"
            ),
            id="user_catalogs_without_input_dir",
        ),
    ],
)
def test_action_module_run_raises_on_invalid_args(
    action_module: Callable[..., ActionModule],
    *,
    validated_args: dict,
    error_match: str,
) -> None:
    """run() raises AnsibleActionFail for invalid argument combinations (empty device list, disabled catalogs, missing dirs)."""
    module = action_module(ActionModule)
    with (
        patch(f"{MODULE_PATH}.HAS_PYAVD", new=True),
        patch(f"{MODULE_PATH}.setup_anta_debug_mode"),
        patch.object(module, "validate_argument_spec", return_value=(MagicMock(), validated_args)),
        patch(f"{MODULE_PATH}.strip_empties_from_dict", side_effect=lambda d: d),
        patch(f"{MODULE_PATH}.get_ansible_vars", return_value={"leaf1": {}}),
        patch(f"{MODULE_PATH}.ActionPluginVars"),
        pytest.raises(AnsibleActionFail, match=rf"Error during plugin '{re.escape(PLUGIN_NAME)}' execution: {error_match}"),
    ):
        module.run(task_vars={})


def test_action_module_run_wraps_unexpected_exception(
    action_module: Callable[..., ActionModule],
) -> None:
    """The shared action base recasts unexpected exceptions with plugin context."""
    module = action_module(ActionModule, ansible_name=PLUGIN_NAME)
    validated_args = {
        "device_list": ["leaf1"],
        "avd_catalogs": {"enabled": False},
        "user_catalogs": {"enabled": True, "input_dir": "/some/catalogs"},
    }
    with (
        patch(f"{MODULE_PATH}.HAS_PYAVD", new=True),
        patch(f"{MODULE_PATH}.setup_anta_debug_mode"),
        patch.object(module, "validate_argument_spec", return_value=(MagicMock(), validated_args)),
        patch(f"{MODULE_PATH}.strip_empties_from_dict", side_effect=lambda d: d),
        patch(f"{MODULE_PATH}.get_ansible_vars", return_value={"leaf1": {}}),
        patch(f"{MODULE_PATH}.ActionPluginVars"),
        patch(f"{MODULE_PATH}.load_user_catalogs", side_effect=RuntimeError("disk on fire")),
        pytest.raises(AnsibleActionFail, match=rf"Error during plugin '{PLUGIN_NAME}' execution: disk on fire"),
    ):
        module.run(task_vars={})


@pytest.mark.parametrize(
    ("summary", "dry_run", "expected_failed", "expected_message"),
    [
        pytest.param(
            {"total_tests": 0, "tests_failed": 0, "tests_error": 0},
            False,
            True,
            "No ANTA tests were run.",
            id="no_tests_run",
        ),
        pytest.param(
            {"total_tests": 2, "tests_failed": 1, "tests_error": 0},
            False,
            True,
            "Task failed due to ANTA test failures/errors.",
            id="test_failure_run",
        ),
        pytest.param(
            {"total_tests": 2, "tests_failed": 0, "tests_error": 1},
            False,
            True,
            "Task failed due to ANTA test failures/errors.",
            id="test_error_run",
        ),
        pytest.param(
            {"total_tests": 2, "tests_failed": 0, "tests_error": 0},
            False,
            False,
            "ANTA tests completed without reported failures/errors.",
            id="success_run",
        ),
        pytest.param(
            {"total_tests": 0, "tests_failed": 0, "tests_error": 0},
            True,
            False,
            "ANTA dry-run completed with no tests to preview.",
            id="no_tests_dry_run",
        ),
        pytest.param(
            {"total_tests": 2, "tests_failed": 1, "tests_error": 0},
            True,
            True,
            "Task failed due to ANTA test failures/errors.",
            id="test_failure_dry_run",
        ),
        pytest.param(
            {"total_tests": 2, "tests_failed": 0, "tests_error": 1},
            True,
            True,
            "Task failed due to ANTA test failures/errors.",
            id="test_error_dry_run",
        ),
        pytest.param(
            {"total_tests": 2, "tests_failed": 0, "tests_error": 0},
            True,
            False,
            "ANTA tests completed without reported failures/errors.",
            id="success_dry_run",
        ),
    ],
)
def test_update_ansible_result_uses_only_test_outcomes(summary: dict[str, int], expected_failed: bool, expected_message: str, *, dry_run: bool) -> None:
    """ANTA test outcomes and run mode determine the task result independently of logging."""
    result: dict = {}

    updated_result = update_ansible_result(result, summary, dry_run=dry_run)

    assert updated_result is result
    assert result.get("failed", False) is expected_failed
    assert result["msg"] == expected_message
    assert result["anta_tests_summary"] is summary


def test_error_log_fails_successful_anta_result(action_module: Callable[..., ActionModule]) -> None:
    """ANTA retains its plugin-specific policy of failing an otherwise successful result on error logs."""
    summary = {"total_tests": 1, "tests_failed": 0, "tests_error": 0}
    module = action_module(ActionModule, task_args={"save_logs": False, "live_display": False})

    def successful_main(_task_vars: dict) -> None:
        update_ansible_result(module.result, summary)
        module.logger.error("ANTA worker error")

    with patch.object(module, "main", side_effect=successful_main):
        result = module.run()

    assert result["failed"] is True
    assert result["msg"] == "Errors detected during ANTA workflow execution."


@pytest.mark.parametrize(
    ("log_level", "expected_failed", "log_key"),
    [
        pytest.param(logging.WARNING, False, "warnings", id="warning_does_not_fail"),
        pytest.param(logging.ERROR, True, "errors", id="error_fails"),
        pytest.param(logging.CRITICAL, True, "errors", id="critical_fails"),
    ],
)
def test_worker_log_controls_final_anta_result(action_module: Callable[..., ActionModule], log_level: int, expected_failed: bool, log_key: str) -> None:
    """Actual forked run_anta logs are drained before ANTA applies its final task-failure policy."""
    module = action_module(ActionModule, task_args={"save_logs": True, "live_display": False})
    parent_pid = os.getpid()
    validated_args = {
        "device_list": ["leaf1"],
        "avd_catalogs": {"enabled": False},
        "user_catalogs": {"enabled": True, "input_dir": "/some/catalogs"},
        "runner": {"batch_size": 1, "tags": [], "dry_run": False},
        "report": {"sorting": {"sort_fields": ["device"], "status_priority": ["success"]}},
    }

    async def successful_runner(*, result_manager: Any, **_kwargs: Any) -> None:
        """Stub network execution, but emit a log and a successful ANTA result in the worker."""
        assert os.getpid() != parent_pid
        result_manager.add(anta_module.TestResult(name="leaf1", test="ExampleTest", categories=[], description="Example test", result="success"))
        anta_module.LOGGER.log(log_level, "Worker log from process %s", os.getpid())

    original_handle_logging_outcome = module._handle_logging_outcome

    def observe_logging_outcome(logging_outcome: LoggingOutcome) -> None:
        """Verify worker records are already available when the plugin's result policy runs."""
        assert logging_outcome.has_errors is expected_failed
        assert module.result["anta_tests_summary"]["tests_passed"] == 1
        assert len(module.result["logs"][log_key]) == 1
        original_handle_logging_outcome(logging_outcome)

    with (
        patch(f"{MODULE_PATH}.HAS_PYAVD", new=True),
        patch(f"{MODULE_PATH}.PLUGIN_ARGS", new=None),
        patch(f"{MODULE_PATH}.ANSIBLE_VARS", new=None),
        patch(f"{MODULE_PATH}.USER_CATALOG", new=None),
        patch(f"{MODULE_PATH}.setup_anta_debug_mode"),
        patch.object(module, "validate_argument_spec", return_value=(MagicMock(), validated_args)),
        patch(f"{MODULE_PATH}.get_ansible_vars", return_value={"leaf1": {}}),
        patch(f"{MODULE_PATH}.ActionPluginVars"),
        patch(f"{MODULE_PATH}.load_user_catalogs", return_value=MagicMock(tests=["ExampleTest"])),
        patch(f"{MODULE_PATH}.build_anta_runner_objects", return_value=(anta_module.ResultManager(), MagicMock(), MagicMock())),
        patch(f"{MODULE_PATH}.AntaRunner", return_value=SimpleNamespace(run=successful_runner)),
        patch.object(module, "_handle_logging_outcome", side_effect=observe_logging_outcome) as policy_hook,
    ):
        result = module.run(task_vars={"ansible_forks": 2})

    policy_hook.assert_called_once()
    assert result.get("failed", False) is expected_failed
    assert result["anta_tests_summary"]["total_tests"] == 1
    assert result["anta_tests_summary"]["tests_failed"] == 0
    assert result["anta_tests_summary"]["tests_error"] == 0
    assert re.fullmatch(r"\[anta-run-[0-9a-f]{8}\] Worker log from process \d+", result["logs"][log_key][0])
    if expected_failed:
        assert result["msg"] == "Errors detected during ANTA workflow execution."
    else:
        assert result["msg"] == "ANTA tests completed without reported failures/errors."


def test_setup_anta_debug_mode_raises_when_anta_logger_absent() -> None:
    """AnsibleActionFail is raised when anta.logger is not present in sys.modules."""
    with (
        patch.dict(sys.modules, {"anta.logger": None}),
        pytest.raises(
            AnsibleActionFail,
            match=(
                r"Cannot find the '__DEBUG__' attribute of the 'anta.logger' module, "
                r"even though PyAVD dependencies were expected to be loaded. "
                r"This indicates a severe issue with the Python environment or ANTA installation."
            ),
        ),
    ):
        setup_anta_debug_mode(verbosity=0)


@pytest.mark.parametrize(
    ("device_vars_extra", "expected_use_session_auth"),
    [
        pytest.param({"anta_use_session_auth": True}, True, id="enabled"),
        pytest.param({"anta_use_session_auth": False}, False, id="disabled"),
        pytest.param({}, False, id="default_false"),
    ],
)
def test_build_anta_device_passes_use_session_auth(
    monkeypatch: pytest.MonkeyPatch,
    *,
    device_vars_extra: dict,
    expected_use_session_auth: bool,
) -> None:
    """`anta_use_session_auth` from inventory is forwarded to AsyncEOSDevice as `use_session_auth`."""
    device_vars = {
        "inventory_hostname": "leaf1",
        "ansible_host": "10.0.0.1",
        "ansible_user": "admin",
        "ansible_password": "secret",
        **device_vars_extra,
    }
    monkeypatch.setattr(anta_module, "ANSIBLE_VARS", {"leaf1": device_vars})
    monkeypatch.setattr(anta_module, "PLUGIN_ARGS", {"runner": {"timeout": 30.0}})
    with patch(f"{MODULE_PATH}.AsyncEOSDevice") as mock_device:
        build_anta_device("leaf1")
    assert mock_device.call_args.kwargs["use_session_auth"] is expected_use_session_auth


def test_build_anta_device_raises_when_required_settings_missing(monkeypatch: pytest.MonkeyPatch) -> None:
    """ValueError with the device name is raised when host, username, or password cannot be resolved."""
    monkeypatch.setattr(anta_module, "ANSIBLE_VARS", {"leaf1": {}})
    monkeypatch.setattr(anta_module, "PLUGIN_ARGS", {})
    with pytest.raises(
        ValueError,
        match=(
            r"Device 'leaf1' is missing required connection settings. "
            r"Please make sure all required connection variables are defined in the Ansible inventory, "
            r"as specified in the role documentation."
        ),
    ):
        build_anta_device("leaf1")


def test_validate_argument_spec_materializes_runner_defaults(action_module: Callable[..., ActionModule]) -> None:
    """`apply_defaults` materializes runner defaults even when the runner block is omitted."""
    module = action_module(ActionModule, task_args={"device_list": ["leaf1"]})

    _validation_result, validated_args = module.validate_argument_spec(anta_module.ARGUMENT_SPEC)
    validated_args = anta_module.strip_empties_from_dict(validated_args)

    assert validated_args["runner"]["timeout"] == 30.0
    assert validated_args["runner"]["batch_size"] == 5
    assert validated_args["runner"]["dry_run"] is False


@pytest.mark.parametrize(
    "task_args_extra",
    [
        pytest.param({"report": {}}, id="with_report"),
        pytest.param({}, id="without_report"),
    ],
)
def test_validate_argument_spec_materializes_report_sorting_defaults(
    action_module: Callable[..., ActionModule],
    *,
    task_args_extra: dict,
) -> None:
    """`apply_defaults` materializes report.sorting defaults whether report is omitted or provided without sorting."""
    module = action_module(
        ActionModule,
        task_args={
            "device_list": ["leaf1"],
            **task_args_extra,
        },
    )

    _validation_result, validated_args = module.validate_argument_spec(anta_module.ARGUMENT_SPEC)
    validated_args = anta_module.strip_empties_from_dict(validated_args)

    assert validated_args["report"]["generate_run_overview"] is False
    assert validated_args["report"]["sorting"]["status_priority"] == ["error", "failure", "skipped", "success", "unset"]
    assert validated_args["report"]["sorting"]["sort_fields"] == ["device", "categories", "test", "description", "custom_field"]


def test_load_one_structured_config_raises_for_missing_file(tmp_path: Path) -> None:
    """FileNotFoundError is raised when the structured config file does not exist."""
    with pytest.raises(FileNotFoundError, match=r"Structured configuration file for device 'leaf1' not found"):
        load_one_structured_config("leaf1", str(tmp_path), "yml")


@pytest.mark.parametrize(
    ("summary_overrides", "has_errors", "expected_failed", "expected_msg"),
    [
        pytest.param(
            {"total_tests": 2},
            False,
            False,
            "ANTA tests completed without reported failures/errors.",
            id="success",
        ),
        pytest.param(
            {"total_tests": 2},
            True,
            True,
            "Errors detected during ANTA workflow execution.",
            id="workflow-error",
        ),
        pytest.param(
            {"total_tests": 0},
            False,
            True,
            "No ANTA tests were run.",
            id="no-tests",
        ),
        pytest.param(
            {"total_tests": 0},
            True,
            True,
            "Errors detected during ANTA workflow execution. No ANTA tests were run.",
            id="workflow-error-with-no-tests",
        ),
        pytest.param(
            {"total_tests": 2, "tests_failed": 1},
            False,
            True,
            "Task failed due to ANTA test failures/errors.",
            id="test-failure",
        ),
        pytest.param(
            {"total_tests": 2, "tests_error": 1, "tests_failed": 1},
            True,
            True,
            "Errors detected during ANTA workflow execution. ANTA tests reported failures/errors.",
            id="workflow-and-test-errors",
        ),
    ],
)
def test_update_ansible_result_maps_all_outcomes(
    action_module: Callable[..., ActionModule],
    *,
    summary_overrides: dict[str, int],
    has_errors: bool,
    expected_failed: bool,
    expected_msg: str,
) -> None:
    """Workflow log errors and ANTA test statistics produce the documented Ansible result."""
    summary = {
        "total_tests": 2,
        "tests_passed": 2,
        "tests_failed": 0,
        "tests_error": 0,
        "tests_skipped": 0,
        "tests_unset": 0,
        "devices_with_test_failures": [],
        "devices_with_test_errors": [],
        **summary_overrides,
    }

    module = action_module(ActionModule, task_args={"save_logs": False, "live_display": False})

    def main(_task_vars: dict) -> None:
        update_ansible_result(module.result, summary)
        if has_errors:
            module.logger.error("ANTA workflow error")

    with patch.object(module, "main", side_effect=main):
        result = module.run()

    assert result.get("failed", False) is expected_failed
    assert result["msg"] == expected_msg
    assert result["anta_tests_summary"] is summary


def test_sort_result_manager_orders_status_then_requested_fields() -> None:
    """Known statuses use the configured rank and unknown statuses sort last alphabetically."""
    results = [
        SimpleNamespace(result="success", name="leaf2", categories=["routing"], test="TestB", description="b", custom_field=None),
        SimpleNamespace(result="success", name="leaf4", categories=["a"], test="TestB", description="b", custom_field=None),
        SimpleNamespace(result="success", name="leaf4", categories=["z"], test="TestA", description="a", custom_field=None),
        SimpleNamespace(result="mystery", name="leaf1", categories=["routing"], test="TestA", description="a", custom_field=None),
        SimpleNamespace(result="failure", name="leaf3", categories=["routing"], test="TestA", description="a", custom_field=None),
        SimpleNamespace(result="success", name="leaf1", categories=["routing"], test="TestA", description="a", custom_field=None),
        SimpleNamespace(result="unset", name="leaf0", categories=["routing"], test="TestA", description="a", custom_field=None),
    ]
    result_manager = SimpleNamespace(results=results)

    anta_module.sort_result_manager(result_manager, ["failure", "success"], ["device", "test"])

    assert [(result.result, result.name, result.test) for result in result_manager.results] == [
        ("failure", "leaf3", "TestA"),
        ("success", "leaf1", "TestA"),
        ("success", "leaf2", "TestB"),
        ("success", "leaf4", "TestA"),
        ("success", "leaf4", "TestB"),
        ("mystery", "leaf1", "TestA"),
        ("unset", "leaf0", "TestA"),
    ]


def test_build_reports_aggregates_results_and_device_statistics() -> None:
    """Batch results are merged and converted into the summary consumed by Ansible."""

    class FakeResultManager:
        def __init__(self) -> None:
            self.results = []
            self.device_stats = {
                "leaf1": SimpleNamespace(tests_failure_count=1, tests_error_count=0),
                "leaf2": SimpleNamespace(tests_failure_count=0, tests_error_count=1),
            }

        def add(self, result: SimpleNamespace) -> None:
            self.results.append(result)

        def get_total_results(self, statuses: set[str] | None = None) -> int:
            if statuses is None:
                return len(self.results)
            return sum(result.result in statuses for result in self.results)

    batch_results = [
        SimpleNamespace(
            results=[
                SimpleNamespace(result="failure", name="leaf1", categories=[], test="TestB", description="b", custom_field=None),
                SimpleNamespace(result="success", name="leaf2", categories=[], test="TestA", description="a", custom_field=None),
            ],
        ),
        SimpleNamespace(
            results=[SimpleNamespace(result="error", name="leaf2", categories=[], test="TestC", description="c", custom_field=None)],
        ),
    ]
    report_settings = {
        "sorting": {"sort_fields": ["device", "test"], "status_priority": ["error", "failure", "success"]},
        "filters": {},
    }

    with patch(f"{MODULE_PATH}.ResultManager", FakeResultManager):
        summary = build_reports(iter(batch_results), report_settings, run_overview_data=DEFAULT_RUN_OVERVIEW_DATA)

    assert summary == {
        "total_tests": 3,
        "tests_passed": 1,
        "tests_failed": 1,
        "tests_error": 1,
        "tests_skipped": 0,
        "tests_unset": 0,
        "devices_with_test_failures": ["leaf1"],
        "devices_with_test_errors": ["leaf2"],
    }


def test_build_reports_filters_report_without_hiding_test_failures(tmp_path: Path) -> None:
    """Report filters hide individual results without changing summary counts or failing devices."""
    manager = anta_module.ResultManager()
    for device, status in [("leaf1", "failure"), ("leaf2", "success")]:
        manager.add(anta_module.TestResult(name=device, test="VerifyNTP", categories=["system"], description="Verify NTP", result=status))

    report_path = tmp_path / "report.json"
    summary = build_reports(
        iter([manager]),
        {
            "json_output": str(report_path),
            "filters": {"exclude_statuses": ["failure"]},
            "sorting": {"sort_fields": ["device"], "status_priority": ["failure", "success"]},
        },
        run_overview_data=DEFAULT_RUN_OVERVIEW_DATA,
    )

    results = json.loads(report_path.read_text(encoding="UTF-8"))
    assert [(result["name"], result["result"]) for result in results] == [("leaf2", "success")]
    assert summary["total_tests"] == 2
    assert summary["tests_passed"] == 1
    assert summary["tests_failed"] == 1
    assert summary["devices_with_test_failures"] == ["leaf1"]


def test_build_anta_runner_objects_builds_catalog_and_inventory_without_connecting(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Catalog generation and device construction can be tested without invoking ANTA or eAPI."""
    structured_config = {"leaf1": {"management_api_http": {"enable_https": True}}}
    monkeypatch.setattr(anta_module, "STRUCTURED_CONFIGS", structured_config)
    monkeypatch.setattr(anta_module, "FABRIC_DATA", MagicMock(name="fabric_data"))
    monkeypatch.setattr(
        anta_module,
        "PLUGIN_ARGS",
        {
            "avd_catalogs": {
                "extra_fabric_validation": True,
                "output_dir": "/out",
                "filters": [{"device_list": ["leaf1"], "run_tests": ["TestBGP"]}],
            },
        },
    )
    user_catalog = MagicMock(name="user_catalog")
    monkeypatch.setattr(anta_module, "USER_CATALOG", user_catalog)
    inventory = MagicMock(name="inventory")
    device = MagicMock(name="device")
    generated_catalog = MagicMock(name="generated_catalog")
    merged_catalog = MagicMock(name="merged_catalog")

    with (
        patch(f"{MODULE_PATH}.ResultManager", return_value=MagicMock()) as result_manager,
        patch(f"{MODULE_PATH}.AntaInventory", return_value=inventory),
        patch(f"{MODULE_PATH}.AntaCatalog") as catalog,
        patch(f"{MODULE_PATH}.AVDCatalogGenerationSettings", return_value=MagicMock()) as settings,
        patch(f"{MODULE_PATH}.get_device_test_catalog", return_value=generated_catalog) as get_catalog,
        patch(f"{MODULE_PATH}.build_anta_device", return_value=device),
    ):
        catalog.merge_catalogs.return_value = merged_catalog
        returned_result_manager, returned_inventory, returned_catalog = build_anta_runner_objects(["leaf1"])

    assert returned_result_manager is result_manager.return_value
    assert returned_inventory is inventory
    assert returned_catalog is merged_catalog
    settings.assert_called_once_with(extra_fabric_validation=True, output_dir="/out", run_tests=["TestBGP"], skip_tests=[])
    get_catalog.assert_called_once_with(
        hostname="leaf1",
        structured_config=structured_config["leaf1"],
        fabric_data=anta_module.FABRIC_DATA,
        settings=settings.return_value,
    )
    inventory.add_device.assert_called_once_with(device)
    catalog.merge_catalogs.assert_called_once_with([user_catalog, generated_catalog])


@pytest.mark.parametrize(
    ("leaf1_metadata", "devices", "expected_devices"),
    [
        pytest.param({}, [], [], id="no_devices"),
        pytest.param({}, ["leaf1"], ["leaf1"], id="skip_not_set"),
        pytest.param({"skip_device_tests": False}, ["leaf1"], ["leaf1"], id="skip_false"),
        pytest.param({"skip_device_tests": True}, ["leaf1"], [], id="all_devices_skipped"),
        pytest.param({"skip_device_tests": True}, ["leaf1", "leaf2"], ["leaf2"], id="with_active_device"),
        pytest.param({"skip_device_tests": True}, ["leaf1", "leaf2", "leaf3", "leaf4"], ["leaf2", "leaf4"], id="multiple_active_and_skipped_devices"),
        pytest.param({"skip_device_tests": True}, ["leaf4", "leaf3", "leaf2", "leaf1"], ["leaf4", "leaf2"], id="preserve_device_order"),
    ],
)
def test_filter_devices_for_validation(
    caplog: pytest.LogCaptureFixture,
    *,
    leaf1_metadata: dict[str, bool],
    devices: list[str],
    expected_devices: list[str],
) -> None:
    """Devices configured to skip validation are filtered in order without removing structured configurations."""
    structured_config = {
        "leaf1": {"metadata": leaf1_metadata},
        "leaf2": {},
        "leaf3": {"metadata": {"skip_device_tests": True}},
        "leaf4": {"metadata": {"skip_device_tests": False}},
    }
    with caplog.at_level(logging.INFO, logger=AVD_LOGGER_NAME):
        devices_to_test = filter_devices_for_validation(devices, structured_config)

    assert devices_to_test == expected_devices
    assert list(structured_config) == ["leaf1", "leaf2", "leaf3", "leaf4"]
    assert caplog.messages == [
        f"<{device}> Device validation is disabled in the structured configuration - Skipping all tests" for device in devices if device not in expected_devices
    ]


@pytest.mark.parametrize(
    ("generate_avd_catalogs", "expected_batches"),
    [
        pytest.param(True, [["leaf3", "leaf5"], ["leaf6"]], id="avd_and_user_catalogs"),
        pytest.param(False, [["leaf1", "leaf2"], ["leaf3", "leaf4"], ["leaf5", "leaf6"]], id="user_catalogs_only"),
    ],
)
def test_anta_workflow_batches_devices_for_validation(
    action_module: Callable[..., ActionModule], *, generate_avd_catalogs: bool, expected_batches: list[list[str]]
) -> None:
    """Only active devices occupy batches while skipped devices remain in fabric data when AVD catalogs are enabled."""
    module = action_module(ActionModule)
    devices = ["leaf1", "leaf2", "leaf3", "leaf4", "leaf5", "leaf6"]
    validated_args = {
        "device_list": devices,
        "avd_catalogs": {"enabled": generate_avd_catalogs, "structured_config_dir": "/configs", "structured_config_suffix": "yml"},
        "user_catalogs": {"enabled": True, "input_dir": "/catalogs"},
        "runner": {"batch_size": 2, "dry_run": False},
    }
    structured_config = {
        name: {"hostname": name, "metadata": {"is_deployed": True, "skip_device_tests": name in ["leaf1", "leaf2", "leaf4"]}} for name in devices
    }
    structured_config["leaf1"]["loopback_interfaces"] = [{"name": "Loopback0", "ip_address": "192.0.2.1/32"}]
    with (
        patch(f"{MODULE_PATH}.HAS_PYAVD", new=True),
        patch(f"{MODULE_PATH}.PLUGIN_ARGS", new=None),
        patch(f"{MODULE_PATH}.ANSIBLE_VARS", new=None),
        patch(f"{MODULE_PATH}.STRUCTURED_CONFIGS", new=None),
        patch(f"{MODULE_PATH}.FABRIC_DATA", new=None),
        patch(f"{MODULE_PATH}.USER_CATALOG", new=None),
        patch(f"{MODULE_PATH}.setup_anta_debug_mode"),
        patch.object(module, "validate_argument_spec", return_value=(MagicMock(), validated_args)),
        patch(f"{MODULE_PATH}.ActionPluginVars"),
        patch(f"{MODULE_PATH}.get_ansible_vars", return_value={name: {} for name in devices}),
        patch(f"{MODULE_PATH}.load_user_catalogs", return_value=MagicMock(tests=["ExampleTest"])),
        patch(f"{MODULE_PATH}.load_structured_configs", return_value=structured_config) as load_configs,
        patch(f"{MODULE_PATH}.AVDFabricData.from_structured_configs", wraps=AVDFabricData.from_structured_configs) as build_fabric_data,
        patch(f"{MODULE_PATH}.ProcessPoolExecutor") as executor,
        patch(f"{MODULE_PATH}.build_reports", return_value={"total_tests": 1, "tests_failed": 0, "tests_error": 0}),
    ):
        result = module.run(task_vars={})
        if generate_avd_catalogs:
            load_configs.assert_called_once_with(devices, "/configs", "yml")
            build_fabric_data.assert_called_once_with(structured_config)
            assert list(anta_module.FABRIC_DATA.devices) == devices
            assert str(anta_module.FABRIC_DATA.loopback0_mapping["leaf1"]) == "192.0.2.1"
            assert anta_module.FABRIC_DATA.loopback0_mapping["leaf1"] in anta_module.FABRIC_DATA.underlay_reachability_targets
        else:
            load_configs.assert_not_called()
            build_fabric_data.assert_not_called()

    executor.return_value.__enter__.return_value.map.assert_called_once_with(run_anta, expected_batches)
    assert result.get("failed", False) is False
    assert result.get("skipped", False) is False


@pytest.mark.parametrize("report_state", ["not_configured", "missing", "existing"])
def test_anta_workflow_skips_when_all_devices_skip_validation(action_module: Callable[..., ActionModule], tmp_path: Path, *, report_state: str) -> None:
    """All-skipped runs remove only configured reports and return an Ansible skipped result."""
    module = action_module(ActionModule)
    validated_args = {
        "device_list": ["leaf1", "leaf2"],
        "avd_catalogs": {"enabled": True, "structured_config_dir": "/configs"},
        "user_catalogs": {"enabled": False},
    }
    report_paths = {
        "csv_output": tmp_path / "anta_report.csv",
        "md_output": tmp_path / "anta_report.md",
        "json_output": tmp_path / "anta_report.json",
    }
    if report_state != "missing":
        for report_path in report_paths.values():
            report_path.write_text("Previous run results", encoding="UTF-8")
    if report_state != "not_configured":
        validated_args["report"] = {key: str(path) for key, path in report_paths.items()}
    unrelated_report = tmp_path / "unrelated_report.json"
    unrelated_report.write_text("Unrelated results", encoding="UTF-8")
    structured_config = {name: {"hostname": name, "metadata": {"is_deployed": True, "skip_device_tests": True}} for name in ["leaf1", "leaf2"]}
    with (
        patch(f"{MODULE_PATH}.HAS_PYAVD", new=True),
        patch(f"{MODULE_PATH}.PLUGIN_ARGS", new=None),
        patch(f"{MODULE_PATH}.ANSIBLE_VARS", new=None),
        patch(f"{MODULE_PATH}.STRUCTURED_CONFIGS", new=None),
        patch(f"{MODULE_PATH}.FABRIC_DATA", new=None),
        patch(f"{MODULE_PATH}.setup_anta_debug_mode"),
        patch.object(module, "validate_argument_spec", return_value=(MagicMock(), validated_args)),
        patch(f"{MODULE_PATH}.ActionPluginVars"),
        patch(f"{MODULE_PATH}.get_ansible_vars", return_value={"leaf1": {}, "leaf2": {}}),
        patch(f"{MODULE_PATH}.load_structured_configs", return_value=structured_config),
        patch(f"{MODULE_PATH}.ProcessPoolExecutor") as executor,
        patch(f"{MODULE_PATH}.build_reports") as reports,
    ):
        result = module.run(task_vars={})

    assert result["skipped"] is True
    assert result.get("failed", False) is False
    assert result["msg"] == "All devices are configured to skip ANTA tests."
    executor.assert_not_called()
    reports.assert_not_called()
    for report_path in report_paths.values():
        assert report_path.exists() is (report_state == "not_configured")
    assert unrelated_report.read_text(encoding="UTF-8") == "Unrelated results"


def test_build_anta_device_applies_anta_overrides_and_connection_defaults(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Explicit ANTA inventory variables override their Ansible equivalents."""
    monkeypatch.setattr(
        anta_module,
        "ANSIBLE_VARS",
        {
            "leaf1": {
                "inventory_hostname": "leaf1",
                "ansible_host": "10.0.0.1",
                "ansible_user": "ansible-user",
                "ansible_password": "ansible-password",
                "ansible_httpapi_port": 443,
                "ansible_httpapi_use_ssl": True,
                "anta_user": "anta-user",
                "anta_password": "anta-password",
                "anta_enable": True,
                "anta_enable_password": "enable-password",
                "anta_port": 8443,
                "anta_use_ssl": False,
                "anta_tags": ["fabric"],
                "anta_use_session_auth": True,
            },
        },
    )
    monkeypatch.setattr(anta_module, "PLUGIN_ARGS", {"runner": {"timeout": 42.0}})

    with patch(f"{MODULE_PATH}.AsyncEOSDevice") as device:
        build_anta_device("leaf1")

    device.assert_called_once_with(
        name="leaf1",
        host="10.0.0.1",
        username="anta-user",
        password="anta-password",  # noqa: S106 - deliberate connection precedence test value
        enable=True,
        enable_password="enable-password",  # noqa: S106 - deliberate connection precedence test value
        port=8443,
        proto="http",
        timeout=42.0,
        tags={"fabric"},
        use_session_auth=True,
    )


@pytest.mark.parametrize("dry_run", [True, False])
@pytest.mark.parametrize("has_workflow_errors", [True, False])
def test_zero_result_outcome_by_mode(action_module: Callable[..., ActionModule], *, dry_run: bool, has_workflow_errors: bool) -> None:
    """Only a valid dry-run may succeed without results; existing failures are preserved."""
    summary = {
        "total_tests": 0,
        "tests_passed": 0,
        "tests_failed": 0,
        "tests_error": 0,
        "tests_skipped": 0,
        "tests_unset": 0,
        "devices_with_test_failures": [],
        "devices_with_test_errors": [],
    }
    module = action_module(ActionModule, task_args={"save_logs": False, "live_display": False})

    def main(_task_vars: dict) -> None:
        update_ansible_result(module.result, summary, dry_run=dry_run)
        if has_workflow_errors:
            module.logger.error("ANTA workflow error")

    with patch.object(module, "main", side_effect=main):
        result = module.run()

    assert result.get("failed", False) is (has_workflow_errors or not dry_run)
    if has_workflow_errors:
        assert result["msg"] == "Errors detected during ANTA workflow execution. No ANTA tests were run."
    else:
        assert result["msg"] == ("ANTA dry-run completed with no tests to preview." if dry_run else "No ANTA tests were run.")
    assert result["anta_tests_summary"] == summary


def test_zero_result_dry_run_preserves_existing_failure() -> None:
    """The zero-result exception must never clear a previously recorded failure."""
    result = {"failed": True}
    update_ansible_result(result, {"total_tests": 0, "tests_failed": 0, "tests_error": 0}, dry_run=True)
    assert result["failed"] is True
