# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

import traceback

import pytest

from pyavd._errors import AristaAvdDuplicateDataError, AristaAvdError, AristaAvdHostDuplicateDataError, AristaAvdHostError


@pytest.mark.parametrize("message", ["Invalid input", "Invalid input.", "", "First line.\nSecond line."])
def test_host_error_keeps_raw_message(message: str) -> None:
    error = AristaAvdHostError(message, host="leaf1")
    expected = f"{message.removesuffix('.')} for host 'leaf1'."

    assert error.message == message
    assert error.args == (message,)
    assert error.host == "leaf1"
    for _ in range(2):
        assert str(error) == expected
    assert error.message == message
    assert "".join(traceback.format_exception_only(error)) == f"pyavd._errors.AristaAvdHostError: {expected}\n"


def test_host_error_renders_current_message() -> None:
    error = AristaAvdHostError("Original diagnostic.", host="leaf1")
    error.message = "Updated diagnostic."

    assert str(error) == "Updated diagnostic for host 'leaf1'."
    assert error.args == ("Original diagnostic.",)


def test_generic_error_keeps_existing_rendering() -> None:
    error = AristaAvdError("Invalid input.")

    assert error.message == "Invalid input."
    assert error.args == ("Invalid input.",)
    assert str(error) == "Invalid input."
    assert not hasattr(error, "host")


@pytest.mark.parametrize("direct", [False, True])
def test_host_duplicate_keeps_details_and_raw_message(direct: bool) -> None:
    source = AristaAvdDuplicateDataError("tenants", "Tenant_A: 10000", "Tenant_A: 20000")
    error = (
        AristaAvdHostDuplicateDataError(source.context, source.context_item_a, source.context_item_b, host="leaf1") if direct else source.as_host_error("leaf1")
    )

    assert isinstance(error, AristaAvdDuplicateDataError)
    assert isinstance(error, AristaAvdHostError)
    assert isinstance(error, AristaAvdError)
    assert error.context == source.context
    assert error.context_item_a == source.context_item_a
    assert error.context_item_b == source.context_item_b
    assert error.message == source.message
    assert error.args == (source.message,)
    assert str(error) == f"{source.message.removesuffix('.')} for host 'leaf1'."
    assert error.as_host_error("spine1") is error
    assert error.host == "leaf1"
    assert str(source) == source.message
    assert not hasattr(source, "host")


@pytest.mark.parametrize(
    ("host", "exception", "message"),
    [("", ValueError, "host must not be empty"), (None, TypeError, "host must be a string"), (1, TypeError, "host must be a string")],
)
def test_host_error_still_validates_hostname(host: object, exception: type[Exception], message: str) -> None:
    with pytest.raises(exception, match=message):
        AristaAvdHostError("Invalid input", host=host)
