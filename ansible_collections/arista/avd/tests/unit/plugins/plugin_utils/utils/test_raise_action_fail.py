# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

import traceback
from typing import NoReturn

import pytest
from ansible.errors import AnsibleActionFail

from ansible_collections.arista.avd.plugins.plugin_utils.constants import ANSIBLE_ABOVE_2_19
from ansible_collections.arista.avd.plugins.plugin_utils.utils.raise_action_fail import raise_action_fail


class RenderedError(Exception):
    """Model an error whose diagnostic is rendered independently of its arguments."""

    def __str__(self) -> str:
        return "Rendered diagnostic for host 'leaf1'."


def _raise_source(source: Exception) -> NoReturn:
    raise source


def _raise_nested_chain(chain: str) -> NoReturn:
    root = ValueError("Root diagnostic")
    try:
        _raise_source(root)
    except ValueError:
        source = RuntimeError("Visible diagnostic")
        if chain == "explicit":
            raise source from root
        if chain == "suppressed":
            raise source from None
        raise source  # noqa: B904 - Exercise implicit exception context.


def _fail_without_source() -> None:
    source = ValueError("Unrelated diagnostic")
    try:
        _raise_source(source)
    except ValueError:
        raise_action_fail("Plugin failed")


@pytest.mark.parametrize("source", [ValueError("Invalid input"), OSError(2, "Missing file", "leaf1.yml"), RenderedError("raw argument")])
def test_preserves_source_exception(source: Exception) -> None:
    """Keep the complete outer diagnostic and all information on the original error."""
    message = f"Plugin failed: {source}"
    original_args = source.args
    original_text = str(source)

    with pytest.raises(type(source)):
        _raise_source(source)
    original_traceback = source.__traceback__
    with pytest.raises(AnsibleActionFail) as exc_info:
        raise_action_fail("Plugin failed", source)

    assert str(exc_info.value) == message
    assert exc_info.value.args == (("Plugin failed",) if ANSIBLE_ABOVE_2_19 else (message,))
    assert exc_info.value.__cause__ is source
    assert source.args == original_args
    assert str(source) == original_text
    assert source.__traceback__ is original_traceback
    assert original_text in "".join(traceback.format_exception(exc_info.value))


@pytest.mark.parametrize("chain", ["explicit", "implicit", "suppressed"])
def test_preserves_nested_chain_with_versioned_summary(chain: str) -> None:
    """Let modern Ansible render causes while legacy versions keep the immediate diagnostic."""
    with pytest.raises(RuntimeError) as source_info:
        _raise_nested_chain(chain)
    source = source_info.value
    original_args = source.args
    original_traceback = source.__traceback__
    original_cause = source.__cause__
    original_context = source.__context__
    original_suppression = source.__suppress_context__

    with pytest.raises(AnsibleActionFail) as exc_info:
        raise_action_fail("Plugin failed", source)

    expected_message = "Plugin failed: Visible diagnostic"
    if ANSIBLE_ABOVE_2_19 and chain == "explicit":
        expected_message += ": Root diagnostic"
    assert str(exc_info.value) == expected_message
    assert exc_info.value.__cause__ is source
    assert source.args == original_args == ("Visible diagnostic",)
    assert original_context.args == ("Root diagnostic",)
    assert source.__traceback__ is original_traceback
    assert source.__cause__ is original_cause
    assert source.__context__ is original_context
    assert source.__suppress_context__ is original_suppression
    rendered = "".join(traceback.format_exception(exc_info.value))
    assert "Visible diagnostic" in rendered
    assert ("Root diagnostic" in rendered) == (chain != "suppressed")


def test_no_exception_suppresses_ambient_context() -> None:
    """A caller supplying only a message must not expose an unrelated active exception."""
    with pytest.raises(AnsibleActionFail) as exc_info:
        _fail_without_source()

    assert str(exc_info.value) == "Plugin failed"
    assert exc_info.value.__cause__ is None
    assert exc_info.value.__suppress_context__
    assert "Unrelated diagnostic" not in "".join(traceback.format_exception(exc_info.value))
