# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

import traceback
from unittest.mock import Mock

import pytest

from pyavd._eos_designs.eos_designs_facts.get_facts import get_facts
from pyavd._errors import AristaAvdDuplicateDataError, AristaAvdError, AristaAvdHostDuplicateDataError, AristaAvdHostError
from pyavd.api.schemas import AVDDesign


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


@pytest.mark.parametrize("with_cause", [False, True])
def test_facts_host_conversion_preserves_implicit_context(monkeypatch: pytest.MonkeyPatch, with_cause: bool) -> None:
    """Host attribution preserves the failure chain without adding a new explicit cause."""
    source = AristaAvdDuplicateDataError("tenants", "Tenant_A: 10000", "Tenant_A: 20000")
    underlying = ValueError("Underlying diagnostic")

    def render() -> None:
        if with_cause:
            raise source from underlying
        raise source

    generator = Mock()
    generator.render.side_effect = render
    monkeypatch.setattr("pyavd._eos_designs.eos_designs_facts.get_facts._create_generator_instance", Mock(return_value=generator))
    inputs = {"leaf1": AVDDesign._from_dict({})}

    with pytest.raises(AristaAvdHostDuplicateDataError) as exc_info:
        get_facts(inputs)

    error = exc_info.value
    assert error.__cause__ is None
    assert error.__context__ is source
    assert not error.__suppress_context__
    assert source.__cause__ is (underlying if with_cause else None)
    assert source.__traceback__ is not None
    assert error.host == "leaf1"
    assert error.message == source.message
    assert error.args == source.args
    assert not hasattr(source, "host")
    rendered = "".join(traceback.format_exception(error))
    assert "During handling of the above exception" in rendered
    assert ("Underlying diagnostic" in rendered) == with_cause
