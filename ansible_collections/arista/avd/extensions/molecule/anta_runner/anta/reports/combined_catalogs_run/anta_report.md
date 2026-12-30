# 📊 ANTA Report <a id="anta-report"></a>

**Table of Contents:**

- [ANTA Report](#anta-report)
  - [Test Results Summary](#test-results-summary)
    - [Summary Totals](#summary-totals)
    - [Summary Totals Device Under Test](#summary-totals-device-under-test)
    - [Summary Totals Per Category](#summary-totals-per-category)
  - [Test Results](#test-results)

## 📉 Test Results Summary <a id="test-results-summary"></a>

### 🔢 Summary Totals <a id="summary-totals"></a>

| Total Tests | ✅&nbsp;Success | ⏭️&nbsp;Skipped | ❌&nbsp;Failure | ❗&nbsp;Error |
| :- | :- | :- | :- | :- |
| 30 | 0 | 0 | 0 | 0 |

### 🔌 Summary Totals Device Under Test <a id="summary-totals-device-under-test"></a>

| Device | Total Tests | ✅&nbsp;Success | ⏭️&nbsp;Skipped | ❌&nbsp;Failure | ❗&nbsp;Error | Categories Skipped | Categories Failed |
| :- | :- | :- | :- | :- | :- | :- | :- |
| **dc2-leaf1a** | 30 | 0 | 0 | 0 | 0 | - | - |

### 🗂️ Summary Totals Per Category <a id="summary-totals-per-category"></a>

| Test Category | Total Tests | ✅&nbsp;Success | ⏭️&nbsp;Skipped | ❌&nbsp;Failure | ❗&nbsp;Error |
| :- | :- | :- | :- | :- | :- |
| **Configuration** | 2 | 0 | 0 | 0 | 0 |
| **Connectivity** | 1 | 0 | 0 | 0 | 0 |
| **Interfaces** | 7 | 0 | 0 | 0 | 0 |
| **Logging** | 1 | 0 | 0 | 0 | 0 |
| **MLAG** | 3 | 0 | 0 | 0 | 0 |
| **OSPF** | 2 | 0 | 0 | 0 | 0 |
| **Routing** | 1 | 0 | 0 | 0 | 0 |
| **Security** | 1 | 0 | 0 | 0 | 0 |
| **Software** | 3 | 0 | 0 | 0 | 0 |
| **STP** | 1 | 0 | 0 | 0 | 0 |
| **System** | 7 | 0 | 0 | 0 | 0 |
| **VXLAN** | 1 | 0 | 0 | 0 | 0 |

## 🧪 Test Results <a id="test-results"></a>

| Device | Categories | Test | Description | Result | Messages |
| :- | :- | :- | :- | :- | :- |
| dc2-leaf1a | Configuration | VerifyRunningConfigDiffs | Verifies there is no difference between the running-config and the startup-config. | Unset | - |
| dc2-leaf1a | Configuration | VerifyZeroTouch | Verifies ZeroTouch is disabled. | Unset | - |
| dc2-leaf1a | Connectivity | VerifyLLDPNeighbors | Verifies the connection status of the specified LLDP (Link Layer Discovery Protocol) neighbors. | Unset | - |
| dc2-leaf1a | Interfaces | VerifyIllegalLACP | Verifies there are no illegal LACP packets in port channels. | Unset | - |
| dc2-leaf1a | Interfaces | VerifyInterfaceDiscards | Verifies that the interfaces packet discard counters are equal to zero. | Unset | - |
| dc2-leaf1a | Interfaces | VerifyInterfaceErrDisabled | Verifies there are no interfaces in the errdisabled state. | Unset | - |
| dc2-leaf1a | Interfaces | VerifyInterfaceErrors | Verifies that the interfaces error counters are equal to zero. | Unset | - |
| dc2-leaf1a | Interfaces | VerifyInterfaceUtilization | Verifies that the utilization of interfaces is below a certain threshold. | Unset | - |
| dc2-leaf1a | Interfaces | VerifyInterfacesStatus | Verifies the operational states of specified interfaces to ensure they match expected configurations. | Unset | - |
| dc2-leaf1a | Interfaces | VerifyPortChannels | Verifies there are no inactive ports in port channels. | Unset | - |
| dc2-leaf1a | Logging | VerifyLoggingErrors | Verifies there are no syslog messages with a severity of ERRORS or higher. | Unset | - |
| dc2-leaf1a | MLAG | VerifyMlagConfigSanity | Verifies there are no MLAG config-sanity inconsistencies. | Unset | - |
| dc2-leaf1a | MLAG | VerifyMlagInterfaces | Verifies there are no inactive or active-partial MLAG ports. | Unset | - |
| dc2-leaf1a | MLAG | VerifyMlagStatus | Verifies the health status of the MLAG configuration. | Unset | - |
| dc2-leaf1a | OSPF | VerifyOSPFMaxLSA | Verifies all OSPF instances did not cross the maximum LSA threshold. | Unset | - |
| dc2-leaf1a | OSPF | VerifyOSPFNeighborState | Verifies all OSPF neighbors are in FULL state. | Unset | - |
| dc2-leaf1a | Routing | VerifyRoutingProtocolModel | Verifies the configured routing protocol model. | Unset | - |
| dc2-leaf1a | Security | VerifyAPIHttpsSSL | Verifies if the eAPI has a valid SSL profile. | Unset | - |
| dc2-leaf1a | Software | VerifyEOSExtensions | Verifies that all EOS extensions installed on the device are enabled for boot persistence. | Unset | - |
| dc2-leaf1a | Software | VerifyEOSVersion | Verifies the EOS version of the device. | Unset | - |
| dc2-leaf1a | Software | VerifyTerminAttrVersion | Verifies the TerminAttr version of the device. | Unset | - |
| dc2-leaf1a | STP | VerifySTPCounters | Verifies there is no errors in STP BPDU packets. | Unset | - |
| dc2-leaf1a | System | VerifyAgentLogs | Verifies there are no agent crash reports. | Unset | - |
| dc2-leaf1a | System | VerifyCoredump | Verifies there are no core dump files. | Unset | - |
| dc2-leaf1a | System | VerifyFileSystemUtilization | Verifies that no partition is utilizing more than 75% of its disk space. | Unset | - |
| dc2-leaf1a | System | VerifyMaintenance | Verifies that the device is not currently under or entering maintenance. | Unset | - |
| dc2-leaf1a | System | VerifyMemoryUtilization | Verifies whether the memory utilization is below 75%. | Unset | - |
| dc2-leaf1a | System | VerifyNTP | Verifies if NTP is synchronised. | Unset | - |
| dc2-leaf1a | System | VerifyReloadCause | Verifies the last reload cause of the device. | Unset | - |
| dc2-leaf1a | VXLAN | VerifyVxlanConfigSanity | Verifies there are no VXLAN config-sanity inconsistencies. | Unset | - |
