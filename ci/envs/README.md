<!--
  ~ Copyright (c) 2026 Arista Networks, Inc.
  ~ Use of this source code is governed by the Apache License 2.0
  ~ that can be found in the LICENSE file.
  -->

# CI environments

Each subdirectory is an independent uv project with its own `pyproject.toml` and checked-in `uv.lock`.
The root workspace excludes these projects so compatibility-test constraints do not restrict development dependencies.

The manifests define each environment's Python, Ansible, and tooling requirements.
The [CI workflow](../../.github/workflows/pull-request-management.yml) defines which jobs use them;
those files are the source of truth for versions and matrix coverage.
CI patch choices do not narrow PyAVD's published compatibility ranges; see [ADR 0006](../../adr/dependencies/dependencies-0006-publish-compatibility-use-locks-for-ci.md).

## Why separate locks

Jobs share a lock when they need the same dependency environment. Molecule tooling is kept separate from ansible-test controllers.
Jobs without special compatibility constraints can reuse the root lock.

`collection-build` intentionally has a small, separate lock, shared with the collection cache warmer.
These jobs need `ansible-galaxy` and its dependencies;
reusing a controller-test lock would also install PyAVD's runtime dependencies and couple collection builds to their updates.

## Installation

CI uses `uv sync --locked` so an outdated or missing lock fails instead of being silently rewritten.
Profiles declaring PyAVD as a virtual dependency read its requirements without installing its code.
CI then installs the source package or built wheel separately with `--no-deps`, preserving the locked dependencies,
and runs `uv pip check`. The workflow selects which package to test.

`UV_PROJECT_ENVIRONMENT` places profile installations in the job's root `.venv`.
Subsequent `uv run --no-sync` commands use that environment without synchronizing it against a different project.
The E2E Makefile targets retain their isolated local default; CI overrides `E2E_RUNNER` to use its prepared environment.

## Updating locks

After changing shared PyAVD runtime requirements, refresh the root and profile locks from the repository root:

```shell
uv lock
for project in ci/envs/*/pyproject.toml; do
  uv lock --project "${project%/pyproject.toml}"
done
```

Commit the changed locks with the requirement changes. To upgrade dependencies in just one environment,
use `uv lock --project ci/envs/PROFILE --upgrade`, replacing `PROFILE` with its directory name.
Renovate also refreshes the locks within their manifest constraints and configured release-age policy.

## Coverage limits

These locks record selected CI environments, not every dependency used anywhere in CI.
Milestone and minimum-dependency tests deliberately resolve dynamically.
For ansible-test, locks pin the initial controller environment. `--requirements` uses pip to install test dependencies
outside the lock and may modify that environment; the complete test environment is therefore not reproducible from the lock alone.
Build isolation and separate environments created by ansible-test and pre-commit also do not inherit these locks.
Other workflows, Ansible Galaxy collections, container contents, and runner/bootstrap tools have their own dependency policies.
A pinned tool or action revision is not a lock of its transitive dependencies.
