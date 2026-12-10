<!--
  ~ Copyright (c) 2026 Arista Networks, Inc.
  ~ Use of this source code is governed by the Apache License 2.0
  ~ that can be found in the LICENSE file.
  -->

# CI environments

Each directory is an independent uv project with its own `pyproject.toml` and checked-in `uv.lock`.
The root development workspace excludes these projects: compatibility constraints in one profile cannot hold back another.
Profiles are shared by jobs that use the same Python, Ansible, and tooling requirements.

## Molecule

| Profile | Python | Ansible | Tooling policy |
| --- | --- | --- | --- |
| `ansible216-min-py311` | 3.11 | Exactly 2.16.19 | Current tooling |
| `ansible222-py315` | 3.15 | Latest compatible 2.22 patch | Current tooling |

The Ansible train and Python version are compatibility boundaries. Renovate may refresh versions inside those boundaries,
but must not turn an older-version test into a newer-version test.
The oldest CI release is patched Ansible 2.16.19, which supports current Molecule tooling.
Ansible 2.17 and 2.19 are excluded, following the published compatibility policy in [ADR 0006](../../adr/dependencies/dependencies-0006-publish-compatibility-use-locks-for-ci.md).
Patch floors in these profiles describe CI choices; they do not narrow PyAVD's published API-compatible dependency ranges.

## Other stable jobs

| Environment | Python | Dependencies and consumers |
| --- | --- | --- |
| `ansible-test216` | 3.11–3.12 | Ansible 2.16 controller and PyAVD runtime, without Molecule |
| `ansible-test218` | 3.11–3.12 | Ansible 2.18 controller and PyAVD runtime, without Molecule |
| `ansible-test220` | 3.12 | Ansible 2.20 controller for role compatibility, without Molecule |
| `ansible-test221` | 3.12 | Ansible 2.21 controller and PyAVD runtime, without Molecule |
| `ansible-test222` | 3.13–3.15 | Ansible 2.22 controller and PyAVD runtime, without Molecule |
| `collection-build` | 3.14 | Ansible 2.22 for building the collection |
| `galaxy-importer` | 3.11 | Ansible 2.16.19 and Galaxy importer 0.4.39, isolated from development tooling |
| Root `doc` group | 3.13 in CI | Documentation build and link checks |
| Root `e2e` group and PyAVD's `ansible` extra | 3.11–3.15 | E2E runner; coverage adds the root `coverage` group |
| Root development groups | Existing CI interpreters | Type checking and ansible-lint |

The root lock already represents multiple Python versions, so E2E and documentation do not need duplicate projects.
The E2E runner is invoked through the locked project interpreter; its inline script metadata does not resolve another environment in CI.

## Installing a profile

From the repository root:

```shell
uv sync --project ci/envs/ansible222-py315 --locked --all-groups
uv pip install --python ci/envs/ansible222-py315/.venv/bin/python --no-deps /path/to/pyavd.whl
uv pip check --python ci/envs/ansible222-py315/.venv/bin/python
```

The local PyAVD source is a virtual dependency. uv reads its runtime requirements, including the `ansible-collection` extra,
without building or installing the source package. The installation above then adds the separately built wheel without resolving again.
This preserves testing of the release artifact rather than accidentally testing an editable checkout or a PyPI release.

CI runs the install commands directly in each job, targeting that job's root `.venv` with `UV_PROJECT_ENVIRONMENT`.
Subsequent commands use `uv run --project "$GITHUB_WORKSPACE" --no-sync` so they use the selected environment without resolving again.
No local composite action or PATH export is required.

## Updating locks

Refresh one environment with:

```shell
uv lock --project ci/envs/ansible222-py315 --upgrade
uv lock --project ci/envs/ansible222-py315 --check
```

After changing PyAVD runtime requirements, update every environment as well as the root lock:

```shell
uv lock
for project in ci/envs/*/pyproject.toml; do
  uv lock --project "${project%/pyproject.toml}"
done
```

Each project applies the repository's seven-day release cutoff. Renovate discovers the nested projects and maintains their locks.
The root development lock remains independent and serves PyAVD tests, documentation, E2E, and development tools.
These profiles record old compatibility-test dependencies too; their vulnerabilities remain visible for assessment.

## Deliberately dynamic tests

The minimum-runtime-requirements job still computes PyAVD's lowest direct requirements from its source manifest.
It installs the built wheel, Ansible 2.16.19, and the E2E runner with those minimum requirements.
Its resulting runtime dependency set is deliberately resolved separately from the normal profile locks.

The milestone controller jobs continue resolving Ansible's `milestone` branch on every run.
It does not use a stable profile lock, which would otherwise pin the branch to an old commit.
Dependency versions used by these dynamic jobs are not fully represented by the stable profile locks.

The controller locks do not include additional environments that `ansible-test --requirements` creates internally.
Wheel build isolation, bootstrap tools, Ansible Galaxy collections, containers, and other workflows are also outside these runtime locks.
The Python requirements installation job intentionally resolves the wheel's declared ranges independently.
Consequently this prototype improves the recorded CI dependency inventory but does not claim that every CI dependency is captured.
