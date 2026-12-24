# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from typing import Any

from ansible_collections.arista.avd.plugins.plugin_utils.utils.avd_action_plugin import AVDActionPlugin


class ActionModule(AVDActionPlugin):
    _requires_connection = False

    def main(self, _task_vars: dict[str, Any]) -> None:
        """Get the effective check mode of the current task."""
        self.result["check_mode"] = self._task.check_mode
