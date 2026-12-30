# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.

from __future__ import annotations

import traceback
from unittest.mock import Mock

import pytest

from pyavd._eos_designs.eos_designs_facts.get_facts import get_facts
from pyavd._errors import (
    AristaAvdError,
    AristaAvdFutureBehaviorWarning,
    AristaAvdHostError,
    AristaAvdHostInvalidInputsError,
    AristaAvdHostMissingVariableError,
    AristaAvdInvalidInputsError,
    AristaAvdMissingVariableError,
)
from pyavd.api.schemas import AVDDesign


@pytest.mark.parametrize("message", ["Invalid input", "Invalid input.", ""])
def test_invalid_inputs_conversion_does_not_mutate_source(message: str) -> None:
    error = AristaAvdInvalidInputsError(message)

    first = error.as_host_error("leaf1")
    second = error.as_host_error("leaf2")

    assert str(first) == f"{message.removesuffix('.')} for host 'leaf1'."
    assert first.message == second.message == message
    assert first.args == (first.message,)
    assert str(second) == f"{message.removesuffix('.')} for host 'leaf2'."
    assert str(error) == error.message == message
    assert error.args == (message,)
    assert not hasattr(error, "host")


def test_host_invalid_inputs_preserves_category_and_original_host() -> None:
    error = AristaAvdHostInvalidInputsError("Invalid input.", host="spine1")

    assert isinstance(error, AristaAvdInvalidInputsError)
    assert isinstance(error, AristaAvdHostError)
    assert isinstance(error, AristaAvdError)
    assert error.as_host_error("leaf1") is error
    assert error.host == "spine1"
    assert str(error) == "Invalid input for host 'spine1'."


@pytest.mark.parametrize(
    ("host", "exception", "message"),
    [("", ValueError, "host must not be empty"), (None, TypeError, "host must be a string"), (1, TypeError, "host must be a string")],
)
def test_invalid_inputs_requires_valid_host(host: object, exception: type[Exception], message: str) -> None:
    error = AristaAvdInvalidInputsError("Invalid input")

    with pytest.raises(exception, match=message):
        error.as_host_error(host)


@pytest.mark.parametrize("existing_host", [None, "spine1"])
def test_facts_invalid_inputs_preserves_host_and_exception_chain(monkeypatch: pytest.MonkeyPatch, existing_host: str | None) -> None:
    """Attribute generic errors to the rendering host, but preserve peer attribution."""
    error = AristaAvdInvalidInputsError("Invalid input") if existing_host is None else AristaAvdHostInvalidInputsError("Invalid input", host=existing_host)
    original_cause = ValueError("Original cause")

    def render() -> None:
        raise error from original_cause

    generator = Mock()
    generator.render.side_effect = render
    monkeypatch.setattr("pyavd._eos_designs.eos_designs_facts.get_facts._create_generator_instance", Mock(return_value=generator))
    inputs = {"leaf1": AVDDesign._from_dict({})}

    with pytest.raises(AristaAvdHostInvalidInputsError) as exc_info:
        get_facts(inputs)

    result = exc_info.value
    assert result.host == (existing_host or "leaf1")
    assert str(result) == f"Invalid input for host '{result.host}'."
    if existing_host:
        assert result is error
        assert result.__cause__ is original_cause
    else:
        assert result is not error
        assert result.__cause__ is None
        assert result.__context__ is error
        assert not result.__suppress_context__
        assert str(error) == "Invalid input"
        assert error.__cause__ is original_cause
        assert "Original cause" in "".join(traceback.format_exception(result))
    assert error.__traceback__ is not None


def test_future_behavior_warning_is_visible_by_default() -> None:
    """Future-behavior warnings must target end users and remain visible under Python's default warning filters."""
    assert issubclass(AristaAvdFutureBehaviorWarning, FutureWarning)
    assert not issubclass(AristaAvdFutureBehaviorWarning, DeprecationWarning)


def test_future_behavior_warning_detailed_message() -> None:
    """The detailed message must include the future version without changing the normal warning message."""
    warning = AristaAvdFutureBehaviorWarning("This configuration is unsupported.", version="7.0.0")

    assert str(warning) == "This configuration is unsupported."
    assert warning.version == "7.0.0"
    assert warning.detailed_message == "This configuration is unsupported. This configuration will be rejected in AVD 7.0.0."


@pytest.mark.parametrize("variable", [None, "", "bgp_as", "tenants[name=Tenant_A].vrfs[name=VRF_A].svis[id=10].ip_address"])
def test_missing_variable_conversion_preserves_details(variable: str | None) -> None:
    error = AristaAvdMissingVariableError(variable)

    first = error.as_host_error("leaf1")
    second = error.as_host_error("leaf2")

    assert first.variable == second.variable == error.variable == variable
    assert isinstance(first, AristaAvdMissingVariableError)
    assert isinstance(first, AristaAvdHostError)
    assert isinstance(first, AristaAvdError)
    assert first.host == "leaf1"
    assert str(first) == f"'{variable}' is required but was not found for host 'leaf1'."
    assert first.message == second.message == error.message
    assert first.args == (first.message,)
    assert str(second) == f"'{variable}' is required but was not found for host 'leaf2'."
    assert first.as_host_error("spine1") is first
    assert str(error) == error.message == f"'{variable}' is required but was not found."
    assert error.args == (error.message,)
    assert not hasattr(error, "host")


def test_missing_variable_default_remains_optional() -> None:
    error = AristaAvdMissingVariableError()
    host_error = AristaAvdHostMissingVariableError(host="leaf1")

    assert error.variable is None
    assert host_error.variable is None
    assert str(error) == "'None' is required but was not found."
    assert str(host_error) == "'None' is required but was not found for host 'leaf1'."


@pytest.mark.parametrize(
    ("host", "exception", "message"),
    [("", ValueError, "host must not be empty"), (None, TypeError, "host must be a string"), (1, TypeError, "host must be a string")],
)
def test_missing_variable_requires_valid_host(host: object, exception: type[Exception], message: str) -> None:
    error = AristaAvdMissingVariableError("bgp_as")

    with pytest.raises(exception, match=message):
        error.as_host_error(host)


@pytest.mark.parametrize("existing_host", [None, "spine1"])
def test_facts_missing_variable_preserves_host_and_exception_chain(monkeypatch: pytest.MonkeyPatch, existing_host: str | None) -> None:
    """Keep the missing variable, peer attribution, and original cause at the facts boundary."""
    error = AristaAvdMissingVariableError("bgp_as") if existing_host is None else AristaAvdHostMissingVariableError("bgp_as", host=existing_host)
    original_cause = ValueError("Original cause")

    def render() -> None:
        raise error from original_cause

    generator = Mock()
    generator.render.side_effect = render
    monkeypatch.setattr("pyavd._eos_designs.eos_designs_facts.get_facts._create_generator_instance", Mock(return_value=generator))
    inputs = {"leaf1": AVDDesign._from_dict({})}

    with pytest.raises(AristaAvdHostMissingVariableError) as exc_info:
        get_facts(inputs)

    result = exc_info.value
    assert result.variable == "bgp_as"
    assert result.host == (existing_host or "leaf1")
    assert str(result) == f"'bgp_as' is required but was not found for host '{result.host}'."
    if existing_host:
        assert result is error
        assert result.__cause__ is original_cause
    else:
        assert result is not error
        assert result.__cause__ is None
        assert result.__context__ is error
        assert not result.__suppress_context__
        assert error.__cause__ is original_cause
        assert str(error) == "'bgp_as' is required but was not found."
        assert "Original cause" in "".join(traceback.format_exception(result))
    assert error.__traceback__ is not None
