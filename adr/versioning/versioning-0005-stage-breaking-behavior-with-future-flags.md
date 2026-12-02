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

# Stage future AVD behavior with future knobs

## Context

A future knob gates an AVD behavior that will become the default in a future major release.
The mechanism lets users adopt that behavior during the current major release while preserving legacy behavior for existing deployments.
It is not intended for optional features that will remain optional indefinitely.

## Decision

Keep the two namespaces independent:

- `avd_design_future` controls AVD Design behavior when generating facts and structured configuration.
- `eos_config_future` controls EOS CLI behavior when rendering configuration and device documentation.

Each namespace exposes its own string selector, `opt_in_through`, initially accepting `"6.1"`, `"6.2"`, `"6.3"`, `"6.4"`, `"6.5"`, and `"6.6"`.
The selected release enables all knobs introduced in that release or earlier, inclusively, in that namespace only.
Choosing one selector never chooses the other. Each selector has no default, so upgrading AVD does not automatically opt users in to new behaviors.

Individual future knobs have no schema default. An explicit individual value takes precedence over the selector: `false` opts out, and `true` opts in
regardless of the selector. Explicit `null` does not enable a knob. Without a selector or an explicit `true`, legacy behavior remains effective.

AVD Design references the EOS Config future schema and carries `eos_config_future`, including its selector and overrides, into generated structured
configuration. This supports a later, separate rendering stage without coupling the selectors.
Model loading preserves EOS Config settings without resolving them. `pyavd.get_device_config` and `pyavd.get_device_doc` resolve the EOS Config selector
when rendering either dictionaries or models, so this mechanism also works for callers that do not use AVD Design.

Every knob names one understandable behavior and documents the AVD release where it became available. Contributors register it under that release
in the corresponding namespace's release mapping. Tests verify the mapping against the schema, both legacy and future behavior, and explicit overrides.
When adding a selectable release, extend both selectors' allowed values and the resolver's accepted releases.

When the behavior becomes unconditional in its target major release, remove the knob and its legacy implementation, and document the migration.
The selector denotes when behavior became available; it does not emulate an entire historical AVD release.

## Consequences

Users can adopt cumulative future behavior independently for design and rendering, with individual exceptions.
Maintainers temporarily support both behavior paths and must preserve the distinction between omitted values and explicit opt-outs.
Release mappings and schema descriptions must stay aligned; automated checks enforce this.

## References

- [AVD Design future schema](../../python-avd/pyavd/_eos_designs/schema/schema_fragments/avd_design_future.schema.yml)
- [EOS Config future schema](../../python-avd/pyavd/_eos_cli_config_gen/schema/schema_fragments/eos_config_future.schema.yml)
- [AVD 6.x release notes](../../docs/release-notes/6.x.x.md)
