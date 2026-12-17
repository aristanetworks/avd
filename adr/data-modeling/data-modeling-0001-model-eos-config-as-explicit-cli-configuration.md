---
status: proposed
date: 2026-11-30
---
<!--
  ~ Copyright (c) 2026 Arista Networks, Inc.
  ~ Use of this source code is governed by the Apache License 2.0
  ~ that can be found in the LICENSE file.
  -->

# Model EOS Config as explicit EOS CLI configuration

## Context

EOS Config provides a structured model of EOS CLI configuration. Its purpose is to let callers explicitly describe the configuration they want
rendered, independently of a particular network design. Inferring design policy or enabling features from omitted values makes the resulting
configuration less predictable.

The goal is to be able to render exactly the configuration shown by `show running-config`. This does not require rendering every implicit EOS
default exposed by `show running-config all`; defaults omitted by `show running-config` do not necessarily need an explicit representation in the
rendered configuration.

## Decision

EOS Config represents explicit EOS configuration choices. EOS Designs or another caller owns design inference before producing EOS Config.

1. Model EOS configuration syntax with typed fields and CLI-oriented names. Rendering owns syntax, ordering, and expansion into command lines; it does not
   infer fabric roles, address allocations, or service policy.
2. For new features, omitted optional input or an empty mapping alone must not enable configuration. Model command selection explicitly and avoid
   defaults that silently select a feature. Defaults for arguments of an explicitly selected command must have documented semantics.
3. Preserve meaningful explicit values, including `false` and zero. Whether `false` emits a negative command or omits a command is field-specific;
   absence, null, and empty containers are not universal deletion requests.
4. Do not attempt to model CLI behavior itself. Only model the final at-rest configuration.

This keeps rendering usable independently of a fabric design, at the cost of requiring callers to supply their intended configuration choices.

## Applicability and compatibility

Apply this contract to new modeling work. Existing exceptions require review at their exact schema path. This decision does not authorize
changing legacy inputs, defaults, or generated commands without the compatibility handling required by the
[SemVer contract](../../docs/versioning/semantic-versioning.md).
