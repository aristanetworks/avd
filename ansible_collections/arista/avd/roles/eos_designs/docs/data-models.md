---
# This title is used for search results
title: AVD Design data models (eos_designs)
---
<!--
  ~ Copyright (c) 2023-2026 Arista Networks, Inc.
  ~ Use of this source code is governed by the Apache License 2.0
  ~ that can be found in the LICENSE file.
  -->

# AVD Design data models (eos_designs)

AVD Design data models provide opinionated yet flexible network-wide data models expressing the intent of your network design and configuration. AVD Design data models are transformed by the Arista AVD framework to generate configuration, documentation and tests. You can extend or override Arista AVD's behaviour by leveraging "structured config" or [custom structured configuration](../../eos_designs/docs/how-to/custom-structured-configuration.md) with data models described in [EOS Config](../../eos_cli_config_gen/docs/data-models.md).

For Ansible users this document describes the supported input variables for the role `arista.avd.eos_designs`.

Since several data models have changed between AVD versions 5.x and 6.x, it is recommended to study the [Porting Guide for AVD 6.x.x](../../../../../../docs/porting-guides/6.x.x.md) for existing deployments.

The data models are documented below in tables and YAML.

!!! note
    All AVD Design data models are validated by a schema. If additional custom keys are desired, a key starting with an underscore `_`, will be ignored.

!!! warning
    Available features and variables may vary by platforms, refer to documentation on arista.com for specifics.

!!! warning
    All the keys marked as PREVIEW or children of a key marked as PREVIEW are subject to change and are not supported.

## Supported designs

Arista AVD supports multiple network design types such as L3LS-EVPN with 3-stage, 5-stage, L2LS, MPLS, AutoVPN and CV Pathfinder. The sections below highlight some of these topologies, but you can extend Arista AVD to support your own topology by using [`node_type_keys`](#node-type-customization) to create your own node type.

### 3-stage clos topology support (Leaf & Spine)

- Arista AVD supports various deployments with layer 3 leaf and spine (3-stage Clos) and optionally, with dedicated overlay controllers.
- 3 stage Clos fabric can be represented as spines, L3 leafs and L2 leafs, and also referred to as a "POD".

See the following examples:

- [AVD example for a single data center using L3LS](../../../examples/single-dc-l3ls/README.md).
- [AVD example for a dual data center using L3LS](../../../examples/dual-dc-l3ls/README.md).

### 5-stage clos topology support (Super Spine)

- Arista AVD supports larger deployments with super-spines (5-stage Clos) and optionally, with dedicated overlay controllers.
- 5 stage Clos fabric can be represented as multiple leaf-spine structures (called PODs - Point of Delivery) interconnected by super-spines.
- The logic to deploy every leaf-spine POD fabric remains unchanged.
- Super-spines can be deployed as a single plane (typically chassis switches) or multiple planes.

### Layer 2 Leaf Spine

- Arista AVD supports various deployments with layer 2 leaf and spine. For example, routing may terminate at the spine level or an external L3 device.
- The Clos fabric can be represented as L3 spines, spines, and leafs.

See the following examples:

- [Example for L2LS Fabric](../../../examples/l2ls-fabric/README.md).
- [Example for Campus Fabric](../../../examples/campus-fabric/README.md).

### MPLS

Arista AVD supports any arbitrary physical mesh topology by combining and interconnecting different node types with the `core_interfaces` settings.

The following underlay routing protocols are supported:

- ISIS-SR (default)
- ISIS + LDP
- ISIS-SR + LDP
- OSPF + LDP

The following overlay routing protocols are supported:

- IBGP (default)

Any node group of 2 or more rr-routers will form a Route Reflector cluster.

The MPLS design supports most fabric topology variables already supported by l3ls-evpn, barring the exceptions outlined below:

- Connectivity is defined with the [`core_interfaces`](#core-interfaces-settings) settings instead of [Node type uplink](#node-type-uplink-management) settings.
- No MLAG support.
- No VXLAN support.
- EVPN overlay settings are set with `mpls_overlay_role` and `mpls_route_reflectors` instead of `evpn_role` and `evpn_route_servers`.
- No Inband Management support.

See the following example:

- [AVD example for a MPLS-VPN based WAN Network](../../../examples/isis-ldp-ipvpn/README.md).

### WAN - AutoVPN and CV Pathfinder

Arista AVD supports AutoVPN and CV Pathfinder deployments with the node types `wan_rr` and `wan_router`.
The default underlay routing protocol is set to none but eBGP is supported as well.

The following overlay routing protocols are supported:

- IBGP (default)

For more information please read the [WAN how-to guide](./how-to/wan.md).

## Fabric topology hierarchy

<div style="text-align:center">
  <img src="../../../../../../docs/_media/5-stage-topology.gif" alt="5 stage topology"/>
</div>

As per the diagram above, the topology hierarchy is the following:

- fabric_name
  - dc_name
    - pod_name

You **must** define the `fabric_name` variable and it **must** match the Ansible inventory group name covering all devices in scope of the fabric.

--8<--
schemas/avd_design/docs/tables/fabric-topology.md
--8<--

## Fabric IP Addressing

--8<--
schemas/avd_design/docs/tables/fabric-ip-addressing.md
--8<--

## PREVIEW - Fabric Numbering

Fabric Numbering controls how various numbers are derived across the fabric.

--8<--
schemas/avd_design/docs/tables/fabric-numbering.md
--8<--

### Node ID Algorithm

IDs will be automatically assigned according to the configured algorithm.

- `static` will use the statically set IDs under node setting.
- `pool_manager` will activate the pool manager for ID pools.
  Any statically set ID under node settings will be reserved in the pool if possible.
  Otherwise an error will be raised.

!!! note
    It is strongly encouraged to use the same Node ID algorithm for all devices in the fabric.
    Using different algorithms for groups of devices may lead to duplicates or inconsistent allocations.

    The pool manager will not change IDs if they are already set under the node settings,
    so it is possible to enable the pool manager on an existing inventory without changes.

#### Details on `pool_manager` for Node IDs

When using `pool_manager` for node IDs the pools are dynamically built and matched on the following device variables:

- `fabric_name`
- `dc_name`
- `pod_name`
- `type`
- `rack`

Each pool will assign the first available ID starting from 1. Any statically set ID under node settings will be reserved in the pool if possible, otherwise an error will be raised.

It is important to make sure the *combination* of the variables above is unique for each intended pool of devices.

!!! warning
    This means changing any of these fields may renumber the node IDs and, in turn, lead to the renumbering of IP addresses, etc.

Stale entries will be reclaimed from each pool automatically after every run.
A stale entry is an entry that was not accessed during the run.

!!! note
    Since stale entries are only reclaimed *after* every run, it is not possible to reuse an ID when removing and adding a new device
    as part of the same execution of AVD.

    To reuse a freed ID, first remove the old device and run AVD. Then add the new device and rerun AVD.

The pool manager stores data in a YAML file per fabric. The default path is `<root_dir>/intended/data/<fabric_name>-ids.yml`

!!! tip
    It is possible to override the automatic assignments by editing the data files manually.
    Just make sure to have a backup or use source control like Git and rerun AVD after changing the file.

## Node Type Variables

The following tables provide information on the default node types that are pre-defined in AVD.

To customize or create new node types, please refer to [node type customization](#node-type-customization) section.

--8<--
ansible_collections/arista/avd/roles/eos_designs/docs/node-type-variables.md
--8<--

## Node type customization

AVD provides the capability to customize your node types, supporting a variety of designs.

!!! note
    The default values will be overridden if this key is defined.
    If you need to change all the existing `node_type_keys`, it is recommended to copy the defaults and modify them.
    If you need to add custom `node_type_keys`, create them under `custom_node_type_keys`; if named identically to default `node_type_keys` entries, custom entries will replace the equivalent default entry.

??? example "Default value for design `l3ls-evpn`"

    ```yaml
    node_type_keys:

      - key: spine
        type: spine
        default_evpn_role: server
        default_ptp_priority1: 20
        cv_tags_topology_type: spine

      - key: l3leaf
        type: l3leaf
        connected_endpoints: true
        default_evpn_role: client
        mlag_support: true
        network_services:
          l2: true
          l3: true
        vtep: true
        default_ptp_priority1: 30
        cv_tags_topology_type: leaf

      - key: l2leaf
        type: l2leaf
        connected_endpoints: true
        mlag_support: true
        network_services:
          l2: true
        underlay_router: false
        uplink_type: port-channel
        cv_tags_topology_type: leaf

      - key: l3spine
        type: l3spine
        connected_endpoints: true
        mlag_support: true
        network_services:
          l2: true
          l3: true
        default_overlay_routing_protocol: none
        default_underlay_routing_protocol: none

      - key: l2spine
        type: spine
        connected_endpoints: true
        mlag_support: true
        network_services:
          l2: true
        underlay_router: false
        uplink_type: port-channel

      - key: super_spine
        type: super-spine
        cv_tags_topology_type: core

      - key: overlay_controller
        type: overlay-controller
        default_evpn_role: server
        cv_tags_topology_type: spine

      - key: wan_router
        type: wan_router
        default_evpn_role: client
        default_wan_role: client
        default_underlay_routing_protocol: none
        default_overlay_routing_protocol: ibgp
        default_flow_tracker_type: hardware
        vtep: true
        network_services:
          l3: true

      - key: wan_rr
        type: wan_rr
        default_evpn_role: server
        default_wan_role: server
        default_underlay_routing_protocol: none
        default_overlay_routing_protocol: ibgp
        default_flow_tracker_type: hardware
        vtep: true
        network_services:
          l3: true

      - key: p
        type: p
        mpls_lsr: true
        default_mpls_overlay_role: none
        default_overlay_routing_protocol: ibgp
        default_underlay_routing_protocol: isis-sr

      - key: pe
        type: pe
        mpls_lsr: true
        connected_endpoints: true
        default_mpls_overlay_role: client
        default_evpn_role: client
        network_services:
          l1: true
          l2: true
          l3: true
        default_overlay_routing_protocol: ibgp
        default_underlay_routing_protocol: isis-sr
        default_overlay_address_families:
        - vpn-ipv4
        default_evpn_encapsulation: mpls

      - key: rr
        type: rr
        mpls_lsr: true
        default_mpls_overlay_role: server
        default_evpn_role: server
        default_overlay_routing_protocol: ibgp
        default_underlay_routing_protocol: isis-sr
        default_overlay_address_families:
          - vpn-ipv4
        default_evpn_encapsulation: mpls
    ```

??? example "Default value for design `l2ls`"

    ```yaml
    node_type_keys:

      - key: l3spine
        type: l3spine
        connected_endpoints: true
        mlag_support: true
        network_services:
          l2: true
          l3: true
        default_overlay_routing_protocol: none
        default_underlay_routing_protocol: none

      - key: spine
        type: spine
        connected_endpoints: true
        mlag_support: true
        network_services:
          l2: true
        underlay_router: false
        uplink_type: port-channel

      - key: leaf
        type: leaf
        connected_endpoints: true
        mlag_support: true
        network_services:
          l2: true
        underlay_router: false
        uplink_type: port-channel
    ```

??? example "Default value for design `mpls`"

    ```yaml
    node_type_keys:

      - key: p
        type: p
        mpls_lsr: true
        default_mpls_overlay_role: none
        default_overlay_routing_protocol: ibgp
        default_underlay_routing_protocol: isis-sr

      - key: pe
        type: pe
        mpls_lsr: true
        connected_endpoints: true
        default_mpls_overlay_role: client
        default_evpn_role: client
        network_services:
          l1: true
          l2: true
          l3: true
        default_overlay_routing_protocol: ibgp
        default_underlay_routing_protocol: isis-sr
        default_overlay_address_families:
          - vpn-ipv4
        default_evpn_encapsulation: mpls

      - key: rr
        type: rr
        mpls_lsr: true
        default_mpls_overlay_role: server
        default_evpn_role: server
        default_overlay_routing_protocol: ibgp
        default_underlay_routing_protocol: isis-sr
        default_overlay_address_families:
          - vpn-ipv4
        default_evpn_encapsulation: mpls
    ```

--8<--
schemas/avd_design/docs/tables/node-type-keys.md
--8<--

### Context for ip_addressing templates

To help calculate the custom IP addressing, the following contextual variables are available to the custom templates:

router_id:

- `{{ switch_id }}`
- `{{ loopback_ipv4_pool }}`
- `{{ loopback_ipv4_offset }}`
- All group/hostvars

mlag_ip_primary & mlag_ip_secondary:

- `{{ mlag_primary_id }}`
- `{{ mlag_secondary_id }}`
- `{{ switch_data.combined.mlag_peer_address_family }}`
- `{{ switch_data.combined.mlag_peer_ipv4_pool }}`
- `{{ switch_data.combined.mlag_peer_ipv6_pool }}`
- All group/hostvars

mlag_l3_ip_primary & mlag_l3_ip_secondary:

- `{{ mlag_primary_id }}`
- `{{ mlag_secondary_id }}`
- `{{ switch_data.combined.mlag_peer_l3_ipv4_pool }}`
- All group/hostvars

mlag_ibgp_peering_ip_primary & mlag_ibgp_peering_ip_secondary:

- `{{ mlag_primary_id }}`
- `{{ mlag_secondary_id }}`
- `{{ vrf.mlag_ibgp_peering_ipv4_pool }}`
- All group/hostvars

p2p_uplinks_ip & p2p_uplinks_peer_ip:

- `{{ switch.uplink_ipv4_pool }}`
- `{{ switch.id }}`
- `{{ switch.max_uplink_switches }}`
- `{{ switch.max_parallel_uplinks }}`
- `{{ uplink_switch_index }}`
- All group/hostvars

vtep_ip_mlag:

- `{{ switch_vtep_loopback_ipv4_pool }}`
- `{{ mlag_primary_id }}`
- `{{ loopback_ipv4_offset }}`
- All group/hostvars

vtep_ip:

- `{{ switch_vtep_loopback_ipv4_pool }}`
- `{{ switch_id }}`
- `{{ loopback_ipv4_offset }}`
- All group/hostvars

### Context for interface_descriptions templates

To help format the custom interface descriptions, the following contextual variables are available to the custom templates:

underlay_ethernet_interfaces:

- `{{ interface }}`
- `{{ link_type }} (underlay_p2p, underlay_l2, l3_edge or core_interfaces)`
- `{{ peer }}`
- `{{ peer_interface }}`
- `{{ wan_carrier }}`
- `{{ wan_circuit_id }}`
- `{{ main_interface_wan_carrier }}`
- `{{ link.interface }}`
- `{{ link.peer }}`
- `{{ link.peer_interface }}`
- `{{ link.type }} (underlay_p2p, underlay_l2, l3_edge or core_interfaces)`
- `{{ link.wan_carrier }}`
- `{{ link.wan_circuit_id }}`
- `{{ link.main_interface_wan_carrier }}`
- All group/hostvars

Note: Variables like `link.*` are deprecated and will be removed in AVD 7.0.

underlay_port_channel_interfaces:

- `{{ interface }}`
- `{{ channel_description }}`
- `{{ channel_group_id }}`
- `{{ peer }}`
- `{{ peer_channel_group_id }}`
- `{{ peer_node_group }}`
- `{{ wan_carrier }}`
- `{{ wan_circuit_id }}` for `l3_port_channels` defined under the node config.
- `{{ main_interface_wan_carrier }}`
- `{{ link.interface }}`
- `{{ link.channel_description }}`
- `{{ link.channel_group_id }}`
- `{{ link.peer }}`
- `{{ link.peer_channel_group_id }}`
- `{{ link.peer_node_group }}`
- `{{ link.wan_circuit_id }}` for `l3_port_channels` defined under the node config.
- `{{ link.wan_carrier }}` for `l3_port_channels` defined under the node config.
- `{{ link.main_interface_wan_carrier }}` for `l3_port_channels` subintefaces defined under the node config.
- All group/hostvars

Note: Variables like `link.*` are deprecated and will be removed in AVD 7.0.

mlag_ethernet_interfaces:

- `{{ mlag_interface }}`
- `{{ mlag_peer }}`
- All group/hostvars

mlag_port_channel_interfaces:

- `{{ interface }}`
- `{{ mlag_interfaces }}` (list of strings)
- `{{ mlag_peer }}`
- `{{ mlag_port_channel_id }}`
- All group/hostvars

connected_endpoints_ethernet_interfaces:

- `{{ interface }}`
- `{{ peer }}`
- `{{ peer_interface }}`
- `{{ adapter_description }}`
- All group/hostvars

connected_endpoints_port_channel_interfaces:

- `{{ interface }}`
- `{{ peer }}`
- `{{ peer_interface }}`
- `{{ adapter_port_channel_id }}`
- `{{ adapter_port_channel_description }}`
- `{{ adapter_description }}`
- All group/hostvars

router_id_loopback_interfaces:

- `{{ interface }}`
- `{{ router_id_loopback_description }}`
- All group/hostvars

vtep_loopback_interface:

- `{{ interface }}`
- `{{ vtep_loopback_description }}`
- All group/hostvars

## Type setting

- The `type:` variable needs to be defined for each device in the fabric.
- This is leveraged to load the appropriate settings to generate the configuration.

!!! tip
    The node type setting can be automatically derived from a switch name by defining the patterns in the [`default_node_types`](#default-node-types-settings) data model.

??? example "Type setting example"

    ```yaml
    # Defined in SPINE.yml file
    # Can also be set directly in your inventory file under spine group
    type: spine

    # Defined in L3LEAFS.yml
    # Can also be set directly in your inventory file under l3leaf group
    type: l3leaf

    # Defined in L2LEAFS.yml
    # Can also be set directly in your inventory file under l2leaf group
    type: l2leaf

    # Defined in SUPER-SPINES.yml
    # Can also be set directly in your inventory file under super-spine group
    type: super-spine

    # Defined in ROUTE-SERVERS.yml
    # Can also be set directly in your inventory file under route-server group
    type: overlay-controller
    ```

--8<--
schemas/avd_design/docs/tables/type-setting.md
--8<--

## Default node types settings

Node types can be defined statically on each node or in each group of nodes.  By leveraging `default_node_types`, regular expressions can be used to determine the node type based
on the hostname.

--8<--
schemas/avd_design/docs/tables/default-node-types.md
--8<--

## Node type settings

Node type settings are defined under the `node_type_keys.key` i.e `spine:`, `l3leaf:`, `l2leaf:` to configure management, underlay, overlay functionality.

### Node type structure

All node types have the same structure based on `defaults`, `node_group`, `node_group.node`, `node` and all variables can be defined in any section and support inheritance like this:

Under `node_type_keys.key:`

```bash
defaults <- node_group <- node_group.node <- node
```

!!! tip
    Define common node settings under defaults. This reduces user input requirements, limiting errors.

--8<--
schemas/avd_design/docs/tables/node-type-structure.md
--8<--

### Node type common configuration

Define your nodes, id, management and common configuration elements.

!!! tip
    If a node is not deployed, leverage `is_deployed: false` to indicate the node as offline.

!!! info
    A static unique identifier (id) is assigned to each device. This is leveraged to derive the IP address assignment from each summary defined in the Fabric Underlay and Overlay Topology Variables.

--8<--
schemas/avd_design/docs/tables/node-type-common-configuration.md
--8<--

### Node type location

Define the physical location of a switch using `site`, `location`, `row`, `rack`, and `rack_unit` under its node configuration or as top-level variables.
Values in the resolved node configuration take precedence over top-level variables.
This includes values inherited from node groups, node type defaults, or device profiles.
Top-level variables provide defaults for any remaining unset fields and can be assigned through Ansible group or host variables.
These values are included under `metadata` in the structured configuration.

Set `site` to record an additional physical facility or building identity, such as `Vancouver Campus - Building A` or `Burnaby Operations Centre`.
The `site` value is independent of `dc_name`.

The location fields can be referenced in `snmp_settings.location_template` when `snmp_settings.location` is enabled.
Use a string for `rack_unit` to describe a single rack unit or a range, such as `"42-43"`.
The resolved `rack` is also used for CloudVision topology tags, SNMP location settings, and node ID pool templates that reference `rack`.

```yaml
site: "Burnaby Operations Centre"
location: "Network Room 1"

l3leaf:
  nodes:
    - name: "leaf1"
      rack: "A03"
      rack_unit: "42"
    - name: "leaf2"
      location: "Network Room 2"
      rack: "B01"
      rack_unit: "40"
```

Top-level location defaults:

--8<--
schemas/avd_design/docs/tables/device-location.md
--8<--

Node configuration overrides:

--8<--
schemas/avd_design/docs/tables/node-type-location.md
--8<--

### Node type inband management

--8<--
schemas/avd_design/docs/tables/node-type-inband-management-configuration.md
--8<--

### Node type uplink management

Connectivity is defined from the child's device perspective.
Source uplink interfaces and parent interfaces are defined on the child.

Set shared physical link properties with `uplink_metadata` on the child.
Use `uplink_interfaces_metadata` for overrides matched by the child's interface name.
Shared settings inherit field by field. Per-interface entries inherit by `name`, with more specific settings taking precedence.
Each interface inherits any remaining unset fields from `uplink_metadata`.
Matching uses the resolved interface names, including interfaces selected from platform defaults or CloudVision topology.
Entries for interfaces that are not resolved uplinks are ignored.
The properties are exposed under `ethernet_interfaces[].metadata` on both switches.
On the child, `transceiver` identifies the local transceiver and `peer_transceiver` identifies the parent's transceiver.
On the parent, these two values are swapped. The `media` and `cable_path` values are the same at both ends.
These properties apply to physical Ethernet interfaces, including port-channel members and parents of subinterfaces.

```yaml
l3leaf:
  defaults:
    uplink_metadata:
      transceiver: "Arista SFP-10G-SR"
      peer_transceiver: "Arista SFP-10G-SRL"
      media: "OM4"
    uplink_interfaces_metadata:
      - name: "Ethernet49"
        cable_path: "A"
      - name: "Ethernet50"
        cable_path: "B"
  nodes:
    - name: "leaf1"
      uplink_interfaces_metadata:
        - name: "Ethernet49"
          cable_path: "C"
```

!!! tip
    Leverage [`default_interfaces`](#default-interface-settings) data model to auto define uplink and downlink interfaces based on the node id.

--8<--
schemas/avd_design/docs/tables/node-type-uplink-configuration.md
--8<--

### Node type L2 and MLAG configuration

Configure shared `mlag_metadata` and per-interface `mlag_interfaces_metadata` on the MLAG node group or the MLAG primary node,
directly (`nodes[]` or `devices[]`) or through a device profile.
The primary node's resolved configuration, including inherited defaults, node-group settings, and device profiles, supplies metadata for both ends of each link.
Metadata configured on the MLAG secondary node is ignored.
Per-interface entries match the MLAG primary node's interface names.
Shared settings inherit field by field. Per-interface entries inherit by `name`, with more specific settings taking precedence.
Each interface inherits any remaining unset fields from `mlag_metadata`.
With CloudVision topology, each entry also applies to the secondary interface connected to the named primary interface.
Entries for interfaces that are not resolved MLAG interfaces on the primary node are ignored.
The properties are exposed under `ethernet_interfaces[].metadata` on the physical MLAG member interfaces.
In the inputs, `transceiver` identifies the MLAG primary node's transceiver and `peer_transceiver` identifies the MLAG secondary node's transceiver.
On the MLAG secondary node, these two values are swapped. The `media` and `cable_path` values are the same at both ends.

```yaml
l3leaf:
  node_groups:
    - group: "MLAG_PAIR"
      mlag_metadata:
        transceiver: "Arista SFP-10G-SR"
        peer_transceiver: "Arista SFP-10G-SRL"
        media: "OM4"
      mlag_interfaces_metadata:
        - name: "Ethernet3"
          cable_path: "A"
        - name: "Ethernet4"
          cable_path: "B"
      nodes:
        - name: "leaf1"
          mlag_interfaces: ["Ethernet3-4"]
        - name: "leaf2"
          mlag_interfaces: ["Ethernet7-8"]
```

!!! tip
    Alternate addressing schemes are available at [`fabric_ip_addressing`](#fabric-ip-addressing).

--8<--
schemas/avd_design/docs/tables/node-type-l2-mlag-configuration.md
--8<--

### Node type Loopback and VTEP configuration

--8<--
schemas/avd_design/docs/tables/node-type-loopback-vtep-configuration.md
--8<--

### Node type L3 interfaces configuration

--8<--
schemas/avd_design/docs/tables/node-type-l3-interfaces-configuration.md
--8<--

### Node type L3 port-channels configuration

--8<--
schemas/avd_design/docs/tables/node-type-l3-port-channels-configuration.md
--8<--

### Node type BGP configuration

--8<--
schemas/avd_design/docs/tables/node-type-bgp-configuration.md
--8<--

### Node type Multicast configuration

--8<--
schemas/avd_design/docs/tables/node-type-multicast.md
--8<--

### Node type network services configuration

--8<--
schemas/avd_design/docs/tables/node-type-evpn-services-configuration.md
--8<--

### Node type EVPN to MPLS IP-VPN gateway configuration

--8<--
schemas/avd_design/docs/tables/node-type-evpn-ipvpn-gateway-configuration.md
--8<--

### Node type EVPN multi-domain gateway configuration

--8<--
schemas/avd_design/docs/tables/node-type-evpn-multi-domain-gateway-configuration.md
--8<--

### Node type ISIS Configuration

--8<--
schemas/avd_design/docs/tables/node-type-isis-configuration.md
--8<--

### Node type MPLS configuration

--8<--
schemas/avd_design/docs/tables/node-type-mpls-configuration.md
--8<--

### Node type WAN configuration

--8<--
schemas/avd_design/docs/tables/node-type-wan-configuration.md
--8<--

### Node type PTP configuration

--8<--
schemas/avd_design/docs/tables/node-type-ptp-configuration.md
--8<--

## Default interface settings

- Set default uplink, downlink, and MLAG interfaces, which will be used if these interfaces are not defined on a device (either directly or through inheritance).
- These are defined based on the combination of node_type (e.g., l3leaf or spine) and a regex for matching the platform.
- A list of interfaces or interface ranges can be specified.
- Each list item supports range syntax that can be expanded into a list of interfaces. Interface range examples:
  - Ethernet49-52/1: Expands to [ Ethernet49/1, Ethernet50/1, Ethernet51/1, Ethernet52/1 ]
  - Ethernet1/31-34/1: Expands to [ Ethernet1/31/1, Ethernet1/32/1, Ethernet1/33/1, Ethernet1/34/1 ]
  - Ethernet49-50,53-54: Expands to [ Ethernet49, Ethernet50, Ethernet53, Ethernet54 ]
  - Ethernet1-2/1-4: Expands to [ Ethernet1/1, Ethernet1/2, Ethernet1/3, Ethernet1/4, Ethernet2/1, Ethernet2/2, Ethernet2/3, Ethernet2/4 ]
- `uplink_interfaces` and `mlag_interfaces` under `default_interfaces` are directly inherited by `uplink_interfaces` and `mlag_interfaces`.
- `downlink_interfaces` are referenced by the child switch (e.g., the leaf in a leaf/spine network). The child switch leverages an upstream switch's `default_downlink_interfaces` using the child switch ID.  This is then used to build `uplink_switch_interfaces` for that child.
  - In the case of `max_parallel_uplinks` > 1 the `default_downlink_interfaces` are mapped with consecutive downlinks per child ID.
  - Example for `max_parallel_uplinks: 2`, downlink interfaces will be mapped as `[ <downlink1 to leaf-id1>, <downlink2 to leaf-id1>, <downlink1 to leaf-id2>, <downlink2 to leaf-id2> ...]`
- Please note that no default interfaces are defined in AVD itself. You will need to create your own based on the example below.

??? example "Default interfaces example"

    ```yaml
    default_interfaces:
      - types: [ spine, l3leaf ]
        platforms: [ "7050[SC]X3", vEOS.*, default ]
        uplink_interfaces: [ Ethernet49-54/1 ]
        mlag_interfaces: [ Ethernet55-56/1 ]
        downlink_interfaces: [ Ethernet1-32/1 ]
    ```

--8<--
schemas/avd_design/docs/tables/default-interfaces.md
--8<--

## L3 edge and DCI settings

The `l3_edge` data model can be used to configure extra L3 P2P links anywhere in the fabric. It can be between two switches that are already part of the fabric inventory, or it can be towards another device, where only one end of the link is on a switch in the fabric.

The data model supports using IP pools, Subnet per link, specifying the IP addresses manually or using ipv6 with rfc5549. One of these options must be set.
For BGP peerings the AS number must be specified. If the AS number is different than the AS number configured for the node, the local-as will be replaced on this BGP peering (`neighbor <ip> local-as <as> no-prepend replace-as`).

Make sure to configure the variables in a group_vars file covering all devices mentioned in the data model.

--8<--
schemas/avd_design/docs/tables/l3-edge.md
--8<--

## Core interfaces settings

The `core_interfaces` data model can be used to configure L3 P2P links anywhere in the fabric. It can be between two switches that are already part of the fabric inventory, or it can be towards another device, where only one end of the link is on a switch in the fabric.

The data model supports using IP pools, Subnet per link or specifying the IP addresses manually.
For BGP peerings the AS number must be specified. If the AS number is different than the AS number configured for the node, the local-as will be replaced on this BGP peering (`neighbor <ip> local-as <as> no-prepend replace-as`).

Make sure to configure the variables in a group_vars file covering all devices mentioned in the data model.

--8<--
schemas/avd_design/docs/tables/core-interfaces.md
--8<--

## Setting a device as not deployed

You can provision configurations for an entire network topology while marking specific devices as undeployed by setting the host-level variable `is_deployed: false`.

This setting does not affect the configuration generation roles (`eos_designs`, `eos_cli_config_gen`), which will still build the complete intended configuration for all devices. However, behavior during deployment depends on the role used:

- The `eos_config_deploy_eapi` role will ignore this setting and attempt to push the configuration to every device.
- The `cv_deploy` role will respect this setting and skip any device marked as `is_deployed: false`, not attempting to configure it via CloudVision.

This practice can create validation challenges. Active, deployed devices will still have configurations for interfaces and BGP sessions pointing to the undeployed neighbor, causing test failures by the `anta_runner` role.

To maintain a clean operational state and ensure validation tests pass on the active devices, AVD enables the following variables by default:

- `shutdown_interfaces_towards_undeployed_peers: true`: On deployed devices, this will add a `shutdown` command to the interfaces connected to undeployed devices. This ensures the ANTA interface and LLDP tests will be skipped for those interfaces.
- `shutdown_bgp_towards_undeployed_peers: true`: On deployed devices, this will add a `shutdown` command to the BGP neighbor configuration towards undeployed devices. This ensures the ANTA BGP tests will be skipped for those neighbors.

!!! note
    `anta_runner` will also **automatically skip all tests** for devices that are themselves marked as `is_deployed: false`.

--8<--
schemas/avd_design/docs/tables/is-deployed.md
--8<--

## Fabric settings

The following underlay routing protocols are supported:

- EBGP (default for l3ls-evpn)
- OSPF.
- ISIS.
- ISIS-SR¹.
- ISIS-LDP¹.
- ISIS-SR-LDP¹.
- OSPF-LDP¹.
- none².

¹ Only supported with core_interfaces data model.<br />
² For use with design type "l2ls" or other designs where there is no requirement for a routing protocol for underlay and/or overlay on l3 devices.

??? note "Details on `enable_trunk_groups`"
    <a id="details-on-enable_trunk_groups"></a>
    Enabling the use of trunk groups will change the behavior of several components in AVD.

    Changes:

    - **Requires** Trunk Groups to be defined on all trunks towards connected endpoints
    - `MLAG` Trunk Group will be configured on all vlans on MLAG switches
    - Use Trunk Groups for uplinks to L2 switches instead of "switchport trunk allow vlan" lists.
      - On the parent switch a Trunk Group with the name of the L2 switch will be assigned on all vlans
        that are allowed towards the L2 switch.
      - The port-channel towards the L2 switch will be assigned to this trunk group only
      - Add `UPLINK` Trunk Group to all vlans on the L2 Switch and assign this to the uplink port-channel

    ![Figure: Enable Trunk Groups](../../../../../../docs/_media/enable_trunk_groups.png)

    While it is recommended for consistency to set `enable_trunk_groups` for all devices in the fabric,
    it can also be set in group_vars or host_vars since trunk-groups are only local to a switch.

    !!! warning
        Because of the nature of the EOS Trunk Group feature, enabling this is "all or nothing".
        *All* vlans and *all* trunks towards connected endpoints must be using trunk groups as well.
        If trunk groups are not assigned to a trunk, no vlans will be enabled on that trunk.

??? note "Details on `only_local_vlan_trunk_groups`"
    Enabling this feature will prevent unneeded trunk groups from being configured on vlans.

    Using the figure under [Details on `enable_trunk_groups`](#details-on-enable_trunk_groups) as basis
    enabling with feature would remove the unmatched trunk groups like this:

    ![Figure: Enable only_local_vlan_trunk_groups](../../../../../../docs/_media/only_local_vlan_trunk_groups.png)

--8<--
schemas/avd_design/docs/tables/fabric-settings.md
--8<--

## BFD settings

--8<--
schemas/avd_design/docs/tables/bfd-settings.md
--8<--

## BGP settings

--8<--
schemas/avd_design/docs/tables/bgp-settings.md
--8<--

## Catalogs

### BGP Peer Filters Catalog

--8<--
schemas/avd_design/docs/tables/bgp-peer-filters-catalog.md
--8<--

### IPv4 extended ACLs Catalog

--8<--
schemas/avd_design/docs/tables/ipv4-acls.md
--8<--

### IPv6 extended ACLs Catalog

--8<--
schemas/avd_design/docs/tables/ipv6-acls.md
--8<--

### IPv4 Standard ACLs Catalog

--8<--
schemas/avd_design/docs/tables/ipv4-standard-acls.md
--8<--

### IPv4 Prefix-List Catalog

--8<--
schemas/avd_design/docs/tables/ipv4-prefix-list-catalog.md
--8<--

### IPv6 Prefix-List Catalog

--8<--
schemas/avd_design/docs/tables/ipv6-prefix-list-catalog.md
--8<--

### MAC ACLs Catalog

--8<--
schemas/avd_design/docs/tables/mac-acls.md
--8<--

## OSPF settings

--8<--
schemas/avd_design/docs/tables/ospf-settings.md
--8<--

## ISIS settings

--8<--
schemas/avd_design/docs/tables/isis-settings.md
--8<--

## Overlay settings

The following overlay routing protocols are supported:

- EBGP (default for l3ls-evpn)
- IBGP (only with OSPF or ISIS variants in underlay)
- none¹
- HER (Head-End Replication)²
- CVX (CloudVision eXchange)

¹ For use with design type "l2ls" or other designs where there is no requirement for a routing protocol for underlay and/or overlay on l3 devices.<br />
² By setting `overlay_routing_protocol:HER`, Arista AVD will configure static VXLAN flood-lists instead of using a dynamic overlay protocol.

--8<--
schemas/avd_design/docs/tables/overlay-settings.md
--8<--

## EVPN settings

--8<--
schemas/avd_design/docs/tables/evpn-settings.md
--8<--

## Address locking settings

--8<--
schemas/avd_design/docs/tables/address-locking-settings.md
--8<--

## WAN Settings

### WAN generic settings

--8<--
schemas/avd_design/docs/tables/wan-settings.md
--8<--

### WAN hierarchy

!!! note

    This section is only relevant for CV Pathfinder and not for AutoVPN

--8<--
schemas/avd_design/docs/tables/wan-cv-pathfinder-regions.md
--8<--

### WAN path-groups and carriers

--8<--
schemas/avd_design/docs/tables/wan-path-groups-and-carriers.md
--8<--

### WAN route-servers

--8<--
schemas/avd_design/docs/tables/wan-route-servers.md
--8<--

### WAN Virtual topologies

WAN virtual topologies leverage Deep Packet Inspection Engine to match traffic.

--8<--
schemas/avd_design/docs/tables/wan-virtual-topologies.md
--8<--

#### Application Classification

--8<--
schemas/avd_design/docs/tables/application-classification.md
--8<--

#### Internet Exit policies

!!! note

    This section is only relevant for CV Pathfinder and not for AutoVPN

--8<--
schemas/avd_design/docs/tables/cv-pathfinder-internet-exit-policies.md
--8<--

##### Zscaler Internet Exit

!!! note

    This data model is intended to be autofilled using a lookup plugin.
    See the top level key description for more information.

--8<--
schemas/avd_design/docs/tables/zscaler-endpoints.md
--8<--

### WAN Zscaler Integration

--8<--
schemas/avd_design/docs/tables/wan-cv-pathfinder-zscaler-integration.md
--8<--

## Management settings

### AAA

--8<--
schemas/avd_design/docs/tables/aaa-settings.md
--8<--

AAA settings profiles can be selected from node type defaults, node groups, or nodes using `aaa_settings_profile`.
Profiles without a `parent_profile` inherit from global `aaa_settings`; child profiles inherit their parent, and the chain falls back to global settings.
Child profile values override matching values from their parent.
For TACACS and RADIUS, `vrfs` entries merge by name across global settings and the profile chain; a more specific entry overrides matching fields.
A defined `servers` list replaces the inherited list for that protocol, while an omitted list keeps the inherited servers.

```yaml
aaa_settings:
  authentication:
    login:
      default: group tacacs+ local

aaa_settings_profiles:
  - profile: common_aaa
    authorization:
      exec:
        default: group tacacs+ local

  - profile: restricted_aaa
    parent_profile: common_aaa
    authorization:
      exec:
        default: local

l3leaf:
  defaults:
    aaa_settings_profile: restricted_aaa
```

The effective `aaa_settings` after applying profiles are:

```yaml
aaa_settings:
  authentication:
    login:
      default: group tacacs+ local
    authorization:
      exec:
        default: local
```

!!! note

    Exercise caution when changing a password through profile inheritance. If global or parent
    settings define `aaa_settings.enable_password.password` and a profile sets
    `aaa_settings.enable_password.cleartext_password`, inheritance retains both values.
    `aaa_settings.enable_password.password` takes precedence over
    `aaa_settings.enable_password.cleartext_password`, so the generated configuration keeps using the
    old password and ignores the new cleartext password. For local users,
    `aaa_settings.local_users[name=<username>].sha512_password` takes precedence over
    `aaa_settings.local_users[name=<username>].cleartext_password` with the same result.

    To override both credentials, explicitly clear the inherited hashes in the selected profile:

    ```yaml
    aaa_settings:
      enable_password:
        password: "<sha512-hash>"
      local_users:
        - name: rotating-user
          sha512_password: "<sha512-hash>"

    aaa_settings_profiles:
      - profile: vaulted_passwords
        enable_password:
          password: null  # Overriding the value in base aaa_settings
          cleartext_password: "<enable-password-from-vault>"
        local_users:
          - name: rotating-user
            sha512_password: null  # Overriding the value in base aaa_settings
            cleartext_password: "<local-user-password-from-vault>"

    l3leaf:
      defaults:
        aaa_settings_profile: vaulted_passwords
    ```

--8<--
schemas/avd_design/docs/tables/aaa-settings-profiles.md
--8<--

### DNS

--8<--
schemas/avd_design/docs/tables/dns-settings.md
--8<--

It is possible to define DNS settings profiles and apply them from node type defaults, node groups, nodes, devices, or device profiles.

In this example, `leaf1` uses `leaf1_dns_profile`, which inherits from `common_dns_profile`. The common profile inherits the DNS server from the global `dns_settings`.

```yaml
fabric_name: FABRIC

dns_settings:
  servers:
    - ip_address: 192.0.2.53
      vrf: default
      priority: 1

dns_settings_profiles:
  - profile: common_dns_profile
    domain: example.com
    vrfs:
      - name: default
        source_interface: Loopback0

  - profile: leaf1_dns_profile
    parent_profile: common_dns_profile
    domain_list:
      - leaf1.example.com
    ip_hosts:
      - hostname: leaf1
        ipv4_addresses:
          - 192.0.2.10

l3leaf:
  defaults:
    dns_settings_profile: common_dns_profile
  nodes:
    - name: leaf1
      dns_settings_profile: leaf1_dns_profile
```

The DNS-related structured configuration generated for `leaf1` is:

```yaml
dns_domain: example.com
domain_list:
  - leaf1.example.com
ip_name_server:
  vrfs:
    - name: default
      servers:
        - ip_address: 192.0.2.53
          priority: 1
ip_domain_lookup:
  source_interfaces:
    - name: Loopback0
ip_hosts:
  - hostname: leaf1
    ipv4_addresses:
      - 192.0.2.10
```

--8<--
schemas/avd_design/docs/tables/dns-settings-profiles.md
--8<--

### Event handlers

--8<--
schemas/avd_design/docs/tables/event-handlers.md
--8<--

### Flow tracking

--8<--
schemas/avd_design/docs/tables/management-flow-tracking-settings.md
--8<--

### Logging

--8<--
schemas/avd_design/docs/tables/logging-settings.md
--8<--

### Management eAPI

--8<--
schemas/avd_design/docs/tables/management-eapi.md
--8<--

### Management interface

--8<--
schemas/avd_design/docs/tables/management-interface-settings.md
--8<--

### Time configuration

--8<--
schemas/avd_design/docs/tables/ntp-settings.md
--8<--

NTP settings profiles can be selected from node type defaults, node groups, or nodes using `ntp_settings_profile`.

In this example, `leaf1` uses `leaf1_ntp_profile`, which inherits the NTP server and VRF from `common_ntp_profile`. Both profiles inherit the global `authenticate` and `set_first_ntp_server_as_preferred` settings from `ntp_settings`.

```yaml
fabric_name: FABRIC
type: l2leaf

ntp_settings:
  authenticate: true
  set_first_ntp_server_as_preferred: false

ntp_settings_profiles:
  - profile: common_ntp_profile
    server_vrf: default
    trusted_keys: "1"
    servers:
      - name: 192.0.2.123
        iburst: true

  - profile: leaf1_ntp_profile
    parent_profile: common_ntp_profile
    authenticate_servers_only: true
    servers:
      - name: 192.0.2.124
        burst: true

l2leaf:
  defaults:
    ntp_settings_profile: common_ntp_profile
  nodes:
    - name: leaf1
      ntp_settings_profile: leaf1_ntp_profile
```

The NTP-related structured configuration generated for `leaf1` is:

```yaml
ntp:
  servers:
    - name: 192.0.2.124
      burst: true
    - name: 192.0.2.123
      iburst: true
  vrf: default
  authenticate: true
  authenticate_servers_only: true
  trusted_keys: "1"
```

--8<--
schemas/avd_design/docs/tables/ntp-settings-profiles.md
--8<--

### sFlow

--8<--
schemas/avd_design/docs/tables/management-sflow-settings.md
--8<--

### Source-interfaces

--8<--
schemas/avd_design/docs/tables/management-source-interfaces-settings.md
--8<--

### SNMP

--8<--
schemas/avd_design/docs/tables/management-snmp-settings.md
--8<--

### SSH

--8<--
schemas/avd_design/docs/tables/ssh-settings.md
--8<--

### ZTP

--8<--
schemas/avd_design/docs/tables/inband-ztp-bootstrap-file.md
--8<--

### Other management settings

--8<--
schemas/avd_design/docs/tables/management-settings.md
--8<--

## 802.1X Settings

--8<--
schemas/avd_design/docs/tables/dot1x-settings.md
--8<--

## Spanning Tree settings

--8<--
schemas/avd_design/docs/tables/spanning-tree-settings.md
--8<--

## Monitoring

### Event monitor

--8<--
schemas/avd_design/docs/tables/event-monitor.md
--8<--

### Load interval

--8<--
schemas/avd_design/docs/tables/load-interval.md
--8<--

### Latency Analyzer (LANZ)

--8<--
schemas/avd_design/docs/tables/latency-analyzer.md
--8<--

### Monitor Connectivity

--8<--
schemas/avd_design/docs/tables/monitor-connectivity.md
--8<--

## System settings

--8<--
schemas/avd_design/docs/tables/system-settings.md
--8<--

## CloudVision Settings

--8<--
schemas/avd_design/docs/tables/cloudvision-settings.md
--8<--

CloudVision settings profiles can be selected from node type defaults, node groups, or nodes using `cv_settings_profile`. A profile inherits the global `cv_settings` values, and profiles can inherit from a `parent_profile`.

In this example, `leaf1` uses `europe_cv_profile`, which inherits TerminAttr settings from `common_cv_profile` and overrides the CVaaS region. The remaining values come from the global `cv_settings`.

```yaml
fabric_name: CV_SETTINGS_PROFILE_EXAMPLE
type: l2leaf
default_mgmt_method: oob

# CVaaS requires DNS and NTP settings. Omitting them for demonstration purposes
# ...

cv_settings:
  cvaas:
    enabled: true
    clusters:
      - name: cvaas
        region: auto

cv_settings_profiles:
  - profile: common_cv_profile
    terminattr:
      disable_aaa: true
  - profile: europe_cv_profile
    parent_profile: common_cv_profile
    cvaas:
      clusters:
        - name: cvaas
          region: eu-3

l2leaf:
  defaults:
    cv_settings_profile: europe_cv_profile
  nodes:
    - name: leaf1
      mgmt_ip: 192.0.2.10/24
```

The CloudVision-related structured configuration generated for `leaf1` is:

```yaml
daemon_terminattr:
  cvaddrs:
    - apiserver.cv-prod-eu-3.arista.io:443
  cvauth:
    method: token-secure
    token_file: /tmp/cv-onboarding-token
  cvsourceintf: Management1
  cvvrf: MGMT
  disable_aaa: true
  smashexcludes: ale,flexCounter,hardware,kni,pulse,strata
```

--8<--
schemas/avd_design/docs/tables/cloudvision-settings-profiles.md
--8<--

## CloudVision Tags Settings

--8<--
schemas/avd_design/docs/tables/cloudvision-tags.md
--8<--

## Endpoint connectivity

AVD supports two different data models for defining connectivity to endpoints:

- ["Connected Endpoints"](#connected-endpoints-settings) is an endpoint-centric model intended for servers or other use cases where most ports have unique configurations.
- ["Network Ports"](#network-ports-settings) is a compact and port-centric model intended for configuration of generic port configurations on large ranges of ports.

Both data models share the same underlying implementation and can coexist without conflicts.
If a switch port is defined in both "Connected Endpoints" and "Network Ports", the "Connected Endpoints" configuration will take precedence.

Both data models support variable inheritance from profiles defined under [`port_profiles`](#port-profiles-settings). The profiles can be shared between the models. Any setting defined under the `port_profiles` will be inherited from `parent_profile` to `profile` to `adapter`.

### Physical link metadata

Use `link_metadata` to define shared transceiver, peer transceiver, media, and cable path properties for physical Ethernet interfaces.
These settings can be inherited from port profiles. Values set on an adapter or network port entry override individual inherited fields.

Use `link_metadata_rules` directly on an adapter or network port entry to override properties for selected links.
The optional `switch_pattern` and `switch_port_pattern` selectors use regular expressions matching the full local switch hostname and expanded interface name.
An omitted selector matches all values. If both selectors are set, both must match.
Rules apply only to the physical interfaces selected by the adapter or network port entry.
All matching rules apply in their configured order, and later rules override only the fields they specify.
Interfaces without a matching rule retain their shared defaults. Link properties are not applied to port-channel interfaces or subinterfaces.

```yaml
port_profiles:
  - profile: "server_links"
    link_metadata:
      transceiver: "Arista SFP-10G-SR"
      media: "OM4"

network_ports:
  - switches:
      - "leaf1[ab]"
    switch_ports: ["Ethernet1-48"]
    profile: "server_links"
    link_metadata:
      # Transceiver on all connected endpoints
      peer_transceiver: "Arista SFP-10G-SRL"
    link_metadata_rules:
      # Odd ports of both switches use cable path A
      - switch_port_pattern: "Ethernet.*[13579]"
        cable_path: "A"
      # Even ports of leaf1a use cable path B
      - switch_pattern: "leaf1a"
        switch_port_pattern: "Ethernet.*[02468]"
        cable_path: "B"
      # Even ports of leaf1b use cable path C
      - switch_pattern: "leaf1b"
        switch_port_pattern: "Ethernet.*[02468]"
        cable_path: "C"
```

Link metadata rules cannot be configured in port profiles.

### Connected endpoints settings

- The connected endpoints variables define connectivity from the perspective of the endpoints that connect to the fabric.
- Each endpoint can have one or more `adapters` defined, under which the connected `switches`, `switch_ports` and `endpoint_ports`
  must be set.
- If port_channel mode is enabled under one "adapter", all switch_ports connected to that "adapter" will become part of this port-channel.
- The keys used to define connected endpoints are configurable using [`connected_endpoints_keys`](#connected-endpoints-keys-settings).
  The default available keys are:
  - `servers`
  - `firewalls`
  - `routers`
  - `load_balancers`
  - `storage_arrays`
  - `cpes`
  - `workstations`
  - `access_points`
  - `phones`
  - `printers`
  - `cameras`
  - `generic_devices`

Endpoint identity fields `site`, `location`, `row`, `rack`, `rack_unit`, `platform`, and `serial_number` are copied to
`ethernet_interfaces[].metadata` as `peer_site`, `peer_location`, `peer_row`, `peer_rack`, `peer_rack_unit`, `peer_platform`, and
`peer_serial_number` on each connected switch port, including port-channel members. The endpoint `name` is exposed as `metadata.peer`.
These identity fields apply to physical Ethernet interfaces. Logical port-channel interfaces and subinterfaces do not receive them.
These fields are optional. Unset fields are omitted, with no fallback to the fabric switch's identity.

Physical link properties can be set with `adapters[].links_metadata`, directly or through a port profile.
Entries follow the order of `switches` and `switch_ports` on the adapter.
The `transceiver` identifies the fabric switch's transceiver and `peer_transceiver` identifies the endpoint's transceiver.
The properties are exposed under `ethernet_interfaces[].metadata` on physical Ethernet interfaces, including port-channel members and parents of subinterfaces.
Use an empty dictionary to skip a link. If the list contains fewer entries than the adapter's links, the remaining links receive no link metadata.

??? example "Example with profiles"

    ```yaml
    port_profiles:

      - profile: VM_Servers
        mode: trunk
        vlans: "110-111,120-121,130-131"
        spanning_tree_portfast: edge

      - profile: MGMT
        mode: access
        vlans: "110"

      - profile: DB_Clusters
        mode: trunk
        vlans: "140-141"

    servers:
      - name: server01
        rack: RackB
        adapters:

          # Single homed interface from E0 toward DC1-LEAF1A_Eth5
          - endpoint_ports: [ E0 ]
            switch_ports: [ Ethernet5 ]
            switches: [ DC1-LEAF1A ]
            profile: MGMT

          # MLAG dual-homed connection from E1 to DC1-LEAF2A_Eth10
          #                            from E2 to DC1-LEAF2B_Eth10
          - endpoint_ports: [ E1, E2 ]
            switch_ports: [ Ethernet10, Ethernet10 ]
            switches: [ DC1-LEAF2A, DC1-LEAF2B ]
            profile: DB_Clusters
            port_channel:
              mode: active

      - name: server03
        rack: RackC
        adapters:

          # MLAG dual-homed connection from E0 to DC1-SVC3A_Eth10
          #                            from E1 to DC1-SVC3B_Eth10
          - endpoint_ports: [ E0, E1 ]
            switch_ports: [ Ethernet10, Ethernet10 ]
            switches: [ DC1-SVC3A, DC1-SVC3B ]
            profile: VM_Servers
            port_channel:
              mode: active
    # Firewall
    firewalls:
      - name: FIREWALL01
        rack: RackB
        adapters:
          - endpoint_ports: [ E0, E1 ]
            switch_ports: [ Ethernet20, Ethernet20 ]
            switches: [ DC1-LEAF2A, DC1-LEAF2B ]
            profile: TENANT_A_B
            port_channel:
              endpoint_port_channel: Bond0
              mode: active

    # Routers
    routers:
      - name: ROUTER01
        rack: RackB
        adapters:
          - endpoint_ports: [ Eth0, Eth1 ]
            switch_ports: [ Ethernet21, Ethernet21 ]
            switches: [ DC1-LEAF2A, DC1-LEAF2B ]
            profile: TENANT_A
    ```

??? example "Example with single attached endpoint"

    Single attached interface from `E0` toward `DC1-LEAF1A` interface `Eth5`

    ```yaml
    servers:
      - name: server01
        rack: RackB
        adapters:
          - endpoint_ports: [ E0 ]
            switch_ports: [ Ethernet5 ]
            switches: [ DC1-LEAF1A ]
            profile: MGMT
    ```

??? example "Example with MLAG dual-attached endpoint"

    MLAG dual-homed connection:

    - From `E0` to `DC1-SVC3A` interface `Eth10`
    - From `E1` to `DC1-SVC3B` interface `Eth10`

    ```yaml
    servers:
      - name: server01
        rack: RackB
        adapters:
          - endpoint_ports: [ E0, E1 ]
            switch_ports: [ Ethernet10, Ethernet10 ]
            switches: [ DC1-SVC3A, DC1-SVC3B ]
            profile: VM_Servers
            port_channel:
              endpoint_port_channel: Bond0
              mode: active
    ```

??? example "Example with EVPN A/A ESI dual-attached endpoint"

    To help provide consistency when configuring EVPN A/A ESI values, arista.avd provides an abstraction in the form of a `short_esi` key.
    `short_esi` is an abbreviated 3 octets value to encode [Ethernet Segment ID](https://tools.ietf.org/html/rfc7432#section-8.3.1) and LACP ID.

    The abstracted `short_esi: "0303:0202:0101"` is transformed into the following network values:

    - *EVPN ESI*: 0000:0000:0303:0202:0101
    - *LACP ID*: 0303.0202.0101
    - *Route Target*: 03:03:02:02:01:01

    In addition, setting the `short_esi` key to `auto` generates the short_esi automatically using a hash of the following data elements:

    - Port-Channel Interfaces: first two uplink switch hostnames, the ports on those switches, the corresponding endpoint ports and the channel-group ID.
    - Port-Channel Subinterface: first two uplink switch hostname, the ports on those switches, the corresponding endpoint ports, the channel-group ID and the subinterface number.
    - Ethernet Interfaces: first two uplink switch hostnames, the ports on those switches, the corresponding endpoint ports and the interface number.

    It should be noted that arista.avd does not currently check for hash collisions when using `short_esi: auto` and while the risk of this happening is non-zero, it is small.

    Active/Active multihoming connections:

    - From `E0` to `DC1-SVC3A` interface `Eth10`
    - From `E1` to `DC1-SVC4A` interface `Eth10`

    ```yaml
    servers:
      - name: server01
        rack: RackB
        adapters:
          - endpoint_ports: [ E0, E1 ]
            switch_ports: [ Ethernet10, Ethernet10 ]
            switches: [ DC1-SVC3A, DC1-SVC4A ]
            profile: VM_Servers
            port_channel:
              endpoint_port_channel: Bond0
              mode: active
            ethernet_segment:
              short_esi: 0303:0202:0101
    ```

--8<--
schemas/avd_design/docs/tables/connected-endpoints.md
--8<--

### Connected endpoints default description or description template settings

Connected endpoints support the customization of generated descriptions with a static value or template.

--8<--
schemas/avd_design/docs/tables/default-connected-endpoints-description.md
--8<--

### Network ports settings

The `network_ports` data model is intended to be used with `port_profiles` and `parent_profiles` to keep the configuration generic and compact,
but all features and keys supported under `connected_endpoints.adapters` are also supported directly under `network_ports`.

Physical link properties can be set with `links_metadata`, directly or through a port profile.
Entries follow the order of the expanded `switch_ports`. The same metadata list is applied independently on each matched switch.
The `transceiver` identifies the fabric switch's transceiver and `peer_transceiver` identifies the endpoint's transceiver.
The properties are exposed under `ethernet_interfaces[].metadata` on physical Ethernet interfaces, including port-channel members.
Use an empty dictionary to skip a link. If the list contains fewer entries than the expanded ports, the remaining ports receive no link metadata.

To filter what switches to configure, match on a switch full hostname or platform type using regex patterns. When both criteria are used together, the switch must match both in order to generate the assigned port configuration.

All ranges defined under `switch_ports` will be expanded to individual port configuration which leads to a some behavioral differences to `connected_endpoints`:

- By default each port will be configured in a port-channel with one member when leveraging automatic channel-id generation.
  To configure multiple ports as member of the same port-channel set the channel-id key (see the example below).
- Inconsistent configurations when used with `short_esi: auto` or `designated_forwarder_algorithm: auto`, since those rely on information from multiple switches and interfaces.

??? example "Example using match criteria"

    ```yaml
    # Port Profiles
    # Common settings inherited to network_ports
    port_profiles:
      - profile: common
        mode: access
        vlans: "999"
        spanning_tree_portfast: edge
        spanning_tree_bpdufilter: enabled

    # Network Ports
    # Switches are matched with regex matching the full hostname and platform type.
    network_ports:
      - switches:
          - network-ports-[est]{5}-.*
        platforms:
          - 720XPM-48Y6
        switch_ports:
          - Ethernet1-48
        profile: common

    # Switches are matched on platform type, regardless of hostname.
      - platforms:
          - 720XPM-24Y6
        switch_ports:
          - Ethernet1-24
        profile: common

    # Custom Platform Settings
    # Copied default 720XP platform settings, adding more specific platform names for match.
    # These platform types can be assigned to devices as part of nodes/node_group settings.
    custom_platform_settings:
      - platforms:
          - 720XPM-48Y6
          - 720XPM-24Y6
        feature_support:
          poe: true
          queue_monitor_length_notify: false
        reload_delay:
          mlag: 300
          non_mlag: 330
        trident_forwarding_table_partition: flexible exact-match 16000 l2-shared 18000 l3-shared
          22000

    ```

??? example "Example using network ports and profiles"

    ```yaml
    # Port Profiles
    # Common settings inherited to network_ports
    port_profiles:
      - profile: common
        mode: access
        vlans: "999"
        spanning_tree_portfast: edge
        spanning_tree_bpdufilter: enabled

      - profile: ap_with_port_channel
        parent_profile: common
        vlans: "101"
        port_channel:
          mode: active

      - profile: pc
        parent_profile: common
        vlans: "100"

    # Network Ports
    # All switch_ports ranges are expanded into individual port configurations
    # Switches are matched with regex matching the full hostname.
    network_ports:
      - switches:
          - network-ports-tests-1
        switch_ports:
          - Ethernet1-2
        profile: pc
        endpoint: PCs

      - switches:
          - network-ports-tests-2$
        switch_ports:
          - Ethernet1-2
        profile: ap_with_port_channel
        endpoint: AP1 with port_channel

      - switches:
          - network-ports-[est]{5}-.*
        switch_ports:
          - Ethernet3-4
          - Ethernet2/1-48
        profile: pc
        endpoint: PCs
    ```

??? example "Example using network ports to configure multiple ports in the same port-channel"

    When defining port-channels, all ranges defined under `switch_ports` will be expanded to individual port configurations
    in a port-channel with one member. To configure multiple ports as members of the same port-channel, set the channel-id key manually
    like in this example:

    ```yaml
    # Network Ports
    # By setting the channel_id key under port-channel, interfaces Ethernet3-4 will
    # be configured under the same port-channel.
    network_ports:
      - switches:
          - network-ports-tests-1
        switch_ports:
          - Ethernet3-4
        description: Multiple interfaces in the same port-channel
        port_channel:
          mode: active
          channel_id: 42
    ```

    This will generate the following config:

    ```shell
    interface Port-Channel42
      description Multiple interfaces in the same port-channel
      no shutdown
      switchport
    !
    !
    interface Ethernet3
      description Multiple interfaces in the same port-channel
      no shutdown
      channel-group 42 mode active
    !
    interface Ethernet4
      description Multiple interfaces in the same port-channel
      no shutdown
      channel-group 42 mode active
    !
    ```

    !!! tip
        To leverage automatic channel-id computation and configure port-channel with multiple members, `connected_endpoints` should be used.

--8<--
schemas/avd_design/docs/tables/network-ports.md
--8<--

### Network ports default description or description template settings

Network ports support the customization of generated descriptions with a static value or template.

--8<--
schemas/avd_design/docs/tables/default-network-ports-description.md
--8<--

### Port profiles settings

Optional profiles to share common settings for connected_endpoints and/or network_ports.
Keys are the same as used under endpoint adapters. Keys defined under endpoints adapters take precedence.

A port profile can refer to another port profile using `parent_profile` to inherit settings in up to two levels (adapter->profile->parent_profile).

--8<--
schemas/avd_design/docs/tables/port-profiles.md
--8<--

### Connected endpoints keys settings

The keys used to define Connected Endpoints are configurable using `connected_endpoints_keys`.

Endpoints connecting to the fabric can be grouped by using separate keys.
The keys can be customized to provide a better better organization or grouping of your data.

`connected_endpoints_keys` should be defined in the top level group_vars for the fabric.

!!! note
    The default values will be overridden if defining this key, so it is recommended to copy the defaults and modify them.

--8<--
schemas/avd_design/docs/tables/connected-endpoints-keys.md
--8<--

## Network Services

The network services variables provide an abstracted model to define network services across the fabric.
The network services are grouped by tenants. The definition of a tenant may vary between organizations. E.g. tenants can be organizations or departments.

The filtering models defined under [Node type network services configuration](#node-type-network-services-configuration) allows
for granular deployment of network services to the fabric leveraging the tenant name and tags applied to the service definition.

- This allows for the reuse of SVI/VLAN IDs across the fabric.
- An error will be returned at runtime in case of duplicate or conflicting SVI/VLAN IDs or VNIs targeted towards the same device.

### Network services settings

The supported network services for each tenant cover:

- VRFs
  - SVIs
  - L3 Interfaces
  - Loopbacks
  - BGP routing
  - OSPF routing
- L2 VLANs
- Point-to-point services (Pseudowires, only for MPLS designs)
- Multicast

Typically services within each tenant share common VNI ranges and MAC VRF assignment pattern.

The keys used to define network services are configurable using [`network_services_keys`](#network-services-keys-settings).
The default available keys is `tenants`.

--8<--
schemas/avd_design/docs/tables/network-services.md
--8<--

#### Network services VRFs configuration

--8<--
schemas/avd_design/docs/tables/network-services-vrfs-settings.md
--8<--

#### Network services VRF SVIs configuration

--8<--
schemas/avd_design/docs/tables/network-services-vrfs-svis-settings.md
--8<--

#### Network services VRF L3 Interfaces configuration

--8<--
schemas/avd_design/docs/tables/network-services-vrfs-l3-interfaces-settings.md
--8<--

#### Network services VRF L3 Port-Channels configuration

--8<--
schemas/avd_design/docs/tables/network-services-vrfs-l3-port-channel-settings.md
--8<--

#### Network services VRF Loopbacks configuration

Loopbacks are usually configured with `vtep_diagnostic` which supports IP pools etc.

`loopbacks` is used to provision extra loopback interfaces with manually assigned
IP addresses on individual nodes.

--8<--
schemas/avd_design/docs/tables/network-services-vrfs-loopbacks-settings.md
--8<--

#### Network services VRF BGP configuration

--8<--
schemas/avd_design/docs/tables/network-services-vrfs-bgp-settings.md
--8<--

#### Network services VRF OSPF configuration

--8<--
schemas/avd_design/docs/tables/network-services-vrfs-ospf-settings.md
--8<--

#### Network services VRF OSPFv3 configuration

--8<--
schemas/avd_design/docs/tables/network-services-vrfs-ospfv3-settings.md
--8<--

#### Network services L2 VLANs configuration

--8<--
schemas/avd_design/docs/tables/network-services-l2vlans-settings.md
--8<--

#### Network services point-to-point services configuration

--8<--
schemas/avd_design/docs/tables/network-services-point-to-point-services-settings.md
--8<--

#### Network services multicast configuration

--8<--
schemas/avd_design/docs/tables/network-services-multicast-settings.md
--8<--

### SVI profiles settings

SVI profiles can be leveraged to share common settings between SVIs.

- Keys are the same as those used under SVI settings, except for the `tags` key.
- Keys defined under SVIs take precedence.
- Structured configuration is not merged recursively and will be taken directly from the most specific level in the following order:

  1. svi.nodes[inventory_hostname].structured_config
  2. svi_profile.nodes[inventory_hostname].structured_config
  3. svi_parent_profile.nodes[inventory_hostname].structured_config
  4. svi.structured_config
  5. svi_profile.structured_config
  6. svi_parent_profile.structured_config

--8<--
schemas/avd_design/docs/tables/svi-profiles.md
--8<--

### EVPN VLAN aware bundles settings

EVPN VLAN aware bundles referenced by name in `<network_services_key>[].evpn_vlan_bundle` or `<network_services_key>[].vrfs[].svis[].evpn_vlan_bundle` or `<network_services_key>[].l2vlans[].evpn_vlan_bundle`.

An EVPN VLAN aware bundle will only be configured if at least one VLAN is associated with it.

--8<--
schemas/avd_design/docs/tables/evpn-vlan-bundles.md
--8<--

### Network services keys settings

Network Services can be grouped by using separate keys.

The keys can be customized to provide a better better organization or grouping of your data.
`network_services_keys` should be defined in the top level group_vars for the fabric.

!!! note
    The default values will be overridden if defining this key, so it is recommended to copy the defaults and modify them.

--8<--
schemas/avd_design/docs/tables/network-services-keys.md
--8<--

## Platform settings

Set platform specific settings like TCAM profile and reload delay.

If the platform is not defined, it will load parameters from the platform tagged `default`.

Management interface is modified for specific platforms like modular platforms with dual supervisor support and container EOS.

!!! note
    The reload delay values should be reviewed and tuned to the specific environment.

!!! note
    The default values will be overridden if `platform_settings` is defined.
    If you need to replace all the default platforms, it is recommended to copy the defaults and modify them.
    If you need to add custom platforms, create them under `custom_platform_settings`; if named identically to default `platform_settings` entries, custom entries will replace the equivalent default entry.

### Platform

--8<--
schemas/avd_design/docs/tables/platform-settings.md
--8<--

### Custom platform

--8<--
schemas/avd_design/docs/tables/custom-platform-settings.md
--8<--

### Platform speed groups

--8<--
schemas/avd_design/docs/tables/platform-speed-groups.md
--8<--

### TCAM profiles

--8<--
schemas/avd_design/docs/tables/tcam-profiles.md
--8<--

## Validation Profiles

--8<--
schemas/avd_design/docs/tables/validation-profiles.md
--8<--

## PTP settings

See the [Configuring PTP](how-to/ptp.md) how-to for details.

--8<--
schemas/avd_design/docs/tables/ptp_settings.md
--8<--

## Custom Structured Configuration

See the [Custom Structured Configuration](how-to/custom-structured-configuration.md) how-to for details.

--8<--
schemas/avd_design/docs/tables/custom-structured-configuration.md
--8<--

## CloudVision Topology settings

Generate AVD topology configurations directly from a given CloudVision topology.

This feature is intended to be used for the integration of AVD and CloudVision Studios.

The topology should be pulled from the CloudVision "Inventory and Topology Studio" inputs. Device IDs must be translated to hostnames.

This feature currently provides the following configurations based on the given CloudVision topology:

- `uplink_switches`
- `uplink_interfaces`
- `uplink_switch_interfaces`
- `mlag_interfaces`
- `platform` (if set)
- `mgmt_interface` (if interface "ManagementX" is found in the list)

!!! note
    `cv_topology` can not be combined with manually set `uplink_switches`, `uplink_interfaces`, `uplink_switch_interfaces` and `mlag_interfaces`.

    When using parallel links between the same devices for L3 uplinks it is important to set
    `max_uplink_switches` and `max_parallel_uplinks` to ensure consistent IP addressing.

??? example "`cv_topology` example"
    To use this feature set `cv_topology_levels` according to the intended design and set `use_cv_topology` to `true`.
    Provide a full topology under `cv_topology` like this example:

    ```yaml
    use_cv_topology: true
    cv_topology_levels:
      - type: super-spine
        level: 1
      - type: spine
        level: 2
      - type: l3leaf
        level: 3
      - type: l2leaf
        level: 4
      - type: overlay-controller
        level: 5
    cv_topology:
      - hostname: s2-spine2
        platform: vEOS-LAB
        interfaces:
          - name: Ethernet2
            neighbor: s2-leaf1
            neighbor_interface: Ethernet3
          - name: Ethernet3
            neighbor: s2-leaf2
            neighbor_interface: Ethernet3
          - name: Ethernet4
            neighbor: s2-leaf3
            neighbor_interface: Ethernet3
          - name: Ethernet5
            neighbor: s2-leaf4
            neighbor_interface: Ethernet3
          - name: Ethernet7
            neighbor: s2-brdr1
            neighbor_interface: Ethernet3
          - name: Ethernet8
            neighbor: s2-brdr2
            neighbor_interface: Ethernet3
          - name: Management0
            neighbor: 00:1c:73:aa:bb:cc
            neighbor_interface: Ethernet21
      - hostname: s1-spine1
      ...cut for readability...
    ```

--8<--
schemas/avd_design/docs/tables/cv-topology.md
--8<--

## PREVIEW - Digital Twin settings

!!! note
    To easily switch between production mode and digital twin mode, it is recommended to create a dedicated playbook where `avd_digital_twin_mode: true` is set in the playbook vars.

    By default, Digital Twin artifacts (such as the topology file, adjusted structured and EOS configuration, device and fabric documentation)
    will replace original fabric artifacts.

    To keep Digital Twin artifacts separate, adjust the `output_dir_name` and `documentation_dir_name` variables for both `eos_designs`
    and `eos_cli_config_gen` to point to a dedicated output location.

AVD Digital Twin functionality natively generates all artifacts required to deploy a virtual replica of a production AVD fabric.
The generated artifacts are automatically optimized for the specific Digital Twin environment. For example, an EOS configuration generated for an ACT environment will automatically remove or adjust any unsupported features.

AVD currently supports the following Digital Twin environments:

- ACT (Arista Cloud Test)
- Containerlab

To generate Digital Twin artifacts, run the `eos_designs` and `eos_cli_config_gen` roles with the `avd_digital_twin_mode` flag set to `true` in your Ansible playbook:

```yaml
---

# Production playbook to generate production fabric artifacts
- name: Build Configurations and Documentation
  hosts: FABRIC
  gather_facts: false
  tasks:

    - name: Generate AVD Structured Configurations and Fabric Documentation
      ansible.builtin.import_role:
        name: arista.avd.eos_designs

    - name: Generate Device Configurations and Documentation
      ansible.builtin.import_role:
        name: arista.avd.eos_cli_config_gen

# Digital Twin playbook to generate Digital Twin mode artifacts
- name: Build Configurations and Documentation
  hosts: FABRIC
  gather_facts: false
  vars:
    # Adjust the output dirs to keep Digital Twin artifacts in a separate directory
    output_dir_name: "digital_twin/intended"
    documentation_dir_name: "digital_twin/documentation"
    # Set this flag to True to enable Digital Twin mode
    avd_digital_twin_mode: true
  tasks:

    - name: Generate AVD Structured Configurations and Fabric Documentation
      ansible.builtin.import_role:
        name: arista.avd.eos_designs

    - name: Generate Device Configurations and Documentation
      ansible.builtin.import_role:
        name: arista.avd.eos_cli_config_gen

```

Produced artifacts (ACT Digital Twin):

```text
.
├── digital_twin
│   ├── documentation
│   │   ├── devices
│   │   │   ├── <DEVICE_NAME>.md
│   │   │   └── ...
│   │   └── fabric
│   │       ├── <FABRIC_NAME>-documentation.md
│   │       ├── <FABRIC_NAME>-p2p-links.csv
│   │       ├── <FABRIC_NAME>-topology.csv
│   │       └── <FABRIC_NAME>-topology.yml
│   └── intended
│       ├── configs
│       │   ├── <DEVICE_NAME>.cfg
│       │   └── ...
│       └── structured_configs
│           ├── <DEVICE_NAME>.yml
│           └── ...
```

If not specified otherwise, AVD uses the following default values when generating ACT Digital Twin artifacts:

| Attribute | Description | Default value | Source of information |
| --------- | ----------- | ------------- | --------------------- |
| act_os_version | OS version of the replica device | `cloudeos`: `4.33.2F`<br>`cvp`: `2024.3.2`<br>`generic`: `ubuntu-2204-lts`<br>`third-party`: `byod`<br>`tools-server`: `ubuntu-2204-lts`<br>`veos`: `4.33.1.1F` | `node_config.digital_twin.act_os_version` or `digital_twin.fabric.act_os_version` |
| act_username | username of the default account deployed on the replica device | `admin` | `digital_twin.fabric.act_username` |
| act_password | password of the default account deployed on the replica device | `admin` | `digital_twin.fabric.act_password` |

--8<--
schemas/avd_design/docs/tables/digital-twin-configuration.md
--8<--

### Node type Digital Twin configuration

--8<--
schemas/avd_design/docs/tables/node-type-digital-twin-configuration.md
--8<--

### Containerlab Digital Twin

Produced artifacts (Containerlab Digital Twin):

```text
.
├── digital_twin
│   ├── <FABRIC_NAME>-topology.clab.yml
│   ├── interface_mapping.json
│   ├── documentation
│   │   ├── devices
│   │   │   ├── <DEVICE_NAME>.md
│   │   │   └── ...
│   │   └── fabric
│   │       ├── <FABRIC_NAME>-documentation.md
│   │       ├── <FABRIC_NAME>-p2p-links.csv
│   │       └── <FABRIC_NAME>-topology.csv
│   └── intended
│       ├── configs
│       │   ├── <DEVICE_NAME>.cfg
│       │   └── ...
│       └── structured_configs
│           ├── <DEVICE_NAME>.yml
│           └── ...
```

Containerlab Digital Twin is available as a `PREVIEW` feature. It is not ready for production use and is intended for user testing only.

To enable it, set `digital_twin.environment: containerlab` and run the same Digital Twin playbook shown above with the environment set to `containerlab`:

```yaml
---
- name: Build Containerlab Digital Twin artifacts
  hosts: FABRIC
  gather_facts: false
  vars:
    output_dir_name: "digital_twin/intended"
    documentation_dir_name: "digital_twin/documentation"
    avd_digital_twin_mode: true
    digital_twin:
      environment: containerlab
      fabric: {}
  tasks:
    - name: Generate AVD Structured Configurations and Fabric Documentation
      ansible.builtin.import_role:
        name: arista.avd.eos_designs

    - name: Generate Device Configurations and Documentation
      ansible.builtin.import_role:
        name: arista.avd.eos_cli_config_gen
```

For Containerlab, `digital_twin.fabric` is still required for schema validation, even if it is left empty as `fabric: {}`. This is a temporary limitation and it will be removed once the shared Digital Twin schema is updated.

Limitations of the current Containerlab implementation:

- It is a `PREVIEW` feature and behavior may still change.
- Only out-of-band management is supported.
- Only `Management1` is supported as the management interface. This is the recommended default, and the management interface is not currently configurable.
- Only a single IPv4 management subnet is supported across the lab.
- Deploying multiple Containerlab Digital Twin topologies on the same host is not supported. The management network name is fixed to `custom_mgmt` and is not configurable. Sharing this network across topologies can cause management IP address collisions when subnets match, or deployment failures when subnets differ. Use a clean lab environment with only one topology deployed at a time.
- Management IP addresses in the lab and production must currently match.
- Each node must have a static `mgmt_ip`. Unset management IPs and `mgmt_ip: dhcp` are not supported.
- `digital_twin.mgmt_ip` is not currently used by the Containerlab topology generator. Instead, topology generation uses each node's `mgmt_ip` value from the AVD fabric facts.
- The generated topology includes fabric nodes and point-to-point fabric links. Connected endpoints and non-point-to-point links are not modeled.
- The generated topology sets `prefix: ""` intentionally to preserve the original AVD hostnames.
- The generated topology currently defaults to `arista_ceos` with `image: arista/ceos:latest`. Please set up your lab environment accordingly, or update the generated topology file if needed.

!!! warning
    Make sure your lab environment is isolated from production. The management addresses are reused, so take the necessary precautions to avoid pushing configurations to the wrong environment.

The generated topology file is written to the parent of `output_dir` as `{{ output_dir | dirname }}/{{ fabric_name }}-topology.clab.yml`, independently of `documentation_dir`.
The `interface_mapping.json` file is written beside the topology and mounted by each node using a path relative to the topology file.
EOS startup configurations are generated by `eos_cli_config_gen` in `eos_config_dir` (default: `{{ output_dir }}/configs`) as `<hostname>.cfg`.
Each node's `startup-config` path is relative to the topology file's directory and is currently fixed to `intended/configs/<hostname>.cfg`.

Example generated topology:

```yaml
---
name: FABRIC
prefix: ''
mgmt:
  network: custom_mgmt
  ipv4-subnet: 172.16.1.0/24
topology:
  defaults:
    kind: arista_ceos
  kinds:
    arista_ceos:
      enforce-startup-config: true
      image: arista/ceos:latest
      binds:
      - interface_mapping.json:/mnt/flash/EosIntfMapping.json:ro
  nodes:
    dc1-leaf1a:
      mgmt-ipv4: 172.16.1.101
      startup-config: intended/configs/dc1-leaf1a.cfg
    dc1-leaf1b:
      mgmt-ipv4: 172.16.1.102
      startup-config: intended/configs/dc1-leaf1b.cfg
    dc1-leaf1c:
      mgmt-ipv4: 172.16.1.151
      startup-config: intended/configs/dc1-leaf1c.cfg
    dc1-leaf2a:
      mgmt-ipv4: 172.16.1.103
      startup-config: intended/configs/dc1-leaf2a.cfg
    dc1-leaf2b:
      mgmt-ipv4: 172.16.1.104
      startup-config: intended/configs/dc1-leaf2b.cfg
    dc1-leaf2c:
      mgmt-ipv4: 172.16.1.152
      startup-config: intended/configs/dc1-leaf2c.cfg
    dc1-spine1:
      mgmt-ipv4: 172.16.1.11
      startup-config: intended/configs/dc1-spine1.cfg
    dc1-spine2:
      mgmt-ipv4: 172.16.1.12
      startup-config: intended/configs/dc1-spine2.cfg
  links:
  - endpoints:
    - dc1-leaf1a:eth1
    - dc1-spine1:eth1
  - endpoints:
    - dc1-leaf1a:eth2
    - dc1-spine2:eth1
  - endpoints:
    - dc1-leaf1a:eth3
    - dc1-leaf1b:eth3
  - endpoints:
    - dc1-leaf1a:eth4
    - dc1-leaf1b:eth4
  - endpoints:
    - dc1-leaf1a:eth8
    - dc1-leaf1c:eth1
  - endpoints:
    - dc1-leaf1b:eth1
    - dc1-spine1:eth2
  - endpoints:
    - dc1-leaf1b:eth2
    - dc1-spine2:eth2
  - endpoints:
    - dc1-leaf1b:eth8
    - dc1-leaf1c:eth2
  - endpoints:
    - dc1-leaf2a:eth1
    - dc1-spine1:eth3
  - endpoints:
    - dc1-leaf2a:eth2
    - dc1-spine2:eth3
  - endpoints:
    - dc1-leaf2a:eth3
    - dc1-leaf2b:eth3
  - endpoints:
    - dc1-leaf2a:eth4
    - dc1-leaf2b:eth4
  - endpoints:
    - dc1-leaf2a:eth8
    - dc1-leaf2c:eth1
  - endpoints:
    - dc1-leaf2b:eth1
    - dc1-spine1:eth4
  - endpoints:
    - dc1-leaf2b:eth2
    - dc1-spine2:eth4
  - endpoints:
    - dc1-leaf2b:eth8
    - dc1-leaf2c:eth2
```

From the root directory containing `digital_twin/`, launch the generated topology with:

```bash
containerlab deploy -t "digital_twin/<FABRIC_NAME>-topology.clab.yml"
```

## PREVIEW - New devices models

See the [Node type settings](#node-type-settings) section for available keys.

--8<--
schemas/avd_design/docs/tables/devices.md
--8<--

## Future AVD Design Behaviors

Opt-in to future AVD behaviors which will become default behaviors in a future AVD major version.

--8<--
schemas/avd_design/docs/tables/avd-design-future.md
--8<--
