# host6

## Table of Contents

- [Management](#management)
  - [Management Interfaces](#management-interfaces)
- [Address Locking](#address-locking)
- [Address Locking Interfaces](#address-locking-interfaces)
- [Monitoring](#monitoring)
  - [SNMP](#snmp)
- [Monitor Layer 1 Logging](#monitor-layer-1-logging)
  - [Monitor Layer 1 Device Configuration](#monitor-layer-1-device-configuration)
- [Interfaces](#interfaces)
  - [Ethernet Interfaces](#ethernet-interfaces)
  - [Port-Channel Interfaces](#port-channel-interfaces)
- [Routing](#routing)
  - [IP Routing](#ip-routing)
  - [IPv6 Routing](#ipv6-routing)
  - [Router OSPFv3](#router-ospfv3)
  - [Router BGP](#router-bgp)
- [MPLS](#mpls)
  - [MPLS and LDP](#mpls-and-ldp)
- [VRF Instances](#vrf-instances)
  - [VRF Instances Summary](#vrf-instances-summary)
  - [VRF Instances Device Configuration](#vrf-instances-device-configuration)

## Management

### Management Interfaces

#### Management Interfaces Summary

##### IPv4

| Management Interface | Description | Type | VRF | IP Address | Gateway |
| -------------------- | ----------- | ---- | --- | ---------- | ------- |
| Management1 | OOB_MANAGEMENT | oob | MGMT | 10.73.255.122/24 | 10.73.255.2 |

##### IPv6

| Management Interface | Description | Type | VRF | IPv6 Address | IPv6 Gateway | ND RA Disabled | ND RA RX Accept | ND Managed Config Flag | ND Other Config Flag | ND Cache | ND RA DNS Servers |
| -------------------- | ----------- | ---- | --- | ------------ | ------------ | -------------- | --------------- | ---------------------- | -------------------- | -------- | ----------------- |
| Management1 | OOB_MANAGEMENT | oob | MGMT | - | - | - | - | - | - | - | - |

#### Management Interfaces Device Configuration

```eos
!
interface Management1
   description OOB_MANAGEMENT
   vrf MGMT
   ip address 10.73.255.122/24
```

## Address Locking

## Address Locking Interfaces

| Interface | IPv4 Address Locking | IPv6 Address Locking |
| --------- | -------------------- | -------------------- |
| Ethernet3 | True | False |

## Monitoring

### SNMP

#### SNMP Configuration Summary

| Contact | Location | SNMP Traps | State |
| ------- | -------- | ---------- | ----- |
| - | - | All | Disabled |

#### SNMP Hosts Configuration

| Host | VRF | Community | Username | Authentication level | SNMP Version |
| ---- | --- | --------- | -------- | -------------------- | ------------ |
| 10.6.75.121 | MGMT | SNMP-COMMUNITY-1 | - | - | 1 |
| 10.6.75.121 | MGMT | SNMP-COMMUNITY-2 | - | - | 2c |

#### SNMP Device Configuration

```eos
!
snmp-server host 10.6.75.121 vrf MGMT version 1 SNMP-COMMUNITY-1
snmp-server host 10.6.75.121 vrf MGMT version 2c SNMP-COMMUNITY-2
```

## Monitor Layer 1 Logging

| Layer 1 Event | Logging |
| ------------- | ------- |
| MAC fault | True |

### Monitor Layer 1 Device Configuration

```eos
!
monitor layer1
   logging mac fault
```

## Interfaces

### Ethernet Interfaces

#### Ethernet Interfaces Summary

##### L2

| Interface | Description | Mode | VLANs | Native VLAN | Trunk Group | Channel-Group |
| --------- | ----------- | ---- | ----- | ----------- | ----------- | ------------- |
| Ethernet1 | Test portfast edge keyword | - | - | - | - | - |
| Ethernet2 | Test portfast network keyword | - | - | - | - | - |

*Inherited from Port-Channel Interface

#### Ethernet Interfaces Device Configuration

```eos
!
interface Ethernet1
   description Test portfast edge keyword
   switchport
   spanning-tree portfast edge
!
interface Ethernet2
   description Test portfast network keyword
   switchport
   spanning-tree portfast network
!
interface Ethernet3
   description Test address locking without the global address locking block
   address locking ipv4
```

### Port-Channel Interfaces

#### Port-Channel Interfaces Summary

##### L2

| Interface | Description | Mode | VLANs | Native VLAN | Trunk Group | LACP Fallback Timeout | LACP Fallback Mode | MLAG ID | EVPN ESI |
| --------- | ----------- | ---- | ----- | ----------- | ----------- | --------------------- | ------------------ | ------- | -------- |
| Port-Channel1 | Test portfast edge keyword | - | - | - | - | - | - | - | - |
| Port-Channel2 | Test portfast network keyword | - | - | - | - | - | - | - | - |

#### Port-Channel Interfaces Device Configuration

```eos
!
interface Port-Channel1
   description Test portfast edge keyword
   switchport
   spanning-tree portfast edge
!
interface Port-Channel2
   description Test portfast network keyword
   switchport
   spanning-tree portfast network
```

## Routing

### IP Routing

#### IP Routing Summary

| VRF | Routing Enabled |
| --- | --------------- |
| default | False |
| MGMT | False |
| TENANT_A | True |
| TENANT_B | True (ipv6 interfaces) |
| TENANT_C | False |

#### IP Routing Device Configuration

```eos
!
no ip routing vrf MGMT
ip routing vrf TENANT_A
ip routing ipv6 interfaces vrf TENANT_B
```

### IPv6 Routing

#### IPv6 Routing Summary

| VRF | Routing Enabled |
| --- | --------------- |
| default | False |
| MGMT | False |
| TENANT_A | False |
| TENANT_B | False |
| TENANT_C | True |

#### IPv6 Routing Device Configuration

```eos
!
ipv6 unicast-routing vrf TENANT_C
```

### Router OSPFv3

#### VRF: default

| Parameter | Value |
| --------- | ----- |
| Router ID | 1.1.1.1 |
| BFD Default | - |
| BFD Adjacency State Any | - |
| Passive Interface Default | True |
| Auto Cost Reference Bandwidth | 1000 |
| SPF Timers (initial/min hold/max wait, msec) | - |
| LSA RX Min Interval (msec) | - |
| LSA TX Delay (initial/min/max, msec) | - |
| Graceful Restart | - |
| Grace Period | - |
| Graceful Restart Helper | - |

##### Address Family IPv4

| Parameter | Value |
| --------- | ----- |
| Router ID | - |
| BFD Default | - |
| BFD Adjacency State Any | - |
| Passive Interface Default | - |
| Auto Cost Reference Bandwidth | - |
| SPF Timers (initial/min hold/max wait, msec) | - |
| LSA RX Min Interval (msec) | - |
| LSA TX Delay (initial/min/max, msec) | - |
| Graceful Restart | True |
| Grace Period | - |
| Graceful Restart Helper | True |

###### Redistribution

| Source Protocol | Include Leaked | Route Map |
| --------------- | -------------- | --------- |
| bgp | True | map1 |
| connected | True | map1 |
| isis level-1 | True | map1 |
| ospfv3 leaked | True | - |
| static | True | map1 |

##### Address Family IPv6

| Parameter | Value |
| --------- | ----- |
| Router ID | - |
| BFD Default | - |
| BFD Adjacency State Any | - |
| Passive Interface Default | - |
| Auto Cost Reference Bandwidth | - |
| LSA Limit | 9100 |
| LSA Disabled Time | - |
| LSA Incident Count Limit | - |
| LSA Incident Count Clear Timeout | - |
| LSA Warning Limit | 70 percent |
| LSA Exceed Action Warn | True |
| SPF Timers (initial/min hold/max wait, msec) | 2500 / 7000 / 30000 |
| LSA RX Min Interval (msec) | 3000 |
| LSA TX Delay (initial/min/max, msec) | 1500 / 3000 / 7000 |
| Graceful Restart | True |
| Grace Period | 26 |
| Graceful Restart Helper | True |

###### Redistribution

| Source Protocol | Include Leaked | Route Map |
| --------------- | -------------- | --------- |
| bgp | True | map1 |
| connected | True | map1 |
| dhcp | - | map1 |
| isis level-1 | True | map1 |
| ospfv3 leaked | True | - |
| static | True | map1 |

#### VRF: MGMT

| Parameter | Value |
| --------- | ----- |
| Router ID | - |
| BFD Default | - |
| BFD Adjacency State Any | - |
| Passive Interface Default | True |
| Auto Cost Reference Bandwidth | 100 |
| SPF Timers (initial/min hold/max wait, msec) | 200 / 1000 / 5000 |
| LSA RX Min Interval (msec) | - |
| LSA TX Delay (initial/min/max, msec) | - |
| Graceful Restart | - |
| Grace Period | - |
| Graceful Restart Helper | True |

##### Address Family IPv6

| Parameter | Value |
| --------- | ----- |
| Router ID | - |
| BFD Default | - |
| BFD Adjacency State Any | - |
| Passive Interface Default | - |
| Auto Cost Reference Bandwidth | - |
| SPF Timers (initial/min hold/max wait, msec) | - |
| LSA RX Min Interval (msec) | 4500 |
| LSA TX Delay (initial/min/max, msec) | 550 / 950 / 1800 |
| Graceful Restart | - |
| Grace Period | - |
| Graceful Restart Helper | - |

###### Redistribution

| Source Protocol | Include Leaked | Route Map |
| --------------- | -------------- | --------- |
| bgp | True | map1 |
| connected | True | map1 |
| dhcp | - | map1 |
| isis level-1 | True | map1 |
| ospfv3 leaked | True | map1 |
| ospfv3 leaked match external | True | map1 |
| ospfv3 leaked match nssa-external | True | map1 |
| static | True | map1 |

#### VRF: TEST

| Parameter | Value |
| --------- | ----- |
| Router ID | - |
| BFD Default | - |
| BFD Adjacency State Any | - |
| Passive Interface Default | - |
| Auto Cost Reference Bandwidth | 100 |
| SPF Timers (initial/min hold/max wait, msec) | - |
| LSA RX Min Interval (msec) | - |
| LSA TX Delay (initial/min/max, msec) | - |
| Graceful Restart | - |
| Grace Period | - |
| Graceful Restart Helper | - |

#### VRF: TEST_VRF

| Parameter | Value |
| --------- | ----- |
| Router ID | 2.2.2.2 |
| BFD Default | - |
| BFD Adjacency State Any | - |
| Passive Interface Default | - |
| Auto Cost Reference Bandwidth | 100 |
| SPF Timers (initial/min hold/max wait, msec) | - |
| LSA RX Min Interval (msec) | 350 |
| LSA TX Delay (initial/min/max, msec) | 400 / 700 / 1600 |
| Graceful Restart | - |
| Grace Period | - |
| Graceful Restart Helper | False |

##### Address Family IPv6

| Parameter | Value |
| --------- | ----- |
| Router ID | - |
| BFD Default | - |
| BFD Adjacency State Any | - |
| Passive Interface Default | True |
| Auto Cost Reference Bandwidth | - |
| SPF Timers (initial/min hold/max wait, msec) | 800 / 2400 / 8000 |
| LSA RX Min Interval (msec) | - |
| LSA TX Delay (initial/min/max, msec) | - |
| Graceful Restart | - |
| Grace Period | - |
| Graceful Restart Helper | - |

###### Redistribution

| Source Protocol | Include Leaked | Route Map |
| --------------- | -------------- | --------- |
| bgp | - | - |

#### VRF: TEST_VRF2

| Parameter | Value |
| --------- | ----- |
| Router ID | 2.2.2.2 |
| BFD Default | True |
| BFD Adjacency State Any | True |
| Passive Interface Default | True |
| Auto Cost Reference Bandwidth | 100 |
| SPF Timers (initial/min hold/max wait, msec) | - |
| LSA RX Min Interval (msec) | - |
| LSA TX Delay (initial/min/max, msec) | - |
| Graceful Restart | - |
| Grace Period | - |
| Graceful Restart Helper | - |

#### VRF: data

##### Address Family IPv4

| Parameter | Value |
| --------- | ----- |
| Router ID | 1.1.1.1 |
| BFD Default | - |
| BFD Adjacency State Any | - |
| Passive Interface Default | True |
| Auto Cost Reference Bandwidth | 1000 |
| SPF Timers (initial/min hold/max wait, msec) | 1100 / 4000 / 16000 |
| LSA RX Min Interval (msec) | 750 |
| LSA TX Delay (initial/min/max, msec) | 700 / 1500 / 3500 |
| Graceful Restart | - |
| Grace Period | - |
| Graceful Restart Helper | - |

#### Router OSPFv3 Device Configuration

```eos
!
router ospfv3 vrf MGMT
   auto-cost reference-bandwidth 100
   passive-interface default
   timers spf delay initial 200 1000 5000
   graceful-restart-helper
   !
   address-family ipv6
      redistribute bgp include leaked route-map map1
      redistribute dhcp route-map map1
      redistribute connected include leaked route-map map1
      redistribute isis include leaked level-1 route-map map1
      redistribute ospfv3 leaked route-map map1
      redistribute ospfv3 leaked match external route-map map1
      redistribute ospfv3 leaked match nssa-external route-map map1
      redistribute static include leaked route-map map1
      timers lsa rx min interval 4500
      timers lsa tx delay initial 550 950 1800
!
router ospfv3 vrf TEST
   auto-cost reference-bandwidth 100
!
router ospfv3 vrf TEST_VRF
   router-id 2.2.2.2
   auto-cost reference-bandwidth 100
   timers lsa rx min interval 350
   timers lsa tx delay initial 400 700 1600
   no graceful-restart-helper
   !
   address-family ipv6
      passive-interface default
      redistribute bgp
      timers spf delay initial 800 2400 8000
!
router ospfv3 vrf TEST_VRF2
   router-id 2.2.2.2
   bfd default
   bfd adjacency state any
   auto-cost reference-bandwidth 100
   passive-interface default
!
router ospfv3 vrf data
   bfd default
   !
   address-family ipv4
      router-id 1.1.1.1
      auto-cost reference-bandwidth 1000
      passive-interface default
      timers spf delay initial 1100 4000 16000
      timers lsa rx min interval 750
      timers lsa tx delay initial 700 1500 3500
!
router ospfv3
   router-id 1.1.1.1
   auto-cost reference-bandwidth 1000
   passive-interface default
   !
   address-family ipv4
      redistribute bgp include leaked route-map map1
      redistribute connected include leaked route-map map1
      redistribute isis include leaked level-1 route-map map1
      redistribute ospfv3 leaked
      redistribute static include leaked route-map map1
      graceful-restart
      graceful-restart-helper
   !
   address-family ipv6
      redistribute bgp include leaked route-map map1
      redistribute dhcp route-map map1
      redistribute connected include leaked route-map map1
      redistribute isis include leaked level-1 route-map map1
      redistribute ospfv3 leaked
      redistribute static include leaked route-map map1
      timers spf delay initial 2500 7000 30000
      timers lsa rx min interval 3000
      timers lsa tx delay initial 1500 3000 7000
      lsa limit 9100 warning limit 70 percent exceed-action warn
      graceful-restart grace-period 26
      graceful-restart-helper
```

### Router BGP

ASN Notation: asplain

#### Router BGP Summary

| BGP AS | Router ID |
| ------ | --------- |
| 65006 | - |

| BGP Tuning |
| ---------- |
| bgp additional-paths send limit 6 |

#### Router BGP Peer Groups

##### evpn-overlay-peers

| Settings | Value |
| -------- | ----- |
| Remote AS | 65001 |

##### IPV4-UNDERLAY-PEERS

| Settings | Value |
| -------- | ----- |
| Remote AS | 65002 |

#### Router BGP IPv4 Labeled Unicast

##### General Settings

| Settings | Value |
| -------- | ----- |

##### IPv4 BGP-LU Peer-groups

| Peer-group | Activate | Route-map In | Route-map Out | RCF In | RCF Out | Peer-tag In | Peer-tag Out |
| ---------- | -------- | ------------ | ------------- | ------ | ------- | ----------- | ------------ |
| evpn-overlay-peers | True | - | - | - | - | - | - |
| IPV4-UNDERLAY-PEERS | True | - | - | - | - | - | - |

#### Router BGP Path-Selection Address Family

#### Router BGP VRFs

| VRF | Route-Distinguisher | Redistribute | Graceful Restart |
| --- | ------------------- | ------------ | ---------------- |
| TENANT_B | - | - | - |

#### Router BGP Device Configuration

```eos
!
router bgp 65006
   bgp additional-paths send limit 6
   neighbor evpn-overlay-peers peer group
   neighbor evpn-overlay-peers remote-as 65001
   neighbor evpn-overlay-peers description EVPN overlay peer group for legacy ordering
   neighbor IPV4-UNDERLAY-PEERS peer group
   neighbor IPV4-UNDERLAY-PEERS remote-as 65002
   neighbor IPV4-UNDERLAY-PEERS description IPv4 underlay peer group for legacy ordering
   redistribute ospf include leaked route-map RM-BGP-OSPF
   !
   address-family ipv4
      bgp additional-paths send limit 4
      neighbor evpn-overlay-peers activate
      neighbor IPV4-UNDERLAY-PEERS activate
   !
   address-family ipv4 labeled-unicast
      no bgp additional-paths send
      neighbor evpn-overlay-peers activate
      neighbor IPV4-UNDERLAY-PEERS activate
   !
   address-family ipv6
      no bgp additional-paths send
      neighbor evpn-overlay-peers activate
      neighbor IPV4-UNDERLAY-PEERS activate
      redistribute ospfv3 match external route-map RM-BGP-OSPFV3-EXTERNAL
   !
   address-family path-selection
      bgp additional-paths send limit 5
   !
   vrf TENANT_B
      !
      address-family ipv6
         bgp additional-paths install ecmp-primary
```

## MPLS

### MPLS and LDP

#### MPLS and LDP Summary

| Setting | Value |
| -------- | ---- |
| MPLS IP Enabled | - |
| LDP Enabled | False |
| LDP Router ID | - |
| LDP Interface Disabled Default | - |
| LDP Transport-Address Interface | - |

## VRF Instances

### VRF Instances Summary

| VRF Name | IP Routing |
| -------- | ---------- |
| MGMT | disabled |
| TENANT_A | enabled |
| TENANT_B | enabled (ipv6 interface) |
| TENANT_C | disabled |

### VRF Instances Device Configuration

```eos
!
vrf instance MGMT
!
vrf instance TENANT_A
!
vrf instance TENANT_B
!
vrf instance TENANT_C
```
