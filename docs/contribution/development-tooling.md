<!--
  ~ Copyright (c) 2023-2026 Arista Networks, Inc.
  ~ Use of this source code is governed by the Apache License 2.0
  ~ that can be found in the LICENSE file.
  -->

# Development Tooling

- To assist the AVD development community, we provide guidance to develop with two primary methods: VSCode dev containers or local Python environment.
  - You may also choose your own development methodology, however we may not be able to provide assistance in a timely manner.
- This guide provides additional information about the development tools leveraged in the project: prek, the PyAVD end-to-end test tool, Molecule and ansible-test.
- Please report any issues and optimization suggestions regarding the development workflow via [Github discussions board](https://github.com/aristanetworks/avd/discussions).

!!! note
    The examples in this guide assume a Linux or macOS based operating system, however, it does not go into details on how to install common development tooling as this differs between operating systems.

## Development environments

Before setting up your development environment, create a fork of the [GitHub AVD project](https://github.com/aristanetworks/avd) and clone your fork to a local directory.

Recommended directory structure:

```shell
├── avd <- Clone of forked avd GitHub repository
└── avd-venv <- Python virtual environment, applicable only when leveraging a Local Python environment.
```

### VSCode Dev Containers

To facilitate onboarding of development the AVD project builds [Dev Containers](../containers/overview.md) with all the required tools to get started.
Before you can leverage the VSCode Dev Container ensure to have the following tools installed on your workstation:

- [Docker](https://docs.docker.com/engine/install/).
- [Visual Studio Code](https://code.visualstudio.com/) and the [Dev Container](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-containers) extension.

The AVD repository contains a devcontainer definition at the root of the project.
This will be executed automatically by VSCode by following these steps:

1. Start VSCode on your worksation
2. Select "File/Open Folder..." and open the cloned avd GitHub repository (your fork).
3. A pop up will appear with "Folder contains a Dev Container configuration file. Reopen folder to develop in a container." Select "Reopen in Container".
4. VScode will re-open and start in the AVD Dev Container.

!!! Warning
    Note, at this time the AVD Dev Container doesn't support docker-in-docker, therefore some of the tests that rely on Docker can not be performed locally. Please rely on the CI pipeline results and logs for troubleshooting.

### Local Python environments

Developing with your local Python environment requires you to configure and install the AVD project development tools and dependencies installed on your workstation:

- [Python 3.11](https://docs.python.org/) or later and [Python Virtual Environments](https://docs.python.org/3/tutorial/venv.html).
- Additional AVD Python package dependencies.
- [Make](https://www.gnu.org/software/make/manual/make.html): Leveraged for automating software building and test procedures.
- [Docker](https://docs.docker.com/engine/install/) (Optional): Some of the tests require docker to be executed locally and useful when troubleshooting failures of the CI pipeline.

Recommended steps with Python virtual environment:

1. Create and activate a Python virtual environment.
2. Install Python dev requirements located in the AVD repository: [pyproject.toml](https://github.com/aristanetworks/avd/blob/devel/pyproject.toml).

!!! note
    Ensure the virtual environment is located outside of the AVD project directory.

```shell
# Create a Python virtual environment `python -m venv <virtual-environment-name>`.
python3 -m venv avd-venv

# Activate Python virtual environment `source <virtual-environment-name>/bin/activate`.
source avd-venv/bin/activate

# Install AVD project dev requirements and `pyavd` in your Python Virtual environment.
# The installation _must_ be performed from the root of the cloned avd repository.
cd avd
pip3 install --group dev --upgrade
make pyavd-editable-install
```

!!! note
    Make sure your pip version is above 25.1 to get support for `--group`

!!! note
    It is important to confirm the Python interpreter Ansible is using.
    You may be required to set `ansible_python_interpreter` in your Ansible inventory.
    For more information consult with the [Ansible documentation](https://docs.ansible.com/ansible/latest/reference_appendices/python_3_support.html#using-python-3-on-the-managed-machines-with-commands-and-playbooks).

## Dependency lock maintenance

The repository root and the `python-avd` workspace member share one checked-in `uv.lock`.
After editing either project's dependencies, update and validate the lock from the repository root:

```shell
uv lock
uv lock --check
```

Use a uv version satisfying `[tool.uv].required-version` in the root `pyproject.toml`.
CI selects the latest version satisfying this requirement; Renovate uses the matching constraint in `.github/renovate.jsonc`.
uv is installed separately from the development dependency groups.

`uv lock` preserves existing locked versions where possible. Renovate's scheduled lock maintenance uses `uv lock --upgrade`
to refresh all dependencies, subject to the repository's release-age settings.

The PyAVD test matrix runs `uv sync --locked` to validate the shared lock against both manifests and install locked dependencies.
The local coverage plugin is installed separately without resolving its dependencies again.
Other `pip install` and `uv pip install` commands resolve dependencies independently unless they use `--no-deps` to install only a local package.

Stable Molecule and ansible-test controller jobs use separate projects and lockfiles under `ci/envs/`.
Each profile constrains its Python versions and Ansible release train without constraining the development workspace.
Documentation, E2E, and development tooling jobs reuse the root lock with the appropriate groups and extras.
See [CI environments](https://github.com/aristanetworks/avd/tree/devel/ci/envs) for installation, lock maintenance,
and the coverage limits of the deliberately dynamic tests and build environments.

## Running from source

Ansible-AVD is able to detect when it is running from source, and will prepend the Python Path with the path to the PyAVD source. This ensures that running Ansible-AVD from source will also use PyAVD from the same source.

The modification of the Python Path is logged as a warning in the Ansible output.

TODO: Add picture.

When running from source, the `verify_requirements` action will check if any schema fragment or templates has changed locally and if so, will recompile on the fly either or both as
required for `eos_cli_config_gen` and `eos_designs`, allowing a seamless development workflow while using Ansible.
When using pyavd, it is required to run prek to achieve the same.

## Prek

- [prek](https://github.com/aristanetworks/avd/blob/devel/.pre-commit-config.yaml) can run standard hooks on every commit to automatically point out issues in code such as missing semicolons, trailing whitespace, and debug statements.
- Pointing these issues out before code review allows a code reviewer to focus on the architecture of a change while not wasting time with trivial style nitpicks.
- Additionally, the AVD project leverages prek hooks to build and update the AVD schemas, templates and documentation artifacts.

The `.pre-commit-config.yaml` file name is retained because `prek` supports this configuration format.

### Install prek hook

Configure the prek git hook to automatically run prek. This is optional, but highly recommended!

```shell
# Change to directory to your cloned avd repository.
cd avd

# Install prek hooks to run automatically, replacing any existing hooks.
prek install --force
```

### Run prek manually

To run `prek` manually before you commit, use this command:

```shell
# Change to directory to your cloned avd repository.
cd avd

# Run prek hooks on all staged files.
# The command will automatically detect changed files using `git status` and run tests according to their type.
prek run

# Run prek hooks on all un-staged and staged files.
prek run --all-files

# Run specific prek schemas hook on all un-staged and staged files.
prek run schemas --all-files
```

!!! note
    This process is also implemented in the project CI to ensure code quality and compliance.
    All prek checks must pass, therefore we highly recommend running this workflow before committing changes!

    Prek will fail if any files are changed by the prek hooks. Make sure to review the changes, commit them and rerun prek.

## Molecule

The [Molecule](https://ansible.readthedocs.io/projects/molecule/) project is designed to aid in developing and testing of Ansible roles.

The AVD project leverages Molecule for:

- Static integration test on the following Ansible roles:
  - `anta_runner`
  - `eos_designs`
  - `eos_cli_config_gen`
- End-to-end systems integration tests on the following CloudVision role and module:
  - `cv_deploy`
  - `cv_workflow`

The Molecule scenarios are located under the `molecule` directory at the root of the collection (`ansible_collections/arista/avd/extensions/molecule`).

Some projects retain their location under this directory during the transition to PyAVD E2E testing but are no longer Molecule scenarios. See the [E2E-only project list](https://github.com/aristanetworks/avd/blob/devel/ansible_collections/arista/avd/extensions/molecule/README.md#e2e-only-projects) and use the [PyAVD E2E instructions](e2e-test/using-the-tool.md#run-selected-projects) to run them and review their generated artifacts.

The directory name of each Molecule scenario folder is used as the `--scenario-name` when executing Molecule, i.e: `eos_cli_config_gen`, `ansible_only`.

### Executing Molecule with makefile method

To run the Molecule tests locally to generate the new expected configuration and documentation leverage Makefile located in the `ansible_collections/arista/avd/extensions/molecule` directory.

The Makefile supports the following targets:

- `help`: Display available make target and descriptions.
- `converge`: Execute molecule "converge" sequence. Specify scenario name with `MOLECULE=<scenario_name>` (default: `eos_cli_config_gen`) and Ansible options with `ANSIBLE_OPTIONS=<options>` (default: `--forks 5`).
  - This is the recommended way for development, as it is quicker and does not execute idempotency checks.
- `test`: Execute molecule "test" sequence. Specify scenario name with `MOLECULE=<scenario_name>` (default: `eos_cli_config_gen`) and Ansible options with `ANSIBLE_OPTIONS=<options>` (default: `--forks 5`).
  - This is executed as part of the CI and tests for idempotency.
- `refresh-facts`: Run all "eos_designs" and "eos_cli_config_gen" [molecule scenarios](https://github.com/aristanetworks/avd/blob/devel/ansible_collections/arista/avd/extensions/molecule/MOLECULE_SCENARIOS.txt).

!!! info
    `make refresh-facts` can be useful when you change common template or structured configuration output.
    Note that it will take a significant amount of local resources and several minutes/hours to execute.

In the majority of new features or bug fixes, the process is the following:

1. Update scenario inventory when required. It is ok to extend an existing host to cover a new test. When in doubt, consult with a maintainer.
2. Update group and host variables in the scenario and ensure to cover all use cases of the feature.
3. Run `make converge` target within the `molecule` directory to generate artifacts. Examples:

    ```shell
    # Change to molecule directory
    cd ansible_collections/arista/avd/extensions/molecule

    # Run ansible_only scenario to generate artifacts
    make converge MOLECULE=ansible_only

    # Run ansible_only scenario with verbosity `-vvv` and max forks of 10 `--forks 10`.
    make converge MOLECULE=ansible_only ANSIBLE_OPTIONS="-vvv --forks 10"

    # Run eos_cli_config_gen scenario with limit.
    make converge ANSIBLE_OPTIONS="--limit logging"
    ```

4. Review generated artifacts and test results on an EOS device to confirm syntax and working configuration.
5. Commit generated artifacts.

!!! info
    Molecule scenarios are also executed in the project CI to ensure code quality and compliance and tested against various versions of `ansible-core` and other Python dependencies.

### Executing Molecule with advanced CLI syntax

You may also run Molecule by leveraging its CLI syntax directly from the root of the collection path: `ansible_collections/arista/avd`.

Examples:

```shell
# Change to root collection directory
cd ansible_collections/arista/avd

# Run eos_cli_config_gen scenario
molecule converge -s eos_cli_config_gen

# Run eos_cli_config_gen scenario limiting to "logging" host only
molecule converge -s eos_cli_config_gen -- --limit logging

# Run ansible_only scenario with verbosity
molecule converge -s ansible_only -- -vvv
```

## Ansible-test

The AVD project leverages [ansible-test](https://www.ansible.com/blog/introduction-to-ansible-test/) to run sanity, unit and integration tests for the `arista.avd` Ansible Collection.

The `eos_designs_facts` and `eos_designs_structured_config` integration targets exercise the Ansible action plugins, including failed results. CI runs these targets against stable Ansible releases and the Ansible `milestone` branch. Exhaustive negative design cases run directly through PyAVD in E2E tests, while action-plugin unit tests cover exception propagation and conversion to Ansible failures.

Testing is performed automatically as part of the CI pipeline. If troubleshooting is required, a Makefile at the root of the `avd` repository supports the following targets to execute `ansible-test`:

- `sanity`: Run ansible-test sanity validation.
- `unit-tests`: Run unit test cases using ansible-test. Optionally specify `ANSIBLE_TEST_MODE=<venv|docker>` (default: `venv`).
- `integration-tests`: Run integration test cases using `ansible-test`. Optionally specify `ANSIBLE_TEST_MODE=<venv|docker>` (default: `venv`).

Examples:

```shell
# Run ansible-test sanity validation.
make sanity

# Run unit test cases using ansible-test with venv (default)
make unit-tests

# Run integration test cases using ansible-test with docker.
make integration-tests ANSIBLE_TEST_MODE=docker
```

### Role integration tests

The `eos_designs_role` integration target runs `eos_designs` and `eos_cli_config_gen` on a two-device fabric. It checks cross-device topology, generated configuration and documentation, and temporary-file cleanup, then repeats both roles to verify idempotence. The larger `eos_designs_unit_tests` inventory runs separately through [PyAVD E2E](e2e-test/using-the-tool.md#run-selected-projects).

Run the role integration target from the collection directory:

```shell
cd ansible_collections/arista/avd
ansible-test integration eos_designs_role --requirements -vv
```

Role dependencies must be installed in `~/.ansible/collections`; CI restores them from the shared collection cache. CI runs the target across supported Ansible versions and the `milestone` branch.

A separate minimum-dependency CI job runs the full `eos_designs_unit_tests` inventory through PyAVD E2E with Python 3.11, the built PyAVD wheel, and the lowest resolvable direct runtime dependencies. Ansible 2.16.0 and GitPython provide inventory loading and test-tool support. CI installs the tooling alongside the exact compiled runtime pins and invokes the tool directly with Python to preserve them. The small role matrix independently covers Ansible compatibility.

## PyAVD tests

Run PyAVD tests directly with [uv](https://docs.astral.sh/uv/) from the repository root.
Install uv using its [installation instructions](https://docs.astral.sh/uv/getting-started/installation/).

### Prepare your environment

Activate an existing virtual environment, or create one with the Python version you want to test:

```shell
uv venv --python 3.12
source .venv/bin/activate
```

Install the test and coverage requirements, PyAVD, and the coverage plugin into that environment:

```shell
uv pip install --group pytest --group coverage \
  -e python-avd -e development/coverage_plugins
```

Repeat the installation when dependency requirements change.
The commands below use `uv run --no-project` to reuse the activated environment, or the repository's `.venv`, without synchronizing project dependencies or updating a lock file.

Build the generated schemas and templates before the first test run in a checkout.
Repeat this step after changing schema or template sources, or their generators:

```shell
uv run --no-project make -C python-avd dep
```

Generation rewrites shared files, so complete it before running tests in that checkout.
Ordinary Python logic changes can be tested directly.

### Run tests

```shell
# Run both configured test roots: PyAVD and the coverage plugin.
uv run --no-project python -m pytest

# Select tests and pass pytest options directly.
uv run --no-project python -m pytest python-avd/tests/pyavd -x -q
```

To test another supported Python version, create and activate a separate environment, then repeat the requirements installation:

```shell
uv venv --python 3.13 .venv-3.13
source .venv-3.13/bin/activate
```

CI tests Python 3.11, 3.12, 3.13 and 3.14, using coverage on Python 3.12.

### Coverage

Use the prepared environment to run the PyAVD tests under coverage. To focus on specific tests, narrow the path or add pytest options.
Run the coverage plugin tests separately because they manage their own coverage sessions.

```shell
uv run --no-project python -m coverage erase
uv run --no-project python -m coverage run -m pytest python-avd/tests
```

After a successful test run, combine the parallel coverage data, write the XML report, and check the configured threshold:

```shell
uv run --no-project python -m coverage combine
uv run --no-project python -m coverage xml --fail-under=0
uv run --no-project python -m coverage report
```

`coverage erase` removes results from earlier runs, and `coverage combine` is required because the repository enables parallel coverage data files.
The local `coverage report` command checks the threshold configured in `pyproject.toml` against pytest coverage.
The preceding command writes `coverage.xml` even if local coverage falls below that threshold.
CI exports separate XML reports for PyAVD pytest and end-to-end coverage and uploads them to Codecov for pull request coverage checks.
