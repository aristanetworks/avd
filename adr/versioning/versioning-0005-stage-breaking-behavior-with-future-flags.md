---
status: proposed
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
- An explicit `true` or `false` overrides the selector. An omitted or `null` flag follows the selector and stays off if the selector does not enable it.
- Resolve `avd_design_future` when generating facts and structured configuration. Pass `eos_config_future` through to structured configuration and resolve
  it when rendering EOS CLI or device documentation. Resolve flags without mutating the caller's inputs.
- When a flag introduces a validation error, warn users whose inputs still build with the flag off. Use `AvdFutureBehaviorWarning` for AVD Design.
  Identify the affected input, explain how to fix it, and give the target major release when known. Update the warning whenever the rejection changes.
- Test both flag states and explicit overrides. For new validation, verify that the same input warns with the flag off and fails with it on.
  When the future behavior becomes unconditional, remove the flag, warning, and legacy path, and document the migration.

## References

- [AVD Design future schema](../../python-avd/pyavd/_eos_designs/schema/schema_fragments/avd_design_future.schema.yml)
- [EOS Config future schema](../../python-avd/pyavd/_eos_cli_config_gen/schema/schema_fragments/eos_config_future.schema.yml)
- [AVD 6.x release notes](../../docs/release-notes/6.x.x.md)
- [Future-behavior warnings](https://github.com/aristanetworks/avd/pull/7653)
