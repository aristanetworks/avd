# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

import asyncio
import logging
from os import environ
from typing import TYPE_CHECKING, Any
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from ansible.errors import AnsibleActionFail
from ansible.plugins.filter.urlsplit import split_url

from ansible_collections.arista.avd.plugins.action.cv_workflow import ARGUMENT_SPEC, ActionModule
from pyavd._cv.workflows.models import CloudVision, DeployToCvResult

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from pyavd._cv.workflows.models import CVDeviceDeployment

MODULE_PATH = "ansible_collections.arista.avd.plugins.action.cv_workflow"
LOG_HANDLERS_PATH = "ansible_collections.arista.avd.plugins.plugin_utils.utils.avd_action_plugin.log_handlers"
LOG_CONFIG_PATH = "ansible_collections.arista.avd.plugins.plugin_utils.utils.avd_action_plugin.log_config"
AVD_LOGGER_NAME = "ansible_collections.arista.avd"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_validated_args(**overrides: object) -> dict:
    """Build minimal validated args for deploy(), overridable per test."""
    defaults: dict = {
        "cv_servers": ["cv.example.com"],
        "cv_verify_certs": True,
        "configuration_dir": "/configs",
        "configlet_name_template": "AVD-${hostname}",
        "return_details": False,
    }
    defaults.update(overrides)
    return defaults


def _make_deploy_result_mock(**overrides: object) -> MagicMock:
    """Build a fake DeployToCvResult-like mock with all change-indicator attributes empty by default."""
    mock = MagicMock()
    mock.errors = []
    mock.warnings = []
    mock.failed = False
    mock.change_control = None
    mock.deployed_configs = []
    mock.deployed_static_config_containers = []
    mock.deployed_static_config_configlets = []
    mock.deployed_device_tags = []
    mock.deployed_interface_tags = []
    mock.deployed_cv_pathfinder_metadata = []
    mock.removed_configs = []
    mock.removed_static_config_containers = []
    mock.removed_static_config_configlets = []
    mock.removed_device_tags = []
    mock.removed_interface_tags = []
    for key, value in overrides.items():
        setattr(mock, key, value)
    return mock


# ---------------------------------------------------------------------------
# run() — error tests
# ---------------------------------------------------------------------------


def test_run_raises_when_pyavd_not_installed(action_module: Callable[..., ActionModule]) -> None:
    """AnsibleActionFail is raised immediately when pyavd is not available."""
    module = action_module(ActionModule)
    module.ansible_name = "arista.avd.cv_workflow"
    shared_display = MagicMock(verbosity=0)

    with (
        patch(f"{MODULE_PATH}.HAS_PYAVD", new=False),
        patch("ansible.plugins.action.ActionBase.run", return_value={}),
        patch(f"{LOG_HANDLERS_PATH}.Display", return_value=shared_display),
        patch(f"{LOG_CONFIG_PATH}.Display", return_value=shared_display),
        pytest.raises(
            AnsibleActionFail,
            match=r"The 'arista.avd.cv_workflow' plugin requires the 'pyavd' Python library. Got import error",
        ),
    ):
        module.run(task_vars={})


@pytest.mark.parametrize("ansible_above_2_19", [False, True])
def test_run_wraps_exceptions_as_action_fail(action_module: Callable[..., ActionModule], ansible_above_2_19: bool) -> None:
    """Any exception raised during deploy() is wrapped by run() as AnsibleActionFail with chaining."""
    module = action_module(ActionModule)
    module.ansible_name = "arista.avd.cv_workflow"
    original_error = RuntimeError("CloudVision connection failed")
    shared_display = MagicMock(verbosity=0)
    validated_args = _make_validated_args()
    expected_message = "Error during plugin 'arista.avd.cv_workflow' execution"
    if not ansible_above_2_19:
        expected_message += ": CloudVision connection failed"

    with (
        patch(f"{MODULE_PATH}.HAS_PYAVD", new=True),
        patch("ansible.plugins.action.ActionBase.run", return_value={}),
        patch.object(module, "validate_argument_spec", return_value=(MagicMock(), validated_args)),
        patch(f"{MODULE_PATH}.strip_empties_from_dict", new=lambda x: x, create=True),
        patch(f"{MODULE_PATH}.CloudVision", side_effect=original_error, create=True),
        patch(f"{LOG_HANDLERS_PATH}.Display", return_value=shared_display),
        patch(f"{LOG_CONFIG_PATH}.Display", return_value=shared_display),
        patch("ansible_collections.arista.avd.plugins.plugin_utils.utils.raise_action_fail.ANSIBLE_ABOVE_2_19", ansible_above_2_19),
        pytest.raises(AnsibleActionFail) as exc_info,
    ):
        module.run(task_vars={})

    # Inspect the supplied message: newer Ansible versions append causes when formatting the exception.
    assert exc_info.value.args == (expected_message,)
    assert exc_info.value.__cause__ is original_error
    assert str(original_error) == "CloudVision connection failed"


# ---------------------------------------------------------------------------
# deploy() — logging tests
# ---------------------------------------------------------------------------


def test_deploy_logs_info_with_redacted_secrets(
    action_module: Callable[..., ActionModule],
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Secrets (cv_token, cv_password, proxy_password) are replaced with '<removed>' in the INFO log."""
    module = action_module(ActionModule)
    fake_credentials = ["real-secret-token", "real-secret-password", "real-secret-proxy"]
    validated_args = _make_validated_args(
        cv_token=fake_credentials[0],
        cv_password=fake_credentials[1],
        proxy_password=fake_credentials[2],
    )

    with (
        patch(f"{MODULE_PATH}.CloudVision", create=True),
        patch(f"{MODULE_PATH}.CVDeployFuture", create=True),
        patch(f"{MODULE_PATH}.CVGRPCChannelConfiguration", create=True),
        patch(f"{MODULE_PATH}.CVGRPCKeepalives", create=True),
        patch(f"{MODULE_PATH}.extract_from_device_deployments", return_value=([], [], [], []), create=True),
        patch(f"{MODULE_PATH}.DeployToCvResult", return_value=_make_deploy_result_mock(), create=True),
        patch.object(module, "build_device_deployments", new_callable=AsyncMock, return_value=[]),
        caplog.at_level(logging.INFO, logger=AVD_LOGGER_NAME),
    ):
        asyncio.run(module.deploy(validated_args))
        result = module.result

    deploy_logs = [msg for msg in caplog.messages if msg.startswith("deploy:")]
    assert deploy_logs, "Expected at least one INFO log starting with 'deploy:'"
    assert "<removed>" in deploy_logs[0]
    for secret in fake_credentials:
        assert secret not in deploy_logs[0]
    assert result["notes"] == ["No configurations, tags, or static config manifest found to deploy."]
    assert result["changed"] is False


def test_deploy_converts_successful_deployment_to_ansible_result(
    action_module: Callable[..., ActionModule],
) -> None:
    """A mocked PyAVD deployment is converted to the detailed Ansible result shape."""
    module = action_module(ActionModule)
    validated_args = _make_validated_args(
        return_details=True,
        static_config_manifest={"containers": [{"name": "container-1"}]},
        workspace={"build_warnings": {"enabled": True}},
        change_control={"name": "cc-1"},
    )
    device_deployment = MagicMock(name="device_deployment")
    config = MagicMock(name="config")
    device_tag = MagicMock(name="device_tag")
    interface_tag = MagicMock(name="interface_tag")
    pathfinder_metadata = MagicMock(name="pathfinder_metadata")
    static_manifest = MagicMock(name="static_manifest")
    cloudvision = MagicMock(proxy_password="proxy-secret")  # noqa: S106 - deliberate redaction test value
    change_control = MagicMock()
    change_control.id = None
    result_object = _make_deploy_result_mock(
        errors=[ValueError("cv-error")],
        warnings=[RuntimeError("cv-warning")],
        deployed_configs=[config],
        failed=True,
    )
    result_object.get_result.return_value = {"workflow_result": "complete"}

    with (
        patch(f"{MODULE_PATH}.CloudVision", return_value=cloudvision),
        patch(f"{MODULE_PATH}.CVDeployFuture", return_value=MagicMock()),
        patch(f"{MODULE_PATH}.CVGRPCChannelConfiguration", return_value=MagicMock()),
        patch(f"{MODULE_PATH}.CVGRPCKeepalives", return_value=MagicMock()),
        patch(f"{MODULE_PATH}.AvdManifest.from_dict", return_value=static_manifest),
        patch(f"{MODULE_PATH}.AvdWorkspaceBuildWarningsConfig.from_dict", return_value=MagicMock()),
        patch(f"{MODULE_PATH}.CVChangeControl", return_value=change_control),
        patch(f"{MODULE_PATH}.AvdChangeControl", return_value=MagicMock()),
        patch(f"{MODULE_PATH}.CVTimeOuts", return_value=MagicMock()),
        patch(f"{MODULE_PATH}.CVWorkspace", return_value=MagicMock()),
        patch(f"{MODULE_PATH}.AvdWorkspace", return_value=MagicMock()),
        patch(f"{MODULE_PATH}.extract_from_device_deployments", return_value=([config], [device_tag], [interface_tag], [pathfinder_metadata])),
        patch(f"{MODULE_PATH}.get_result", side_effect=lambda value: {"value": value}),
        patch.object(module, "build_device_deployments", new_callable=AsyncMock, return_value=[device_deployment]),
        patch(f"{MODULE_PATH}.deploy_to_cv", new_callable=AsyncMock, return_value=result_object) as deploy_to_cv,
    ):
        module.result["warnings"] = ["logger-warning"]
        asyncio.run(module.deploy(validated_args))
        result = module.result

    deploy_to_cv.assert_awaited_once()
    assert result["cloudvision"]["token"] == "<removed>"  # noqa: S105 - deliberate redaction test
    assert result["cloudvision"]["proxy_password"] == "<removed>"  # noqa: S105 - deliberate redaction test
    assert result["configs"] == [{"value": config}]
    assert result["device_tags"] == [{"value": device_tag}]
    assert result["interface_tags"] == [{"value": interface_tag}]
    assert result["cv_pathfinder_metadata"] == [{"value": pathfinder_metadata}]
    assert result["static_config_manifest"] == {"value": static_manifest}
    assert result["workflow_result"] == "complete"
    assert result["changed"] is True
    assert result_object.errors == ["cv-error"]
    assert result_object.warnings == ["cv-warning", "logger-warning"]


@pytest.mark.parametrize("cv_password", [None, "fake-cv-password"])
def test_deploy_redacts_credentials_in_detailed_result(
    action_module: Callable[..., ActionModule],
    cv_password: str | None,
) -> None:
    """Detailed results mask supplied credentials without changing the credentials used for deployment."""
    module = action_module(ActionModule)
    fake_token = "fake-cv-token"  # noqa: S105 - deliberate redaction test value
    fake_proxy_password = "fake-proxy-password"  # noqa: S105 - deliberate redaction test value
    validated_args = _make_validated_args(
        return_details=True,
        cv_token=fake_token,
        cv_password=cv_password,
        proxy_password=fake_proxy_password,
    )

    with (
        patch.object(module, "build_device_deployments", new_callable=AsyncMock, return_value=[]),
        patch(f"{MODULE_PATH}.CloudVision", wraps=CloudVision) as cloudvision_class,
    ):
        asyncio.run(module.deploy(validated_args))
        result = module.result

    assert cloudvision_class.call_args.kwargs["password"] == cv_password
    assert result["cloudvision"]["password"] == ("<removed>" if cv_password is not None else None)
    assert result["cloudvision"]["token"] == "<removed>"  # noqa: S105 - deliberate redaction test
    assert result["cloudvision"]["proxy_password"] == "<removed>"  # noqa: S105 - deliberate redaction test
    for credential in (fake_token, cv_password, fake_proxy_password):
        if credential is not None:
            assert credential not in str(result)


@pytest.mark.parametrize(
    ("https_proxy", "expected_proxy_settings"),
    [
        pytest.param(
            "http://http-connect-proxy.local:3128",
            {"proxy_host": "http-connect-proxy.local", "proxy_port": 3128, "proxy_username": None, "proxy_password": None},
            id="EXPLICIT_PORT_WITHOUT_CREDENTIALS",
        ),
        pytest.param(
            "http://http-connect-proxy.local",
            {"proxy_host": "http-connect-proxy.local", "proxy_port": 8080, "proxy_username": None, "proxy_password": None},
            id="DEFAULT_PORT_WITHOUT_CREDENTIALS",
        ),
        pytest.param(
            "http://avd_user:avd_password@http-connect-proxy.local:3128",
            {"proxy_host": "http-connect-proxy.local", "proxy_port": 3128, "proxy_username": "avd_user", "proxy_password": "avd_password"},
            id="EXPLICIT_PORT_WITH_CREDENTIALS",
        ),
        pytest.param(
            "http://avd%40user:avd%3Apassword@http-connect-proxy.local:3128",
            {"proxy_host": "http-connect-proxy.local", "proxy_port": 3128, "proxy_username": "avd%40user", "proxy_password": "avd%3Apassword"},
            id="URL_ENCODED_CREDENTIALS",
        ),
    ],
)
def test_deploy_uses_proxy_settings_parsed_from_https_proxy(
    action_module: Callable[..., ActionModule],
    https_proxy: str,
    expected_proxy_settings: dict[str, str | int | None],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Test that the suggested/documented https_proxy recipe passes normalized settings to the workflow."""
    monkeypatch.setenv("https_proxy", https_proxy)
    cv_proxy_url = environ["https_proxy"]
    validated_args = _make_validated_args(
        proxy_host=split_url(cv_proxy_url, "hostname"),
        proxy_port=split_url(cv_proxy_url, "port") or 8080,
        proxy_username=split_url(cv_proxy_url, "username"),
        proxy_password=split_url(cv_proxy_url, "password"),
    )
    module = action_module(ActionModule)
    result_object = _make_deploy_result_mock()

    with (
        patch(f"{MODULE_PATH}.CloudVision", wraps=CloudVision) as cloudvision_class,
        patch(f"{MODULE_PATH}.CVDeployFuture", return_value=MagicMock()),
        patch(f"{MODULE_PATH}.CVGRPCChannelConfiguration", return_value=MagicMock()),
        patch(f"{MODULE_PATH}.CVGRPCKeepalives", return_value=MagicMock()),
        patch(f"{MODULE_PATH}.extract_from_device_deployments", return_value=([], [], [], [])),
        patch(f"{MODULE_PATH}.DeployToCvResult", return_value=result_object),
        patch.object(module, "build_device_deployments", new_callable=AsyncMock, return_value=[]),
        patch(f"{MODULE_PATH}.deploy_to_cv", new_callable=AsyncMock, return_value=result_object),
    ):
        asyncio.run(module.deploy(validated_args))

    assert {key: cloudvision_class.call_args.kwargs[key] for key in expected_proxy_settings} == expected_proxy_settings


def test_run_snapshots_detailed_inputs_before_deployment(
    action_module: Callable[..., ActionModule],
    tmp_path: Path,
) -> None:
    """Device discovery changes deployment results without rewriting the input snapshot."""
    module = action_module(ActionModule)
    validated_args = _make_validated_args(configuration_dir=str(tmp_path), device_list=["leaf1"], return_details=True)

    async def discover_device(device_deployments: list[CVDeviceDeployment], **_kwargs: Any) -> DeployToCvResult:
        deployment = device_deployments[0]
        assert deployment.eos_config is not None
        deployment.device.serial_number = "DISCOVERED-SERIAL"
        deployment.device.exists_on_cv = True
        return DeployToCvResult(deployed_configs=[deployment.eos_config])

    # The legacy root handler is not cleaned up by the plugin. Isolate it from other tests.
    root_logger = logging.getLogger()
    with (
        patch("ansible.plugins.action.ActionBase.run", return_value={}),
        patch.object(module, "validate_argument_spec", return_value=(MagicMock(), validated_args)),
        patch(f"{MODULE_PATH}.deploy_to_cv", side_effect=discover_device),
        patch.object(root_logger, "handlers", []),
        patch.object(root_logger, "level", logging.WARNING),
    ):
        result = module.run(task_vars={})

    assert result["configs"][0]["device"]["serial_number"] is None
    assert result["configs"][0]["device"]["exists_on_cv"] is None
    assert result["deployed_configs"][0]["device"]["serial_number"] == "DISCOVERED-SERIAL"
    assert result["deployed_configs"][0]["device"]["exists_on_cv"] is True
    assert result["changed"] is True
    assert result["failed"] is False


def test_deploy_reads_validated_inputs_from_tmp_dir(
    action_module: Callable[..., ActionModule],
    tmp_path: Path,
) -> None:
    """The preview input mode passes the validated JSON directory to deployment building."""
    module = action_module(ActionModule)
    validated_args = _make_validated_args(
        tmp_dir=str(tmp_path),
        preview_features={"read_from_validated_inputs": True},
    )
    empty_result = _make_deploy_result_mock()
    validated_path = tmp_path / "validated"

    with (
        patch(f"{MODULE_PATH}.CloudVision", return_value=MagicMock()),
        patch(f"{MODULE_PATH}.CVDeployFuture", return_value=MagicMock()),
        patch(f"{MODULE_PATH}.CVGRPCChannelConfiguration", return_value=MagicMock()),
        patch(f"{MODULE_PATH}.CVGRPCKeepalives", return_value=MagicMock()),
        patch(f"{MODULE_PATH}.get_tmp_paths", return_value=(tmp_path / "templated", validated_path)) as get_tmp_paths,
        patch(f"{MODULE_PATH}.extract_from_device_deployments", return_value=([], [], [], [])),
        patch(f"{MODULE_PATH}.DeployToCvResult", return_value=empty_result),
        patch.object(module, "build_device_deployments", new_callable=AsyncMock, return_value=[]) as build_deployments,
    ):
        asyncio.run(module.deploy(validated_args))

    get_tmp_paths.assert_called_once_with(str(tmp_path))
    build_deployments.assert_awaited_once_with(
        device_list=[],
        structured_config_dir=str(validated_path),
        structured_config_suffix="json",
        configuration_dir="/configs",
        configlet_name_template="AVD-${hostname}",
    )


# ---------------------------------------------------------------------------
# deploy() — error tests
# ---------------------------------------------------------------------------


def test_deploy_raises_when_read_from_validated_inputs_without_tmp_dir(
    action_module: Callable[..., ActionModule],
) -> None:
    """ValueError is raised when preview_features.read_from_validated_inputs=True but tmp_dir is absent."""
    module = action_module(ActionModule)
    validated_args = _make_validated_args(preview_features={"read_from_validated_inputs": True})

    with pytest.raises(
        ValueError,
        match=r"tmp_dir is required when preview_features.read_from_validated_inputs is true",
    ):
        asyncio.run(module.deploy(validated_args))


# ---------------------------------------------------------------------------
# deploy() — behaviour tests
# ---------------------------------------------------------------------------


def test_deploy_includes_static_config_manifest_when_provided(
    action_module: Callable[..., ActionModule],
) -> None:
    """Verify the manifest built from validated args is passed to deployment."""
    module = action_module(ActionModule)
    validated_args = _make_validated_args(static_config_manifest={"containers": []})

    with (
        patch(f"{MODULE_PATH}.CloudVision", create=True),
        patch(f"{MODULE_PATH}.CVDeployFuture", create=True),
        patch(f"{MODULE_PATH}.CVGRPCChannelConfiguration", create=True),
        patch(f"{MODULE_PATH}.CVGRPCKeepalives", create=True),
        patch(f"{MODULE_PATH}.extract_from_device_deployments", return_value=([], [], [], []), create=True),
        patch(f"{MODULE_PATH}.AvdManifest") as mock_manifest,
        patch(f"{MODULE_PATH}.deploy_to_cv", new_callable=AsyncMock, return_value=_make_deploy_result_mock(), create=True) as mock_deploy,
        patch.object(module, "build_device_deployments", new_callable=AsyncMock, return_value=[]),
    ):
        asyncio.run(module.deploy(validated_args))

    mock_manifest.from_dict.assert_called_once_with(validated_args["static_config_manifest"])
    mock_deploy.assert_awaited_once()
    assert mock_deploy.await_args.kwargs["static_config_manifest"] is mock_manifest.from_dict.return_value


def test_deploy_calls_deploy_to_cv_when_work_to_do(
    action_module: Callable[..., ActionModule],
) -> None:
    """Verify deploy_to_cv is awaited when extract_from_device_deployments returns at least one EOS config."""
    module = action_module(ActionModule)
    validated_args = _make_validated_args()

    with (
        patch(f"{MODULE_PATH}.CloudVision", create=True),
        patch(f"{MODULE_PATH}.CVDeployFuture", create=True),
        patch(f"{MODULE_PATH}.CVGRPCChannelConfiguration", create=True),
        patch(f"{MODULE_PATH}.CVGRPCKeepalives", create=True),
        patch(f"{MODULE_PATH}.extract_from_device_deployments", return_value=([MagicMock()], [], [], []), create=True),
        patch(f"{MODULE_PATH}.deploy_to_cv", new_callable=AsyncMock, return_value=_make_deploy_result_mock(), create=True) as mock_deploy,
        patch(f"{MODULE_PATH}.CVChangeControl", create=True),
        patch(f"{MODULE_PATH}.AvdChangeControl", create=True),
        patch(f"{MODULE_PATH}.CVTimeOuts", create=True),
        patch(f"{MODULE_PATH}.CVWorkspace", create=True),
        patch(f"{MODULE_PATH}.AvdWorkspace", create=True),
        patch.object(module, "build_device_deployments", new_callable=AsyncMock, return_value=[]),
    ):
        asyncio.run(module.deploy(validated_args))

    mock_deploy.assert_awaited_once()
    assert module.result.get("failed") is False


def test_deploy_skips_deploy_to_cv_when_no_work_to_do(
    action_module: Callable[..., ActionModule],
) -> None:
    """Verify deploy_to_cv is not awaited when there are no configs, tags, or manifest to deploy."""
    module = action_module(ActionModule)
    validated_args = _make_validated_args()

    with (
        patch(f"{MODULE_PATH}.CloudVision", create=True),
        patch(f"{MODULE_PATH}.CVDeployFuture", create=True),
        patch(f"{MODULE_PATH}.CVGRPCChannelConfiguration", create=True),
        patch(f"{MODULE_PATH}.CVGRPCKeepalives", create=True),
        patch(f"{MODULE_PATH}.extract_from_device_deployments", return_value=([], [], [], []), create=True),
        patch(f"{MODULE_PATH}.deploy_to_cv", new_callable=AsyncMock, return_value=_make_deploy_result_mock(), create=True) as mock_deploy,
        patch(f"{MODULE_PATH}.DeployToCvResult", return_value=_make_deploy_result_mock(), create=True),
        patch.object(module, "build_device_deployments", new_callable=AsyncMock, return_value=[]),
    ):
        asyncio.run(module.deploy(validated_args))

    mock_deploy.assert_not_awaited()
    assert module.result.get("notes") == ["No configurations, tags, or static config manifest found to deploy."]


@pytest.mark.parametrize("live_display", [False, True])
@pytest.mark.parametrize("save_logs", [None, False, True])
@pytest.mark.parametrize("return_details", [False, True])
@pytest.mark.parametrize("work_to_do", [False, True])
@pytest.mark.parametrize("logger_name", ["pyavd._cv", "requests", "urllib3.connectionpool", "grpclib.client", "asyncio"])
def test_deploy_displays_logs_without_changing_workflow_results(
    action_module: Callable[..., ActionModule],
    save_logs: bool | None,
    return_details: bool,
    work_to_do: bool,
    live_display: bool,
    logger_name: str,
) -> None:
    """Logging display and optional saving do not change workflow warnings or failure policy."""
    task_args = {"live_display": live_display}
    if save_logs is not None:
        task_args["save_logs"] = save_logs
    module = action_module(ActionModule, task_args=task_args)
    module.ansible_name = "arista.avd.cv_workflow"
    validated_args = _make_validated_args(return_details=return_details)
    deploy_result = _make_deploy_result_mock(warnings=["Deployment warning"] if work_to_do else [])
    deploy_result.get_result.side_effect = lambda: {"warnings": deploy_result.warnings, "errors": deploy_result.errors, "failed": deploy_result.failed}
    shared_display = MagicMock(verbosity=0)

    async def build_device_deployments(**_kwargs: object) -> list:
        logging.getLogger(logger_name).warning("Device offline")
        logging.getLogger(logger_name).error("API error")
        logging.getLogger(logger_name).critical("Critical error")
        module.result["warnings"] = ["Existing warning"]
        return []

    with (
        patch("ansible.plugins.action.ActionBase.run", return_value={}),
        patch.object(module, "validate_argument_spec", return_value=(MagicMock(), validated_args)),
        patch(f"{LOG_HANDLERS_PATH}.Display", return_value=shared_display),
        patch(f"{LOG_CONFIG_PATH}.Display", return_value=shared_display),
        patch(f"{MODULE_PATH}.CloudVision", create=True),
        patch(f"{MODULE_PATH}.CVDeployFuture", create=True),
        patch(f"{MODULE_PATH}.CVGRPCChannelConfiguration", create=True),
        patch(f"{MODULE_PATH}.CVGRPCKeepalives", create=True),
        patch(f"{MODULE_PATH}.get_result", return_value={}, create=True),
        patch(f"{MODULE_PATH}.extract_from_device_deployments", return_value=([MagicMock()] if work_to_do else [], [], [], []), create=True),
        patch(f"{MODULE_PATH}.deploy_to_cv", new_callable=AsyncMock, return_value=deploy_result, create=True),
        patch(f"{MODULE_PATH}.DeployToCvResult", return_value=deploy_result, create=True),
        patch(f"{MODULE_PATH}.CVChangeControl", create=True),
        patch(f"{MODULE_PATH}.AvdChangeControl", create=True),
        patch(f"{MODULE_PATH}.CVTimeOuts", create=True),
        patch(f"{MODULE_PATH}.CVWorkspace", create=True),
        patch(f"{MODULE_PATH}.AvdWorkspace", create=True),
        patch.object(module, "build_device_deployments", side_effect=build_device_deployments),
    ):
        result = module.run(task_vars={})

    assert result["warnings"] == (["Deployment warning"] if work_to_do else []) + ["Existing warning"]
    if live_display:
        shared_display.warning.assert_called_once_with("Device offline")
    else:
        shared_display.warning.assert_not_called()
    if live_display:
        assert shared_display.error.call_args_list == [
            (("API error",), {"wrap_text": False}),
            (("Critical error",), {"wrap_text": False}),
        ]
    else:
        shared_display.error.assert_not_called()
    if save_logs:
        assert result["logs"] == {"warnings": ["Device offline"], "errors": ["API error", "Critical error"]}
    else:
        assert "logs" not in result
    assert "stderr_lines" not in result
    assert "stderr" not in result
    assert result["errors"] == []
    assert result["failed"] is False


# ---------------------------------------------------------------------------
# Helper methods — testing coverage
# ---------------------------------------------------------------------------


def test_prepare_logged_args_masks_only_present_keys(
    action_module: Callable[..., ActionModule],
) -> None:
    """Verify _prepare_logged_args only masks keys that are present in the input."""
    module = action_module(ActionModule)
    # Only provide cv_token, not cv_password or proxy_password
    validated_args = {"cv_token": "secret-token", "cv_servers": ["cv.example.com"]}

    result = module._prepare_logged_args(validated_args)

    assert result["cv_token"] == "<removed>"  # noqa: S105
    assert result["cv_servers"] == ["cv.example.com"]
    assert "cv_password" not in result or result.get("cv_password") is None


def test_prepare_workspace_args_converts_build_warnings(
    action_module: Callable[..., ActionModule],
) -> None:
    """Verify _prepare_workspace_args converts build_warnings to AvdWorkspaceBuildWarningsConfig."""
    module = action_module(ActionModule)
    validated_args = {"workspace": {"build_warnings": {"errors": ["error1"]}}}

    with patch(f"{MODULE_PATH}.AvdWorkspaceBuildWarningsConfig") as mock_config:
        mock_config.from_dict.return_value = MagicMock()
        result = module._prepare_workspace_args(validated_args)

    mock_config.from_dict.assert_called_once_with({"errors": ["error1"]})
    assert "build_warnings" in result


def test_deploy_routes_existing_change_control_to_cc_only_mode(action_module: Callable[..., ActionModule]) -> None:
    """An existing Change Control ID selects Change-Control-only mode."""
    module = action_module(ActionModule)
    validated_args = _make_validated_args(
        device_list=[],
        change_control={"id": "cc-id", "requested_state": "running", "approval_note": "Approved", "start_note": "Started"},
        workspace={
            "requested_state": "submitted",
            "force": False,
            "build_warnings": {"enabled": True, "suppress_patterns": [], "suppress_portfast": False},
        },
    )
    deploy_result = _make_deploy_result_mock(change_control=MagicMock(changed=True))

    with (
        patch.object(module, "build_device_deployments", new_callable=AsyncMock, return_value=[]),
        patch(f"{MODULE_PATH}.deploy_to_cv", new_callable=AsyncMock, return_value=deploy_result) as deploy_to_cv,
    ):
        module.result["warnings"] = ["Logger warning"]
        asyncio.run(module.deploy(validated_args))
        result = module.result

    deploy_to_cv.assert_called_once()
    change_control = deploy_to_cv.call_args.kwargs["change_control"]
    assert change_control.id == "cc-id"
    assert change_control.requested_state == "running"
    assert change_control.avd_change_control.approval_note == "Approved"
    assert change_control.avd_change_control.start_note == "Started"
    assert deploy_to_cv.call_args.kwargs["workspace"] is None
    assert result["warnings"] == ["Logger warning"]
    assert result["changed"] is True


def test_validate_argument_spec_materializes_change_control_note_defaults(action_module: Callable[..., ActionModule]) -> None:
    """Change Control note defaults are materialized when the Change Control dictionary is provided."""
    module = action_module(
        ActionModule,
        task_args={
            "configuration_dir": "/configs",
            "cv_servers": ["cv.example.com"],
            "change_control": {"id": "cc-id"},
        },
    )

    _validation_result, validated_args = module.validate_argument_spec(ARGUMENT_SPEC)
    change_control = validated_args["change_control"]

    assert change_control["approval_note"] == "Automatic approval by AVD"
    assert change_control["start_note"] == "Automatically started by AVD"


def test_deploy_existing_change_control_with_empty_manifest_reports_unchanged_for_noop(action_module: Callable[..., ActionModule]) -> None:
    """CC-only mode ignores the empty static config manifest supplied by the role."""
    module = action_module(ActionModule)
    validated_args = _make_validated_args(
        device_list=[],
        change_control={"id": "cc-id", "requested_state": "approved"},
        static_config_manifest={"preserve_existing_containers": False},
    )
    deploy_result = _make_deploy_result_mock(change_control=MagicMock(changed=False))

    with (
        patch.object(module, "build_device_deployments", new_callable=AsyncMock, return_value=[]),
        patch(f"{MODULE_PATH}.deploy_to_cv", new_callable=AsyncMock, return_value=deploy_result),
    ):
        asyncio.run(module.deploy(validated_args))
        result = module.result

    assert result["changed"] is False


def test_deploy_rejects_device_deployments_with_existing_change_control(action_module: Callable[..., ActionModule]) -> None:
    """An existing Change Control ID cannot be combined with device deployments."""
    module = action_module(ActionModule)
    validated_args = _make_validated_args(device_list=["leaf1"], change_control={"id": "cc-id", "requested_state": "approved"})

    with (
        patch.object(module, "build_device_deployments", new_callable=AsyncMock, return_value=[MagicMock()]),
        patch(f"{MODULE_PATH}.extract_from_device_deployments", return_value=([], [], [], [])),
        patch(f"{MODULE_PATH}.deploy_to_cv", new_callable=AsyncMock) as deploy_to_cv,
        pytest.raises(ValueError, match="Change-Control-only mode cannot be combined with a Workspace or deployment inputs"),
    ):
        asyncio.run(module.deploy(validated_args))

    deploy_to_cv.assert_not_called()


def test_deploy_rejects_workspace_id_with_existing_change_control(action_module: Callable[..., ActionModule]) -> None:
    """An existing Change Control ID cannot be combined with an existing Workspace ID."""
    module = action_module(ActionModule)
    validated_args = _make_validated_args(
        device_list=[],
        change_control={"id": "cc-id", "requested_state": "approved"},
        workspace={"id": "workspace-id", "requested_state": "submitted"},
    )

    with (
        patch.object(module, "build_device_deployments", new_callable=AsyncMock, return_value=[]),
        patch(f"{MODULE_PATH}.deploy_to_cv", new_callable=AsyncMock) as deploy_to_cv,
        pytest.raises(ValueError, match="Change-Control-only mode cannot be combined with a Workspace or deployment inputs"),
    ):
        asyncio.run(module.deploy(validated_args))

    deploy_to_cv.assert_not_called()


def test_deploy_rejects_static_config_manifest_with_existing_change_control(action_module: Callable[..., ActionModule]) -> None:
    """An existing Change Control ID cannot be combined with a non-empty static config manifest."""
    module = action_module(ActionModule)
    validated_args = _make_validated_args(
        device_list=[],
        change_control={"id": "cc-id", "requested_state": "approved"},
        static_config_manifest={"configlets": [{"name": "configlet", "file": "/configs/configlet.cfg"}]},
    )

    with (
        patch.object(module, "build_device_deployments", new_callable=AsyncMock, return_value=[]),
        patch(f"{MODULE_PATH}.deploy_to_cv", new_callable=AsyncMock) as deploy_to_cv,
        pytest.raises(ValueError, match="Change-Control-only mode cannot be combined with a Workspace or deployment inputs"),
    ):
        asyncio.run(module.deploy(validated_args))

    deploy_to_cv.assert_not_called()


# ---------------------------------------------------------------------------
# load_structured_config() — logging tests
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("hostname", "use_none_dir"),
    [
        pytest.param("my-device", True, id="no_structured_config_dir"),
        pytest.param("missing-device", False, id="file_does_not_exist"),
    ],
)
def test_load_structured_config_logs_info_when_file_unavailable(
    action_module: Callable[..., ActionModule],
    caplog: pytest.LogCaptureFixture,
    tmp_path: Path,
    hostname: str,
    use_none_dir: bool,
) -> None:
    """An INFO log naming the host is emitted when structured_config_dir is None or the file is missing."""
    module = action_module(ActionModule)
    structured_config_dir = None if use_none_dir else str(tmp_path)

    with caplog.at_level(logging.INFO, logger=AVD_LOGGER_NAME):
        module.load_structured_config(hostname, structured_config_dir, "yml")

    assert f"load_structured_config: No structured config file for {hostname}" in caplog.messages


# ---------------------------------------------------------------------------
# load_structured_config() — file-reading tests
# ---------------------------------------------------------------------------


def test_load_structured_config_reads_yaml_file(
    action_module: Callable[..., ActionModule],
    tmp_path: Path,
) -> None:
    """Verify a YAML structured config file is parsed and the metadata section is returned as a dict."""
    module = action_module(ActionModule)
    hostname = "spine1"
    yaml_content = "hostname: spine1\nmetadata:\n  serial_number: ABC123\nother_key: value\n"
    (tmp_path / f"{hostname}.yml").write_text(yaml_content, encoding="UTF-8")

    result = module.load_structured_config(hostname, str(tmp_path), "yml")

    assert result == {"metadata": {"serial_number": "ABC123"}}


def test_load_structured_config_reads_json_file(
    action_module: Callable[..., ActionModule],
    tmp_path: Path,
) -> None:
    """Verify a JSON structured config file is loaded via AVDFileHandler and returned as a dict."""
    module = action_module(ActionModule)
    hostname = "spine1"
    expected = {"hostname": "spine1", "serial_number": "XYZ789"}
    (tmp_path / f"{hostname}.json").write_text("{}", encoding="UTF-8")

    with (
        patch(f"{MODULE_PATH}.AVDVaultHandler"),
        patch(f"{MODULE_PATH}.AVDFileHandler") as mock_handler_cls,
    ):
        mock_handler_cls.return_value.load_json.return_value = expected
        result = module.load_structured_config(hostname, str(tmp_path), "json")

    mock_handler_cls.return_value.load_json.assert_called_once()
    assert result == expected


# ---------------------------------------------------------------------------
# build_device_deployment() — logging tests
# ---------------------------------------------------------------------------


def test_build_device_deployment_logs_info_for_each_device(
    action_module: Callable[..., ActionModule],
    caplog: pytest.LogCaptureFixture,
) -> None:
    """An INFO log naming the device hostname is emitted at the start of build_device_deployment."""
    module = action_module(ActionModule)

    with (
        patch(f"{MODULE_PATH}.CVDeviceDeployment", create=True),
        patch(f"{MODULE_PATH}.CVDevice", create=True),
        patch(f"{MODULE_PATH}.AvdDevice", create=True),
        patch(f"{MODULE_PATH}.CVEosConfig", create=True),
        patch.object(module, "load_structured_config", return_value={}),
        caplog.at_level(logging.INFO, logger=AVD_LOGGER_NAME),
    ):
        asyncio.run(module.build_device_deployment("spine1", "/structured", "yml", "/configs", "AVD-${hostname}"))

    assert any("build_device_deployment: spine1" in msg for msg in caplog.messages)


# ---------------------------------------------------------------------------
# build_device_deployment() — behaviour tests
# ---------------------------------------------------------------------------


def test_build_device_deployment_returns_none_when_not_deployed(
    action_module: Callable[..., ActionModule],
) -> None:
    """Verify build_device_deployment returns None immediately when is_deployed=False in structured config."""
    module = action_module(ActionModule)

    with patch.object(module, "load_structured_config", return_value={"is_deployed": False}):
        result = asyncio.run(module.build_device_deployment("leaf1", "/structured", "yml", "/configs", "AVD-${hostname}"))

    assert result is None


def test_build_device_deployment_skips_eos_config_when_using_manifest(
    action_module: Callable[..., ActionModule],
) -> None:
    """Verify CVEosConfig is not created and eos_config=None when cv_use_static_config_manifest=True."""
    module = action_module(ActionModule)

    with (
        patch(f"{MODULE_PATH}.CVDeviceDeployment", create=True) as mock_deployment_cls,
        patch(f"{MODULE_PATH}.CVDevice", create=True),
        patch(f"{MODULE_PATH}.AvdDevice", create=True),
        patch(f"{MODULE_PATH}.CVEosConfig", create=True) as mock_eos_config_cls,
        patch.object(module, "load_structured_config", return_value={"cv_use_static_config_manifest": True}),
    ):
        asyncio.run(module.build_device_deployment("spine1", "/structured", "yml", "/configs", "AVD-${hostname}"))

    mock_eos_config_cls.assert_not_called()
    assert mock_deployment_cls.call_args.kwargs["eos_config"] is None
    assert mock_deployment_cls.call_args.kwargs["use_static_config_manifest"] is True


def test_build_device_deployment_creates_pathfinder_metadata_object(
    action_module: Callable[..., ActionModule],
) -> None:
    """Verify CVPathfinderMetadata is instantiated when cv_pathfinder_metadata is present in structured config."""
    module = action_module(ActionModule)

    with (
        patch(f"{MODULE_PATH}.CVDeviceDeployment", create=True),
        patch(f"{MODULE_PATH}.CVDevice", create=True),
        patch(f"{MODULE_PATH}.AvdDevice", create=True),
        patch(f"{MODULE_PATH}.CVEosConfig", create=True),
        patch(f"{MODULE_PATH}.CVPathfinderMetadata", create=True) as mock_pathfinder_cls,
        patch.object(module, "load_structured_config", return_value={"cv_pathfinder_metadata": {"wan_router": True}}),
    ):
        asyncio.run(module.build_device_deployment("spine1", "/structured", "yml", "/configs", "AVD-${hostname}"))

    mock_pathfinder_cls.assert_called_once()


# ---------------------------------------------------------------------------
# build_device_deployments() — behaviour tests
# ---------------------------------------------------------------------------


def test_build_device_deployments_filters_none_results(
    action_module: Callable[..., ActionModule],
) -> None:
    """Verify build_device_deployments runs one coroutine per host and drops None (not-deployed) entries."""
    module = action_module(ActionModule)
    mock_deployment = MagicMock()

    async def fake_build(hostname: str, *_args: object, **_kwargs: object) -> MagicMock | None:
        return mock_deployment if hostname == "deployed-device" else None

    with patch.object(module, "build_device_deployment", side_effect=fake_build):
        result = asyncio.run(
            module.build_device_deployments(
                device_list=["deployed-device", "not-deployed-device"],
                structured_config_dir=None,
                structured_config_suffix="yml",
                configuration_dir="/configs",
                configlet_name_template="AVD-${hostname}",
            )
        )

    assert result == [mock_deployment]


def test_build_device_deployment_builds_config_tags_and_pathfinder_metadata(
    action_module: Callable[..., ActionModule],
) -> None:
    """Structured-config metadata is mapped to the corresponding CV deployment objects."""
    module = action_module(ActionModule)
    structured_config = {
        "serial_number": "global-serial",
        "system_mac_address": "00:00:00:00:00:01",
        "cv_device_tags": [{"name": "ignored", "value": "global"}],
        "metadata": {
            "serial_number": "metadata-serial",
            "system_mac_address": "00:00:00:00:00:02",
            "cv_use_static_config_manifest": False,
            "cv_tags": {
                "device_tags": [
                    {"name": "topology_hint_datacenter", "value": "DC1"},
                    {"name": "missing-value"},
                ],
                "interface_tags": [
                    {
                        "interface": "Ethernet3",
                        "tags": [
                            {"name": "peer_device_interface", "value": "Ethernet3"},
                            {"name": "missing-value"},
                        ],
                    },
                    {"interface": "Ethernet4"},
                ],
            },
            "cv_pathfinder": {"role": "edge"},
        },
    }

    with (
        patch.object(module, "load_structured_config", return_value=structured_config),
        patch(f"{MODULE_PATH}.AvdDevice", return_value=MagicMock(name="avd_device")) as avd_device,
        patch(f"{MODULE_PATH}.CVDevice", return_value=MagicMock(name="device")) as cv_device,
        patch(f"{MODULE_PATH}.CVEosConfig", return_value=MagicMock(name="eos_config")) as eos_config,
        patch(f"{MODULE_PATH}.CVDeviceTag", return_value=MagicMock(name="device_tag")) as device_tag,
        patch(f"{MODULE_PATH}.CVInterfaceTag", return_value=MagicMock(name="interface_tag")) as interface_tag,
        patch(f"{MODULE_PATH}.CVPathfinderMetadata", return_value=MagicMock(name="pathfinder")) as pathfinder,
        patch(f"{MODULE_PATH}.CVDeviceDeployment", return_value=MagicMock(name="deployment")) as deployment,
    ):
        result = asyncio.run(module.build_device_deployment("leaf1", "/structured", "yml", "/configs", "cfg-${hostname}"))

    assert result is deployment.return_value
    avd_device.assert_called_once_with(hostname="leaf1", serial_number="metadata-serial", system_mac_address="00:00:00:00:00:02")
    cv_device.assert_called_once()
    eos_config.assert_called_once_with(
        file="/configs/leaf1.cfg",
        device=cv_device.return_value,
        configlet_name="cfg-leaf1",
    )
    device_tag.assert_called_once_with(label="topology_hint_datacenter", value="DC1", device=cv_device.return_value)
    interface_tag.assert_called_once_with(
        label="peer_device_interface",
        value="Ethernet3",
        device=cv_device.return_value,
        interface="Ethernet3",
    )
    pathfinder.assert_called_once_with(metadata={"role": "edge"}, device=cv_device.return_value)
    deployment.assert_called_once_with(
        device=cv_device.return_value,
        use_static_config_manifest=False,
        eos_config=eos_config.return_value,
        device_tags=[device_tag.return_value],
        interface_tags=[interface_tag.return_value],
        cv_pathfinder_metadata=pathfinder.return_value,
    )


@pytest.mark.parametrize(
    ("structured_config", "expected_result"),
    [
        pytest.param({"metadata": {"is_deployed": False}}, None, id="not-deployed"),
        pytest.param(
            {"metadata": {"serial_number": "serial", "cv_use_static_config_manifest": True}},
            "deployment",
            id="static-config-manifest",
        ),
    ],
)
def test_build_device_deployment_handles_not_deployed_and_static_manifest(
    action_module: Callable[..., ActionModule],
    *,
    structured_config: dict,
    expected_result: str | None,
) -> None:
    """Undeployed devices are omitted and manifest devices have no flat EOS config."""
    module = action_module(ActionModule)
    with (
        patch.object(module, "load_structured_config", return_value=structured_config),
        patch(f"{MODULE_PATH}.CVDevice", return_value=MagicMock()) as cv_device,
        patch(f"{MODULE_PATH}.AvdDevice", return_value=MagicMock()),
        patch(f"{MODULE_PATH}.CVDeviceDeployment", return_value=expected_result) as deployment,
        patch(f"{MODULE_PATH}.CVEosConfig") as eos_config,
    ):
        result = asyncio.run(module.build_device_deployment("leaf1", "/structured", "yml", "/configs", "cfg-${hostname}"))

    assert result == expected_result
    if expected_result is None:
        cv_device.assert_not_called()
        deployment.assert_not_called()
        eos_config.assert_not_called()
    else:
        cv_device.assert_called_once()
        deployment.assert_called_once_with(
            device=cv_device.return_value,
            use_static_config_manifest=True,
            eos_config=None,
            device_tags=[],
            interface_tags=[],
            cv_pathfinder_metadata=None,
        )
        eos_config.assert_not_called()
