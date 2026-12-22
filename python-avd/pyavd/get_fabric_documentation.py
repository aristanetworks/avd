# Copyright (c) 2024-2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
from __future__ import annotations

from ipaddress import ip_network
from re import findall as re_findall
from typing import TYPE_CHECKING, cast

from pyavd._eos_designs.digital_twin import act_node_type_supports_feature
from pyavd._utils.get import get
from pyavd._utils.get_ip_from_ip_prefix import get_ip_from_ip_prefix
from pyavd.api.fabric_documentation import (
    ACTDigitalTwin,
    ActLinkSettings,
    ActNodeSettings,
    ActNodeTypeSettings,
    ActSettings,
    ContainerlabDefaults,
    ContainerlabDigitalTwin,
    ContainerlabKind,
    ContainerlabLinkSettings,
    ContainerlabMgmt,
    ContainerlabNode,
    ContainerlabTopology,
    FabricDocumentation,
)

if TYPE_CHECKING:
    from ._eos_designs.eos_designs_facts.schema import EosDesignsFacts
    from ._eos_designs.fabric_documentation_facts import FabricDocumentationFacts
    from .api.schemas import EOSConfig


def get_fabric_documentation(
    avd_facts: dict[str, EosDesignsFacts],
    structured_configs: dict[str, dict] | dict[str, EOSConfig],
    fabric_name: str,
    fabric_documentation: bool = True,
    include_connected_endpoints: bool = False,
    topology_csv: bool = False,
    p2p_links_csv: bool = False,
    toc: bool = True,
    digital_twin: bool = False,
) -> FabricDocumentation:
    """
    Build and return the AVD fabric documentation.

    The returned object will contain the content of the requested documentation areas:
    - Fabric documentation as Markdown, optionally including connected endpoints.
    - Topology CSV containing the physical interface connections for every device.
    - P2P links CSV containing the Routed point-to-point links.

    Args:
        avd_facts: Dictionary of avd_facts as returned from `pyavd.get_avd_facts`.
        structured_configs:
            Dictionary of structured configurations for all devices, keyed by hostname.
            The structured configuration can either be given as a dictionary or as an EOSConfig instance and they must all be of the same type.
        fabric_name: Name of the fabric. Only used for the main heading in the Markdown documentation.
        fabric_documentation: Returns fabric documentation when set to True.
        include_connected_endpoints: Includes connected endpoints in the fabric documentation when set to True.
        topology_csv: Returns topology CSV when set to True.
        p2p_links_csv: Returns P2P links CSV when set to True.
        toc: Skip TOC when set to False.
        digital_twin: PREVIEW: Returns Digital Twin topology when set to True.

    Returns:
        FabricDocumentation object containing the requested documentation areas.
    """
    from ._eos_designs.fabric_documentation_facts import FabricDocumentationFacts  # noqa: PLC0415
    from .api.schemas import EOSConfig  # noqa: PLC0415
    from .constants import EOS_DESIGNS_JINJA2_PRECOMPILED_TEMPLATE_PATH  # noqa: PLC0415
    from .j2filters import add_md_toc  # noqa: PLC0415
    from .templater import Templar  # noqa: PLC0415

    # TODO: Fix FabricDocumentationFacts to take EOSConfig instances directly and reverse this logic.
    for hostname, structured_config in structured_configs.items():
        if isinstance(structured_config, EOSConfig):
            structured_configs[hostname] = structured_config._as_dict()  # pyright: ignore[reportArgumentType]
        else:
            # We expect all entries to be of the same type.
            break

    structured_configs = cast("dict[str, dict]", structured_configs)

    fabric_documentation_facts = FabricDocumentationFacts(avd_facts, structured_configs, fabric_name, include_connected_endpoints, toc)
    result = FabricDocumentation()
    doc_templar = Templar(precompiled_templates_path=EOS_DESIGNS_JINJA2_PRECOMPILED_TEMPLATE_PATH)
    if fabric_documentation:
        fabric_documentation_facts_dict = fabric_documentation_facts.render()
        result.fabric_documentation = doc_templar.render_template_from_file("fabric_documentation.j2", fabric_documentation_facts_dict)
        if include_connected_endpoints:
            result.fabric_documentation += "\n" + doc_templar.render_template_from_file("connected_endpoints_documentation.j2", fabric_documentation_facts_dict)
        if toc:
            result.fabric_documentation = add_md_toc(result.fabric_documentation, skip_lines=3)

    if topology_csv:
        result.topology_csv = _get_topology_csv(fabric_documentation_facts)
    if p2p_links_csv:
        result.p2p_links_csv = _get_p2p_links_csv(fabric_documentation_facts)
    if digital_twin:
        result.digital_twin = _get_digital_twin(fabric_documentation_facts)

    return result


def _get_topology_csv(fabric_documentation_facts: FabricDocumentationFacts) -> str:
    from csv import writer  # noqa: PLC0415
    from io import StringIO  # noqa: PLC0415

    csv_content = StringIO()
    csv_writer = writer(csv_content, lineterminator="\n")
    csv_writer.writerow(
        ("Node Type", "Node", "Serial Number", "Node Interface", "Peer Type", "Peer Node", "Peer Serial Number", "Peer Interface", "Node Interface Enabled")
    )
    csv_writer.writerows(fabric_documentation_facts.get_physical_links())
    csv_content.seek(0)
    return csv_content.read()


def _get_p2p_links_csv(fabric_documentation_facts: FabricDocumentationFacts) -> str:
    from csv import writer  # noqa: PLC0415
    from io import StringIO  # noqa: PLC0415

    csv_content = StringIO()
    csv_writer = writer(csv_content, lineterminator="\n")
    csv_writer.writerow(
        (
            "Type",
            "Node",
            "Serial Number",
            "Node Interface",
            "Leaf IP Address",
            "Peer Type",
            "Peer Node",
            "Peer Serial Number",
            "Peer Interface",
            "Peer IP Address",
        )
    )
    csv_writer.writerows(
        (
            topology_link["type"],
            topology_link["node"],
            topology_link["serial_number"],
            topology_link["node_interface"],
            topology_link["node_ip_address"],
            topology_link["peer_type"],
            topology_link["peer"],
            topology_link["peer_serial_number"],
            topology_link["peer_interface"],
            topology_link["peer_ip_address"],
        )
        for topology_link in fabric_documentation_facts.topology_links
        if topology_link["routed"]
    )
    csv_content.seek(0)
    return csv_content.read()


def _get_digital_twin(fabric_documentation_facts: FabricDocumentationFacts) -> ACTDigitalTwin | ContainerlabDigitalTwin | None:
    digital_twin_env = next(
        (
            environment
            for device_structurude_config in fabric_documentation_facts.structured_configs.values()
            if (environment := get(device_structurude_config, "metadata.digital_twin.environment")) is not None
        ),
        None,
    )
    match digital_twin_env:
        case "act":
            return _get_digital_twin_act(fabric_documentation_facts)
        case "containerlab":
            return _get_digital_twin_containerlab(fabric_documentation_facts)
        case _:
            return None


def _is_p2p_link(topology_link: dict) -> bool:
    # Skip connections where at least one of the contributing sources is not a non-empty string
    return bool(
        isinstance(topology_link["node"], str)
        and topology_link["node"]
        and isinstance(topology_link["node_interface"], str)
        and topology_link["node_interface"]
        and "." not in topology_link["node_interface"]
        and isinstance(topology_link["peer"], str)
        and topology_link["peer"]
        and isinstance(topology_link["peer_interface"], str)
        and topology_link["peer_interface"]
        and "." not in topology_link["peer_interface"]
    )


def _get_digital_twin_containerlab(fabric_documentation_facts: FabricDocumentationFacts) -> ContainerlabDigitalTwin:
    """
    Build and return the Containerlab topology data.

    The returned object contains the minimal information required to render
    Containerlab nodes with management addresses under `topology.nodes` and
    inter-switch links under `topology.links`.
    """
    from pyavd._errors import AristaAvdInvalidInputsError  # noqa: PLC0415

    sorted_avd_facts = sorted(fabric_documentation_facts.avd_facts.items())

    unsupported_devices = [device for device, facts in sorted_avd_facts if not facts.mgmt_ip or facts.mgmt_ip == "dhcp"]
    if unsupported_devices:
        msg = (
            "Containerlab Digital Twin is unsupported for nodes without a static management IPv4 address. "
            f"Found unsupported management IPv4 address settings: {', '.join(unsupported_devices)}."
        )
        raise AristaAvdInvalidInputsError(msg)

    mgmt_ips = [(device, cast("str", facts.mgmt_ip)) for device, facts in sorted_avd_facts]
    nodes = {}
    for device, mgmt_ip in mgmt_ips:
        metadata = get(fabric_documentation_facts.structured_configs.get(device, {}), "metadata", default={})
        identity = {
            "SERIALNUMBER": metadata.get("serial_number"),
            "SYSTEMMACADDR": metadata.get("system_mac_address"),
        }
        for key, value in identity.items():
            if value is not None and ("\r" in value or "\n" in value):
                msg = f"Containerlab Digital Twin '{key}' for node '{device}' must not contain carriage returns or newlines."
                raise AristaAvdInvalidInputsError(msg)
        ceos_config = "".join(f"{key}={value}\n" for key, value in identity.items() if value is not None) or None
        nodes[device] = ContainerlabNode(
            mgmt_ipv4=get_ip_from_ip_prefix(mgmt_ip),
            binds=(f"sn/{device}.txt:/mnt/flash/ceos-config:ro",) if ceos_config else None,
            ceos_config=ceos_config,
        )

    links = [
        ContainerlabLinkSettings(
            endpoints=(
                f"{topology_link['node']}:{topology_link['node_interface'].replace('Ethernet', 'eth').replace('/', '_')}",
                f"{topology_link['peer']}:{topology_link['peer_interface'].replace('Ethernet', 'eth').replace('/', '_')}",
            )
        )
        for topology_link in fabric_documentation_facts.topology_links
        if _is_p2p_link(topology_link)
    ]
    ethernet_interface_mapping = {
        endpoint_interface: endpoint_interface.replace("eth", "Ethernet", 1).replace("_", "/")
        for link in links
        for endpoint in link.endpoints
        for endpoint_interface in [endpoint.rsplit(":", maxsplit=1)[1]]
    }
    default_kind = "arista_ceos"

    # Find the Containerlab management network and raise an error if nodes are not in the same subnet.
    unique_mgmt_networks = {ip_network(mgmt_ip, strict=False) for _, mgmt_ip in mgmt_ips}

    if len(unique_mgmt_networks) > 1:
        mgmt_networks = ", ".join(f"{network}" for network in unique_mgmt_networks)
        msg = f"Containerlab Digital Twin requires all node management IPv4 addresses to belong to the same subnet. Found multiple subnets: {mgmt_networks}."
        raise AristaAvdInvalidInputsError(msg)

    return ContainerlabDigitalTwin(
        name=f"{fabric_documentation_facts.fabric_name}",
        prefix="",
        mgmt=ContainerlabMgmt(network="custom_mgmt", ipv4_subnet=str(next(iter(unique_mgmt_networks)))),
        topology=ContainerlabTopology(
            defaults=ContainerlabDefaults(kind=default_kind),
            kinds={
                default_kind: ContainerlabKind(
                    enforce_startup_config=True,
                    image="arista/ceos:latest",
                    binds=("interface_mapping.json:/mnt/flash/EosIntfMapping.json:ro",),
                )
            },
            nodes=nodes,
            links=tuple(links),
        ),
        interface_mapping={
            "ManagementIntf": {"eth0": "Management1"},
            "EthernetIntf": dict(sorted(ethernet_interface_mapping.items())),
        },
    )


def _get_digital_twin_act(fabric_documentation_facts: FabricDocumentationFacts) -> ACTDigitalTwin:
    """
    Build and return the ACT topology data.

    The returned object will contain information required to render ACT topology file:
    - ACT global node definitions.
    - ACT individual node definitions.
    - ACT node links.

    Args:
        fabric_documentation_facts: FabricDocumentationFacts object holding facts used for generating Fabric Documentation.

    Returns:
        ACTDigitalTwin object containing information to render ACT topology file.
    """
    # Identify common username for fabric nodes
    # Value is enforced as a non-empty string during the generation of the metadata part of the structured_config
    digital_twin_fabric_username: str = next(
        (
            get(device_structured_config, "metadata.digital_twin.username")
            for device_structured_config in fabric_documentation_facts.structured_configs.values()
        ),
    )

    # Identify common password for fabric nodes
    # Value is enforced as a non-empty string during the generation of the metadata part of the structured_config
    digital_twin_fabric_password: str = next(
        (
            get(device_structured_config, "metadata.digital_twin.password")
            for device_structured_config in fabric_documentation_facts.structured_configs.values()
        ),
    )
    act_legacy_eos_versioning = next(
        (
            get(device_structured_config, "metadata.digital_twin.act_legacy_eos_versioning")
            for device_structured_config in fabric_documentation_facts.structured_configs.values()
        ),
    )
    digital_twin_settings = ActSettings(legacy_eos_versioning=act_legacy_eos_versioning) if act_legacy_eos_versioning is not None else None

    digital_twin_node_types: dict[str, ActNodeTypeSettings | None] = {
        "cloudeos": None,
        "cvp": None,
        "generic": None,
        "third-party": None,
        "tools-server": None,
        "veos": None,
    }
    digital_twin_devices: list[dict[str, ActNodeSettings]] = []
    device_list: list[str] = list(fabric_documentation_facts.avd_facts)
    for device in sorted(device_list):
        if (
            digital_twin_node_type := get(fabric_documentation_facts.structured_configs, f"{device}..metadata..digital_twin..node_type", separator="..")
        ) in digital_twin_node_types and not digital_twin_node_types[digital_twin_node_type]:
            digital_twin_node_types[digital_twin_node_type] = ActNodeTypeSettings(username=digital_twin_fabric_username, password=digital_twin_fabric_password)

        digital_twin_devices.append(
            {
                device: ActNodeSettings(
                    # node_type and version are enforced as non-empty strings during the generation of the metadata part of the structured_config
                    # ip_addr may be None for cloudeos/veos node types
                    node_type=digital_twin_node_type,
                    ip_addr=get(fabric_documentation_facts.structured_configs, f"{device}..metadata..digital_twin..ip_addr", separator=".."),
                    version=get(fabric_documentation_facts.structured_configs, f"{device}..metadata..digital_twin..version", separator=".."),
                    instance_type=get(fabric_documentation_facts.structured_configs, f"{device}..metadata..digital_twin..act_instance_type", separator="..")
                    if act_node_type_supports_feature(digital_twin_node_type, "instance_type")
                    else None,
                    serial_number=get(fabric_documentation_facts.structured_configs, f"{device}..metadata..serial_number", separator="..")
                    if act_node_type_supports_feature(digital_twin_node_type, "serial_number")
                    else None,
                    system_mac_address=get(fabric_documentation_facts.structured_configs, f"{device}..metadata..system_mac_address", separator="..")
                    if act_node_type_supports_feature(digital_twin_node_type, "system_mac_address")
                    else None,
                    ztp=get(fabric_documentation_facts.structured_configs, f"{device}..metadata..digital_twin..ztp", separator="..")
                    if act_node_type_supports_feature(digital_twin_node_type, "ztp")
                    else None,
                    internet_access=get(fabric_documentation_facts.structured_configs, f"{device}..metadata..digital_twin..internet_access", separator="..")
                    if act_node_type_supports_feature(digital_twin_node_type, "internet_access")
                    else None,
                    # Render Ethernet ports for veos node type devices (excluding subinterfaces).
                    # ports are not derived from gated metadata therefore node type check is enforced here
                    ports=tuple(
                        sorted(
                            (
                                ethernet_interface["name"]
                                for ethernet_interface in get(
                                    fabric_documentation_facts.structured_configs, f"{device}..ethernet_interfaces", [], separator=".."
                                )
                                if "." not in ethernet_interface["name"]
                            ),
                            # Extract digits from the interface names and use them to sort interfaces using the natural order
                            # Can not use natural_sort utility here directly due to the triggered CI deps import failure
                            # TODO: Make natural_sort importable without breaking CI
                            key=lambda interface_name: list(map(int, re_findall(r"\d+", interface_name))),
                        )
                    )
                    or None
                    if act_node_type_supports_feature(digital_twin_node_type, "ports")
                    else None,
                )
            }
        )

    return ACTDigitalTwin(
        settings=digital_twin_settings,
        nodes=tuple(digital_twin_devices),
        links=tuple(
            ActLinkSettings(
                connection=(f"{topology_link['node']}:{topology_link['node_interface']}", f"{topology_link['peer']}:{topology_link['peer_interface']}")
            )
            for topology_link in fabric_documentation_facts.topology_links
            if _is_p2p_link(topology_link)
        ),
        cloudeos=digital_twin_node_types["cloudeos"],
        cvp=digital_twin_node_types["cvp"],
        generic=digital_twin_node_types["generic"],
        third_party=digital_twin_node_types["third-party"],
        tools_server=digital_twin_node_types["tools-server"],
        veos=digital_twin_node_types["veos"],
    )
