# Copyright (c) 2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

import json
import logging
from copy import deepcopy
from dataclasses import dataclass, field
from typing import TYPE_CHECKING
from unittest.mock import MagicMock, patch

import pytest
import yaml
from ansible.errors import AnsibleActionFail

from ansible_collections.arista.avd.plugins.action.eos_designs_documentation import ActionModule, _normalize_yaml_data
from ansible_collections.arista.avd.plugins.plugin_utils.utils import get_tmp_paths
from pyavd._errors import AristaAvdInvalidInputsError
from pyavd.api.fabric_documentation import (
    ACTDigitalTwin,
    ActLinkSettings,
    ActNodeSettings,
    ActNodeTypeSettings,
    ContainerlabDefaults,
    ContainerlabDigitalTwin,
    ContainerlabKind,
    ContainerlabMgmt,
    ContainerlabNode,
    ContainerlabTopology,
)

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

MODULE_PATH = "ansible_collections.arista.avd.plugins.action.eos_designs_documentation"
LOG_HANDLERS_PATH = "ansible_collections.arista.avd.plugins.plugin_utils.utils.avd_action_plugin.log_handlers"
LOG_CONFIG_PATH = "ansible_collections.arista.avd.plugins.plugin_utils.utils.avd_action_plugin.log_config"
MOCK_TMP_DIR = "/avd/mocked/tmp"
FABRIC_NAME = "DC1_FABRIC"


"""Default validated_args returned by the action module's argument-spec validation.

Tests spread this and override only the keys relevant to the scenario under test.
"""
BASE_VALIDATED_ARGS = {
    "tmp_dir": MOCK_TMP_DIR,
    "structured_config_dir": "/output/structured_configs",
    "structured_config_suffix": "yml",
    "fabric_documentation": True,
    "include_connected_endpoints": False,
    "topology_csv": False,
    "p2p_links_csv": False,
    "toc": True,
    "digital_twin": False,
}


def test_normalize_yaml_data_recursively_honors_dataclass_yaml_keys() -> None:
    """Normalize nested cLab-shaped dataclasses into YAML-ready data while preserving explicit YAML key aliases."""

    @dataclass(frozen=True)
    class SampleContainerlabNode:
        mgmt_ipv4: str = field(metadata={"yaml_key": "mgmt-ipv4"})

    @dataclass(frozen=True)
    class SampleContainerlabKind:
        enforce_startup_config: bool = field(metadata={"yaml_key": "enforce-startup-config"})
        image: str

    @dataclass(frozen=True)
    class SampleContainerlabMgmt:
        network: str
        ipv4_subnet: str = field(metadata={"yaml_key": "ipv4-subnet"})

    @dataclass(frozen=True)
    class SampleContainerlabTopology:
        nodes: dict[object, SampleContainerlabNode]
        kinds: tuple[SampleContainerlabKind, ...]
        endpoint_lists: list[tuple[str, str]]

    @dataclass(frozen=True)
    class SampleContainerlabDigitalTwin:
        mgmt: SampleContainerlabMgmt
        topology: SampleContainerlabTopology

    data = SampleContainerlabDigitalTwin(
        mgmt=SampleContainerlabMgmt(network="clab-mgmt", ipv4_subnet="172.16.1.0/24"),
        topology=SampleContainerlabTopology(
            nodes={1: SampleContainerlabNode(mgmt_ipv4="172.16.1.101")},
            kinds=(SampleContainerlabKind(enforce_startup_config=True, image="ceos:latest"),),
            endpoint_lists=[("leaf1:eth1", "spine1:eth1")],
        ),
    )

    assert _normalize_yaml_data(data) == {
        "mgmt": {"network": "clab-mgmt", "ipv4-subnet": "172.16.1.0/24"},
        "topology": {
            "nodes": {"1": {"mgmt-ipv4": "172.16.1.101"}},
            "kinds": [{"enforce-startup-config": True, "image": "ceos:latest"}],
            "endpoint_lists": [["leaf1:eth1", "spine1:eth1"]],
        },
    }


def _empty_output() -> MagicMock:
    """Return a mock FabricDocumentation with all outputs empty so no files are written."""
    output = MagicMock()
    output.fabric_documentation = ""
    output.topology_csv = ""
    output.p2p_links_csv = ""
    output.digital_twin = None
    return output


def test_read_structured_configs_warns_with_each_missing_device_name(
    action_module: Callable[..., ActionModule], tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    module = action_module(ActionModule)
    (tmp_path / "spine1.yml").write_text("hostname: spine1\n", encoding="UTF-8")

    with caplog.at_level(logging.WARNING, logger="ansible_collections.arista.avd"):
        result = module.read_structured_configs(["spine1", "leaf1", "leaf2"], str(tmp_path), "yml")

    assert result == {"spine1": {"hostname": "spine1"}}
    assert len(caplog.records) == 1
    record = caplog.records[0]
    assert record.levelno == logging.WARNING
    assert record.getMessage() == "Could not find structured config files for 'leaf1,leaf2'. The documentation may be incomplete."


def test_run_routes_missing_device_warning_to_display(action_module: Callable[..., ActionModule], tmp_path: Path) -> None:
    """End-to-end: a WARNING logged in read_structured_configs is routed to display.warning with the missing device name visible."""
    module = action_module(ActionModule)
    facts_path = tmp_path / "eos_designs_facts.json"
    facts_path.write_text(json.dumps({"spine1": {}, "leaf1": {}}), encoding="UTF-8")
    structured_dir = tmp_path / "structured_configs"
    structured_dir.mkdir()
    (structured_dir / "spine1.yml").write_text("hostname: spine1\n", encoding="UTF-8")

    validated_args = {**BASE_VALIDATED_ARGS, "structured_config_dir": str(structured_dir), "fabric_documentation": False}

    # verbosity=3 makes the base class configure the AVD logger at DEBUG, routing WARNING to display.warning
    shared_display = MagicMock(verbosity=3)

    with (
        patch(f"{MODULE_PATH}.HAS_PYAVD", new=True),
        patch("ansible.plugins.action.ActionBase.run", return_value={}),
        patch.object(module, "validate_argument_spec", return_value=(MagicMock(), validated_args)),
        patch(f"{MODULE_PATH}.get_eos_designs_facts_path", return_value=facts_path),
        patch(f"{MODULE_PATH}.EosDesignsFacts"),
        patch(f"{MODULE_PATH}.get_fabric_documentation", return_value=_empty_output()),
        patch(f"{LOG_HANDLERS_PATH}.Display", return_value=shared_display),
        patch(f"{LOG_CONFIG_PATH}.Display", return_value=shared_display),
    ):
        result = module.run(task_vars={"fabric_name": FABRIC_NAME, "inventory_hostname": "spine1"})

    expected_message = "Could not find structured config files for 'leaf1'. The documentation may be incomplete."
    warning_messages = [call.args[0] for call in shared_display.warning.call_args_list]
    assert warning_messages == [expected_message]
    assert result.get("failed") is not True


def test_main_marks_changed_when_p2p_links_csv_changes(action_module: Callable[..., ActionModule], tmp_path: Path) -> None:
    """Cover changed aggregation for p2p link CSV output."""
    module = action_module(ActionModule)
    module.result["changed"] = False
    p2p_links_csv_file = tmp_path / "p2p-links.csv"
    output = _empty_output()
    output.p2p_links_csv = "node,peer\nleaf1,spine1\n"
    written_files: dict[str, str] = {}

    def mock_write_file(content: str, filename: str, file_mode: str) -> bool:
        assert file_mode == "0o664"
        written_files[filename] = content
        return True

    with (
        patch.object(
            module,
            "_validate_args",
            return_value={
                **BASE_VALIDATED_ARGS,
                "p2p_links_csv": True,
                "p2p_links_csv_file": str(p2p_links_csv_file),
                "mode": "0o664",
            },
        ),
        patch.object(module, "load_facts", return_value={}),
        patch.object(module, "read_structured_configs", return_value={}),
        patch(f"{MODULE_PATH}.get_fabric_documentation", return_value=output),
        patch(f"{MODULE_PATH}.write_file", side_effect=mock_write_file),
    ):
        module.main(task_vars={"fabric_name": FABRIC_NAME})

    assert written_files == {str(p2p_links_csv_file): "node,peer\nleaf1,spine1\n"}
    assert module.result["changed"] is True


def test_main_writes_containerlab_topology_with_ordered_name_and_prefix(action_module: Callable[..., ActionModule], tmp_path: Path) -> None:
    """Cover the cLab-only topology key ordering: name and prefix must be emitted first."""
    module = action_module(ActionModule)
    module.result["changed"] = False
    topology_file = tmp_path / "fabric.clab.yml"
    output = _empty_output()
    output.digital_twin = ContainerlabDigitalTwin(
        name="DC1",
        prefix="",
        mgmt=ContainerlabMgmt(network="clab-mgmt", ipv4_subnet="172.16.1.0/24"),
        topology=ContainerlabTopology(
            defaults=ContainerlabDefaults(kind="arista_ceos"),
            kinds={"arista_ceos": ContainerlabKind(enforce_startup_config=True, image="ceos:latest")},
            nodes={"leaf1": ContainerlabNode(mgmt_ipv4="172.16.1.101")},
            links=(),
        ),
        interface_mapping={
            "ManagementIntf": {"eth0": "Management1"},
            "EthernetIntf": {"eth1": "Ethernet1"},
        },
    )
    written_files: dict[str, str] = {}

    def mock_write_file(content: str, filename: str, file_mode: str) -> bool:
        assert file_mode == "0o664"
        written_files[filename] = content
        return True

    with (
        patch.object(
            module,
            "_validate_args",
            return_value={
                **BASE_VALIDATED_ARGS,
                "digital_twin": True,
                "digital_twin_file": str(topology_file),
                "mode": "0o664",
            },
        ),
        patch.object(module, "load_facts", return_value={}),
        patch.object(module, "read_structured_configs", return_value={}),
        patch(f"{MODULE_PATH}.get_fabric_documentation", return_value=output),
        patch(f"{MODULE_PATH}.write_file", side_effect=mock_write_file),
    ):
        module.main(task_vars={"fabric_name": FABRIC_NAME, "digital_twin": {"environment": "containerlab"}})

    assert written_files[str(topology_file)].splitlines()[:3] == ["---", "name: DC1", "prefix: ''"]
    assert json.loads(written_files[str(tmp_path / "interface_mapping.json")]) == {
        "ManagementIntf": {"eth0": "Management1"},
        "EthernetIntf": {"eth1": "Ethernet1"},
    }


def test_main_writes_containerlab_topology_without_interface_mapping(action_module: Callable[..., ActionModule], tmp_path: Path) -> None:
    """Cover cLab topology rendering when no interface mapping sidecar is present."""
    module = action_module(ActionModule)
    module.result["changed"] = False
    topology_file = tmp_path / "fabric.clab.yml"
    output = _empty_output()
    output.digital_twin = ContainerlabDigitalTwin(
        name="DC1",
        prefix="",
        mgmt=ContainerlabMgmt(network="clab-mgmt", ipv4_subnet="172.16.1.0/24"),
        topology=ContainerlabTopology(
            defaults=ContainerlabDefaults(kind="arista_ceos"),
            kinds={"arista_ceos": ContainerlabKind(enforce_startup_config=True, image="ceos:latest")},
            nodes={"leaf1": ContainerlabNode(mgmt_ipv4="172.16.1.101")},
            links=(),
        ),
        interface_mapping=None,
    )
    written_files: dict[str, str] = {}

    def mock_write_file(content: str, filename: str, file_mode: str) -> bool:
        assert file_mode == "0o664"
        written_files[filename] = content
        return True

    with (
        patch.object(
            module,
            "_validate_args",
            return_value={
                **BASE_VALIDATED_ARGS,
                "digital_twin": True,
                "digital_twin_file": str(topology_file),
                "mode": "0o664",
            },
        ),
        patch.object(module, "load_facts", return_value={}),
        patch.object(module, "read_structured_configs", return_value={}),
        patch(f"{MODULE_PATH}.get_fabric_documentation", return_value=output),
        patch(f"{MODULE_PATH}.write_file", side_effect=mock_write_file),
    ):
        module.main(task_vars={"fabric_name": FABRIC_NAME, "digital_twin": {"environment": "containerlab"}})

    assert list(written_files) == [str(topology_file)]
    assert written_files[str(topology_file)].splitlines()[:3] == ["---", "name: DC1", "prefix: ''"]


def test_main_writes_act_topology_without_containerlab_post_processing(action_module: Callable[..., ActionModule], tmp_path: Path) -> None:
    """Cover the generic Digital Twin serialization path for non-cLab topologies."""
    module = action_module(ActionModule)
    module.result["changed"] = False
    topology_file = tmp_path / "fabric.yml"
    output = _empty_output()
    output.digital_twin = ACTDigitalTwin(
        nodes=(
            {
                "leaf1": ActNodeSettings(
                    node_type="veos",
                    ip_addr="192.0.2.1",
                    version="4.33.1.1F",
                    serial_number=None,
                    system_mac_address=None,
                    ztp=None,
                    internet_access=None,
                    ports=None,
                    instance_type=None,
                )
            },
        ),
    )
    written_files: dict[str, str] = {}

    def mock_write_file(content: str, filename: str, file_mode: str) -> bool:
        assert file_mode == "0o664"
        written_files[filename] = content
        return True

    with (
        patch.object(
            module,
            "_validate_args",
            return_value={
                **BASE_VALIDATED_ARGS,
                "digital_twin": True,
                "digital_twin_file": str(topology_file),
                "mode": "0o664",
            },
        ),
        patch.object(module, "load_facts", return_value={}),
        patch.object(module, "read_structured_configs", return_value={}),
        patch(f"{MODULE_PATH}.get_fabric_documentation", return_value=output),
        patch(f"{MODULE_PATH}.write_file", side_effect=mock_write_file),
        patch.object(module, "load_act_custom_configuration", return_value=None),
    ):
        module.main(task_vars={"fabric_name": FABRIC_NAME, "inventory_hostname": "leaf1", "digital_twin": {"environment": "act"}})

    assert list(written_files) == [str(topology_file)]
    assert written_files[str(topology_file)].splitlines()[:2] == ["---", "nodes:"]


@pytest.mark.parametrize(
    ("custom_settings", "expected_settings"),
    [
        pytest.param(
            None,
            None,
            id="clear-native-settings",
        ),
        pytest.param(
            {},
            {"native_option": True, "nested": {"keep": "native", "override": "native"}, "values": ["native-second", "native-first"]},
            id="empty-custom-settings",
        ),
        pytest.param(
            {"native_option": False, "nested": {"override": "custom", "extra": ["second", "first"]}},
            {
                "native_option": False,
                "nested": {"keep": "native", "override": "custom", "extra": ["second", "first"]},
                "values": ["native-second", "native-first"],
            },
            id="merge-extra-settings-and-override-with-false",
        ),
        pytest.param(
            {"values": ["custom-second", "custom-first"]},
            {
                "native_option": True,
                "nested": {"keep": "native", "override": "native"},
                "values": ["native-second", "native-first", "custom-second", "custom-first"],
            },
            id="append-custom-list-in-input-order",
        ),
        pytest.param(
            {
                "native_option": None,
                "nested": {"keep": "", "override": None, "empty_mapping": {}},
                "values": [None, "", {}, [], False, 0, "custom"],
                "empty_branch": {"nested": [None, "", {}, []]},
            },
            {
                "values": ["native-second", "native-first", False, 0, "custom"],
            },
            id="clear-native-values-before-stripping-empties",
        ),
    ],
)
def test_main_merges_custom_settings_after_normalizing_native_dataclasses(
    action_module: Callable[..., ActionModule], tmp_path: Path, custom_settings: dict | None, expected_settings: dict | None
) -> None:
    """Native settings can have a fixed dataclass shape while custom settings remain extensible dictionaries."""

    @dataclass(frozen=True)
    class SampleSettings:
        native_option: bool = True
        nested: dict = field(default_factory=lambda: {"keep": "native", "override": "native"})
        values: tuple[str, ...] = ("native-second", "native-first")

    @dataclass(frozen=True)
    class SampleACTDigitalTwin(ACTDigitalTwin):
        settings: SampleSettings = field(default_factory=SampleSettings, kw_only=True)

    module = action_module(ActionModule)
    output = _empty_output()
    output.digital_twin = SampleACTDigitalTwin(nodes=())
    original_topology = deepcopy(output.digital_twin)
    original_custom_settings = deepcopy(custom_settings)
    with (
        patch.object(
            module,
            "_validate_args",
            return_value={**BASE_VALIDATED_ARGS, "digital_twin": True, "digital_twin_file": str(tmp_path / "topology.yml"), "mode": "0o664"},
        ),
        patch.object(module, "load_facts", return_value={"leaf1": {}}),
        patch.object(module, "read_structured_configs", return_value={}),
        patch.object(module, "load_act_custom_configuration", return_value={"settings": custom_settings}),
        patch(f"{MODULE_PATH}.get_fabric_documentation", return_value=output),
        patch(f"{MODULE_PATH}.write_file", return_value=True) as write_file_mock,
    ):
        module.main(
            task_vars={"fabric_name": FABRIC_NAME, "inventory_hostname": "leaf1", "digital_twin_act_custom_configuration": {"settings": custom_settings}}
        )

    write_file_mock.assert_called_once()
    expected = {"settings": expected_settings} if expected_settings is not None else {}
    assert yaml.safe_load(write_file_mock.call_args.kwargs["content"]) == expected
    assert output.digital_twin == original_topology
    assert custom_settings == original_custom_settings


@pytest.mark.parametrize(
    "task_hostvars",
    [
        pytest.param({}, id="no-task-digital-twin"),
        pytest.param(
            {"digital_twin": {"fabric": {}, "use_default_interfaces_of_digital_twin_platform": True}},
            id="task-host-overrides-digital-twin",
        ),
        pytest.param(
            {"digital_twin_act_custom_configuration": {"veos": {"username": "unvalidated-user"}}},
            id="task-configuration-differs-from-validated",
        ),
    ],
)
def test_main_merges_custom_configuration_from_validated_task_host_inputs(
    action_module: Callable[..., ActionModule], tmp_path: Path, task_hostvars: dict
) -> None:
    """Use the task host's validated configuration even when another host appears first in the facts."""
    module = action_module(ActionModule)
    module._loader._vault.secrets = []
    _templated_path, validated_path = get_tmp_paths(str(tmp_path))
    custom_configuration = {
        "veos": {"username": "custom-user", "password": "custom-password", "internet_access": False},
        "tools_server": {"username": "tools-user", "password": "tools-password", "extra": {"values": ["second", "first"]}},
        "nodes": {
            "veos": [{"name": "leaf1", "version": "custom-version", "extra_setting": {"enabled": False, "count": 0, "empty_list": []}}],
            "tools_server": [{"name": "tools1", "ip_addr": "192.0.2.10/32", "extra_setting": {"nested_key": "custom-value"}}],
        },
        "links": [{"connection": ["leaf1:Ethernet2", "tools1:eth2"], "extra_setting": {"enabled": False, "count": 0, "empty_mapping": {}}}],
    }
    (validated_path / "leaf1.json").write_text(
        json.dumps({"digital_twin_act_custom_configuration": {"veos": {"username": "other-user", "password": "other-password"}}}), encoding="utf-8"
    )
    (validated_path / "leaf2.json").write_text(json.dumps({"digital_twin_act_custom_configuration": custom_configuration}), encoding="utf-8")
    output = _empty_output()
    native_credentials = {"username": "native-user", "password": "native-password"}
    output.digital_twin = ACTDigitalTwin(
        nodes=(
            {
                "leaf1": ActNodeSettings(
                    node_type="veos",
                    ip_addr="192.0.2.1/32",
                    version="native-version",
                    serial_number=None,
                    system_mac_address=None,
                    ztp=None,
                    internet_access=None,
                    ports=None,
                )
            },
        ),
        veos=ActNodeTypeSettings(**native_credentials),
        links=(ActLinkSettings(connection=("leaf1:Ethernet1", "tools1:eth1")),),
    )
    original_topology = deepcopy(output.digital_twin)
    with (
        patch.object(
            module,
            "_validate_args",
            return_value={
                **BASE_VALIDATED_ARGS,
                "tmp_dir": str(tmp_path),
                "digital_twin": True,
                "digital_twin_file": str(tmp_path / "topology.yml"),
                "mode": "0o664",
            },
        ),
        patch.object(module, "load_facts", return_value={"leaf1": {}, "leaf2": {}}),
        patch.object(module, "read_structured_configs", return_value={}),
        patch(f"{MODULE_PATH}.get_fabric_documentation", return_value=output),
        patch(f"{MODULE_PATH}.write_file", return_value=True) as write_file_mock,
    ):
        module.main(task_vars={"fabric_name": FABRIC_NAME, "inventory_hostname": "leaf2", **task_hostvars})

    write_file_mock.assert_called_once()
    topology = yaml.safe_load(write_file_mock.call_args.kwargs["content"])
    assert topology == {
        "nodes": [
            {"leaf1": {"node_type": "veos", "ip_addr": "192.0.2.1/32", "version": "custom-version", "extra_setting": {"enabled": False, "count": 0}}},
            {"tools1": {"node_type": "tools-server", "ip_addr": "192.0.2.10/32", "extra_setting": {"nested_key": "custom-value"}}},
        ],
        "veos": {"username": "custom-user", "password": "custom-password", "internet_access": False},
        "tools-server": {"username": "tools-user", "password": "tools-password", "extra": {"values": ["second", "first"]}},
        "links": [
            {"connection": ["leaf1:Ethernet1", "tools1:eth1"]},
            {"connection": ["leaf1:Ethernet2", "tools1:eth2"], "extra_setting": {"enabled": False, "count": 0}},
        ],
    }
    assert list(topology) == ["nodes", "tools-server", "veos", "links"]
    assert output.digital_twin == original_topology


@pytest.mark.parametrize("validated_inputs", [{}, {"digital_twin": {"environment": "act"}}, {"digital_twin_act_custom_configuration": {}}])
def test_main_preserves_native_topology_when_task_host_has_no_custom_configuration(
    action_module: Callable[..., ActionModule], tmp_path: Path, validated_inputs: dict
) -> None:
    """Configuration on another host or in raw task variables must not replace the task host's validated inputs."""
    module = action_module(ActionModule)
    module._loader._vault.secrets = []
    _templated_path, validated_path = get_tmp_paths(str(tmp_path))
    (validated_path / "leaf1.json").write_text(
        json.dumps({"digital_twin_act_custom_configuration": {"veos": {"username": "other-user", "password": "other-password"}}}), encoding="utf-8"
    )
    (validated_path / "leaf2.json").write_text(json.dumps(validated_inputs), encoding="utf-8")
    output = _empty_output()
    native_credentials = {"username": "native-user", "password": "native-password"}
    output.digital_twin = ACTDigitalTwin(nodes=(), veos=ActNodeTypeSettings(**native_credentials))
    with (
        patch.object(
            module,
            "_validate_args",
            return_value={
                **BASE_VALIDATED_ARGS,
                "tmp_dir": str(tmp_path),
                "digital_twin": True,
                "digital_twin_file": str(tmp_path / "topology.yml"),
                "mode": "0o664",
            },
        ),
        patch.object(module, "load_facts", return_value={"leaf1": {}, "leaf2": {}}),
        patch.object(module, "read_structured_configs", return_value={}),
        patch(f"{MODULE_PATH}.get_fabric_documentation", return_value=output),
        patch(f"{MODULE_PATH}.write_file", return_value=True) as write_file_mock,
    ):
        module.main(
            task_vars={
                "fabric_name": FABRIC_NAME,
                "inventory_hostname": "leaf2",
                "digital_twin_act_custom_configuration": {"veos": {"username": "other-user", "password": "other-password"}},
            }
        )

    write_file_mock.assert_called_once()
    assert yaml.safe_load(write_file_mock.call_args.kwargs["content"]) == {"veos": native_credentials}


def test_load_act_custom_configuration_preserves_undeclared_settings(action_module: Callable[..., ActionModule], tmp_path: Path) -> None:
    """Read settings directly from validated JSON to preserve keys outside the generated models."""
    module = action_module(ActionModule)
    module.tmp_dir = str(tmp_path)
    module._loader._vault.secrets = []
    _templated_path, validated_path = get_tmp_paths(str(tmp_path))
    custom_configuration = {"settings": {"extra_setting": {"enabled": False, "count": 0, "values": ["second", "first"]}}}
    (validated_path / "leaf1.json").write_text(json.dumps({"digital_twin_act_custom_configuration": custom_configuration}), encoding="utf-8")

    assert module.load_act_custom_configuration("leaf1") == custom_configuration


def test_main_reports_missing_validated_inputs_for_act_overrides(action_module: Callable[..., ActionModule], tmp_path: Path) -> None:
    """Explicit ACT overrides require validated data instead of falling back to raw task variables."""
    module = action_module(ActionModule)
    _templated_path, validated_path = get_tmp_paths(str(tmp_path))
    (validated_path / "leaf1.json").write_text(json.dumps({"digital_twin": {"fabric": {}}}), encoding="utf-8")
    output = _empty_output()
    output.digital_twin = ACTDigitalTwin(nodes=())
    with (
        patch.object(module, "_validate_args", return_value={**BASE_VALIDATED_ARGS, "tmp_dir": str(tmp_path), "digital_twin": True}),
        patch.object(module, "load_facts", return_value={"leaf1": {}}),
        patch.object(module, "read_structured_configs", return_value={}),
        patch(f"{MODULE_PATH}.get_fabric_documentation", return_value=output),
        pytest.raises(FileNotFoundError, match=r"Missing validated inputs for host 'leaf2'.*arista\.avd\.validate_inputs"),
    ):
        module.main(
            task_vars={
                "fabric_name": FABRIC_NAME,
                "inventory_hostname": "leaf2",
                "digital_twin_act_custom_configuration": {"settings": {"legacy_eos_versioning": False}},
            }
        )


@pytest.mark.parametrize(
    ("custom_configuration", "custom_configuration_provided"),
    [
        (None, False),
        ({}, True),
        ({"settings": {"empty": None}}, True),
        ({"veos": {"username": "native-user"}}, True),
        ({"veos": {"password": "custom-password"}}, True),
        ({"settings": {"legacy_eos_versioning": False}}, True),
        ({"nodes": {"veos": [{"name": "leaf1"}]}}, True),
        ({"links": [{"connection": ["leaf1:Ethernet1", "leaf2:Ethernet1"]}]}, True),
    ],
)
def test_main_merges_and_validates_act_topology_when_custom_configuration_is_provided(
    action_module: Callable[..., ActionModule], tmp_path: Path, custom_configuration: dict | None, custom_configuration_provided: bool
) -> None:
    """Merge and validate supplied configuration, while missing configuration only needs native cleanup."""
    module = action_module(ActionModule)
    output = _empty_output()
    native_credentials = {"username": "native-user", "password": "native-password"}
    output.digital_twin = ACTDigitalTwin(nodes=(), veos=ActNodeTypeSettings(**native_credentials))
    with (
        patch.object(
            module,
            "_validate_args",
            return_value={**BASE_VALIDATED_ARGS, "digital_twin": True, "digital_twin_file": str(tmp_path / "topology.yml"), "mode": "0o664"},
        ),
        patch.object(module, "load_facts", return_value={}),
        patch.object(module, "read_structured_configs", return_value={}),
        patch.object(module, "load_act_custom_configuration", return_value=custom_configuration),
        patch(f"{MODULE_PATH}.get_fabric_documentation", return_value=output),
        patch(f"{MODULE_PATH}.merge_act_custom_configuration", return_value={"veos": native_credentials}) as merge_custom_configuration_mock,
        patch(f"{MODULE_PATH}.validate_act_topology") as validate_topology_mock,
        patch(f"{MODULE_PATH}.write_file", return_value=True) as write_file_mock,
    ):
        module.main(task_vars={"fabric_name": FABRIC_NAME, "inventory_hostname": "leaf1"})

    write_file_mock.assert_called_once()
    if custom_configuration_provided:
        merge_custom_configuration_mock.assert_called_once()
        validate_topology_mock.assert_called_once_with(yaml.safe_load(write_file_mock.call_args.kwargs["content"]))
    else:
        merge_custom_configuration_mock.assert_not_called()
        validate_topology_mock.assert_not_called()
        assert yaml.safe_load(write_file_mock.call_args.kwargs["content"]) == {"veos": native_credentials}


@pytest.mark.parametrize(
    ("custom_configuration", "field", "native_credentials"),
    [
        ({"tools_server": {"password": "password"}}, "username", None),
        ({"nodes": {"tools_server": [{"name": "tools1"}]}}, "ip_addr", None),
        ({"links": [{"description": "missing connection"}]}, "connection", None),
        ({"veos": {"password": None}}, "password", {"username": "native-user", "password": "native-password"}),
    ],
)
def test_main_rejects_incomplete_act_configuration_before_writing(
    action_module: Callable[..., ActionModule], tmp_path: Path, custom_configuration: dict, field: str, native_credentials: dict[str, str] | None
) -> None:
    """Validation errors prevent an incomplete topology from being written."""
    module = action_module(ActionModule)
    output = _empty_output()
    output.digital_twin = ACTDigitalTwin(nodes=(), veos=ActNodeTypeSettings(**native_credentials) if native_credentials else None)
    with (
        patch.object(
            module,
            "_validate_args",
            return_value={**BASE_VALIDATED_ARGS, "digital_twin": True, "digital_twin_file": str(tmp_path / "topology.yml"), "mode": "0o664"},
        ),
        patch.object(module, "load_facts", return_value={}),
        patch.object(module, "read_structured_configs", return_value={}),
        patch.object(module, "load_act_custom_configuration", return_value=custom_configuration),
        patch(f"{MODULE_PATH}.get_fabric_documentation", return_value=output),
        patch(f"{MODULE_PATH}.write_file") as write_file_mock,
        pytest.raises(AristaAvdInvalidInputsError, match=rf"(?s)Invalid ACT topology.*{field}"),
    ):
        module.main(task_vars={"fabric_name": FABRIC_NAME, "inventory_hostname": "leaf1"})

    write_file_mock.assert_not_called()


# ---------------------------------------------------------------------------
# Exceptions: user-visible failure messages.
# ---------------------------------------------------------------------------


def test_load_facts_raises_with_path_and_upstream_task_when_file_missing(action_module: Callable[..., ActionModule], tmp_path: Path) -> None:
    """The error message names the missing path and points the user at the upstream eos_designs_facts task."""
    module = action_module(ActionModule)
    module.tmp_dir = str(tmp_path)
    missing_path = tmp_path / "eos_designs_facts.json"

    with (
        patch(f"{MODULE_PATH}.get_eos_designs_facts_path", return_value=missing_path),
        pytest.raises(
            FileNotFoundError,
            match=r"Missing AVD eos_designs facts to generate documentation .*Ensure the 'arista.avd.eos_designs_facts' task ran successfully.",
        ),
    ):
        module.load_facts()


def test_run_wraps_exceptions_as_action_fail(action_module: Callable[..., ActionModule], tmp_path: Path) -> None:
    """Test that any exception during execution is wrapped with the 'Error during plugin ... execution:' prefix and chained."""
    module = action_module(ActionModule, ansible_name="arista.avd.eos_designs_documentation")
    facts_path = tmp_path / "eos_designs_facts.json"
    facts_path.write_text(json.dumps({"spine1": {}}), encoding="UTF-8")
    validated_args = {**BASE_VALIDATED_ARGS, "structured_config_dir": str(tmp_path)}
    original_error = RuntimeError("pyavd exploded")
    shared_display = MagicMock(verbosity=0)

    with (
        patch(f"{MODULE_PATH}.HAS_PYAVD", new=True),
        patch("ansible.plugins.action.ActionBase.run", return_value={}),
        patch.object(module, "validate_argument_spec", return_value=(MagicMock(), validated_args)),
        patch(f"{MODULE_PATH}.get_eos_designs_facts_path", return_value=facts_path),
        patch(f"{MODULE_PATH}.EosDesignsFacts"),
        patch(f"{MODULE_PATH}.get_fabric_documentation", side_effect=original_error),
        patch(f"{LOG_HANDLERS_PATH}.Display", return_value=shared_display),
        patch(f"{LOG_CONFIG_PATH}.Display", return_value=shared_display),
        pytest.raises(AnsibleActionFail, match=r"Error during plugin 'arista.avd.eos_designs_documentation' execution: pyavd exploded") as exc_info,
    ):
        module.run(task_vars={"fabric_name": FABRIC_NAME, "inventory_hostname": "spine1"})

    assert exc_info.value.__cause__ is original_error


def test_run_raises_when_pyavd_not_installed(action_module: Callable[..., ActionModule]) -> None:
    """Test that AnsibleActionFail is raised immediately when pyavd is missing."""
    module = action_module(ActionModule, ansible_name="arista.avd.eos_designs_documentation")
    shared_display = MagicMock(verbosity=0)

    with (
        patch(f"{MODULE_PATH}.HAS_PYAVD", new=False),
        patch("ansible.plugins.action.ActionBase.run", return_value={}),
        patch(f"{LOG_HANDLERS_PATH}.Display", return_value=shared_display),
        patch(f"{LOG_CONFIG_PATH}.Display", return_value=shared_display),
        pytest.raises(AnsibleActionFail, match=r"The 'arista.avd.eos_designs_documentation' plugin requires the 'pyavd' Python library. Got import error."),
    ):
        module.run(task_vars={"fabric_name": FABRIC_NAME, "inventory_hostname": "spine1"})
