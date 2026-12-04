# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

from collections import ChainMap
from copy import deepcopy
from typing import TYPE_CHECKING, Any, ClassVar

import pytest

from pyavd import ConfigRenderConfiguration, DocRenderConfiguration, get_device_config, get_device_doc
from pyavd.api.schemas import EOSConfig
from pyavd.templater import _get_templar

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator


class MockTemplar:
    instances_created: ClassVar[int] = 0
    render_calls: ClassVar[list[dict[str, Any] | ChainMap[str, Any]]] = []
    rendered_template_vars: ClassVar[dict[str, Any] | ChainMap[str, Any]] = {}

    def __init__(self, precompiled_templates_path: str, *, cache_size: int = 400) -> None:
        del precompiled_templates_path, cache_size
        MockTemplar.instances_created += 1

    def render_template_from_file(self, template_file: str, template_vars: dict[str, Any] | ChainMap[str, Any]) -> str:
        del template_file
        MockTemplar.render_calls.append(template_vars)
        MockTemplar.rendered_template_vars = template_vars
        return "rendered"


@pytest.fixture(autouse=True)
def mock_templar(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    _get_templar.cache_clear()
    MockTemplar.instances_created = 0
    MockTemplar.render_calls = []
    MockTemplar.rendered_template_vars = {}
    monkeypatch.setattr("pyavd.templater.Templar", MockTemplar)
    yield
    _get_templar.cache_clear()


def get_rendered_template_vars() -> dict[str, Any] | ChainMap[str, Any]:
    return MockTemplar.rendered_template_vars


@pytest.fixture
def structured_config() -> dict[str, Any]:
    return {
        "enable_password": {
            "hash_algorithm": "sha512",
            "key": "super-secret",
        },
        "eos_cli_config_gen_configuration": {
            "hide_passwords": True,
        },
        "eos_cli_config_gen_documentation": {
            "hide_passwords": True,
        },
    }


@pytest.mark.parametrize(
    ("first_render", "first_configuration_type", "second_render", "second_configuration_type"),
    [
        (get_device_config, ConfigRenderConfiguration, get_device_config, ConfigRenderConfiguration),
        (get_device_doc, DocRenderConfiguration, get_device_doc, DocRenderConfiguration),
        (get_device_config, ConfigRenderConfiguration, get_device_doc, DocRenderConfiguration),
        (get_device_doc, DocRenderConfiguration, get_device_config, ConfigRenderConfiguration),
    ],
    ids=["configuration", "documentation", "configuration-then-documentation", "documentation-then-configuration"],
)
def test_reuses_templar_with_independent_render_variables(
    first_render: Callable[..., str],
    first_configuration_type: type[ConfigRenderConfiguration | DocRenderConfiguration],
    second_render: Callable[..., str],
    second_configuration_type: type[ConfigRenderConfiguration | DocRenderConfiguration],
) -> None:
    """Reuse the renderer while preserving each device's inputs and render options."""
    first_config = {"hostname": "first-device", "enable_password": {"hash_algorithm": "sha512", "key": "first-secret"}}
    second_config = {"hostname": "second-device", "enable_password": {"hash_algorithm": "sha512", "key": "second-secret"}}
    original_configs = deepcopy((first_config, second_config))

    first_render(first_config, configuration=first_configuration_type(hide_passwords=True))
    second_render(second_config, configuration=second_configuration_type(hide_passwords=False))

    assert MockTemplar.instances_created == 1
    assert len(MockTemplar.render_calls) == 2
    first_vars = MockTemplar.render_calls[0]
    second_vars = MockTemplar.render_calls[1]
    assert isinstance(first_vars, ChainMap)
    assert isinstance(second_vars, ChainMap)
    assert first_vars is not second_vars
    assert first_vars.maps[1] is first_config
    assert second_vars.maps[1] is second_config
    assert first_vars["hostname"] == "first-device"
    assert second_vars["hostname"] == "second-device"
    assert first_vars["_eos_cli_config_gen_hide_passwords"] is True
    assert second_vars["_eos_cli_config_gen_hide_passwords"] is False
    assert (first_config, second_config) == original_configs


def test_get_device_config_hide_passwords_uses_structured_config_by_default(structured_config: dict[str, Any]) -> None:
    """Verify structured config hide_passwords behavior is preserved."""
    get_device_config(structured_config)
    rendered_template_vars = get_rendered_template_vars()

    assert isinstance(rendered_template_vars, ChainMap)
    assert rendered_template_vars.maps[1] is structured_config
    assert rendered_template_vars["eos_cli_config_gen_configuration"]["hide_passwords"] is True
    assert "_eos_cli_config_gen_hide_passwords" not in rendered_template_vars


def test_get_device_config_hide_passwords_configuration_overrides_structured_config(structured_config: dict[str, Any]) -> None:
    """Verify explicit config render option overrides structured config."""
    original_structured_config = deepcopy(structured_config)

    get_device_config(structured_config, configuration=ConfigRenderConfiguration(hide_passwords=False))
    rendered_template_vars = get_rendered_template_vars()

    assert isinstance(rendered_template_vars, ChainMap)
    assert rendered_template_vars.maps[1] is structured_config
    assert rendered_template_vars["_eos_cli_config_gen_hide_passwords"] is False
    assert rendered_template_vars["eos_cli_config_gen_configuration"]["hide_passwords"] is True
    assert structured_config == original_structured_config


def test_get_device_config_hide_passwords_configuration_without_structured_config_key(structured_config: dict[str, Any]) -> None:
    """Verify config render option works when structured config files do not contain the role setting."""
    structured_config.pop("eos_cli_config_gen_configuration")

    get_device_config(structured_config, configuration=ConfigRenderConfiguration(hide_passwords=True))
    rendered_template_vars = get_rendered_template_vars()

    assert isinstance(rendered_template_vars, ChainMap)
    assert rendered_template_vars["_eos_cli_config_gen_hide_passwords"] is True
    assert "eos_cli_config_gen_configuration" not in structured_config
    assert "eos_cli_config_gen_configuration" not in rendered_template_vars


def test_get_device_config_hide_passwords_configuration_updates_dumped_eosconfig(structured_config: dict[str, Any]) -> None:
    """Verify config render option overlays the dumped EOSConfig without an extra copy."""
    get_device_config(EOSConfig._from_dict(structured_config), configuration=ConfigRenderConfiguration(hide_passwords=False))
    rendered_template_vars = get_rendered_template_vars()

    assert isinstance(rendered_template_vars, ChainMap)
    assert rendered_template_vars["_eos_cli_config_gen_hide_passwords"] is False
    assert rendered_template_vars["eos_cli_config_gen_configuration"]["hide_passwords"] is True


def test_get_device_doc_hide_passwords_uses_structured_config_by_default(structured_config: dict[str, Any]) -> None:
    """Verify structured config documentation hide_passwords behavior is preserved."""
    get_device_doc(structured_config)
    rendered_template_vars = get_rendered_template_vars()

    assert isinstance(rendered_template_vars, ChainMap)
    assert rendered_template_vars.maps[1] is structured_config
    assert rendered_template_vars["eos_cli_config_gen_documentation"]["hide_passwords"] is True
    assert "_eos_cli_config_gen_hide_passwords" not in rendered_template_vars


def test_get_device_doc_hide_passwords_configuration_overrides_structured_config(structured_config: dict[str, Any]) -> None:
    """Verify explicit documentation render option overrides structured config."""
    original_structured_config = deepcopy(structured_config)

    get_device_doc(structured_config, configuration=DocRenderConfiguration(hide_passwords=False))
    rendered_template_vars = get_rendered_template_vars()

    assert isinstance(rendered_template_vars, ChainMap)
    assert rendered_template_vars.maps[1] is structured_config
    assert rendered_template_vars["_eos_cli_config_gen_hide_passwords"] is False
    assert rendered_template_vars["eos_cli_config_gen_documentation"]["hide_passwords"] is True
    assert structured_config == original_structured_config


def test_get_device_doc_hide_passwords_configuration_without_structured_config_key(structured_config: dict[str, Any]) -> None:
    """Verify documentation render option works when structured config files do not contain the role setting."""
    structured_config.pop("eos_cli_config_gen_documentation")

    get_device_doc(structured_config, configuration=DocRenderConfiguration(hide_passwords=True))
    rendered_template_vars = get_rendered_template_vars()

    assert isinstance(rendered_template_vars, ChainMap)
    assert rendered_template_vars["_eos_cli_config_gen_hide_passwords"] is True
    assert "eos_cli_config_gen_documentation" not in structured_config
    assert "eos_cli_config_gen_documentation" not in rendered_template_vars


def test_get_device_doc_hide_passwords_configuration_updates_dumped_eosconfig(structured_config: dict[str, Any]) -> None:
    """Verify documentation render option overlays the dumped EOSConfig without an extra copy."""
    get_device_doc(EOSConfig._from_dict(structured_config), configuration=DocRenderConfiguration(hide_passwords=False))
    rendered_template_vars = get_rendered_template_vars()

    assert isinstance(rendered_template_vars, ChainMap)
    assert rendered_template_vars["_eos_cli_config_gen_hide_passwords"] is False
    assert rendered_template_vars["eos_cli_config_gen_documentation"]["hide_passwords"] is True


@pytest.mark.parametrize(("renderer", "configuration_type"), [(get_device_config, ConfigRenderConfiguration), (get_device_doc, DocRenderConfiguration)])
@pytest.mark.parametrize("as_model", [False, True])
@pytest.mark.parametrize("internal_hide_passwords", [None, False, True])
def test_future_settings_preserve_render_option_precedence(
    renderer: Callable[..., str],
    configuration_type: type[ConfigRenderConfiguration | DocRenderConfiguration],
    as_model: bool,
    internal_hide_passwords: bool | None,
) -> None:
    """Resolve future settings while retaining explicit flags, password precedence, and caller inputs."""
    inputs = {"hostname": "test", "eos_config_future": {"opt_in_through": "6.3.0", "render_spanning_tree_portfast_edge": False}}
    if internal_hide_passwords is not None:
        inputs["_eos_cli_config_gen_hide_passwords"] = internal_hide_passwords
    original = deepcopy(inputs)
    data = EOSConfig._from_dict(inputs) if as_model else inputs
    renderer(data, configuration=configuration_type(hide_passwords=True))
    rendered = get_rendered_template_vars()
    assert rendered["hostname"] == "test"
    assert rendered["eos_config_future"]["render_monitor_layer1_without_enabled"] is True
    assert rendered["eos_config_future"]["render_spanning_tree_portfast_edge"] is False
    assert rendered["_eos_cli_config_gen_hide_passwords"] is (True if internal_hide_passwords is None else internal_hide_passwords)
    assert inputs == original
    if as_model:
        assert data._as_dict() == original
