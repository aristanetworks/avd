# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.

import pytest

from pyavd._cv.client.exceptions import CVDecommissionFailed


@pytest.mark.parametrize(
    ("message", "failure_details", "expected_message"),
    [
        pytest.param("Staging failed.", (), "Staging failed.", id="MESSAGE_ONLY"),
        pytest.param(
            "Staging failed.",
            ("leaf1 (SN1): Test error returned by CloudVision",),
            "Staging failed.\nFailed device(s): leaf1 (SN1): Test error returned by CloudVision.",
            id="MESSAGE_AND_DETAILS",
        ),
        pytest.param("", ("SN1: Test error returned by CloudVision",), "Failed device(s): SN1: Test error returned by CloudVision.", id="DETAILS_ONLY"),
    ],
)
def test_decommission_error_formats_context(message: str, failure_details: tuple[str, ...], expected_message: str) -> None:
    """Decommission errors keep the base message separate from the device details shown to users."""
    error = CVDecommissionFailed(message, failure_details=failure_details)

    assert error.args == (message,)
    assert error.failure_details == failure_details
    assert str(error) == expected_message
