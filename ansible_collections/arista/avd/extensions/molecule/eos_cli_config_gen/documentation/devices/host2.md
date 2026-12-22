# host2

## Table of Contents

- [Physical Location](#physical-location)
- [Management](#management)
  - [Banner](#banner)
  - [Management Interfaces](#management-interfaces)
  - [NTP](#ntp)
  - [PTP](#ptp)
  - [Management SSH](#management-ssh)
  - [Management API gNMI](#management-api-gnmi)
  - [Management CVX Summary](#management-cvx-summary)
  - [Management API HTTP](#management-api-http)
- [Management LDAP](#management-ldap)
  - [LDAP Server Defaults](#ldap-server-defaults)
  - [Management LDAP Device Configuration](#management-ldap-device-configuration)
- [CVX](#cvx)
  - [CVX Device Configuration](#cvx-device-configuration)
- [Authentication](#authentication)
  - [Enable Password](#enable-password)
  - [TACACS Servers](#tacacs-servers)
  - [IP TACACS Source Interfaces](#ip-tacacs-source-interfaces)
  - [RADIUS Server](#radius-server)
  - [IP RADIUS Source Interfaces](#ip-radius-source-interfaces)
  - [AAA Server Groups](#aaa-server-groups)
  - [AAA Authentication](#aaa-authentication)
  - [AAA Authorization](#aaa-authorization)
  - [AAA Accounting](#aaa-accounting)
- [Address Locking](#address-locking)
  - [Address Locking Summary](#address-locking-summary)
  - [Address Locking Device Configuration](#address-locking-device-configuration)
- [Management Security](#management-security)
  - [Management Security Summary](#management-security-summary)
  - [Management Security SSL Profiles](#management-security-ssl-profiles)
  - [Management Security Device Configuration](#management-security-device-configuration)
- [Prompt Device Configuration](#prompt-device-configuration)
- [DHCP Relay](#dhcp-relay)
  - [DHCP Relay Summary](#dhcp-relay-summary)
  - [DHCP Relay Device Configuration](#dhcp-relay-device-configuration)
- [Monitoring](#monitoring)
  - [TerminAttr Daemon](#terminattr-daemon)
  - [Logging](#logging)
  - [MCS Client Summary](#mcs-client-summary)
  - [SNMP](#snmp)
  - [Tap Aggregation](#tap-aggregation)
  - [SFlow](#sflow)
  - [Flow Tracking](#flow-tracking)
  - [Monitor Telemetry Postcard Policy](#monitor-telemetry-postcard-policy)
  - [Monitor Server Radius Summary](#monitor-server-radius-summary)
  - [Transceiver](#transceiver)
- [Monitor Connectivity](#monitor-connectivity)
  - [Global Configuration](#global-configuration)
  - [Monitor Connectivity Device Configuration](#monitor-connectivity-device-configuration)
- [Monitor Layer 1 Logging](#monitor-layer-1-logging)
  - [Monitor Layer 1 Device Configuration](#monitor-layer-1-device-configuration)
- [Hardware TCAM Profile](#hardware-tcam-profile)
  - [Custom TCAM Profiles](#custom-tcam-profiles)
  - [Hardware TCAM Device Configuration](#hardware-tcam-device-configuration)
- [Load Balance](#load-balance)
  - [Load Balance Cluster](#load-balance-cluster)
  - [Load Balance Configuration](#load-balance-configuration)
- [LLDP](#lldp)
  - [LLDP Summary](#lldp-summary)
  - [LLDP Device Configuration](#lldp-device-configuration)
- [LACP](#lacp)
  - [LACP Summary](#lacp-summary)
  - [LACP Device Configuration](#lacp-device-configuration)
- [Spanning Tree](#spanning-tree)
  - [Spanning Tree Summary](#spanning-tree-summary)
  - [Spanning Tree Device Configuration](#spanning-tree-device-configuration)
- [MAC Address Table](#mac-address-table)
  - [MAC Address Table Summary](#mac-address-table-summary)
  - [MAC Address Table Device Configuration](#mac-address-table-device-configuration)
- [Interfaces](#interfaces)
  - [Switchport Default](#switchport-default)
  - [Interface Defaults](#interface-defaults)
  - [DPS Interfaces](#dps-interfaces)
  - [VLAN Interfaces](#vlan-interfaces)
  - [VXLAN Interface](#vxlan-interface)
- [Switchport](#switchport)
  - [Switchport Port-security](#switchport-port-security)
- [Routing](#routing)
  - [Service Routing Configuration BGP](#service-routing-configuration-bgp)
  - [Service Routing Protocols Model](#service-routing-protocols-model)
  - [IP Routing](#ip-routing)
  - [IPv6 Routing](#ipv6-routing)
  - [Static Routes](#static-routes)
  - [ARP](#arp)
  - [Router Adaptive Virtual Topology](#router-adaptive-virtual-topology)
  - [Router OSPF](#router-ospf)
  - [Router OSPFv3](#router-ospfv3)
  - [Router ISIS](#router-isis)
  - [Router BGP](#router-bgp)
  - [PBR Policy Maps](#pbr-policy-maps)
- [BFD](#bfd)
  - [Router BFD](#router-bfd)
  - [BFD Interfaces](#bfd-interfaces)
- [Monitor Loop Protection](#monitor-loop-protection)
  - [Monitor Loop Protection Configuration](#monitor-loop-protection-configuration)
- [Monitor Security Awake](#monitor-security-awake)
  - [Nucleus](#nucleus)
  - [Monitor Security Awake Device Configuration](#monitor-security-awake-device-configuration)
- [MPLS](#mpls)
  - [MPLS and LDP](#mpls-and-ldp)
  - [MPLS RSVP](#mpls-rsvp)
  - [MPLS Device Configuration](#mpls-device-configuration)
- [Queue Monitor](#queue-monitor)
  - [Queue Monitor Length](#queue-monitor-length)
  - [Queue Monitor Streaming](#queue-monitor-streaming)
  - [Queue Monitor Configuration](#queue-monitor-configuration)
- [Multicast](#multicast)
  - [IP IGMP Snooping](#ip-igmp-snooping)
  - [Router Multicast](#router-multicast)
  - [PIM Sparse Mode](#pim-sparse-mode)
- [Filters](#filters)
  - [AS Path Lists](#as-path-lists)
- [802.1X Port Security](#8021x-port-security)
  - [802.1X Summary](#8021x-summary)
- [VRF Instances](#vrf-instances)
  - [VRF Instances Summary](#vrf-instances-summary)
  - [VRF Instances Device Configuration](#vrf-instances-device-configuration)
- [Platform](#platform)
  - [Platform Summary](#platform-summary)
  - [Platform Device Configuration](#platform-device-configuration)
- [Application Traffic Recognition](#application-traffic-recognition)
  - [Applications](#applications)
  - [Router Application-Traffic-Recognition Device Configuration](#router-application-traffic-recognition-device-configuration)
  - [Router Path-selection](#router-path-selection)
- [Router L2 VPN](#router-l2-vpn)
  - [Router L2 VPN Summary](#router-l2-vpn-summary)
  - [Router L2 VPN Device Configuration](#router-l2-vpn-device-configuration)
- [IP DHCP Relay](#ip-dhcp-relay)
  - [IP DHCP Relay Summary](#ip-dhcp-relay-summary)
  - [IP DHCP Relay Device Configuration](#ip-dhcp-relay-device-configuration)
- [IPv6 DHCP Relay](#ipv6-dhcp-relay)
  - [IPv6 DHCP Relay Summary](#ipv6-dhcp-relay-summary)
  - [IPv6 DHCP Relay Device Configuration](#ipv6-dhcp-relay-device-configuration)
- [IP DHCP Snooping](#ip-dhcp-snooping)
  - [IP DHCP Snooping Device Configuration](#ip-dhcp-snooping-device-configuration)
- [IP NAT](#ip-nat)
  - [NAT Pools](#nat-pools)
  - [NAT Synchronization](#nat-synchronization)
  - [IP NAT Device Configuration](#ip-nat-device-configuration)
- [IP Software Forwarding](#ip-software-forwarding)
  - [IP Software Forwarding Summary](#ip-software-forwarding-summary)
  - [IP Software Forwarding Configuration](#ip-software-forwarding-configuration)
- [Errdisable](#errdisable)
  - [Errdisable Summary](#errdisable-summary)
- [MACsec](#macsec)
  - [MACsec Summary](#macsec-summary)
  - [MACsec Device Configuration](#macsec-device-configuration)
  - [Traffic Policies information](#traffic-policies-information)
- [Quality Of Service](#quality-of-service)
  - [QOS](#qos)
  - [Priority Flow Control](#priority-flow-control)
- [STUN](#stun)
  - [STUN Server](#stun-server)
  - [STUN Device Configuration](#stun-device-configuration)
- [Schedule](#schedule)
  - [Schedule Config](#schedule-config)
  - [Schedule Device Configuration](#schedule-device-configuration)

## Physical Location

| Site | Location | Row | Rack | Rack Unit |
| ---- | -------- | --- | ---- | --------- |
| - | - | - | A01 | - |

## Management

### Banner

#### Login Banner

```text
!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
!***!!!Unauthorized access prohibited!!!***!
!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
EOF
```

#### MOTD Banner

```text
.         Switch       : $(hostname)                            .
.         Site         : DC1                      .
.         Type info for information about the device            .
.         Type help for information about the aliases           .
EOF
```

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

### NTP

#### NTP Summary

##### NTP Authentication

- Authentication enabled

#### NTP Device Configuration

```eos
!
ntp authenticate
```

### PTP

#### PTP Summary

| Clock ID | Source IP | Priority 1 | Priority 2 | TTL | Domain | Mode | Forward V1 | Forward Unicast | Free Running Enabled |
| -------- | --------- | ---------- | ---------- | --- | ------ | ---- | ---------- | --------------- | -------------------- |
| - | - | - | - | - | - | - | False | - | True |

#### PTP Device Configuration

```eos
!
ptp free-running
no ptp monitor sequence-id
```

### Management SSH

#### VRFs

| VRF | Enabled | IPv4 ACL | IPv6 ACL |
| --- | ------- | -------- | -------- |
| mgt | True | ACL-SSH-VRF | - |
| default | False | ACL-SSH | - |

#### Authentication Settings

| Authentication protocols | Empty passwords |
| ------------------------ | --------------- |
| keyboard-interactive, public-key | permit |

#### Other SSH Settings

| Idle Timeout | Login Timeout | Connection Limit | Max from a single Host | Ciphers | Key-exchange methods | MAC algorithms | Hostkey server algorithms |
| ------------ | ------------- | ---------------- | ---------------------- | ------- | -------------------- | -------------- | ------------------------- |
| 15 | 0 | 55 | - | aes256-cbc, aes256-ctr, aes256-gcm@openssh.com | ecdh-sha2-nistp521 | hmac-sha2-512, hmac-sha2-512-etm@openssh.com | ecdsa-nistp256, ecdsa-nistp521, dsa |

#### Management SSH Device Configuration

```eos
!
management ssh
   ip access-group ACL-SSH-VRF vrf mgt in
   ip access-group ACL-SSH in
   idle-timeout 15
   cipher aes256-cbc aes256-ctr aes256-gcm@openssh.com
   key-exchange ecdh-sha2-nistp521
   mac hmac-sha2-512 hmac-sha2-512-etm@openssh.com
   hostkey server dsa ecdsa-nistp256 ecdsa-nistp521
   connection limit 55
   authentication empty-passwords permit
   shutdown
   no login timeout
   hostkey server cert sshkey.cert
   !
   vrf mgt
      no shutdown
```

### Management API gNMI

#### Management API gNMI Summary

| Transport | SSL Profile | VRF | Notification Timestamp | ACL | Port | Authorization Requests |
| --------- | ----------- | --- | ---------------------- | --- | ---- | ---------------------- |
| MGMT | - | MGMT | last-change-time | ACL-GNMI | 6030 | - |
| MONITORING | - | MONITORING | last-change-time | - | 6031 | - |

#### Management API gNMI Device Configuration

```eos
!
management api gnmi
   transport grpc MGMT
      vrf MGMT
      ip access-group ACL-GNMI
   !
   transport grpc MONITORING
      port 6031
      vrf MONITORING
```

### Management CVX Summary

| Shutdown | CVX Servers |
| -------- | ----------- |
| True | - |

#### Management CVX Device Configuration

```eos
!
management cvx
   shutdown
```

### Management API HTTP

#### Management API HTTP Summary

| HTTP | HTTPS | UNIX-Socket | Default Services | Session Timeout |
| ---- | ----- | ----------- | ---------------- | --------------- |
| True | False | False | False | 1440 minutes |

#### Management API HTTP Device Configuration

```eos
!
management api http-commands
   no protocol https
   protocol http
   no protocol unix-socket
   no default-services
   no shutdown
```

## Management LDAP

### LDAP Server Defaults

| Setting | Value |
| ------- | ----- |
| Search Username | cn=ldap-admin,dc=example,dc=com |

### Management LDAP Device Configuration

```eos
!
management ldap
   server defaults
      search username cn=ldap-admin,dc=example,dc=com password <removed>
```

## CVX

CVX is disabled

### CVX Device Configuration

```eos
!
cvx
   shutdown
   !
   service mcs
      shutdown
   !
   service openstack
      shutdown
   !
   service vxlan
      shutdown
```

## Authentication

### Enable Password

md5 encrypted enable password is configured

#### Enable Password Device Configuration

```eos
!
enable password 5 <removed>
!
```

### TACACS Servers

#### TACACS Servers

| VRF | TACACS Servers | Single-Connection | Timeout |
| --- | -------------- | ----------------- | ------- |
| default | 10.10.10.159 | False | - |

#### TACACS Servers Device Configuration

```eos
!
tacacs-server host 10.10.10.159 key 8a <removed>
```

### IP TACACS Source Interfaces

#### IP TACACS Source Interfaces

| VRF | Source Interface Name |
| --- | --------------------- |
| default | Loopback10 |
| TEST1 | Loopback3 |
| mgmt | Loopback1 |

#### IP TACACS Source Interfaces Device Configuration

```eos
!
ip tacacs vrf mgmt source-interface Loopback1
!
ip tacacs vrf TEST1 source-interface Loopback3
!
ip tacacs vrf default source-interface Loopback10
```

### RADIUS Server

- Attribute 32 is included in access requests using format 'myformat'

#### RADIUS Server Device Configuration

```eos
!
radius-server attribute 32 include-in-access-req format myformat
```

### IP RADIUS Source Interfaces

#### IP RADIUS Source Interfaces

| VRF | Source Interface Name |
| --- | --------------- |
| default | Loopback1 |
| BLAH | Loopback10 |
| MGMT | Management1 |
| abc | Loopback10 |

#### IP RADIUS Source Interfaces Device Configuration

```eos
!
ip radius vrf default source-interface Loopback1
!
ip radius vrf abc source-interface Loopback10
!
ip radius vrf BLAH source-interface Loopback10
!
ip radius vrf MGMT source-interface Management1
```

### AAA Server Groups

#### AAA Server Groups Summary

| Server Group Name | Type | VRF | IP address | TLS Enabled | TLS Port |
| ----------------- | ---- | --- | ---------- | ----------- | -------- |
| TACACS | tacacs+ | MGMT | 10.10.11.157 | - | - |

#### AAA Server Groups Device Configuration

```eos
!
aaa group server tacacs+ TACACS
   server 10.10.11.157 vrf MGMT
```

### AAA Authentication

#### AAA Authentication Summary

| Type | Sub-type | User Stores |
| ---- | -------- | ---------- |

Policy lockout has been enabled. After **3** failed login attempts within **1440** minutes, you'll be locked out for **300** minutes.

#### AAA Authentication Device Configuration

```eos
aaa authentication policy lockout failure 3 duration 300
!
```

### AAA Authorization

#### AAA Authorization Summary

| Type | User Stores |
| ---- | ----------- |

Authorization for configuration commands is disabled.

#### AAA Authorization Privilege Levels Summary

| Privilege Level | User Stores |
| --------------- | ----------- |
| all | group TACACS |

#### AAA Authorization Device Configuration

```eos
aaa authorization commands all default group TACACS
no aaa authorization config-commands
!
```

### AAA Accounting

#### AAA Accounting Summary

| Type | Commands | Record type | Groups | Logging |
| ---- | -------- | ----------- | ------ | ------- |
| Exec - Console | - | none | - | - |
| Commands - Console | all | none | - | - |
| Commands - Console | 0 | none | - | - |
| Exec - Default | - | none | - | - |
| System - Default | - | none | - | - |
| Dot1x - Default | - | start-stop | - | True |
| Commands - Default | all | none | - | - |
| Commands - Default | 0 | none | - | - |

#### AAA Accounting Device Configuration

```eos
aaa accounting exec console none
aaa accounting commands all console none
aaa accounting commands 0 console none
aaa accounting exec default none
aaa accounting system default none
aaa accounting dot1x default start-stop logging
aaa accounting commands all default none
aaa accounting commands 0 default none
```

## Address Locking

### Address Locking Summary

| Setting | Value |
| -------- | ----- |
| Disable IP locking on configured ports | False |

### Address Locking Device Configuration

```eos
!
address locking
```

## Management Security

### Management Security Summary

| Settings | Value |
| -------- | ----- |
| Reversible password encryption | aes-256-gcm |
| Signature verification | Enabled |

### Management Security SSL Profiles

| SSL Profile Name | TLS protocol accepted | Certificate filename | Key filename | Auto-Certificate Profile | Ciphers | CRLs | FIPS restrictions enabled |
| ---------------- | --------------------- | -------------------- | ------------ | ------------------------ | ------- | ---- | ------------------------- |
| cipher-v1.0-v1.3 | - | - | - | - | v1.0 to v1.2: SHA256:SHA384<br>v1.3: TLS_AES_256_GCM_SHA384:TLS_CHACHA20_POLY1305_SHA256 | - | - |

### Management Security Device Configuration

```eos
!
management security
   signature-verification extension
   password encryption reversible aes-256-gcm
   !
   ssl profile cipher-v1.0-v1.3
      cipher v1.0 SHA256:SHA384
      cipher v1.3 TLS_AES_256_GCM_SHA384:TLS_CHACHA20_POLY1305_SHA256
```

## Prompt Device Configuration

```eos
!
prompt Test
```

## DHCP Relay

### DHCP Relay Summary

- DHCP Relay is enabled for tunnelled requests
- DHCP Relay is enabled for MLAG peer-link requests

| DHCP Relay Servers |
| ------------------ |
| dhcp-relay-server1 |
| dhcp-relay-server2 |

### DHCP Relay Device Configuration

```eos
!
dhcp relay
   server dhcp-relay-server1
   server dhcp-relay-server2
```

## Monitoring

### TerminAttr Daemon

#### TerminAttr Daemon Summary

| CV Compression | CloudVision Servers | VRF | Authentication | Smash Excludes | Sysdb Excludes | Ingest Exclude | Bypass AAA |
| -------------- | ------------------- | --- | -------------- | -------------- | -------------- | -------------- | ---------- |
| gzip | 10.20.20.3:9910 | - | - | - | - | - | False |
| gzip | 10.20.20.1:9910 | mgt | certs,/persist/secure/ssl/terminattr/DC1/certs/client.crt,/persist/secure/ssl/terminattr/DC1/keys/client.key,/persist/secure/ssl/terminattr/DC1/certs/ca.crt | - | - | - | False |
| gzip | 10.30.30.1:9910 | mgt | key,<removed> | - | - | - | False |
| gzip | 10.40.40.1:9910 | mgt | token,/tmp/tokenDC3 | - | - | - | False |
| gzip | 10.40.40.1:9910 | mgt | token-secure,/tmp/tokenDC4 | - | - | - | False |
| gzip | 10.20.20.2:9910 | mgt | certs,/persist/secure/ssl/terminattr/DC1/certs/client.crt,/persist/secure/ssl/terminattr/DC1/keys/client.key | - | - | - | False |
| gzip | 10.20.20.3:9910 | - | - | - | - | - | False |
| gzip | apiserver.arista.io:443 | - | key,<removed> | - | - | - | False |

#### TerminAttr Daemon Device Configuration

```eos
!
daemon TerminAttr
   exec /usr/bin/TerminAttr -cvopt ac7.addr=10.20.20.3:9910 -cvopt DC1.addr=10.20.20.1:9910 -cvopt DC1.auth=certs,/persist/secure/ssl/terminattr/DC1/certs/client.crt,/persist/secure/ssl/terminattr/DC1/keys/client.key,/persist/secure/ssl/terminattr/DC1/certs/ca.crt -cvopt DC1.vrf=mgt -cvopt DC1.sourceintf=Loopback10 -cvopt DC2.addr=10.30.30.1:9910 -cvopt DC2.auth=key,<removed> -cvopt DC2.vrf=mgt -cvopt DC2.sourceintf=Vlan500 -cvopt DC3.addr=10.40.40.1:9910 -cvopt DC3.auth=token,/tmp/tokenDC3 -cvopt DC3.vrf=mgt -cvopt DC3.sourceintf=Vlan500 -cvopt DC4.addr=10.40.40.1:9910 -cvopt DC4.auth=token-secure,/tmp/tokenDC4 -cvopt DC4.vrf=mgt -cvopt DC4.sourceip=10.10.10.10 -cvopt DC4.proxy=http://arista:arista@10.10.10.1:3128 -cvopt DC4.obscurekeyfile=True -cvopt DC4.sourceintf=Vlan500 -cvopt DC5.addr=10.20.20.2:9910 -cvopt DC5.auth=certs,/persist/secure/ssl/terminattr/DC1/certs/client.crt,/persist/secure/ssl/terminattr/DC1/keys/client.key -cvopt DC5.vrf=mgt -cvopt DC5.sourceintf=Loopback11 -cvopt DC6.addr=10.20.20.3:9910 -cvaddr=apiserver.arista.io:443 -cvauth=key,<removed> -taillogs -ipfix=false -sflow=false -flowdns -someflag
   no shutdown
```

### Logging

#### Logging Servers and Features Summary

| Type | Level |
| ---- | ----- |
| Console | disabled |
| Monitor | debugging |
| Buffer | disabled |
| Trap | alerts |
| Synchronous | disabled |

| Format Type | Setting |
| ----------- | ------- |
| Hostname | ipv4 |
| Sequence-numbers | false |
| RFC5424 | False |

| VRF | Source Interface |
| --- | ---------------- |
| - | Ethernet1 |

**Syslog facility value:** syslog

#### Logging Servers and Features Device Configuration

```eos
!
no logging repeat-messages
no logging buffered
logging trap alerts
no logging console
logging monitor debugging
no logging synchronous
logging format hostname ipv4
logging facility syslog
logging source-interface Ethernet1
!
logging event link-status global
```

### MCS Client Summary

MCS client is shutdown

| Secondary CVX cluster | Server Hosts | VRF | Source Interface | Enabled |
| --------------------- | ------------ | --- | ---------------- | ------- |
| default | - | - | Management0 | False |

#### MCS Client Device Configuration

```eos
!
mcs client
   shutdown
   !
   cvx secondary default
      shutdown
      source-interface Management0
```

### SNMP

#### SNMP Configuration Summary

| Contact | Location | SNMP Traps | State |
| ------- | -------- | ---------- | ----- |
| - | - | All | Disabled |

#### SNMP Device Configuration

```eos
!
no snmp-server enable traps
```

### Tap Aggregation

#### Tap Aggregation Summary

| Settings | Values |
| -------- | ------ |
| Mode Exclusive | True |
| Mode Exclusive No-Errdisable | Ethernet1/1, Ethetnet 42/1, Port-Channel200 |
| Mac Timestamp | Replace Source-Mac |
| Mac FCS Append | True |

#### Tap Aggregation Device Configuration

```eos
!
tap aggregation
   mode exclusive
   mode exclusive no-errdisable Ethernet1/1
   mode exclusive no-errdisable Ethetnet 42/1
   mode exclusive no-errdisable Port-Channel200
   mac timestamp replace source-mac
   mac fcs append
```

### SFlow

#### SFlow Summary

sFlow is disabled.

Egress sFlow is enabled on all interfaces by default.

#### SFlow Device Configuration

```eos
!
sflow source 1.1.1.1
sflow interface egress enable default
```

### Flow Tracking

#### Flow Tracking Sampled

| Sample Size | Minimum Sample Size | Hardware Offload for IPv4 | Hardware Offload for IPv6 | Encapsulations |
| ----------- | ------------------- | ------------------------- | ------------------------- | -------------- |
| 666 | default | enabled | enabled | - |

##### Trackers Summary

| Tracker Name | Record Export On Inactive Timeout | Record Export On Interval | MPLS | Number of Exporters | Applied On | Table Size |
| ------------ | --------------------------------- | ------------------------- | ---- | ------------------- | ---------- | ---------- |
| T21 | 3666 | 5666 | True | 0 | - | - |

##### Exporters Summary

| Tracker Name | Exporter Name | Collector IP/Host | Collector Port | Local Interface |
| ------------ | ------------- | ----------------- | -------------- | --------------- |

#### Flow Tracking mirror-on-drop

| Sample Limit Size | Encapsulations |
| ----------------- | -------------- |
| default | mpls |

##### Trackers Summary

| Tracker Name | Record Export On Inactive Timeout | Record Export On Interval | Number of Exporters |
| ------------ | --------------------------------- | ------------------------- | ------------------- |
| T1 | 3666 | 5666 | 0 |

#### Flow Tracking Device Configuration

```eos
!
flow tracking mirror-on-drop
   tracker T1
      record export on inactive timeout 3666
      record export on interval 5666
!
flow tracking sampled
   sample 666
   hardware offload ipv4 ipv6
   tracker T21
      record export on inactive timeout 3666
      record export on interval 5666
      record export mpls
```

### Monitor Telemetry Postcard Policy

#### Monitor Telemetry Postcard Policy Configuration

```eos
!
monitor telemetry postcard policy
   disabled
   ingress sample tcp-udp-checksum value 65000 mask 0xffff
   marker vxlan
   ingress collection gre source 10.3.3.3 destination 10.3.3.4
```

### Monitor Server Radius Summary

#### Server Probe Settings

| Setting | Value |
| ------- | ----- |
| Probe method | status-server |

#### Monitor Server Radius Device Configuration

```eos
!
monitor server radius
   probe method status-server
```

### Transceiver

Transceiver dom-threshold file: default

## Monitor Connectivity

### Global Configuration

#### Interface Sets

| Name | Interfaces |
| ---- | ---------- |
| GLOBAL_SET2 | Ethernet1 |
| HOST_SET2 | Loopback2-4, Loopback10-12 |

#### Probing Configuration

| Enabled | Interval | Default Interface Set | Address Only |
| ------- | -------- | --------------------- | ------------ |
| False | 5 | HOST_SET2 | False |

### Monitor Connectivity Device Configuration

```eos
!
monitor connectivity
   interval 5
   shutdown
   interface set GLOBAL_SET2 Ethernet1
   interface set HOST_SET2 Loopback2-4, Loopback10-12
   local-interfaces HOST_SET2 default
```

## Monitor Layer 1 Logging

| Layer 1 Event | Logging |
| ------------- | ------- |

### Monitor Layer 1 Device Configuration

```eos
!
monitor layer1
```

## Hardware TCAM Profile

TCAM profile **`default`** is active

### Custom TCAM Profiles

Following TCAM profiles are configured on device:

- Profile Name: `MY_TCAM_PROFILE`

### Hardware TCAM Device Configuration

```eos
!
hardware tcam
   profile MY_TCAM_PROFILE
Thisisnotaidealinput
   !
```

## Load Balance

### Load Balance Cluster

| Setting | Value |
| ------- | ----- |
| Forwarding Type | bridged encapsulation vxlan ipv4 |
| Destination Grouping | prefix length 10 |
| Load-balance Method Flow Round-robin | False |
| Flow Monitor | False |

### Load Balance Configuration

```eos
!
load-balance cluster
   forwarding type bridged encapsulation vxlan ipv4
   destination grouping prefix length 10
```

## LLDP

### LLDP Summary

#### LLDP Global Settings

| Enabled | Management Address | Management VRF | Timer | Hold-Time | Re-initialization Timer | Drop Received Tagged Packets |
| ------- | ------------------ | -------------- | ----- | --------- | ----------------------- | ---------------------------- |
| False | - | Default | 30 | 120 | 2 | - |

### LLDP Device Configuration

```eos
!
no lldp run
```

## LACP

### LACP Summary

| Port-id range | Rate-limit default | System-priority |
| ------------- | ------------------ | --------------- |
| - | True | 0 |

### LACP Device Configuration

```eos
!
lacp system-priority 0
lacp rate-limit default
```

## Spanning Tree

### Spanning Tree Summary

STP mode: **rstp**

#### Global Spanning-Tree Settings

- Global RSTP priority: 8192
- Global BPDU Guard for Edge ports is enabled.
- Global BPDU Filter for Edge ports is enabled.

### Spanning Tree Device Configuration

```eos
!
spanning-tree mode rstp
spanning-tree edge-port bpduguard default
spanning-tree edge-port bpdufilter default
no spanning-tree bpduguard rate-limit default
spanning-tree priority 8192
```

## MAC Address Table

### MAC Address Table Summary

- Logging MAC address interface flapping is Disabled

### MAC Address Table Device Configuration

```eos
!
no mac address-table notification host-flap logging
```

## Interfaces

### Switchport Default

#### Switchport Defaults Summary

- Default Switchport Mode: routed
- Default Switchport Phone Trunk: tagged phone
- Default Switchport Phone QOS trust mode: dscp

#### Switchport Default Device Configuration

```eos
!
switchport default mode routed
!
switchport default phone trunk tagged phone
!
switchport default phone qos trust dscp
```

### Interface Defaults

#### Interface Defaults Summary

- Default Ethernet Interface Shutdown: False

#### Interface Defaults Device Configuration

```eos
!
interface defaults
   ethernet
      no shutdown
```

### DPS Interfaces

#### DPS Interfaces Summary

| Interface | IP address | IPv6 addresses | Shutdown | MTU | Flow tracker(s) | TCP MSS Ceiling |
| --------- | ---------- | -------------- | -------- | --- | --------------- | --------------- |
| Dps1 | 192.168.42.42/24 | - | False | 666 | Sampled: FT-S | - |

#### DPS Interfaces Device Configuration

```eos
!
interface Dps1
   description Test DPS Interface
   no shutdown
   mtu 666
   flow tracker sampled FT-S
   ip address 192.168.42.42/24
```

### VLAN Interfaces

#### VLAN Interfaces Summary

| Interface | Description | VRF | MTU | Shutdown |
| --------- | ----------- | --- | --- | -------- |
| Vlan85 | SVI Description | default | - | - |
| Vlan1000 | Vlan with minimal ospfv3 configurations | default | - | - |
| Vlan1001 | Test VLAN with both ospfv3 and ipv6_ospf configurations | default | - | - |
| Vlan1002 | Test OSPFv3 without passive-interface settings | default | - | - |
| Vlan1003 | OSPFv3 BFD disabled at interface level | default | - | - |
| Vlan1004 | OSPFv3 address-family BFD without area configuration | default | - | - |
| Vlan1005 | OSPFv3 IPv6 BFD disabled at address-family level | default | - | - |
| Vlan1006 | OSPFv3 IPv6 BFD disabled as IPv4 address-family level gets precedence | default | - | - |

##### IPv4

| Interface | VRF | IP Address | IP Address Virtual | IP Router Virtual Address | ACL In | ACL Out |
| --------- | --- | ---------- | ------------------ | ------------------------- | ------ | ------- |
| Vlan85 | default | 10.10.84.1/24 | - | - | - | - |
| Vlan1000 | default | - | - | - | - | - |
| Vlan1001 | default | - | - | - | - | - |
| Vlan1002 | default | - | - | - | - | - |
| Vlan1003 | default | - | - | - | - | - |
| Vlan1004 | default | - | - | - | - | - |
| Vlan1005 | default | - | - | - | - | - |
| Vlan1006 | default | - | - | - | - | - |

##### OSPFv3

| Interface | OSPFv3 Passive Interface | OSPFv3 Network Point to Point | OSPFv3 BFD | OSPFv3 Cost | OSPFv3 IPv4 BFD | OSPFv3 IPv4 Area | OSPFv3 IPv4 Cost | OSPFv3 IPv6 BFD | OSPFv3 IPv6 Area | OSPFv3 IPv6 Cost |
| --------- | ------------------------ | ----------------------------- | ---------- | ----------- | --------------- | ---------------- | ---------------- | --------------- | ---------------- | ---------------- |
| Vlan85 | True | True | - | - | True | 0.0.0.0 | 10 | True | 1000 | 20 |
| Vlan1000 | False | - | True | - | - | 1000 | - | - | 0.0.0.0 | - |
| Vlan1001 | True | True | - | 30 | - | 1000 | - | - | 0.0.0.0 | - |
| Vlan1002 | - | - | - | - | - | 0.0.0.0 | - | - | 0.0.0.0 | - |
| Vlan1003 | - | - | False | - | - | - | - | - | - | 50 |
| Vlan1004 | - | - | - | - | False | - | - | True | - | - |
| Vlan1005 | - | - | - | - | - | - | - | False | - | - |
| Vlan1006 | - | - | - | - | True | - | - | - | - | - |

##### ISIS

| Interface | ISIS Instance | ISIS BFD | ISIS Metric | Mode | ISIS Circuit Type | Hello Padding | ISIS Authentication Mode |
| --------- | ------------- | -------- | ----------- | ---- | ----------------- | ------------- | ------------------------ |
| Vlan85 | EVPN_UNDERLAY | - | - | - | - | False | sha |

#### VLAN Interfaces Device Configuration

```eos
!
interface Vlan85
   description SVI Description
   ip address 10.10.84.1/24
   bfd interval 500 min-rx 500 multiplier 5
   bfd echo
   no mpls ldp igp sync
   no mpls ip
   ospfv3 passive-interface
   ospfv3 network point-to-point
   ospfv3 ipv4 bfd
   ospfv3 ipv4 cost 10
   ospfv3 ipv4 area 0.0.0.0
   ospfv3 ipv6 bfd
   ospfv3 ipv6 cost 20
   ospfv3 ipv6 area 1000
   isis enable EVPN_UNDERLAY
   no isis hello padding
   isis authentication mode sha key-id 2
   isis authentication key 0 password
!
interface Vlan1000
   description Vlan with minimal ospfv3 configurations
   ospfv3 bfd
   no ospfv3 passive-interface
   ospfv3 ipv4 area 1000
   ospfv3 ipv6 area 0.0.0.0
!
interface Vlan1001
   description Test VLAN with both ospfv3 and ipv6_ospf configurations
   ospfv3 passive-interface
   ospfv3 cost 30
   ospfv3 network point-to-point
   ospfv3 ipv4 area 1000
   ospfv3 ipv6 area 0.0.0.0
!
interface Vlan1002
   description Test OSPFv3 without passive-interface settings
   ospfv3 ipv4 area 0.0.0.0
   ospfv3 ipv6 area 0.0.0.0
!
interface Vlan1003
   description OSPFv3 BFD disabled at interface level
   no ospfv3 bfd
   ospfv3 ipv6 cost 50
!
interface Vlan1004
   description OSPFv3 address-family BFD without area configuration
   no ospfv3 ipv4 bfd
   ospfv3 ipv6 bfd
!
interface Vlan1005
   description OSPFv3 IPv6 BFD disabled at address-family level
   no ospfv3 ipv6 bfd
!
interface Vlan1006
   description OSPFv3 IPv6 BFD disabled as IPv4 address-family level gets precedence
   ospfv3 ipv4 bfd
```

### VXLAN Interface

#### VXLAN Interface Summary

| Setting | Value |
| ------- | ----- |
| Shutdown | True |
| UDP port | 4789 |
| VXLAN flood-lists learning from data-plane | Disabled |
| Qos dscp propagation encapsulation | Disabled |
| Qos ECN propagation | Disabled |
| Qos map dscp to traffic-class decapsulation | Disabled |
| Multicast headend-replication | Disabled |

##### VLAN to VNI, Flood List and Multicast Group Mappings

| VLAN | VNI | Flood List | Multicast Group |
| ---- | --- | ---------- | --------------- |
| 111,113,115-118 | 10111,10113,10115-10118 | - | - |
| 110 | 10110 | - | 239.9.1.4 |
| 111 | - | 10.1.1.10<br/>10.1.1.11 | - |

#### VXLAN Interface Device Configuration

```eos
!
interface Vxlan1
   shutdown
   vxlan vlan 110 vni 10110
   vxlan vlan 111,113,115-118 vni 10111,10113,10115-10118
   vxlan vlan 111 flood vtep 10.1.1.10 10.1.1.11
   vxlan vlan 110 multicast group 239.9.1.4
   no vxlan qos ecn propagation
   no vxlan qos dscp propagation encapsulation
   no vxlan qos map dscp to traffic-class decapsulation
```

## Switchport

### Switchport Port-security

#### Switchport Port-security Summary

| Settings | Value |
| -------- | ----- |
| Mac-address Aging | True |

#### Switchport Port-security Device Configuration

```eos
!
switchport port-security mac-address aging
```

## Routing

### Service Routing Configuration BGP

BGP no equals default disabled

```eos
```

### Service Routing Protocols Model

Single agent routing protocol model enabled

```eos
!
service routing protocols model ribd
```

### IP Routing

#### IP Routing Summary

| VRF | Routing Enabled |
| --- | --------------- |
| default | False |
| MGMT | True |

#### IP Routing Device Configuration

```eos
!
no ip routing
no ip icmp redirect
ip routing vrf MGMT
```

### IPv6 Routing

#### IPv6 Routing Summary

| VRF | Routing Enabled |
| --- | --------------- |
| default | False |
| MGMT | False |

### Static Routes

#### Static Routes Summary

| VRF | Destination Prefix | Next Hop IP | Exit interface | Administrative Distance | Tag | Route Name | Metric |
| --- | ------------------ | ----------- | -------------- | ----------------------- | --- | ---------- | ------ |
| MGMT | 0.0.0.0/0 | 10.73.255.2 | - | 1 | - | - | - |

#### Static Routes Device Configuration

```eos
!
ip route vrf MGMT 0.0.0.0/0 10.73.255.2
```

### ARP

ARP cache persistency is enabled.

#### ARP Device Configuration

```eos
!
arp persistent
```

### Router Adaptive Virtual Topology

#### Router Adaptive Virtual Topology Summary

Topology role: edge

VXLAN gateway: Enabled

#### Router Adaptive Virtual Topology Configuration

```eos
!
router adaptive-virtual-topology
   topology role edge gateway vxlan
```

### Router OSPF

#### Router OSPF Summary

| Process ID | Router ID | Default Passive Interface | No Passive Interface | BFD | Max LSA | Default Information Originate | Log Adjacency Changes Detail | Auto Cost Reference Bandwidth | Maximum Paths | MPLS LDP Sync Default | Distribute List In |
| ---------- | --------- | ------------------------- | -------------------- | --- | ------- | ----------------------------- | ---------------------------- | ----------------------------- | ------------- | --------------------- | ------------------ |
| 701 | 10.255.0.2 | disabled | - | disabled | default | disabled | disabled | - | - | - | - |

#### Router OSPF Segment Routing

| Process ID | Adjacency Segment Allocation | Shutdown |
| ---------- | ---------------------------- | -------- |
| 701 | sr-peers | True |

##### OSPF Prefix Segments

| Process ID | Prefix | Index |
| ---------- | ------ | ----- |
| 701 | 192.0.2.0/24 | 300 |

#### Router OSPF Device Configuration

```eos
!
router ospf 701
   router-id 10.255.0.2
   segment-routing mpls
      shutdown
      prefix-segment 192.0.2.0/24 index 300
      adjacency-segment allocation sr-peers
```

### Router OSPFv3

#### VRF: default

| Parameter | Value |
| --------- | ----- |
| Router ID | - |
| BFD Default | True |
| BFD Adjacency State Any | True |
| Passive Interface Default | True |
| Auto Cost Reference Bandwidth | - |
| LSA Limit | 20000 |
| LSA Disabled Time | 30 minutes |
| LSA Incident Count Limit | 10 |
| LSA Incident Count Clear Timeout | 20 minutes |
| LSA Warning Limit | 80 percent |
| LSA Exceed Action Warn | - |
| SPF Timers (initial/min hold/max wait, msec) | - |
| LSA RX Min Interval (msec) | - |
| LSA TX Delay (initial/min/max, msec) | - |
| Graceful Restart | True |
| Grace Period | - |
| Graceful Restart Helper | - |

##### Address Family IPv4

###### Redistribution

| Source Protocol | Include Leaked | Route Map |
| --------------- | -------------- | --------- |
| bgp | - | - |
| connected | - | - |
| isis | - | - |
| ospfv3 leaked | True | - |
| static | - | - |

##### Address Family IPv6

###### Redistribution

| Source Protocol | Include Leaked | Route Map |
| --------------- | -------------- | --------- |
| bgp | - | - |
| connected | - | - |
| dhcp | - | - |
| isis | - | - |
| ospfv3 leaked | True | - |
| static | - | - |

#### VRF: FULL

##### Address Family IPv4

| Parameter | Value |
| --------- | ----- |
| Router ID | 3.3.3.3 |
| BFD Default | True |
| BFD Adjacency State Any | True |
| Passive Interface Default | True |
| Auto Cost Reference Bandwidth | 500 |
| LSA Limit | 5000 |
| LSA Disabled Time | - |
| LSA Incident Count Limit | - |
| LSA Incident Count Clear Timeout | - |
| LSA Warning Limit | 70 percent |
| LSA Exceed Action Warn | True |
| SPF Timers (initial/min hold/max wait, msec) | - |
| LSA RX Min Interval (msec) | - |
| LSA TX Delay (initial/min/max, msec) | - |
| Graceful Restart | - |
| Grace Period | - |
| Graceful Restart Helper | - |

###### Redistribution

| Source Protocol | Include Leaked | Route Map |
| --------------- | -------------- | --------- |
| bgp | True | - |
| connected | True | - |
| isis level-2 | True | - |
| ospfv3 leaked match internal | True | map2 |
| ospfv3 leaked match external | True | map2 |
| ospfv3 leaked match nssa-external | True | map2 |

##### Address Family IPv6

| Parameter | Value |
| --------- | ----- |
| Router ID | 4.4.4.4 |
| BFD Default | True |
| BFD Adjacency State Any | True |
| Passive Interface Default | True |
| Auto Cost Reference Bandwidth | 500 |
| LSA Limit | 6000 |
| LSA Disabled Time | 15 minutes |
| LSA Incident Count Limit | 4 |
| LSA Incident Count Clear Timeout | 12 minutes |
| LSA Warning Limit | 75 percent |
| LSA Exceed Action Warn | - |
| SPF Timers (initial/min hold/max wait, msec) | - |
| LSA RX Min Interval (msec) | - |
| LSA TX Delay (initial/min/max, msec) | - |
| Graceful Restart | False |
| Grace Period | - |
| Graceful Restart Helper | - |

###### Redistribution

| Source Protocol | Include Leaked | Route Map |
| --------------- | -------------- | --------- |
| bgp | True | - |
| connected | True | - |
| isis level-2 | True | - |
| ospfv3 leaked match internal | True | map2 |
| ospfv3 leaked match external | True | map2 |
| ospfv3 leaked match nssa-external | True | map2 |

#### VRF: MGMT

| Parameter | Value |
| --------- | ----- |
| Router ID | 2.2.2.2 |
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

##### Address Family IPv4

| Parameter | Value |
| --------- | ----- |
| Router ID | - |
| BFD Default | - |
| BFD Adjacency State Any | - |
| Passive Interface Default | False |
| Auto Cost Reference Bandwidth | - |
| LSA Limit | 4100 |
| LSA Disabled Time | 9 minutes |
| LSA Incident Count Limit | - |
| LSA Incident Count Clear Timeout | - |
| LSA Warning Limit | - |
| LSA Exceed Action Warn | - |
| SPF Timers (initial/min hold/max wait, msec) | - |
| LSA RX Min Interval (msec) | - |
| LSA TX Delay (initial/min/max, msec) | - |
| Graceful Restart | True |
| Grace Period | - |
| Graceful Restart Helper | - |

###### Redistribution

| Source Protocol | Include Leaked | Route Map |
| --------------- | -------------- | --------- |
| bgp | - | - |
| connected | - | - |
| isis | - | - |
| ospfv3 leaked | True | - |
| static | - | - |

##### Address Family IPv6

| Parameter | Value |
| --------- | ----- |
| Router ID | - |
| BFD Default | - |
| BFD Adjacency State Any | - |
| Passive Interface Default | True |
| Auto Cost Reference Bandwidth | - |
| SPF Timers (initial/min hold/max wait, msec) | - |
| LSA RX Min Interval (msec) | - |
| LSA TX Delay (initial/min/max, msec) | - |
| Graceful Restart | True |
| Grace Period | - |
| Graceful Restart Helper | False |

###### Redistribution

| Source Protocol | Include Leaked | Route Map |
| --------------- | -------------- | --------- |
| bgp | - | - |
| connected | - | - |
| dhcp | - | - |
| isis | - | - |
| ospfv3 leaked | True | - |
| static | - | - |

#### VRF: Test

##### Address Family IPv4

| Parameter | Value |
| --------- | ----- |
| Router ID | 1.1.1.1 |
| BFD Default | - |
| BFD Adjacency State Any | - |
| Passive Interface Default | - |
| Auto Cost Reference Bandwidth | - |
| SPF Timers (initial/min hold/max wait, msec) | - |
| LSA RX Min Interval (msec) | - |
| LSA TX Delay (initial/min/max, msec) | - |
| Graceful Restart | False |
| Grace Period | - |
| Graceful Restart Helper | True |

###### Redistribution

| Source Protocol | Include Leaked | Route Map |
| --------------- | -------------- | --------- |
| ospfv3 leaked | True | - |
| ospfv3 leaked match external | True | - |
| ospfv3 leaked match nssa-external | True | - |

##### Address Family IPv6

| Parameter | Value |
| --------- | ----- |
| Router ID | - |
| BFD Default | - |
| BFD Adjacency State Any | - |
| Passive Interface Default | True |
| Auto Cost Reference Bandwidth | - |
| SPF Timers (initial/min hold/max wait, msec) | - |
| LSA RX Min Interval (msec) | - |
| LSA TX Delay (initial/min/max, msec) | - |
| Graceful Restart | True |
| Grace Period | 25 |
| Graceful Restart Helper | True |

###### Redistribution

| Source Protocol | Include Leaked | Route Map |
| --------------- | -------------- | --------- |
| ospfv3 leaked | True | - |
| ospfv3 leaked match external | True | - |
| ospfv3 leaked match nssa-external | True | - |

#### VRF: Test_VRF

| Parameter | Value |
| --------- | ----- |
| Router ID | 1.1.1.1 |
| BFD Default | - |
| BFD Adjacency State Any | - |
| Passive Interface Default | True |
| Auto Cost Reference Bandwidth | 1000 |
| LSA Limit | 4500 |
| LSA Disabled Time | 7 minutes |
| LSA Incident Count Limit | 2 |
| LSA Incident Count Clear Timeout | 5 minutes |
| LSA Warning Limit | - |
| LSA Exceed Action Warn | - |
| SPF Timers (initial/min hold/max wait, msec) | - |
| LSA RX Min Interval (msec) | - |
| LSA TX Delay (initial/min/max, msec) | - |
| Graceful Restart | - |
| Grace Period | - |
| Graceful Restart Helper | - |

#### VRF: WARN_FALSE

| Parameter | Value |
| --------- | ----- |
| Router ID | - |
| BFD Default | - |
| BFD Adjacency State Any | - |
| Passive Interface Default | - |
| Auto Cost Reference Bandwidth | - |
| LSA Limit | 8000 |
| LSA Disabled Time | - |
| LSA Incident Count Limit | - |
| LSA Incident Count Clear Timeout | - |
| LSA Warning Limit | 65 percent |
| LSA Exceed Action Warn | False |
| SPF Timers (initial/min hold/max wait, msec) | - |
| LSA RX Min Interval (msec) | - |
| LSA TX Delay (initial/min/max, msec) | - |
| Graceful Restart | - |
| Grace Period | - |
| Graceful Restart Helper | - |

#### VRF: WARN_ONLY

| Parameter | Value |
| --------- | ----- |
| Router ID | - |
| BFD Default | - |
| BFD Adjacency State Any | - |
| Passive Interface Default | - |
| Auto Cost Reference Bandwidth | - |
| LSA Limit | 8000 |
| LSA Disabled Time | - |
| LSA Incident Count Limit | - |
| LSA Incident Count Clear Timeout | - |
| LSA Warning Limit | 65 percent |
| LSA Exceed Action Warn | True |
| SPF Timers (initial/min hold/max wait, msec) | - |
| LSA RX Min Interval (msec) | - |
| LSA TX Delay (initial/min/max, msec) | - |
| Graceful Restart | - |
| Grace Period | - |
| Graceful Restart Helper | - |

#### VRF: ZERO_LIMIT

| Parameter | Value |
| --------- | ----- |
| Router ID | - |
| BFD Default | - |
| BFD Adjacency State Any | - |
| Passive Interface Default | - |
| Auto Cost Reference Bandwidth | - |
| LSA Limit | 0 |
| LSA Disabled Time | - |
| LSA Incident Count Limit | - |
| LSA Incident Count Clear Timeout | - |
| LSA Warning Limit | - |
| LSA Exceed Action Warn | - |
| SPF Timers (initial/min hold/max wait, msec) | - |
| LSA RX Min Interval (msec) | - |
| LSA TX Delay (initial/min/max, msec) | - |
| Graceful Restart | True |
| Grace Period | 22 |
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
| Graceful Restart | - |
| Grace Period | - |
| Graceful Restart Helper | False |

#### VRF: data

| Parameter | Value |
| --------- | ----- |
| Router ID | 2.2.2.2 |
| BFD Default | - |
| BFD Adjacency State Any | - |
| Passive Interface Default | True |
| Auto Cost Reference Bandwidth | - |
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
| Auto Cost Reference Bandwidth | 1000 |
| LSA Limit | 7000 |
| LSA Disabled Time | - |
| LSA Incident Count Limit | 3 |
| LSA Incident Count Clear Timeout | 6 minutes |
| LSA Warning Limit | 90 percent |
| LSA Exceed Action Warn | - |
| SPF Timers (initial/min hold/max wait, msec) | - |
| LSA RX Min Interval (msec) | - |
| LSA TX Delay (initial/min/max, msec) | - |
| Graceful Restart | - |
| Grace Period | - |
| Graceful Restart Helper | - |

###### Redistribution

| Source Protocol | Include Leaked | Route Map |
| --------------- | -------------- | --------- |
| bgp | - | map1 |
| connected | - | map1 |
| isis | - | map1 |
| ospfv3 leaked | True | map1 |
| static | True | map1 |

##### Address Family IPv6

| Parameter | Value |
| --------- | ----- |
| Router ID | - |
| BFD Default | - |
| BFD Adjacency State Any | - |
| Passive Interface Default | - |
| Auto Cost Reference Bandwidth | 1000 |
| LSA Limit | 8000 |
| LSA Disabled Time | - |
| LSA Incident Count Limit | - |
| LSA Incident Count Clear Timeout | - |
| LSA Warning Limit | 65 percent |
| LSA Exceed Action Warn | True |
| SPF Timers (initial/min hold/max wait, msec) | - |
| LSA RX Min Interval (msec) | - |
| LSA TX Delay (initial/min/max, msec) | - |
| Graceful Restart | - |
| Grace Period | - |
| Graceful Restart Helper | - |

###### Redistribution

| Source Protocol | Include Leaked | Route Map |
| --------------- | -------------- | --------- |
| bgp | - | map1 |
| connected | - | map1 |
| dhcp | - | map1 |
| isis | - | map1 |
| ospfv3 leaked | True | map1 |
| static | - | map1 |

#### Router OSPFv3 Device Configuration

```eos
!
router ospfv3 vrf FULL
   address-family ipv4
      router-id 3.3.3.3
      bfd default
      bfd adjacency state any
      auto-cost reference-bandwidth 500
      passive-interface default
      redistribute bgp include leaked
      redistribute connected include leaked
      redistribute isis include leaked level-2
      redistribute ospfv3 leaked match internal route-map map2
      redistribute ospfv3 leaked match external route-map map2
      redistribute ospfv3 leaked match nssa-external route-map map2
      lsa limit 5000 warning limit 70 percent exceed-action warn
   !
   address-family ipv6
      router-id 4.4.4.4
      bfd default
      bfd adjacency state any
      auto-cost reference-bandwidth 500
      passive-interface default
      redistribute bgp include leaked
      redistribute connected include leaked
      redistribute isis include leaked level-2
      redistribute ospfv3 leaked match internal route-map map2
      redistribute ospfv3 leaked match external route-map map2
      redistribute ospfv3 leaked match nssa-external route-map map2
      lsa limit 6000 warning limit 75 percent disabled-time 15 minutes incident-count limit 4 incident-count clear-timeout 12 minutes
!
router ospfv3 vrf MGMT
   router-id 2.2.2.2
   auto-cost reference-bandwidth 100
   !
   address-family ipv4
      redistribute bgp
      redistribute connected
      redistribute isis
      redistribute ospfv3 leaked
      redistribute static
      lsa limit 4100 disabled-time 9 minutes
      graceful-restart
   !
   address-family ipv6
      passive-interface default
      redistribute bgp
      redistribute dhcp
      redistribute connected
      redistribute isis
      redistribute ospfv3 leaked
      redistribute static
      graceful-restart
      no graceful-restart-helper
!
router ospfv3 vrf Test
   address-family ipv4
      router-id 1.1.1.1
      redistribute ospfv3 leaked
      redistribute ospfv3 leaked match external
      redistribute ospfv3 leaked match nssa-external
      graceful-restart-helper
   !
   address-family ipv6
      passive-interface default
      redistribute ospfv3 leaked
      redistribute ospfv3 leaked match external
      redistribute ospfv3 leaked match nssa-external
      graceful-restart grace-period 25
      graceful-restart-helper
!
router ospfv3 vrf Test_VRF
   router-id 1.1.1.1
   auto-cost reference-bandwidth 1000
   passive-interface default
   lsa limit 4500 disabled-time 7 minutes incident-count limit 2 incident-count clear-timeout 5 minutes
!
router ospfv3 vrf WARN_FALSE
   lsa limit 8000 warning limit 65 percent
!
router ospfv3 vrf WARN_ONLY
   lsa limit 8000 warning limit 65 percent exceed-action warn
!
router ospfv3 vrf ZERO_LIMIT
   lsa limit 0
   graceful-restart grace-period 22
   !
   address-family ipv4
      no graceful-restart-helper
!
router ospfv3 vrf data
   router-id 2.2.2.2
   passive-interface default
   !
   address-family ipv4
      auto-cost reference-bandwidth 1000
      redistribute bgp route-map map1
      redistribute connected route-map map1
      redistribute isis route-map map1
      redistribute ospfv3 leaked route-map map1
      redistribute static include leaked route-map map1
      lsa limit 7000 warning limit 90 percent incident-count limit 3 incident-count clear-timeout 6 minutes
   !
   address-family ipv6
      auto-cost reference-bandwidth 1000
      redistribute bgp route-map map1
      redistribute dhcp route-map map1
      redistribute connected route-map map1
      redistribute isis route-map map1
      redistribute ospfv3 leaked route-map map1
      redistribute static route-map map1
      lsa limit 8000 warning limit 65 percent exceed-action warn
!
router ospfv3
   bfd default
   bfd adjacency state any
   passive-interface default
   lsa limit 20000 warning limit 80 percent disabled-time 30 minutes incident-count limit 10 incident-count clear-timeout 20 minutes
   graceful-restart
   !
   address-family ipv4
      redistribute bgp
      redistribute connected
      redistribute isis
      redistribute ospfv3 leaked
      redistribute static
   !
   address-family ipv6
      redistribute bgp
      redistribute dhcp
      redistribute connected
      redistribute isis
      redistribute ospfv3 leaked
      redistribute static
```

### Router ISIS

#### Router ISIS Summary

| Settings | Value |
| -------- | ----- |
| Instance | EVPN_UNDERLAY |
| Net-ID | 49.0001.0001.0001.0001.00 |
| Type | level-2 |
| Router-ID | 192.168.255.3 |
| Log Adjacency Changes | True |
| SR MPLS Enabled | False |
| SPF Interval | 250 seconds |

#### ISIS Route Timers

| Settings | Value |
| -------- | ----- |
| Local Convergence Delay | 10000 milliseconds |

#### ISIS Interfaces Summary

| Interface | ISIS Instance | ISIS Metric | Interface Mode |
| --------- | ------------- | ----------- | -------------- |
| Vlan85 | EVPN_UNDERLAY | - | - |

#### ISIS IPv4 Address Family Summary

| Settings | Value |
| -------- | ----- |
| IPv4 Address-family Enabled | True |

#### Tunnel Source

| Source Protocol | RCF |
| --------------- | --- |
| BGP Labeled-Unicast | - |

#### ISIS IPv6 Address Family Summary

| Settings | Value |
| -------- | ----- |
| IPv6 Address-family Enabled | True |
| BFD All-interfaces | True |
| TI-LFA SRLG Enabled | True |

#### Router ISIS Device Configuration

```eos
!
router isis EVPN_UNDERLAY
   net 49.0001.0001.0001.0001.00
   router-id ipv4 192.168.255.3
   is-type level-2
   log-adjacency-changes
   timers local-convergence-delay protected-prefixes
   set-overload-bit on-startup wait-for-bgp
   spf-interval 250
   authentication mode sha key-id 5 rx-disabled level-1
   authentication mode shared-secret profile test2 algorithm md5 rx-disabled level-2
   authentication key 0 password
   !
   address-family ipv4 unicast
      tunnel source-protocol bgp ipv4 labeled-unicast
   !
   address-family ipv6 unicast
      bfd all-interfaces
      fast-reroute ti-lfa srlg
   !
   segment-routing mpls
      shutdown
```

### Router BGP

ASN Notation: asplain

#### Router BGP Summary

| BGP AS | Router ID |
| ------ | --------- |
| 65101 | - |

| BGP Tuning |
| ---------- |
| graceful-restart |
| no graceful-restart-helper |
| no bgp additional-paths receive |
| no bgp additional-paths send |
| no bgp default ipv4-unicast |
| no bgp default ipv4-unicast transport ipv6 |
| bgp route-reflector preserve-attributes |

#### Route Distinguisher

| Address Families | Range |
| ---------------- | ----- |
| - | 25-29 |

#### Router BGP EVPN Address Family

##### EVPN Peer Groups

| Peer Group | Activate | Route-map In | Route-map Out | Peer-tag In | Peer-tag Out | Encapsulation | Next-hop-self Source Interface |
| ---------- | -------- | ------------ | ------------- | ----------- | ------------ | ------------- | ------------------------------ |
| EVPN-OVERLAY-PEERS | True | - | - | - | - | default | - |
| MLAG-IPv4-UNDERLAY-PEER | False | - | - | - | - | default | - |

##### EVPN Neighbor Default Encapsulation

| Neighbor Default Encapsulation | Next-hop-self Source Interface |
| ------------------------------ | ------------------------------ |
| path-selection | - |

##### EVPN Host Flapping Settings

| State | Window | Threshold | Expiry Timeout |
| ----- | ------ | --------- | -------------- |
| Enabled | - | - | 20 Seconds |

##### EVPN DCI Gateway Summary

| Settings | Value |
| -------- | ----- |
| L3 Gateway Configured | True |
| L3 Gateway Inter-domain | True |

#### Router BGP IPv4 Labeled Unicast

##### General Settings

| Settings | Value |
| -------- | ----- |
| Graceful-restart | Enabled |

#### BGP LU RIB

| RIB | Enabled | Route-map |
| --- | ------- | --------- |
| IP | True | RM-test2 |
| Tunnel | True | - |

#### Router BGP VPN-IPv6 Address Family

#### Router BGP Path-Selection Address Family

#### Router BGP VRFs

| VRF | Route-Distinguisher | Redistribute | Graceful Restart |
| --- | ------------------- | ------------ | ---------------- |
| VRF01 | 10.50.64.15:30003 (Remote Domain: 10.50.64.15:30003) | - | - |
| VRF02 | - (Remote Domain: 10.50.64.15:30006) | - | - |
| VRF03 | - | connected | - |

#### Router BGP Device Configuration

```eos
!
router bgp 65101
   bgp labeled-unicast rib ip route-map RM-test2 tunnel
   no bgp default ipv4-unicast
   no bgp default ipv4-unicast transport ipv6
   graceful-restart
   no graceful-restart-helper
   bgp route-reflector preserve-attributes
   no bgp additional-paths receive
   no bgp additional-paths send
   neighbor default received attribute discard 10-23
   neighbor default send-community large
   bgp redistribute-internal
   redistribute connected include leaked route-map RM-CONN-2-BGP
   redistribute isis level-2 include leaked rcf RCF_CONN_2_BGP()
   redistribute ospf match internal include leaked route-map RM_BGP_EVPN
   redistribute ospf match external include leaked route-map RM_BGP_EVPN
   redistribute ospfv3 match internal include leaked route-map RM-CONN-2-BGP
   redistribute static route-map RM-STATIC-2-BGP
   redistribute dynamic rcf RCF_CONN_2_BGP()
   !
   route-distinguisher
      assignment auto range 25 29
   !
   address-family evpn
      no bgp additional-paths send
      neighbor default encapsulation path-selection
      neighbor EVPN-OVERLAY-PEERS activate
      no neighbor MLAG-IPv4-UNDERLAY-PEER activate
      neighbor default next-hop-self received-evpn-routes route-type ip-prefix inter-domain
      host-flap detection expiry timeout 20 seconds
   !
   address-family ipv4
      bgp additional-paths install ecmp-primary
      no bgp additional-paths send
      bgp redistribute-internal
      redistribute bgp leaked
      redistribute connected route-map RM_BGP_EVPN_IPV4
      redistribute dynamic rcf RCF_BGP_EVPN_IPV4()
      redistribute isis level-1 include leaked rcf Address_Family_IPV4_ISIS()
      redistribute ospf include leaked route-map RM_BGP_EVPN_IPV4
      redistribute ospfv3 match internal include leaked route-map RM_BGP_EVPN_IPV4
      redistribute ospf match external include leaked route-map RM_BGP_EVPN_IPV4
      redistribute ospf match nssa-external 1 include leaked route-map RM_BGP_EVPN_IPV4
      redistribute static include leaked route-map RM_BGP_EVPN_IPV4
   !
   address-family ipv4 labeled-unicast
      bgp additional-paths send any
      graceful-restart
   !
   address-family ipv4 multicast
      redistribute ospf match internal route-map AFIPV4M_OSPF_INTERNAL
      redistribute ospfv3 route-map AFIPV4M_OSPFV3
      redistribute ospf match external route-map AFIPV4M_OSPF_EXTERNAL
   !
   address-family ipv6
      bgp additional-paths install
      bgp additional-paths send ecmp limit 8
      no bgp redistribute-internal
      redistribute attached-host route-map RM-Address_Family_IPV6_Attached-Host
      redistribute dhcp route-map RM-Address_Family_IPV6_DHCP
      redistribute connected route-map RM-Address_Family_IPV6_Connected
      redistribute dynamic rcf RCF_Address_Family_IPV6_Dynamic()
      redistribute user rcf RCF_Address_Family_IPV6_User()
      redistribute isis include leaked route-map RM-Address_Family_IPV6_ISIS
      redistribute ospfv3 match internal include leaked route-map RM-REDISTRIBUTE-OSPF-INTERNAL
      redistribute ospfv3 match external include leaked
      redistribute ospfv3 match nssa-external 1 include leaked route-map RM-REDISTRIBUTE-OSPF-NSSA-EXTERNAL
      redistribute static include leaked rcf RCF_IPV6_STATIC_TO_BGP()
   !
   address-family ipv6 labeled-unicast
      no bgp additional-paths send
   !
   address-family ipv6 multicast
      redistribute isis rcf Router_BGP_Isis()
      redistribute ospf match internal route-map RM-address_family_ipv6_multicast-OSPF
      redistribute ospfv3 match internal route-map RM-address_family_ipv6_multicast-OSPFv3
   !
   address-family path-selection
      no bgp additional-paths send
   !
   address-family vpn-ipv6
      domain identifier 65000:0
   !
   vrf VRF01
      rd evpn domain all 10.50.64.15:30003
   !
   vrf VRF02
      rd evpn domain remote 10.50.64.15:30006
   !
   vrf VRF03
      redistribute connected
```

### PBR Policy Maps

#### PBR Policy Maps Summary

##### POLICY_DROP_THEN_NEXTHOP

| Class | Index | Drop | Nexthop | Recursive |
| ----- | ----- | ---- | ------- | --------- |
| CLASS_DROP | 10 | True | - | - |
| CLASS_NEXTHOP | 20 | - | 172.30.1.2 | True |
| NO_ACTION | - | - | - | - |

#### PBR Policy Maps Device Configuration

```eos
!
policy-map type pbr POLICY_DROP_THEN_NEXTHOP
   10 class CLASS_DROP
      drop
   !
   20 class CLASS_NEXTHOP
      set nexthop recursive 172.30.1.2
   !
   class NO_ACTION
```

## BFD

### Router BFD

#### Router BFD Device Configuration

```eos
!
router bfd
   session stats snapshot interval dangerous 8
```

### BFD Interfaces

| Interface | Interval | Minimum RX | Multiplier | Echo |
| --------- | -------- | ---------- | ---------- | ---- |
| Vlan85 | 500 | 500 | 5 | True |

## Monitor Loop Protection

| Enabled | Disabled-time | Protect vlan | Rate-limit | Transmit-interval | Disabled Interfaces |
| ------- | ------------- | ------------ | ---------- | ----------------- | ------------------- |
| False | 100 | 1000-1100 | 100 | 10 | - |

### Monitor Loop Protection Configuration

```eos ####
!
monitor loop-protection
   shutdown
   protect vlan 1000-1100
   rate-limit 100
   transmit-interval 10
   disabled-time 100
```

## Monitor Security Awake

| Disabled | Flow Table Size Entries | Ipfix Listener Port | Monitor Point Identifier | Unknown Udp Ndr Application | Topic |
| -------- | ----------------------- | ------------------- | ------------------------ | --------------------------- | ----- |
| True | - | 4739 | - | False | - |

### Nucleus

| Name | Local Interface | Destination IP | Port | SSL Profile |
| ---- | --------------- | -------------- | ---- | ----------- |
| NUCLEUS-B.EXAMPLE.COM | - | 192.0.2.22 | - | - |
| nucleus-a.example.com | - | - | - | - |

### Monitor Security Awake Device Configuration

```eos
!
monitor security awake
   nucleus NUCLEUS-B.EXAMPLE.COM
      destination 192.0.2.22
   disabled
```

## MPLS

### MPLS and LDP

#### MPLS and LDP Summary

| Setting | Value |
| -------- | ---- |
| MPLS IP Enabled | True |
| LDP Enabled | False |
| LDP Router ID | - |
| LDP Interface Disabled Default | False |
| LDP Transport-Address Interface | - |
| ICMP TTL-Exceeded Tunneling Enabled | True |

### MPLS RSVP

#### MPLS RSVP Summary

| Setting | Value |
| ------- | ----- |
| Refresh interval | 4 |
| Authentication type | - |
| Authentication sequence-number window | - |
| Authentication active index | 766 |
| SRLG | Enabled |
| Preemption method | hard |
| Fast reroute mode | node-protection |
| Fast reroute reversion | - |
| Fast reroute  bypass tunnel optimization interval | - |
| Hitless restart | Active |
| Hitless restart recovery timer | - |
| P2MP | True |
| Shutdown | False |

##### RSVP Graceful Restart

| Role | Recovery timer | Restart timer |
| ---- | -------------- | ------------- |
| Helper | - | - |
| Speaker | - | - |

### MPLS Device Configuration

```eos
!
mpls ip
!
mpls ldp
   shutdown
!
mpls icmp ttl-exceeded tunneling
!
mpls rsvp
   refresh interval 4
   authentication index 766 active
   fast-reroute mode node-protection
   srlg
   preemption method hard
   !
   hitless-restart
   !
   graceful-restart role helper
   !
   graceful-restart role speaker
   !
   p2mp
   no shutdown
```

## Queue Monitor

### Queue Monitor Length

| Enabled | Logging Interval | Default Thresholds High | Default Thresholds Low | Notifying | TX Latency | CPU Thresholds High | CPU Thresholds Low | Mirroring Enabled | Mirror destinations |
| ------- | ---------------- | ----------------------- | ---------------------- | --------- | ---------- | ------------------- | ------------------ | ----------------- | ------------------ |
| True | - | 100 | - | disabled | disabled | 200000 | - | - | Tunnel |

### Queue Monitor Streaming

| Enabled | IP Access Group | IPv6 Access Group | Max Connections | VRF |
| ------- | --------------- | ----------------- | --------------- | --- |
| False | - | - | - | - |

### Queue Monitor Configuration

```eos
!
queue-monitor length
no queue-monitor length notifying
queue-monitor length default threshold 100
queue-monitor length cpu threshold 200000
!
queue-monitor length mirror destination tunnel mode gre source 1.1.1.1 destination 3.3.3.3 ttl 200 dscp 45 protocol 0xFFFF vrf VRF10
!
queue-monitor streaming
   shutdown
```

## Multicast

### IP IGMP Snooping

#### IP IGMP Snooping Summary

| IGMP Snooping | Fast Leave | Interface Restart Query | Proxy | Restart Query Interval | Robustness Variable |
| ------------- | ---------- | ----------------------- | ----- | ---------------------- | ------------------- |
| Disabled | False | - | False | - | - |

| Querier Enabled | IP Address | Query Interval | Max Response Time | Last Member Query Interval | Last Member Query Count | Startup Query Interval | Startup Query Count | Version |
| --------------- | ---------- | -------------- | ----------------- | -------------------------- | ----------------------- | ---------------------- | ------------------- | ------- |
| False | - | - | - | - | - | - | - | - |

##### IP IGMP Snooping Vlan Summary

| Vlan | IGMP Snooping | Fast Leave | Max Groups | Proxy |
| ---- | ------------- | ---------- | ---------- | ----- |
| 20 | False | - | - | - |
| 30 | False | - | - | - |

#### IP IGMP Snooping Device Configuration

```eos
!
no ip igmp snooping
no ip igmp snooping fast-leave
no ip igmp snooping vlan 20
no ip igmp snooping vlan 30
no ip igmp snooping querier
```

### Router Multicast

#### IP Router Multicast Summary

- Multipathing operates deterministically by selecting the same-colored upstream routers.
- IPv4 software forwarding is handled by the Linux kernel.

#### Router Multicast Device Configuration

```eos
!
router multicast
   ipv4
      multipath deterministic color
      software-forwarding kernel
```

### PIM Sparse Mode

#### Router PIM Sparse Mode

##### IP Sparse Mode Information

BFD enabled: False

Make-before-break: True

##### IP Sparse Mode VRFs

| VRF Name | SSM Range ACL | BFD Enabled | Make-before-break | Register Local Interface |
| -------- | ------------- | ----------- | ----------------- | ------------------------ |
| MCAST_VRF1 | standard | False | True | - |

##### Router Multicast Device Configuration

```eos
!
router pim sparse-mode
   ipv4
      make-before-break
   !
   vrf MCAST_VRF1
      ipv4
         ssm range standard
         make-before-break
```

## Filters

### AS Path Lists

#### AS Path Lists Summary

| List Name | Type | Match | Origin |
| --------- | ---- | ----- | ------ |

#### AS Path Lists Device Configuration

```eos
!
```

## 802.1X Port Security

### 802.1X Summary

#### 802.1X Global

| System Auth Control | Protocol LLDP Bypass | Dynamic Authorization | Dropped Packets Statistics |
| ------------------- | -------------------- | --------------------- | -------------------------- |
| True | True | True | - |

#### 802.1X Radius AV pair

| Type | Value | Auth Only |
| ---- | ----- | --------- |
| Service Type | - | - |
| Framed MTU | 1500 | - |
| LLDP System-name | - | No |
| LLDP System-description | - | No |
| DHCP Hostname | - | No |
| DHCP Parameter Request List | - | No |
| DHCP Vendor Class ID | - | No |

#### Dot1x Configuration

```eos
dot1x
   aaa unresponsive phone action apply cached-results
   aaa unresponsive action traffic allow
   radius av-pair service-type
   radius av-pair framed-mtu 1500
   radius av-pair lldp system-name
   radius av-pair lldp system-description
   radius av-pair dhcp hostname
   radius av-pair dhcp parameter-request-list
   radius av-pair dhcp vendor-class-id
!
dot1x system-auth-control
dot1x protocol lldp bypass
dot1x protocol bpdu bypass
dot1x dynamic-authorization
```

## VRF Instances

### VRF Instances Summary

| VRF Name | IP Routing |
| -------- | ---------- |
| MGMT | enabled |

### VRF Instances Device Configuration

```eos
!
vrf instance MGMT
```

## Platform

### Platform Summary

#### Platform Trident Summary

| Settings | Value |
| -------- | ----- |
| MMU Headroom-pool Limit | 557 bytes |

#### Platform Sand Summary

| Settings | Value |
| -------- | ----- |
| Default Multicast Replication | fabric-egress |

#### Platform FAP Summary

| Settings | Value |
| -------- | ----- |
| Buffering Egress Profile | balanced |
| VOQ Credit Rates Unified | False |

### Platform Device Configuration

```eos
!
platform fap buffering egress profile balanced
!
platform sand multicast replication default fabric-egress
!
platform trident mmu headroom-pool limit 557
```

## Application Traffic Recognition

### Applications

#### IPv4 Applications

| Name | Source Prefix | Destination Prefix | Protocols | Protocol Ranges | TCP Source Port Set | TCP Destination Port Set | UDP Source Port Set | UDP Destination Port Set | DSCP |
| ---- | ------------- | ------------------ | --------- | --------------- | ------------------- | ------------------------ | ------------------- | ------------------------ | ---- |
| user_defined_app1 | src_prefix_set1 | dest_prefix_set1 | udp, tcp | - | src_port_set1 | dest_port_set1 | - | - | 12-19 af43 af41 ef 1-4,6 32-33,34-35 11 56-57, 58 59-60, 61-62 |

#### Layer 4 Applications

| Name | Protocols | Protocol Ranges | TCP Source Port Set | TCP Destination Port Set | UDP Source Port Set | UDP Destination Port Set |
| ---- | --------- | --------------- | ------------------- | ------------------------ | ------------------- | ------------------------ |
| l4-app-1 | tcp, udp | - | src_port_set1 | dest_port_set1 | - | - |

### Router Application-Traffic-Recognition Device Configuration

```eos
!
application traffic recognition
   !
   application ipv4 user_defined_app1
      source prefix field-set src_prefix_set1
      destination prefix field-set dest_prefix_set1
      protocol tcp source port field-set src_port_set1 destination port field-set dest_port_set1
      protocol udp
      dscp 12-19 af43 af41 ef 1-4,6 32-33,34-35 11 56-57, 58 59-60, 61-62
   !
   application l4 l4-app-1
      protocol tcp source port field-set src_port_set1 destination port field-set dest_port_set1
      protocol udp
```

### Router Path-selection

#### MTU Discovery Summary

- MTU discovery for hosts on the LAN: Enabled

#### Router Path-selection Device Configuration

```eos
!
router path-selection
   mtu discovery hosts
```

## Router L2 VPN

### Router L2 VPN Summary

- VXLAN ARP Proxying is disabled for IPv4 addresses defined in the prefix-list pl-router-l2-vpn.

### Router L2 VPN Device Configuration

```eos
!
router l2-vpn
   arp proxy prefix-list pl-router-l2-vpn
```

## IP DHCP Relay

### IP DHCP Relay Summary

IP DHCP Relay Option 82 is enabled.

### IP DHCP Relay Device Configuration

```eos
!
ip dhcp relay information option
```

## IPv6 DHCP Relay

### IPv6 DHCP Relay Summary

Add RemoteID option 37 in format MAC address and interface name.

### IPv6 DHCP Relay Device Configuration

```eos
!
ipv6 dhcp relay option remote-id format %m:%p
```

## IP DHCP Snooping

IP DHCP Snooping is enabled

IP DHCP Snooping Circuit-ID Suboption: 10

IP DHCP Snooping Circuit-ID Format: %h:%p

### IP DHCP Snooping Device Configuration

```eos
!
ip dhcp snooping
ip dhcp snooping information option circuit-id type 10 format %h:%p
```

## IP NAT

### NAT Pools

| Pool Name | Pool Type | Prefix Length | Utilization Log Threshold | First-Last IP Addresses | First-Last Ports |
| --------- | --------- | ------------- | ------------------------- | ----------------------- | ---------------- |
| host2-pool | ip-port | 32 | - | - | - |

### NAT Synchronization

| Setting | Value |
| -------- | ----- |
| State | Enabled |
| Port Range Split | Enabled |

### IP NAT Device Configuration

```eos
!
!
ip nat pool host2-pool prefix-length 32
ip nat synchronization
```

## IP Software Forwarding

### IP Software Forwarding Summary

| Setting | Value |
| ------- | ----- |
| MTU Size | 9000 |

### IP Software Forwarding Configuration

```eos
ip software forwarding mtu 9000
```

## Errdisable

### Errdisable Summary

| Cause | Detection Enabled | Recovery Enabled | Recovery Interval (seconds) |
| ----- | ----------------- | ---------------- | --------------------------- |
| acl | False | - | - |
| arp-inspection | False | False | - |
| bpduguard | - | True | - |
| dot1x | False | - | - |
| dot1x-coa | False | - | - |
| dot1x-phone-classification | False | - | - |
| dot1x-session-replace | False | - | - |
| error-correction-encoding | False | - | - |
| hardware-speed-group | False | - | - |
| hitless-reload-down | - | False | - |
| interface-speed | False | - | - |
| internal-error | False | - | - |
| lacp-rate-limit | - | True | - |
| link-change | False | - | - |
| link-flap | - | True | - |
| no-internal-vlan | - | False | - |
| port-breakout | False | - | - |
| portchannelguard | - | True | - |
| portsec | - | True | - |
| storm-control | False | - | - |
| switchcard-unreachable | False | - | - |
| tapagg | False | False | - |
| transceiver-adapter | False | - | - |
| uplink-failure-detection | - | True | - |
| xcvr-misconfigured | False | - | - |
| xcvr-overheat | False | - | - |
| xcvr-power-unsupported | False | - | - |

```eos
!
no errdisable detect cause acl
no errdisable detect cause arp-inspection
no errdisable detect cause dot1x
no errdisable detect cause dot1x-coa
no errdisable detect cause dot1x-phone-classification
no errdisable detect cause dot1x-session-replace
no errdisable detect cause error-correction-encoding
no errdisable detect cause hardware-speed-group
no errdisable detect cause interface-speed
no errdisable detect cause internal-error
no errdisable detect cause link-change
no errdisable detect cause port-breakout
no errdisable detect cause storm-control
no errdisable detect cause switchcard-unreachable
no errdisable detect cause tapagg
no errdisable detect cause transceiver-adapter
no errdisable detect cause xcvr-misconfigured
no errdisable detect cause xcvr-overheat
no errdisable detect cause xcvr-power-unsupported
no errdisable recovery cause arp-inspection
errdisable recovery cause bpduguard
no errdisable recovery cause hitless-reload-down
errdisable recovery cause lacp-rate-limit
errdisable recovery cause link-flap
no errdisable recovery cause no-internal-vlan
errdisable recovery cause portchannelguard
errdisable recovery cause portsec
no errdisable recovery cause tapagg
errdisable recovery cause uplink-failure-detection
```

## MACsec

### MACsec Summary

License is not installed.

### MACsec Device Configuration

```eos
!
mac security
```

### Traffic Policies information

#### IPv6 Field Sets

| Field Set Name | IPv6 Prefixes | Excluded Prefixes |
| -------------- | ------------- | ----------------- |
| IPv6-DEMO-1 | 11:22:33:44:55:66:77:88/128<br/>dead::/64 | 22:33:44:55:66:77:88:11/128<br/>cafe::/32<br/>dead::/64 |
| IPv6-DEMO-2 | - | - |

#### Traffic Policies Device Configuration

```eos
!
traffic-policies
   field-set ipv6 prefix IPv6-DEMO-1
      11:22:33:44:55:66:77:88/128 dead::/64
      except 22:33:44:55:66:77:88:11/128 cafe::/32 dead::/64
   !
   field-set ipv6 prefix IPv6-DEMO-2
```

## Quality Of Service

### QOS

#### QOS Summary

QOS rewrite DSCP: **disabled**

##### QOS Mappings

| COS to Traffic Class mappings |
| ----------------------------- |
| 1 2 3 4 to traffic-class 2 |
| 3 to traffic-class 3 |

#### QOS Device Configuration

```eos
!
qos map cos 1 2 3 4 to traffic-class 2
qos map cos 3 to traffic-class 3
```

### Priority Flow Control

#### Global Settings

##### Priority Flow Control Watchdog Settings

| Action | Timeout | Recovery | Polling | Override Action Drop |
| ------ | ------- | -------- | ------- |
| errdisable | - | - | - | True |

```eos
priority-flow-control pause watchdog override action drop
```

## STUN

### STUN Server

| Server Local Interfaces | Bindings Timeout (s) | SSL Profile | SSL Connection Lifetime | Port |
| ----------------------- | -------------------- | ----------- | ----------------------- | ---- |
| Ethernet1 | - | - | 3 hours | 3478 |

### STUN Device Configuration

```eos
!
stun
   server
      local-interface Ethernet1
      ssl connection lifetime 3 hours
```

## Schedule

### Schedule Config

| Max Concurrent Jobs | Prepend Hostname Logfile |
| ------------------- | ------------------------ |
| - | False |

### Schedule Device Configuration

```eos
!
no schedule config prepend-hostname-logfile
```
