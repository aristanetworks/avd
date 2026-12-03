# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from ansible_collections.arista.avd.plugins.plugin_utils.utils import LazyJsonFileMapping, get_custom_hostvars


def test_lazy_json_file_mapping_loads_once_on_first_access() -> None:
    """The JSON file is loaded once on first access and the loaded mapping remains mutable."""
    file_handler = MagicMock()
    file_handler.load_json.return_value = {"key": "value"}
    file_path = Path("validated/device.json")

    data = LazyJsonFileMapping(file_handler, file_path)

    file_handler.load_json.assert_not_called()

    assert data["key"] == "value"
    file_handler.load_json.assert_called_once_with(file_path)

    data["other_key"] = "other_value"
    del data["key"]

    assert dict(data) == {"other_key": "other_value"}
    file_handler.load_json.assert_called_once_with(file_path)


@pytest.mark.parametrize("has_snapshot", [False, True])
def test_custom_hostvars_loads_fallback_only_when_needed(tmp_path: Path, *, has_snapshot: bool) -> None:
    """Known keys use coerced values; unknown keys lazily fall back to the saved validation input."""
    validated_path = tmp_path / "validated.json"
    original_path = tmp_path / "templated.json"
    if has_snapshot:
        original_path.touch()
    validated = {"known": 42}
    original = {"known": "42", "custom": "templated"}
    file_handler = MagicMock()
    file_handler.load_json.side_effect = lambda path: validated if path == validated_path else original

    hostvars = get_custom_hostvars(file_handler, validated_path, original_path)
    file_handler.load_json.assert_not_called()
    assert hostvars["known"] == 42
    file_handler.load_json.assert_called_once_with(validated_path)
    assert hostvars.get("custom") == ("templated" if has_snapshot else None)
    assert file_handler.load_json.call_count == (2 if has_snapshot else 1)


def test_lazy_json_file_mapping_rejects_non_mapping_json() -> None:
    """A JSON value that is not an object cannot satisfy the mapping contract."""
    file_handler = MagicMock()
    file_handler.load_json.return_value = []
    file_path = Path("validated/device.json")
    data = LazyJsonFileMapping(file_handler, file_path)

    with pytest.raises(TypeError, match=r"Expected a JSON object in 'validated/device.json'\."):
        len(data)


def test_lazy_json_file_mapping_data_reuses_loaded_dict() -> None:
    """The data accessor returns the cached dictionary and shares mutations with the mapping."""
    file_handler = MagicMock()
    file_handler.load_json.return_value = {"key": "value"}
    file_path = Path("validated/device.json")
    mapping = LazyJsonFileMapping(file_handler, file_path)

    file_handler.load_json.assert_not_called()
    data = mapping.data

    assert data is file_handler.load_json.return_value
    assert mapping.data is data
    data["other_key"] = "other_value"
    assert mapping["other_key"] == "other_value"
    mapping["key"] = "updated"
    assert data["key"] == "updated"
    file_handler.load_json.assert_called_once_with(file_path)
