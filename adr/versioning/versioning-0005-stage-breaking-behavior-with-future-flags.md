---
status: accepted
date: 2026-12-02
---
<!--
  ~ Copyright (c) 2026 Arista Networks, Inc.
  ~ Use of this source code is governed by the Apache License 2.0
  ~ that can be found in the LICENSE file.
  -->

# Stage future AVD behavior with future flags

## Context

Future flags let users adopt behavior planned for a major AVD release while keeping legacy behavior as the current default.

## Decision

- Each flag controls one behavior and documents the AVD release that introduced it. Each namespace has an independent `opt_in_through` selector with
  no default. A supported `major.minor.patch` value enables flags introduced in that release or earlier in that namespace.
  Only minor releases in the current AVD major release are valid selector values.
- An explicit `true` or `false` overrides the selector. An omitted or `null` flag follows the selector and stays off if the selector does not enable it.
- Describe both behavior paths according to the [schema description guidance](../data-modeling/data-modeling-0002-describe-behavior-in-schema-descriptions.md).
- Resolve `avd_design_future` when generating facts and structured configuration. Pass `eos_config_future` through to structured configuration and resolve
  it when rendering EOS CLI or device documentation. Resolve flags without mutating the caller's inputs.
- When a flag introduces a validation error, warn users whose inputs still build with the flag off. Use `AristaAvdFutureBehaviorWarning` for AVD Design.
  Identify the affected input, explain how to fix it, and give the target major release when known. Update the warning whenever the rejection changes.
- Test both flag states and explicit overrides. For new validation, verify that the same input warns with the flag off and fails with it on.
  When the future behavior becomes unconditional, remove the flag, warning, and legacy path, and document the migration.
