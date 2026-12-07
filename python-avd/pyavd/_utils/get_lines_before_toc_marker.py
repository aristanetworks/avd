# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations


def get_lines_before_toc_marker(md_input: str, toc_marker: str = "<!-- toc -->") -> int:
    """
    Return the number of lines before the first TOC marker in a Markdown document.

    Meant as the `skip_lines` argument of `add_md_toc`, so the headings above the TOC
    (document title, serial number and the "Table of Contents" heading itself) are not
    listed in the TOC, whatever the number of lines in that header.

    Args:
        md_input: Markdown document.
        toc_marker: TOC marker line, as given to `add_md_toc`.

    Returns:
        The index of the first line equal to `toc_marker`, or 0 if there is no such line,
        so `add_md_toc` still reports the missing markers.
    """
    for line_num, line in enumerate(md_input.split("\n")):
        if line == toc_marker:
            return line_num
    return 0
