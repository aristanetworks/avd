---
status: proposed
date: 2026-12-14
---
<!--
  ~ Copyright (c) 2026 Arista Networks, Inc.
  ~ Use of this source code is governed by the Apache License 2.0
  ~ that can be found in the LICENSE file.
  -->

# Describe behavior in schema descriptions

## Context

Schema descriptions help users understand configuration choices. Descriptions centered on YAML values or other key names require readers to
translate implementation details into the resulting behavior. Future flags can also be enabled through a release selector, so a flag's raw value
alone does not explain which behavior applies.

## Decision

- Describe the resulting network behavior, generated configuration, or validation in plain language. Prefer feature names over references to other
  schema keys, and avoid YAML-oriented conditions such as "when `true`" where an explanation of the behavior is clearer.
- Keep exact key names, values, and cross-references when they are needed to identify a setting or explain an interaction unambiguously.
  This is a readability guideline, not a reason to omit necessary technical detail.
- For future flags, describe both paths using "When this behavior is enabled, ..." and "Otherwise, ...". Explain how flags are enabled, including
  selector precedence and unset values, once at the namespace level.

Apply this guidance to new and updated descriptions; it does not require rewriting unrelated schemas.
