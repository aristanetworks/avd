# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

from typing import Any
from unittest.mock import patch

from ansible.errors import AnsibleActionFail
from ansible.plugins.action import ActionBase

from ansible_collections.arista.avd.plugins.action import anta_workflow


class ActionModule(ActionBase):
    """Run the ANTA workflow while checking each device's connection address."""

    def run(self, tmp: Any = None, task_vars: dict[str, Any] | None = None) -> dict[str, Any]:
        """Check connection addresses and delegate execution to the ANTA workflow."""
        task = self._task.copy()
        expected_hosts = task.args.pop("expected_hosts")
        task.action = "arista.avd.anta_workflow"
        original_device = anta_workflow.AsyncEOSDevice

        def validate_connection(**device_settings: Any) -> anta_workflow.AsyncEOSDevice:
            """Validate the connection address and create the ANTA device."""
            device_name = device_settings["name"]
            expected_host = expected_hosts[device_name]
            if device_settings["host"] != expected_host:
                msg = f"Device '{device_name}' connects to '{device_settings['host']}', expected '{expected_host}'."
                raise AnsibleActionFail(msg)
            return original_device(**device_settings)

        action = anta_workflow.ActionModule(
            task=task,
            connection=self._connection,
            play_context=self._play_context,
            loader=self._loader,
            templar=self._templar,
            shared_loader_obj=self._shared_loader_obj,
        )
        action.ansible_name = "arista.avd.anta_workflow"
        with patch.object(anta_workflow, "AsyncEOSDevice", new=validate_connection):
            return action.run(tmp=tmp, task_vars=task_vars)
