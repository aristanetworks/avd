# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

import json
from typing import TYPE_CHECKING
from unittest.mock import MagicMock, patch

import pytest
from ansible.errors import AnsibleActionFail

from ansible_collections.arista.avd.plugins.action.eos_cli_config_gen import ActionModule

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

MODULE_PATH = "ansible_collections.arista.avd.plugins.action.eos_cli_config_gen"
LOG_HANDLERS_PATH = "ansible_collections.arista.avd.plugins.plugin_utils.utils.avd_action_plugin.log_handlers"
LOG_CONFIG_PATH = "ansible_collections.arista.avd.plugins.plugin_utils.utils.avd_action_plugin.log_config"
MOCK_TMP_DIR = "/avd/mocked/tmp"


@pytest.mark.parametrize(
    ("generate_device_config", "generate_device_doc", "with_custom_templates", "expected_messages"),
    [
        pytest.param(
            True,
            True,
            False,
            [
                "Validating task arguments...",
                "Validating task arguments [done].",
                "Loading structured config...",
                "Loading structured config [done].",
                "Rendering configuration...",
                "Rendering configuration [done].",
                "Rendering documentation...",
                "Rendering documentation [done].",
            ],
            id="config_and_doc",
        ),
        pytest.param(
            True,
            False,
            False,
            [
                "Validating task arguments...",
                "Validating task arguments [done].",
                "Loading structured config...",
                "Loading structured config [done].",
                "Rendering configuration...",
                "Rendering configuration [done].",
            ],
            id="config_only",
        ),
        pytest.param(
            False,
            True,
            False,
            [
                "Validating task arguments...",
                "Validating task arguments [done].",
                "Loading structured config...",
                "Loading structured config [done].",
                "Rendering documentation...",
                "Rendering documentation [done].",
            ],
            id="doc_only",
        ),
        pytest.param(
            False,
            False,
            False,
            [
                "Validating task arguments...",
                "Validating task arguments [done].",
                "Loading structured config...",
                "Loading structured config [done].",
            ],
            id="no_generation",
        ),
        pytest.param(
            True,
            True,
            True,
            [
                "Validating task arguments...",
                "Validating task arguments [done].",
                "Loading structured config...",
                "Loading structured config [done].",
                "Rendering configuration...",
                "Rendering config custom templates...",
                "Rendering config custom templates [done].",
                "Rendering configuration [done].",
                "Rendering documentation...",
                "Rendering documentation custom templates...",
                "Rendering documentation custom templates [done].",
                "Rendering documentation [done].",
            ],
            id="config_and_doc_with_custom_templates",
        ),
    ],
)
def test_run_emits_expected_debug_logs_and_routes_to_display(
    action_module: Callable[..., ActionModule],
    generate_device_config: bool,
    generate_device_doc: bool,
    with_custom_templates: bool,
    expected_messages: list[str],
) -> None:
    """Verify run emits the expected DEBUG logs and routes them to display.vv prefixed with the hostname."""
    hostname = "my-spine-1"
    module = action_module(ActionModule)
    validated_args = {
        "tmp_dir": MOCK_TMP_DIR,
        "generate_device_config": generate_device_config,
        "generate_device_doc": generate_device_doc,
        "config_filename": "/output/config.cfg",
        "documentation_filename": "/output/doc.md",
        "device_doc_toc": False,
    }
    task_vars: dict = {"inventory_hostname": hostname}
    if with_custom_templates:
        task_vars["custom_templates"] = ["some/template.j2"]

    # verbosity=3 makes the base class configure the AVD logger at DEBUG, routing to display.vv
    shared_display = MagicMock(verbosity=3)

    with (
        patch(f"{MODULE_PATH}.HAS_PYAVD", new=True),
        patch("ansible.plugins.action.ActionBase.run", return_value={}),
        patch.object(module, "validate_args", return_value=validated_args),
        patch.object(module, "load_structured_config", return_value={}),
        patch(f"{MODULE_PATH}.get_tmp_paths", return_value=(MagicMock(), MagicMock())),
        patch(f"{MODULE_PATH}.get_custom_hostvars", return_value=MagicMock(maps=[{}, {}])),
        patch(f"{MODULE_PATH}.AVDVaultHandler"),
        patch.object(module, "write_file", return_value=False) as mock_write_file,
        patch.object(module, "render_template_with_ansible_templar", return_value="! custom\n"),
        patch(f"{MODULE_PATH}.get_device_config", return_value="! config\n", create=True),
        patch(f"{MODULE_PATH}.get_device_doc", return_value="# doc\n", create=True),
        patch(f"{LOG_HANDLERS_PATH}.Display", return_value=shared_display),
        patch(f"{LOG_CONFIG_PATH}.Display", return_value=shared_display),
    ):
        result = module.run(task_vars=task_vars)

    display_messages = [call.args[0] for call in shared_display.vv.call_args_list]
    assert display_messages == [f"<{hostname}> {msg}" for msg in expected_messages]
    if not generate_device_config and not generate_device_doc:
        assert result["changed"] is False
        mock_write_file.assert_not_called()


def test_load_structured_config_raises_when_file_missing(action_module: Callable[..., ActionModule]) -> None:
    """Test that FileNotFoundError is raised with a message identifying the missing host."""
    module = action_module(ActionModule)
    module.tmp_dir = MOCK_TMP_DIR

    mock_file_path = MagicMock()
    mock_file_path.exists.return_value = False
    mock_validated_path = MagicMock()
    mock_validated_path.__truediv__ = MagicMock(return_value=mock_file_path)

    with (
        patch(f"{MODULE_PATH}.get_tmp_paths", return_value=(MagicMock(), mock_validated_path)),
        patch(f"{MODULE_PATH}.AVDVaultHandler"),
        patch(f"{MODULE_PATH}.AVDFileHandler"),
        pytest.raises(
            FileNotFoundError,
            match=(
                r"Missing the validated structured config for host 'my-spine-device'. "
                r"Ensure the 'arista.avd.validate_inputs' task ran successfully for this host "
                r"and that no validation errors occurred."
            ),
        ),
    ):
        module.load_structured_config("my-spine-device")


def test_run_wraps_exceptions_as_action_fail(action_module: Callable[..., ActionModule]) -> None:
    """Test that any exception during execution is wrapped with the 'Error during plugin execution:' prefix and chained."""
    module = action_module(ActionModule)
    module.ansible_name = "arista.avd.eos_cli_config_gen"
    validated_args = {
        "tmp_dir": MOCK_TMP_DIR,
        "generate_device_config": True,
        "generate_device_doc": False,
        "config_filename": "/output/config.cfg",
    }
    original_error = RuntimeError("pyavd exploded")
    shared_display = MagicMock(verbosity=0)

    with (
        patch(f"{MODULE_PATH}.HAS_PYAVD", new=True),
        patch("ansible.plugins.action.ActionBase.run", return_value={}),
        patch.object(module, "validate_args", return_value=validated_args),
        patch.object(module, "load_structured_config", return_value={}),
        patch(f"{MODULE_PATH}.get_device_config", side_effect=original_error, create=True),
        patch(f"{LOG_HANDLERS_PATH}.Display", return_value=shared_display),
        patch(f"{LOG_CONFIG_PATH}.Display", return_value=shared_display),
        pytest.raises(AnsibleActionFail, match=r"Error during plugin 'arista.avd.eos_cli_config_gen' execution: pyavd exploded") as exc_info,
    ):
        module.run(task_vars={"inventory_hostname": "test-device"})

    assert exc_info.value.__cause__ is original_error


def test_main_passes_hide_passwords_options_to_pyavd(action_module: Callable[..., ActionModule]) -> None:
    """Verify role render settings are passed explicitly to PyAVD."""
    structured_config = {"hostname": "test-device"}
    task_args = {
        "tmp_dir": MOCK_TMP_DIR,
        "generate_device_config": True,
        "generate_device_doc": True,
        "config_filename": "/output/config.cfg",
        "documentation_filename": "/output/doc.md",
        "device_doc_toc": False,
        "configuration_hide_passwords": False,
        "documentation_hide_passwords": False,
    }
    module = action_module(ActionModule, task_args=task_args)

    with (
        patch.object(module, "load_structured_config", return_value=structured_config),
        patch.object(module, "write_file", return_value=False),
        patch(f"{MODULE_PATH}.get_device_config", return_value="! config\n", create=True) as mock_get_device_config,
        patch(f"{MODULE_PATH}.get_device_doc", return_value="# doc\n", create=True) as mock_get_device_doc,
    ):
        module.main({"inventory_hostname": "test-device"})

    assert mock_get_device_config.call_args.args == (structured_config,)
    assert mock_get_device_config.call_args.kwargs["configuration"].hide_passwords is False
    assert mock_get_device_doc.call_args.args == (structured_config,)
    assert mock_get_device_doc.call_args.kwargs["add_md_toc"] is False
    assert mock_get_device_doc.call_args.kwargs["configuration"].hide_passwords is False


def test_run_raises_when_pyavd_not_installed(action_module: Callable[..., ActionModule]) -> None:
    """Test that AnsibleActionFail is raised immediately when pyavd is missing."""
    module = action_module(ActionModule)
    module.ansible_name = "arista.avd.eos_cli_config_gen"
    shared_display = MagicMock(verbosity=0)

    with (
        patch(f"{MODULE_PATH}.HAS_PYAVD", new=False),
        patch("ansible.plugins.action.ActionBase.run", return_value={}),
        patch(f"{LOG_HANDLERS_PATH}.Display", return_value=shared_display),
        patch(f"{LOG_CONFIG_PATH}.Display", return_value=shared_display),
        pytest.raises(AnsibleActionFail, match=r"The 'arista.avd.eos_cli_config_gen' plugin requires the 'pyavd' Python library. Got import error"),
    ):
        module.run(task_vars={"inventory_hostname": "test-device"})


@pytest.mark.parametrize("has_custom_templates", [False, True])
def test_custom_templates_overlay_validated_config_on_original_input(
    action_module: Callable[..., ActionModule], tmp_path: Path, *, has_custom_templates: bool
) -> None:
    """Built-in rendering only sees validated config; custom templates retain file variables ahead of current task vars."""
    templated_path = tmp_path / "templated"
    templated_path.mkdir()
    (templated_path / "test-device.json").write_text(json.dumps({"custom_value": "original", "hostname": 42}))
    structured_config = {"hostname": "42"}
    task_args = {
        "tmp_dir": str(tmp_path),
        "generate_device_config": True,
        "generate_device_doc": False,
        "config_filename": str(tmp_path / "config.cfg"),
    }
    module = action_module(ActionModule, task_args=task_args)
    # A real loader is needed by the Vault-aware snapshot reader.
    from ansible.parsing.dataloader import DataLoader

    module._loader = DataLoader()
    task_vars = {"inventory_hostname": "test-device", "custom_value": "current task", "task_only": "available"}
    if has_custom_templates:
        task_vars["custom_templates"] = ["custom.j2"]

    with (
        patch.object(module, "load_structured_config", return_value=structured_config),
        patch.object(module, "write_file", return_value=False),
        patch.object(module, "render_template_with_ansible_templar", return_value="! custom\n") as render_template,
        patch(f"{MODULE_PATH}.get_device_config", return_value="! config\n") as render_config,
    ):
        module.main(task_vars)

    assert render_config.call_args.args == (structured_config,)
    assert structured_config["inventory_hostname"] == "test-device"
    if has_custom_templates:
        context = render_template.call_args.args[0]
        assert context["hostname"] == "42"
        assert context["custom_value"] == "original"
        assert context["task_only"] == "available"
    else:
        render_template.assert_not_called()
