---
status: proposed
date: 2026-12-02
decision-type: prospective
decision-makers: [AVD maintainers]
---
<!--
  ~ Copyright (c) 2026 Arista Networks, Inc.
  ~ Use of this source code is governed by the Apache License 2.0
  ~ that can be found in the LICENSE file.
  -->

# Stage future AVD behavior with future flags

## Context

A future flag gates an AVD behavior that will become the default in a future major release.
The mechanism lets users adopt that behavior during the current major release while preserving legacy behavior for existing deployments.
It is not intended for optional features that will remain optional indefinitely.

## Decision

During the current major release, future behavior requires explicit user opt-in through either:

- The individual future flag set to `true`.
- The corresponding namespace's `opt_in_through` selector set to a release that includes the behavior.

Without either form of opt-in, legacy behavior remains in effect.

Keep the two namespaces independent:

- `avd_design_future` controls AVD Design behavior when generating facts and structured configuration.
- `eos_config_future` controls EOS CLI behavior when rendering configuration and device documentation.

Each namespace exposes its own string selector, `opt_in_through`, selecting an AVD minor release.
The selected release enables all flags introduced in that release or earlier, inclusively, in that namespace only.
Choosing one selector never chooses the other. Each selector has no default, so upgrading AVD does not automatically opt users in to new behaviors.

Individual future flags are unset by default. Unset flags behave as `false`, unless the selector includes the release where the behavior was introduced.
An explicit individual value takes precedence over the selector: `false` opts out, and `true` opts in
regardless of the selector. An individual flag set to `null` is treated as unset and follows the selector.

AVD Design references the EOS Config future schema and carries `eos_config_future`, including its selector and overrides, into generated structured
configuration. This supports a later, separate rendering stage without coupling the selectors.
AVD Design model loading preserves the selector and individual flags. Both facts generation and structured configuration generation resolve design
flags from the current inputs before processing, without storing automatically enabled flags in the caller's input model.
Model loading preserves EOS Config settings without resolving them. `pyavd.get_device_config` and `pyavd.get_device_doc` resolve the EOS Config selector
when rendering either dictionaries or models, so this mechanism also works for callers that do not use AVD Design.

Every flag names one understandable behavior and must document the AVD release in which that behavior first became available.
This introduction version determines whether `opt_in_through` enables the flag.
Tests must cover legacy behavior, future behavior, and explicit overrides.
Schema validation defines the supported selector releases.

When the behavior becomes unconditional in its target major release, remove the flag and its legacy implementation, and document the migration.
The selector denotes when behavior became available; it does not emulate an entire historical AVD release.

## Consequences

Users can adopt cumulative future behavior independently for design and rendering, with individual exceptions.
Maintainers temporarily support both behavior paths and must preserve the distinction between omitted values and explicit opt-outs.
Release-based enablement must remain consistent with each flag's documented introduction version.

## References

- [AVD Design future schema](../../python-avd/pyavd/_eos_designs/schema/schema_fragments/avd_design_future.schema.yml)
- [EOS Config future schema](../../python-avd/pyavd/_eos_cli_config_gen/schema/schema_fragments/eos_config_future.schema.yml)
- [AVD 6.x release notes](../../docs/release-notes/6.x.x.md)
