# host5

## Table of Contents

- [Management](#management)
  - [Management Interfaces](#management-interfaces)
- [Monitoring](#monitoring)
  - [TerminAttr Daemon](#terminattr-daemon)
- [Routing](#routing)
  - [IP Routing](#ip-routing)
  - [IPv6 Routing](#ipv6-routing)
  - [Router OSPFv3](#router-ospfv3)
  - [Router BGP](#router-bgp)
- [Multicast](#multicast)
  - [Router Multicast](#router-multicast)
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

## Monitoring

### TerminAttr Daemon

#### TerminAttr Daemon Summary

| CV Compression | CloudVision Servers | VRF | Authentication | Smash Excludes | Sysdb Excludes | Ingest Exclude | Bypass AAA |
| -------------- | ------------------- | --- | -------------- | -------------- | -------------- | -------------- | ---------- |
| gzip | 192.0.2.1:9910,192.0.2.2:9910,192.0.2.3:9910 | mgt | token,/tmp/token | ale,flexCounter,hardware,kni,pulse,strata | /Sysdb/cell/1/agent,/Sysdb/cell/2/agent | - | False |

#### TerminAttr Daemon Device Configuration

```eos
!
daemon TerminAttr
   exec /usr/bin/TerminAttr -cvaddr=192.0.2.1:9910,192.0.2.2:9910,192.0.2.3:9910 -cvauth=token,/tmp/token -cvvrf=mgt -smashexcludes=ale,flexCounter,hardware,kni,pulse,strata -ingestexclude=/Sysdb/cell/1/agent,/Sysdb/cell/2/agent -taillogs
   no shutdown
```

## Routing

### IP Routing

#### IP Routing Summary

| VRF | Routing Enabled |
| --- | --------------- |
| default | False |
| FUTURE_IPV6_INTERFACES | True (ipv6 interfaces) |
| IPv6_ROUTING_ENABLED_VRF | False |
| MGMT | False |

#### IP Routing Device Configuration

```eos
!
ip routing ipv6 interfaces vrf FUTURE_IPV6_INTERFACES
no ip routing vrf MGMT
```

### IPv6 Routing

#### IPv6 Routing Summary

| VRF | Routing Enabled |
| --- | --------------- |
| default | True |
| FUTURE_IPV6_INTERFACES | False |
| IPv6_ROUTING_ENABLED_VRF | True |
| MGMT | False |

#### IPv6 Routing Device Configuration

```eos
!
ipv6 unicast-routing
ipv6 hardware fib optimize prefixes profile internet
ipv6 unicast-routing vrf IPv6_ROUTING_ENABLED_VRF
```

### Router OSPFv3

#### VRF: default

               or default_timers %}

| Parameter | Value |
| --------- | ----- |
| Router ID | - |
| BFD Default | True |
| BFD Adjacency State Any | - |
| Passive Interface Default | - |
| Auto Cost Reference Bandwidth | - |
| SPF Timers (initial/min hold/max wait, msec) | 1000 / 5000 / 30000 |
| LSA RX Min Interval (msec) | 2000 |
| LSA TX Delay (initial/min/max, msec) | 1000 / 2000 / 5000 |

##### Address Family IPv4

                   or router_ospfv3.address_family_ipv4.timers.spf.delay is arista.avd.defined
                   or router_ospfv3.address_family_ipv4.timers.lsa.rx.min_interval is arista.avd.defined
                   or router_ospfv3.address_family_ipv4.timers.lsa.tx.delay is arista.avd.defined %}

| Parameter | Value |
| --------- | ----- |
| Router ID | 2.2.2.2 |
| BFD Default | - |
| BFD Adjacency State Any | - |
| Passive Interface Default | True |
| Auto Cost Reference Bandwidth | 2000 |
| LSA Limit | 3333 |
| LSA Disabled Time | - |
| LSA Incident Count Limit | - |
| LSA Incident Count Clear Timeout | - |
| LSA Warning Limit | 85 percent |
| LSA Exceed Action Warn | True |
| SPF Timers (initial/min hold/max wait, msec) | - |
| LSA RX Min Interval (msec) | - |
| LSA TX Delay (initial/min/max, msec) | - |

###### Redistribution

| Source Protocol | Include Leaked | Route Map |
| --------------- | -------------- | --------- |
| ospfv3 leaked match internal | True | - |
| ospfv3 leaked match external | True | - |
| ospfv3 leaked match nssa-external | True | - |

##### Address Family IPv6

                   or router_ospfv3.address_family_ipv6.timers.spf.delay is arista.avd.defined
                   or router_ospfv3.address_family_ipv6.timers.lsa.rx.min_interval is arista.avd.defined
                   or router_ospfv3.address_family_ipv6.timers.lsa.tx.delay is arista.avd.defined %}

| Parameter | Value |
| --------- | ----- |
| Router ID | 3.3.3.3 |
| BFD Default | - |
| BFD Adjacency State Any | True |
| Passive Interface Default | True |
| Auto Cost Reference Bandwidth | 2000 |
| LSA Limit | 4444 |
| LSA Disabled Time | - |
| LSA Incident Count Limit | 4 |
| LSA Incident Count Clear Timeout | 8 minutes |
| LSA Warning Limit | 88 percent |
| LSA Exceed Action Warn | - |
| SPF Timers (initial/min hold/max wait, msec) | - |
| LSA RX Min Interval (msec) | - |
| LSA TX Delay (initial/min/max, msec) | - |

###### Redistribution

| Source Protocol | Include Leaked | Route Map |
| --------------- | -------------- | --------- |
| ospfv3 leaked match internal | True | - |
| ospfv3 leaked match external | True | - |
| ospfv3 leaked match nssa-external | True | - |

#### Router OSPFv3 Device Configuration

```eos
!
router ospfv3
   bfd default
   timers spf delay initial 1000 5000 30000
   timers lsa rx min interval 2000
   timers lsa tx delay initial 1000 2000 5000
   !
   address-family ipv4
      router-id 2.2.2.2
      auto-cost reference-bandwidth 2000
      passive-interface default
      redistribute ospfv3 leaked match internal
      redistribute ospfv3 leaked match external
      redistribute ospfv3 leaked match nssa-external
      lsa limit 3333 warning limit 85 percent exceed-action warn
   !
   address-family ipv6
      router-id 3.3.3.3
      bfd adjacency state any
      auto-cost reference-bandwidth 2000
      passive-interface default
      redistribute ospfv3 leaked match internal
      redistribute ospfv3 leaked match external
      redistribute ospfv3 leaked match nssa-external
      lsa limit 4444 warning limit 88 percent incident-count limit 4 incident-count clear-timeout 8 minutes
```

### Router BGP

ASN Notation: asplain

#### Router BGP Summary

| BGP AS | Router ID |
| ------ | --------- |
| 65005 | 192.0.2.5 |

| BGP Tuning |
| ---------- |
| bgp additional-paths send backup |

#### Router BGP Peer Groups

##### evpn-overlay-peers

| Settings | Value |
| -------- | ----- |

##### IPV4-UNDERLAY-PEERS

| Settings | Value |
| -------- | ----- |

#### Router BGP EVPN Address Family

- Next-hop-unchanged is explicitly configured (default behaviour)
- Next-hop MPLS resolution Primary-RIB : tunnel-rib host5-rib

#### Router BGP IPv4 Labeled Unicast

##### General Settings

| Settings | Value |
| -------- | ----- |

##### IPv4 BGP-LU Peer-groups

| Peer-group | Activate | Route-map In | Route-map Out | RCF In | RCF Out | Peer-tag In | Peer-tag Out |
| ---------- | -------- | ------------ | ------------- | ------ | ------- | ----------- | ------------ |
| evpn-overlay-peers | True | - | - | - | - | - | - |
| IPV4-UNDERLAY-PEERS | True | - | - | - | - | - | - |

#### Router BGP Device Configuration

```eos
!
router bgp 65005
   router-id 192.0.2.5
   bgp additional-paths send backup
   neighbor IPV4-UNDERLAY-PEERS peer group
   neighbor evpn-overlay-peers peer group
   !
   address-family evpn
      bgp next-hop-unchanged
      next-hop mpls resolution ribs tunnel-rib host5-rib
   !
   address-family ipv4
      neighbor IPV4-UNDERLAY-PEERS activate
      neighbor evpn-overlay-peers activate
   !
   address-family ipv4 labeled-unicast
      neighbor IPV4-UNDERLAY-PEERS activate
      neighbor evpn-overlay-peers activate
   !
   address-family ipv6
      neighbor IPV4-UNDERLAY-PEERS activate
      neighbor evpn-overlay-peers activate
```

## Multicast

### Router Multicast

#### IP Router Multicast Summary

- IPv6 software forwarding is handled by the Linux kernel.

#### Router Multicast Device Configuration

```eos
!
router multicast
   !
   ipv6
      software-forwarding kernel
```

## VRF Instances

### VRF Instances Summary

| VRF Name | IP Routing |
| -------- | ---------- |
| FUTURE_IPV6_INTERFACES | enabled (ipv6 interface) |
| IPv6_ROUTING_ENABLED_VRF | disabled |
| MGMT | disabled |

### VRF Instances Device Configuration

```eos
!
vrf instance FUTURE_IPV6_INTERFACES
!
vrf instance IPv6_ROUTING_ENABLED_VRF
!
vrf instance MGMT
```
