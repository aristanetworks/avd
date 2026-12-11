---
status: proposed
date: 2026-12-11
---
<!--
  ~ Copyright (c) 2026 Arista Networks, Inc.
  ~ Use of this source code is governed by the Apache License 2.0
  ~ that can be found in the LICENSE file.
  -->

# Warn before enabling future error behavior

## Context

AVD uses future-behavior knobs to let users opt in to behavior planned for a future release. Some knobs make configurations that are currently
accepted raise an error. If the legacy path remains silent until such a knob becomes the default, users only discover the incompatibility when
upgrading to the release that enables the error.

## Decision

When adding a future-behavior knob whose enabled path raises an error, emit an `AristaAvdFutureBehaviorWarning` on every corresponding
soon-to-be-breaking path while the knob is disabled.

The warning must identify the incompatible configuration and, when known, the AVD version that will reject it. Tests must cover both paths:

1. With the knob disabled, the legacy behavior continues and emits the warning.
2. With the knob enabled, the same input raises the intended error.

`AristaAvdFutureBehaviorWarning` is a regular visible warning, not a deprecation warning. It must not be emitted when the future behavior does not
turn the accepted configuration into an error.

## Applicability and compatibility

Apply this decision to new future-behavior knobs that introduce errors and to existing unflipped error-handling knobs when they are updated. The
warning preserves current behavior; changing the behavior still follows the compatibility requirements in the
[SemVer contract](../../docs/versioning/semantic-versioning.md).
