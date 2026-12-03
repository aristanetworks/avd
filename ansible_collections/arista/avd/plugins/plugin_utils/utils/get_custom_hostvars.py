# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

from collections import ChainMap
from typing import TYPE_CHECKING, Any

from .lazy_json_file_mapping import LazyJsonFileMapping

if TYPE_CHECKING:
    from pathlib import Path

    from .avd_file_handler import AVDFileHandler


def get_custom_hostvars(file_handler: AVDFileHandler, validated_file: Path, original_input_file: Path) -> ChainMap[str, Any]:
    """
    Provide validated variables over the original validation input for custom code.

    Neither file is loaded until a consumer accesses its layer. Hostvars inputs use
    the templated snapshot; file inputs use the JSON snapshot saved before validation.
    Older validation runs without a snapshot retain their validated-only context.
    All file access goes through the supplied Vault-aware file handler.
    """
    validated = LazyJsonFileMapping(file_handler, validated_file)
    if original_input_file.exists():
        return ChainMap(validated, LazyJsonFileMapping(file_handler, original_input_file))
    return ChainMap(validated)
