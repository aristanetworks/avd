# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

import traceback
import warnings
from unittest.mock import Mock

import pytest

from pyavd._eos_designs.eos_designs_facts.get_facts import get_facts
from pyavd._errors import AristaAvdHostError, AvdDeprecationWarning, AvdHostDeprecationWarning
from pyavd._utils.deprecated_dict import DeprecatedDict
from pyavd.api.schemas import AVDDesign


@pytest.mark.parametrize(
    "source",
    [
        AvdDeprecationWarning(["old_key"], "new_key", "7.0.0", "2027-01-01", "https://example.invalid/migrate"),
        AvdDeprecationWarning(["tenants", 0, "old_key"], "new_key", conflict=True, conflict_context="which is set via the profile 'PROFILE'"),
        AvdDeprecationWarning(["old_key"], "new_key", removed=True, conflict=True),
    ],
)
def test_host_deprecation_preserves_diagnostic_and_metadata(source: AvdDeprecationWarning) -> None:
    """Preserve ordinary, conflicting, and removed diagnostics and their different metadata."""
    original_metadata = vars(source).copy()
    error = source.as_host_error("leaf1")

    assert isinstance(error, AvdDeprecationWarning)
    assert isinstance(error, DeprecationWarning)
    assert isinstance(error, AristaAvdHostError)
    assert error.message == source.message
    assert error.args == source.args == (source.message,)
    assert str(error) == f"{source.message.removesuffix('.')} for host 'leaf1'."
    assert vars(error) == {**original_metadata, "host": "leaf1"}
    assert error.as_host_error("spine1") is error
    assert error.host == "leaf1"
    assert vars(source) == original_metadata
    assert not hasattr(source, "host")

    second = source.as_host_error("leaf2")
    assert second.host == "leaf2"
    assert second.message == error.message
    assert vars(source) == original_metadata


def test_facts_deprecated_dict_warning_as_error_preserves_category(monkeypatch: pytest.MonkeyPatch) -> None:
    """Exercise Python's warning promotion inside the real DeprecatedDict access path."""
    legacy = DeprecatedDict({"old_key": "value"}, _deprecated_dict_key="link", _new_keys={"old_key": "new_key"}, _remove_in_version="7.0.0")
    generator = Mock()
    generator.render.side_effect = lambda: legacy["old_key"]
    monkeypatch.setattr("pyavd._eos_designs.eos_designs_facts.get_facts._create_generator_instance", Mock(return_value=generator))
    inputs = {"leaf1": AVDDesign._from_dict({})}

    with warnings.catch_warnings():
        warnings.simplefilter("error", DeprecationWarning)
        with pytest.raises(AvdDeprecationWarning) as exc_info:
            get_facts(inputs)

    error = exc_info.value
    assert isinstance(error, AvdHostDeprecationWarning)
    assert isinstance(error, DeprecationWarning)
    assert error.host == "leaf1"
    assert error.path == "link.old_key"
    assert error.version == "7.0.0"
    assert error.date is None
    source = error.__context__
    assert type(source) is AvdDeprecationWarning
    assert not hasattr(source, "host")
    assert error.message == source.message
    assert error.args == source.args
    assert error.__cause__ is None
    assert not error.__suppress_context__
    assert any(frame.name == "_warn" for frame in traceback.extract_tb(source.__traceback__))
    assert str(error) == "The input data model 'link.old_key' is deprecated. Use 'new_key' instead for host 'leaf1'."


def test_facts_deprecated_dict_warning_remains_a_warning(monkeypatch: pytest.MonkeyPatch) -> None:
    """Normal warning capture must still return facts and preserve deprecation metadata."""
    legacy = DeprecatedDict({"old_key": "value"}, _deprecated_dict_key="link", _new_keys={"old_key": "new_key"}, _remove_in_version="7.0.0")
    generator = Mock()
    generator.render.side_effect = lambda: legacy["old_key"]
    monkeypatch.setattr("pyavd._eos_designs.eos_designs_facts.get_facts._create_generator_instance", Mock(return_value=generator))
    inputs = {"leaf1": AVDDesign._from_dict({})}

    with pytest.warns(AvdDeprecationWarning) as captured:
        facts = get_facts(inputs)

    assert facts == {"leaf1": "value"}
    assert len(captured) == 1
    source = captured[0].message
    assert type(source) is AvdDeprecationWarning
    assert source.path == "link.old_key"
    assert source.version == "7.0.0"
    assert not hasattr(source, "host")


def test_facts_host_deprecation_keeps_peer_attribution(monkeypatch: pytest.MonkeyPatch) -> None:
    source = AvdDeprecationWarning(["old_key"], "new_key", conflict=True).as_host_error("spine1")
    underlying = ValueError("Underlying diagnostic")

    def render() -> None:
        raise source from underlying

    generator = Mock()
    generator.render.side_effect = render
    monkeypatch.setattr("pyavd._eos_designs.eos_designs_facts.get_facts._create_generator_instance", Mock(return_value=generator))
    inputs = {"leaf1": AVDDesign._from_dict({})}

    with pytest.raises(AvdHostDeprecationWarning) as exc_info:
        get_facts(inputs)

    assert exc_info.value is source
    assert source.host == "spine1"
    assert source.__cause__ is underlying
    assert source.new_key_path == "new_key"
