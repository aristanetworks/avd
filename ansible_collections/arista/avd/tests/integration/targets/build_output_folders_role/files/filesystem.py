# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
"""Batch filesystem fixtures and checks while Ansible exercises the real role."""

from __future__ import annotations

import json
import stat
import sys
from pathlib import Path
from typing import Any


def seed(manifest: dict[str, Any]) -> None:
    """Create fixture directories and files in one controller invocation."""
    if unknown := sorted(manifest.keys() - {"directories", "files"}):
        msg = f"Unknown seed manifest keys: {unknown}"
        raise SystemExit(msg)

    for directory in manifest.get("directories", []):
        Path(directory).mkdir(parents=True, exist_ok=True)
    for filename, content in manifest.get("files", {}).items():
        Path(filename).write_text(content, encoding="utf-8")


def verify(manifest: dict[str, Any]) -> None:
    """Report every unexpected path, directory mode, or file content."""
    if unknown := sorted(manifest.keys() - {"directories", "files", "absent", "empty"}):
        msg = f"Unknown verify manifest keys: {unknown}"
        raise SystemExit(msg)

    errors = []
    for directory in manifest.get("directories", []):
        path = Path(directory)
        if path.is_symlink():
            errors.append(f"Expected directory, got symlink: {path}")
        elif not path.is_dir():
            errors.append(f"Expected directory: {path}")
        elif (mode := stat.S_IMODE(path.stat().st_mode)) != 0o775:
            errors.append(f"Expected directory mode 0775, got {mode:04o}: {path}")

    for filename, content in manifest.get("files", {}).items():
        path = Path(filename)
        if not path.is_file():
            errors.append(f"Expected preserved file: {path}")
        elif (actual := path.read_bytes()) != content.encode("utf-8"):
            errors.append(f"Expected content {content!r}, got {actual!r}: {path}")

    for filename in manifest.get("absent", []):
        path = Path(filename)
        if path.exists() or path.is_symlink():
            errors.append(f"Expected absent path: {path}")

    for directory in manifest.get("empty", []):
        path = Path(directory)
        if path.is_symlink() or not path.is_dir():
            errors.append(f"Expected empty directory: {path}")
        elif entries := sorted(str(entry) for entry in path.iterdir()):
            errors.append(f"Expected empty directory: {path}; found {entries}")

    if errors:
        raise SystemExit("\n".join(errors))


if __name__ == "__main__":
    {"seed": seed, "verify": verify}[sys.argv[1]](json.load(sys.stdin))
