# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
import pytest

from pyavd._utils.get_lines_before_toc_marker import get_lines_before_toc_marker
from pyavd.j2filters import add_md_toc

DOC_WITHOUT_SERIAL_NUMBER = "# host\n\n## Table of Contents\n\n<!-- toc -->\n<!-- toc -->\n\n## Management\n"
DOC_WITH_SERIAL_NUMBER = "# host\n\nSerial Number: ABC123\n\n## Table of Contents\n\n<!-- toc -->\n<!-- toc -->\n\n## Management\n"


@pytest.mark.parametrize(
    ("md_input", "toc_marker", "expected"),
    [
        pytest.param(DOC_WITHOUT_SERIAL_NUMBER, "<!-- toc -->", 4, id="without-serial-number"),
        pytest.param(DOC_WITH_SERIAL_NUMBER, "<!-- toc -->", 6, id="with-serial-number"),
        pytest.param("# host\n\n## Management\n", "<!-- toc -->", 0, id="no-marker"),
        pytest.param("# host\n<!-- custom -->\n<!-- custom -->\n", "<!-- custom -->", 1, id="custom-marker"),
        pytest.param("<!-- toc -->\n<!-- toc -->\n\n## Management\n", "<!-- toc -->", 0, id="marker-on-first-line"),
        pytest.param("# host\n\n<!-- toc -->", "<!-- toc -->", 2, id="marker-on-last-line-without-final-newline"),
    ],
)
def test_get_lines_before_toc_marker(md_input: str, toc_marker: str, expected: int) -> None:
    assert get_lines_before_toc_marker(md_input, toc_marker) == expected


@pytest.mark.parametrize("md_input", [DOC_WITHOUT_SERIAL_NUMBER, DOC_WITH_SERIAL_NUMBER], ids=["without-serial-number", "with-serial-number"])
def test_toc_does_not_list_document_header(md_input: str) -> None:
    result = add_md_toc(md_input, skip_lines=get_lines_before_toc_marker(md_input))
    assert "- [Management](#management)" in result
    assert "[Table of Contents]" not in result
    assert "[host]" not in result
