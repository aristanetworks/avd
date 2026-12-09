---
status: proposed
date: 2026-12-09
decision-type: prospective
decision-makers: [AVD maintainers]
consulted: [AVD contributors]
informed: [AVD users and contributors]
---
<!--
  ~ Copyright (c) 2026 Arista Networks, Inc.
  ~ Use of this source code is governed by the Apache License 2.0
  ~ that can be found in the LICENSE file.
  -->

# Separate Ansible Core support from CI patch selection

## Context and Problem Statement

AVD publishes Ansible Core compatibility through the `pyavd[ansible]` extra and the `arista.avd` collection metadata.
Ansible Automation Platform users still need the 2.16 series. The 2.17 series reached end of life without a fix for CVE-2026-11332.
The 2.19 series reached end of life in November 2026 and is outside the supported Ansible Automation Platform releases.

AVD also controls which Ansible Core patches it runs in CI. Encoding a different security floor for each supported series in the public metadata
requires individual exclusions under PEP 440. Galaxy Importer limits `requires_ansible` to 255 characters.

## Decision Drivers

- Keep public compatibility consistent between the Python package and Ansible collection.
- Retain the 2.16 series for Ansible Automation Platform users.
- Use patched Ansible Core releases in CI and make the resolved versions reviewable.
- Keep the published requirement readable and within Galaxy's metadata limit.

## Considered Options

- Publish series-level compatibility and select patched releases in CI.
- Publish per-series patch floors through explicit exclusions and enforce them in the AVD requirements action.
- Raise the public minimum to a newer series and end 2.16 support.

## Decision Outcome

Publish `>=2.16.0,<2.23.0,!=2.17.*,!=2.19.*` in PyAVD and the collection for AVD 6.6. The supported series are
2.16, 2.18, 2.20, 2.21, and 2.22. Release notes direct users to the latest security patch compatible with their control-node Python version.

Use patched releases for the stable CI matrix. The PyAVD test jobs already consume the shared `uv.lock` with `uv sync --locked`.
Jobs that resolve independently use patched pins or lower bounds when they select a specific series. As those jobs move to checked-in
environment locks, keep each supported series and its Python combination explicit. Review Ansible Core changes in lockfile updates against
upstream advisories and refresh locks when a fix is available. The upstream milestone job follows a moving branch to detect upcoming changes.

### Consequences

The published range expresses compatibility by series. An installer can resolve an older, affected patch within a supported series
when the environment pins it there. CI patch selection protects the environments AVD runs. Users are responsible for updating their controller
or execution environment to a patched release.

### Confirmation

- The PyAVD extra, generated installation requirements, and collection metadata agree on the supported series.
- The stable CI matrix excludes 2.17 and 2.19. The shared lock and explicit stable CI selections use versions with the fix for CVE-2026-11332.
- Collection validation accepts the published specifier and the release notes describe the series supported by AVD.

## Pros and Cons of the Options

### Publish series-level compatibility and select patched releases in CI

- Preserves compatibility with existing execution environments and fits Galaxy's metadata.
- Makes CI's resolved versions reviewable as jobs adopt locks.
- Leaves remediation of older patches in customer environments to the operator.

### Publish per-series patch floors

- Rejects affected patches during dependency resolution and role startup.
- The explicit exclusions exceed Galaxy's metadata limit. Splitting the checks between Galaxy and the AVD runtime creates a second enforcement path.

### Raise the public minimum to a newer series

- Expresses the older-version cutoff with a single bound.
- Ends support for Ansible Automation Platform users who need 2.16.

## Future Direction and Revisit Triggers

Revisit 2.16 support when supported Ansible Automation Platform environments can move to a newer series. Revisit the published constraints if
a future advisory requires AVD to reject an affected patch at installation time, or if the packaging and publication tooling can express
disjoint ranges directly.

## Evidence

- [AVD issue #7773](https://github.com/aristanetworks/avd/issues/7773)
- [CVE-2026-11332 advisory](https://github.com/advisories/GHSA-w8p5-mx5w-cpqj)
- [Galaxy Importer limit on the full specifier](https://github.com/aristanetworks/avd/actions/runs/48075488307/job/147509419654)
- [PyAVD package metadata](../../python-avd/pyproject.toml)
- [Collection runtime metadata](../../ansible_collections/arista/avd/meta/runtime.yml)
- [Collection CI workflow](../../.github/workflows/pull-request-management.yml)
- [Shared uv lockfile](../../uv.lock)
