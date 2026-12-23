# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
import yaml

if TYPE_CHECKING:
    from collections.abc import Mapping

COLLECTION_ROOT = Path(__file__).resolve().parents[3]
REPOSITORY_ROOT = COLLECTION_ROOT.parents[2]
HOSTS = ("leaf1", "leaf2", "leaf3", "leaf4")

# Mock the EOS action while running the AVD role with Ansible.
# Backups are written in check mode to match the EOS action behavior.
EOS_ACTION = """\
import json
from pathlib import Path

from ansible.plugins.action import ActionBase


class ActionModule(ActionBase):
    _requires_connection = False

    def run(self, tmp=None, task_vars=None):
        result = super().run(tmp, task_vars)
        host = task_vars["inventory_hostname"]
        root = Path(task_vars["test_directory"])
        state = root / "state" / host
        running = state.read_text()
        deployment = "src" in self._task.args
        candidate = Path(self._task.args["src"]).read_text() if deployment else running
        changed = candidate != running
        record = {
            "deployment": deployment,
            "check_mode": self._task.check_mode,
            "args": dict(self._task.args),
        }
        with (root / "calls" / (host + ".jsonl")).open("a") as stream:
            stream.write(json.dumps(record) + "\\n")
        if self._task.args.get("backup"):
            options = self._task.args["backup_options"]
            directory = Path(options["dir_path"])
            directory.mkdir(parents=True, exist_ok=True)
            (directory / options["filename"]).write_text(running.strip())
        if changed:
            result["diff"] = {"before": running, "after": candidate}
            if not self._task.check_mode:
                state.write_text(candidate)
        result["changed"] = bool(changed)
        return result
"""


@pytest.mark.parametrize(
    ("cli_check", "role_check", "changed", "pre_backup", "direct_notify"),
    [
        pytest.param(False, None, True, False, False, id="normal-changed"),
        pytest.param(True, None, True, False, False, id="check-changed"),
        pytest.param(False, None, False, False, False, id="normal-unchanged"),
        pytest.param(True, None, False, False, False, id="check-unchanged"),
        pytest.param(True, False, True, False, False, id="check-forced-normal-changed"),
        pytest.param(False, True, True, False, False, id="normal-forced-check-changed"),
        pytest.param(True, False, False, False, False, id="check-forced-normal-unchanged"),
        pytest.param(False, True, False, False, False, id="normal-forced-check-unchanged"),
        pytest.param(True, None, True, True, False, id="check-pre-backup"),
        pytest.param(False, None, True, True, False, id="normal-pre-backup"),
        pytest.param(True, False, True, True, False, id="check-forced-normal-pre-backup"),
        pytest.param(False, True, True, True, False, id="normal-forced-check-pre-backup"),
        pytest.param(False, "mixed", True, False, False, id="per-host-check-mode"),
        pytest.param(False, None, False, False, True, id="direct-handler-name-notification"),
    ],
)
def test_post_backup_respects_effective_check_mode(
    tmp_path: Path,
    cli_check: bool,
    role_check: bool | str | None,
    changed: bool,
    pre_backup: bool,
    direct_notify: bool,
) -> None:
    """Test post-deployment backups with effective check mode and mocked EOS responses."""
    plugins = tmp_path / "collections/ansible_collections/arista/eos/plugins"
    (plugins / "action").mkdir(parents=True)
    (plugins / "modules").mkdir()
    (plugins / "action/eos_config.py").write_text(EOS_ACTION)
    (plugins / "modules/eos_config.py").write_text("# Execution is provided by the test action.\n")
    for directory in ("state", "calls", "configs"):
        (tmp_path / directory).mkdir()
    for host in HOSTS:
        (tmp_path / "state" / host).write_text(f"hostname {host}-old\n")
        (tmp_path / "configs" / f"{host}.cfg").write_text(f"hostname {host}-{'new' if changed else 'old'}\n")

    if role_check == "mixed":
        # Create the backup directory to test per-host check mode independently of directory creation.
        (tmp_path / "post-backups").mkdir()
        role_check = "{{ inventory_hostname == 'leaf1' }}"

    inventory = tmp_path / "inventory.yml"
    inventory.write_text(yaml.safe_dump({"eos": {"hosts": {host: {} for host in HOSTS}}}))
    role_task = {"name": "Run deployment role", "ansible.builtin.import_role": {"name": "arista.avd.eos_config_deploy_eapi"}}
    if role_check is not None:
        role_task["check_mode"] = role_check
    tasks = [role_task]
    if direct_notify:
        tasks.append(
            {
                "name": "Notify the original handler name directly",
                "ansible.builtin.debug": {"msg": "Request a running-config backup"},
                "changed_when": True,
                "notify": "Backup running config",
            }
        )
    tasks.append({"name": "Flush backup handlers", "ansible.builtin.meta": "flush_handlers"})
    playbook = tmp_path / "playbook.yml"
    playbook.write_text(
        yaml.safe_dump(
            [
                {
                    "name": "Check post-deployment backup behavior",
                    "hosts": "eos",
                    "gather_facts": False,
                    "vars": {
                        "ansible_connection": "local",
                        "ansible_python_interpreter": sys.executable,
                        "avd_verify_requirements": False,
                        "test_directory": str(tmp_path),
                        "eos_config_dir": str(tmp_path / "configs"),
                        "post_running_config_backup_dir": str(tmp_path / "post-backups"),
                        "pre_running_config_backup_dir": str(tmp_path / "pre-backups"),
                        "post_running_config_backup_filename": "{{ inventory_hostname }}-post.cfg",
                        "pre_running_config_backup_filename": "{{ inventory_hostname }}-pre.cfg",
                        "eos_config_deploy_eapi_pre_running_config_backup": pre_backup,
                    },
                    "tasks": tasks,
                }
            ],
            sort_keys=False,
        )
    )
    environment = {
        **os.environ,
        "ANSIBLE_COLLECTIONS_PATH": os.pathsep.join((str(tmp_path / "collections"), str(REPOSITORY_ROOT))),
        "ANSIBLE_LOCAL_TEMP": str(tmp_path / "local-tmp"),
        "ANSIBLE_REMOTE_TEMP": str(tmp_path / "remote-tmp"),
        "ANSIBLE_NOCOLOR": "1",
        "OBJC_DISABLE_INITIALIZE_FORK_SAFETY": "YES",
    }
    command = [sys.executable, "-m", "ansible.cli.playbook", "-i", str(inventory), str(playbook), "--forks", "4", "--diff"]
    if cli_check:
        command.append("--check")
    result = subprocess.run(command, env=environment, capture_output=True, text=True, check=False, timeout=90)  # noqa: S603
    assert result.returncode == 0, result.stdout + result.stderr

    for host in HOSTS:
        if role_check is None:
            effective_check = cli_check
        elif isinstance(role_check, str):
            effective_check = host == "leaf1"
        else:
            effective_check = role_check
        calls: list[Mapping] = [json.loads(line) for line in (tmp_path / "calls" / f"{host}.jsonl").read_text().splitlines()]
        deployment = [call for call in calls if call["deployment"]]
        backup = [call for call in calls if not call["deployment"]]
        assert len(deployment) == 1
        assert deployment[0]["check_mode"] is effective_check
        assert deployment[0]["args"]["backup"] is pre_backup
        assert deployment[0]["args"]["replace"] == "config"
        assert deployment[0]["args"]["save_when"] == "modified"
        current = f"hostname {host}-{'new' if changed and not effective_check else 'old'}"
        assert (tmp_path / "state" / host).read_text().strip() == current

        post_path = tmp_path / "post-backups" / f"{host}-post.cfg"
        if (changed or direct_notify) and not effective_check:
            assert len(backup) == 1
            assert backup[0]["check_mode"] is False
            assert backup[0]["args"] == {
                "backup": True,
                "backup_options": {"filename": f"{host}-post.cfg", "dir_path": str(tmp_path / "post-backups")},
            }
            assert post_path.read_text() == current
        else:
            assert not backup
            assert not post_path.exists()

        pre_path = tmp_path / "pre-backups" / f"{host}-pre.cfg"
        if pre_backup:
            assert pre_path.read_text() == f"hostname {host}-old"
        else:
            assert not pre_path.exists()
