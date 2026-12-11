---
status: accepted
date: 2026-12-09
---
<!--
  ~ Copyright (c) 2026 Arista Networks, Inc.
  ~ Use of this source code is governed by the Apache License 2.0
  ~ that can be found in the LICENSE file.
  -->

# Declare direct dependency ranges by API compatibility

## Context

PyAVD is a library. A compatible dependency release may still be affected by a vulnerability.

## Decision

PyAVD's published requirements declare the supported versions of its direct dependencies based on API compatibility. AVD uses checked-in CI lockfiles to record and update the versions it runs.
Deployments should use patched dependency versions within the supported ranges.
