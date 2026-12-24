# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations


def _scan_key(text: str, ignore_case: bool) -> list[int | str]:
    """Build a natural sort key from decimal-digit and text runs."""
    if text.isdecimal():
        return ["", int(text)]
    if ignore_case:
        text = text.lower()
    parts: list[int | str] = []
    start = 0
    in_digits = False
    for index, char in enumerate(text):
        is_digit = char.isdecimal()
        if is_digit == in_digits:
            continue
        fragment = text[start:index]
        parts.append(int(fragment) if in_digits else fragment)
        start = index
        in_digits = is_digit

    fragment = text[start:]
    parts.append(int(fragment) if in_digits else fragment)
    return parts
