# Copyright (c) 2023-2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.

from pathlib import Path

import pytest
from yaml import CSafeLoader, load

from pyavd import get_fabric_documentation
from pyavd._eos_designs.eos_designs_facts.schema import EosDesignsFacts
from pyavd._errors import AristaAvdInvalidInputsError
from pyavd.api.fabric_documentation import ACTDigitalTwin, ContainerlabDigitalTwin, FabricDocumentation


def test_containerlab_startup_config_references() -> None:
    """Check cross-file references in the E2E artifacts without rebuilding the scenario."""
    artifact_dir = Path(__file__).parents[4] / "ansible_collections/arista/avd/extensions/molecule/digital_twin_containerlab/digital_twin"
    topology_file = artifact_dir / "DIGITAL_TWIN_CONTAINERLAB-topology.clab.yml"
    topology = load(topology_file.read_text(), Loader=CSafeLoader)
    for node_name, node in topology["topology"]["nodes"].items():
        startup_config = node["startup-config"]
        assert (artifact_dir / startup_config).is_file(), f"Node '{node_name}' in {topology_file} references missing startup config '{startup_config}'"
        assert node["binds"] == [f"sn/{node_name}.txt:/mnt/flash/ceos-config:ro"]
        identity_file = artifact_dir / "sn" / f"{node_name}.txt"
        if node_name == "digital-twin-hardware-identity-containerlab-tests-l2leaf":
            assert identity_file.read_text() == "SERIALNUMBER=DTCONTAINERLAB03\nSYSTEMMACADDR=02:1c:73:01:00:03\n"
        else:
            assert identity_file.read_text() == f"SERIALNUMBER=DT-{node_name.upper()}\n"


def test_get_fabric_documentation_with_no_connected_endpoints(monkeypatch: pytest.MonkeyPatch) -> None:
    """Test connected endpoints documentation empty state."""

    class FabricDocumentationFacts:
        def __init__(self, *args: object, **kwargs: object) -> None:
            pass

        def render(self) -> dict[str, object]:
            return {
                "fabric_name": "EMPTY_FABRIC",
                "toc": False,
                "fabric_switches": [],
                "topology_links": [],
                "uplink_ipv4_networks": [],
                "loopback_ipv4_networks": [],
                "vtep_loopback_ipv4_networks": [],
                "has_isis": False,
                "all_connected_endpoints": {},
                "all_connected_endpoints_keys": [],
                "all_port_profiles": [],
            }

    monkeypatch.setattr("pyavd._eos_designs.fabric_documentation_facts.FabricDocumentationFacts", FabricDocumentationFacts)

    fabric_documentation_obj = get_fabric_documentation(
        avd_facts={},
        structured_configs={},
        fabric_name="EMPTY_FABRIC",
        include_connected_endpoints=True,
        toc=False,
    )

    assert "## Connected Endpoints\n\nNo connected endpoint configured!" in fabric_documentation_obj.fabric_documentation


@pytest.mark.parametrize("digital_twin_enabled", [True, False])
def test_get_fabric_documentation_containerlab(digital_twin_enabled: bool) -> None:
    """Test Containerlab environment selection and the Digital Twin enable flag."""
    fabric_documentation_obj = get_fabric_documentation(
        avd_facts={"leaf1": EosDesignsFacts._from_dict({"mgmt_ip": "192.0.2.1/24"})},
        structured_configs={"leaf1": {"metadata": {"digital_twin": {"environment": "containerlab"}}}},
        fabric_name="CONTAINERLAB_FABRIC",
        fabric_documentation=False,
        digital_twin=digital_twin_enabled,
    )

    assert isinstance(fabric_documentation_obj, FabricDocumentation)
    if digital_twin_enabled:
        assert isinstance(fabric_documentation_obj.digital_twin, ContainerlabDigitalTwin)
        assert fabric_documentation_obj.digital_twin.name == "CONTAINERLAB_FABRIC"
        assert fabric_documentation_obj.digital_twin.prefix == ""
        assert fabric_documentation_obj.digital_twin.mgmt.ipv4_subnet == "192.0.2.0/24"
    else:
        assert fabric_documentation_obj.digital_twin is None


@pytest.mark.parametrize(("field", "record"), [("serial_number", "SERIALNUMBER"), ("system_mac_address", "SYSTEMMACADDR")])
@pytest.mark.parametrize("line_break", ["\r", "\n", "\r\n"])
def test_get_fabric_documentation_containerlab_rejects_multiline_identity(field: str, record: str, line_break: str) -> None:
    """Reject identity values that could create extra records in ceos-config."""
    with pytest.raises(
        AristaAvdInvalidInputsError,
        match=f"Containerlab Digital Twin '{record}' for node 'leaf1' must not contain carriage returns or newlines.",
    ):
        get_fabric_documentation(
            avd_facts={"leaf1": EosDesignsFacts._from_dict({"mgmt_ip": "192.0.2.1/24"})},
            structured_configs={
                "leaf1": {"metadata": {"digital_twin": {"environment": "containerlab"}, field: f"DT{line_break}SYSTEMMACADDR=02:1c:73:00:00:01"}}
            },
            fabric_name="CONTAINERLAB_FABRIC",
            fabric_documentation=False,
            digital_twin=True,
        )


def test_get_digital_twin_returns_none_for_unsupported_environment() -> None:
    """Test fallback behavior through the public documentation API."""
    output = get_fabric_documentation(
        avd_facts={},
        structured_configs={"leaf1": {"metadata": {"digital_twin": {"environment": "unsupported"}}}},
        fabric_name="UNSUPPORTED_FABRIC",
        fabric_documentation=False,
        digital_twin=True,
    )

    assert output.digital_twin is None


def test_get_fabric_documentation_act_gates_optional_node_settings() -> None:
    """Test defensive ACT node-type capability gating through the public documentation API."""
    digital_twin_metadata = {
        "environment": "act",
        "ip_addr": "192.0.2.1/24",
        "version": "4.33.1.1F",
        "username": "cvpadmin",
        "password": "cvp123!",
        "ztp": True,
        "internet_access": True,
    }
    structured_configs = {
        "third-party-tests": {
            "metadata": {
                "serial_number": "THIRD-PARTY-SERIAL",
                "system_mac_address": "02:1c:73:00:00:01",
                "digital_twin": {**digital_twin_metadata, "node_type": "third-party"},
            }
        },
        "veos-tests": {
            "metadata": {
                "serial_number": "VEOS-SERIAL",
                "system_mac_address": "02:1c:73:00:00:02",
                "digital_twin": {**digital_twin_metadata, "node_type": "veos"},
            }
        },
    }
    output = get_fabric_documentation(
        avd_facts={hostname: EosDesignsFacts._from_dict({"mgmt_ip": "192.0.2.1/24"}) for hostname in structured_configs},
        structured_configs=structured_configs,
        fabric_name="ACT_FABRIC",
        fabric_documentation=False,
        digital_twin=True,
    )

    assert isinstance(output.digital_twin, ACTDigitalTwin)
    third_party_node = output.digital_twin.nodes[0]["third-party-tests"]
    assert third_party_node.serial_number is None
    assert third_party_node.system_mac_address is None
    assert third_party_node.ztp is None
    assert third_party_node.internet_access is None

    veos_node = output.digital_twin.nodes[1]["veos-tests"]
    assert veos_node.serial_number == "VEOS-SERIAL"
    assert veos_node.system_mac_address == "02:1c:73:00:00:02"
    assert veos_node.ztp is True
    assert veos_node.internet_access is True
