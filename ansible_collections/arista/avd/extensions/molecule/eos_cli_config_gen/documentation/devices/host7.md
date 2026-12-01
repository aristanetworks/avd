# host7

## Table of Contents

- [Management](#management)
  - [Management Interfaces](#management-interfaces)
- [Routing](#routing)
  - [Router OSPFv3](#router-ospfv3)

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

## Routing

### Router OSPFv3

#### VRF: default

| Parameter | Value |
| --------- | ----- |
| Router ID | 192.0.2.1 |
| BFD Default | - |
| BFD Adjacency State Any | - |
| Passive Interface Default | - |
| Auto Cost Reference Bandwidth | - |
| SPF Timers (initial/min hold/max wait, msec) | - |
| LSA RX Min Interval (msec) | - |
| LSA TX Delay (initial/min/max, msec) | - |
| Graceful Restart | - |
| Grace Period | - |
| Graceful Restart Helper | - |

##### Address Family IPv4

#### Router OSPFv3 Device Configuration

```eos
!
router ospfv3
   router-id 192.0.2.1
   !
   address-family ipv4
```
