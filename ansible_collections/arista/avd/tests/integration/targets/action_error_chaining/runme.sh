#!/usr/bin/env bash
# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
set -euo pipefail
cd "$(dirname "$0")"

export ANSIBLE_ACTION_PLUGINS="${PWD}/action_plugins"
export ANSIBLE_NOCOLOR=1
export ANSIBLE_STDOUT_CALLBACK=default
export ANSIBLE_DISPLAY_TRACEBACK=always

output_file=$(mktemp)
trap 'rm -f "$output_file"' EXIT
ansible-playbook -i localhost, -c local playbook.yml "$@" 2>&1 | tee "$output_file"

# The summary excludes nested causes, but Ansible 2.19+ must retain their tracebacks.
python - "$output_file" <<'PY'
import sys
from pathlib import Path

from ansible.release import __version__

if tuple(map(int, __version__.split(".")[:2])) >= (2, 19):
    output = Path(sys.argv[1]).read_text()
    assert "ValueError: CHAIN_ROOT_DIAGNOSTIC" in output, "Nested cause traceback was lost"
PY
