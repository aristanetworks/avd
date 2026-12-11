# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
import pytest

from pyavd._cv.client.exceptions import CVUnsupportedVersionError


@pytest.mark.parametrize(
    ("supported_versions", "expected_versions"),
    [
        pytest.param((("2025.1.0", "CVaaS"),), "2025.1.0 or later (including CVaaS)", id="MINIMUM_VERSION"),
        pytest.param((("2024.1.0", "2024.1.99"),), "2024.1.0 through 2024.1.99", id="BOUNDED_RANGE"),
        pytest.param((("CVaaS", "CVaaS"),), "CVaaS", id="CVAAS_ONLY"),
        pytest.param((("2025.1.0", "2025.1.0"),), "2025.1.0", id="SINGLE_VERSION"),
        pytest.param(
            (("2024.2.0", "CVaaS"), ("2024.1.0", "2024.1.99")),
            "2024.2.0 or later (including CVaaS), 2024.1.0 through 2024.1.99",
            id="FALLBACK_RANGES_IN_REGISTRATION_ORDER",
        ),
    ],
)
@pytest.mark.parametrize("workspace_id", [None, "test-workspace"])
def test_unsupported_version_error_rendering(supported_versions: tuple[tuple[str, str], ...], expected_versions: str, workspace_id: str | None) -> None:
    """Rendering must preserve the stored message and diagnostic details."""
    error = CVUnsupportedVersionError(
        method_name="test_method",
        cv_version="2023.1.0",
        supported_versions=supported_versions,
        workspace_id=workspace_id,
    )
    expected_message = (
        "Unsupported version of CloudVision.\n"
        "API method 'test_method' is not supported by the connected CloudVision server running version '2023.1.0'. "
        f"Supported CloudVision versions: {expected_versions}."
    )
    if workspace_id is not None:
        expected_message += " Workspace: 'test-workspace'."

    assert str(error) == expected_message
    assert error.message == "Unsupported version of CloudVision."
    assert error.args == ("Unsupported version of CloudVision.",)
    assert error.method_name == "test_method"
    assert error.cv_version == "2023.1.0"
    assert error.supported_versions == supported_versions
    assert error.workspace_id == workspace_id


@pytest.mark.parametrize(
    "message",
    [
        pytest.param("The required CloudVision API is unavailable.", id="PERIOD"),
        pytest.param("The required CloudVision API is unavailable", id="NO_PUNCTUATION"),
        pytest.param("Why is this API unavailable?", id="QUESTION_MARK"),
        pytest.param("The requested API failed:", id="COLON"),
        pytest.param("First diagnostic line.\nSecond diagnostic line", id="MULTILINE"),
        pytest.param("", id="EMPTY"),
    ],
)
def test_unsupported_version_error_custom_message(message: str) -> None:
    """A supplied diagnostic must remain intact regardless of its punctuation or line breaks."""
    error = CVUnsupportedVersionError(
        message,
        method_name="test_method",
        cv_version="2023.1.0",
        supported_versions=(("2025.1.0", "CVaaS"),),
    )

    expected_message = f"{message}\n" if message else ""
    expected_message += (
        "API method 'test_method' is not supported by the connected CloudVision server running version '2023.1.0'. "
        "Supported CloudVision versions: 2025.1.0 or later (including CVaaS)."
    )

    assert str(error) == expected_message
    assert error.message == message
    assert error.args == (message,)
