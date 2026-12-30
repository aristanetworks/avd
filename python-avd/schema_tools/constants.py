# Copyright (c) 2023-2026 Arista Networks, Inc.
# Use of this source code is governed by the Apache License 2.0
# that can be found in the LICENSE file.
"""AVD schematools constants."""

from dataclasses import dataclass
from pathlib import Path
from typing import Literal

REPO_ROOT = Path(__file__).parents[2]
PYAVD_DIR = REPO_ROOT.joinpath("python-avd/pyavd")
SCHEMAS_DIR = REPO_ROOT.joinpath("schemas")

LICENSE_HEADER = REPO_ROOT.joinpath("development/license-short.txt").read_text(encoding="UTF-8").strip()

METASCHEMA_DIR = PYAVD_DIR.joinpath("_schema")
EOS_CLI_CONFIG_GEN_SCHEMA_DIR = PYAVD_DIR.joinpath("_eos_cli_config_gen/schema")
EOS_DESIGNS_SCHEMA_DIR = PYAVD_DIR.joinpath("_eos_designs/schema")
EOS_DESIGNS_FACTS_SCHEMA_DIR = PYAVD_DIR.joinpath("_eos_designs/eos_designs_facts/schema")
CV_DEPLOY_SCHEMA_DIR = PYAVD_DIR.joinpath("_cv/schema")

PYTHON_CLASS_INIT_PATH = "__init__.py"


@dataclass(frozen=True)
class SchemaPaths:
    yaml_file: Path
    pickled_schema: Path
    fragments_dir: Path | None = None
    python_class_name: Literal["EosDesigns", "EosCliConfigGen", "EosDesignsFactsProtocol", "CvDeploy", "AVDDesign", "EOSConfig"] | None = None
    python_class: Path | None = None
    docs_path: Path | None = None


# Remember to also update PICKLED_SCHEMAS in pyavd/_schema/constants.py
SCHEMAS = {
    "avd_meta_schema": SchemaPaths(
        yaml_file=METASCHEMA_DIR.joinpath("avd_meta_schema.json"),
        pickled_schema=METASCHEMA_DIR.joinpath("avd_meta_schema.pickle"),
    ),
    "eos_cli_config_gen": SchemaPaths(
        yaml_file=EOS_CLI_CONFIG_GEN_SCHEMA_DIR.joinpath("eos_cli_config_gen.schema.yml"),
        pickled_schema=EOS_CLI_CONFIG_GEN_SCHEMA_DIR.joinpath("eos_cli_config_gen.schema.pickle"),
        fragments_dir=EOS_CLI_CONFIG_GEN_SCHEMA_DIR.joinpath("schema_fragments"),
        python_class_name="EosCliConfigGen",
        python_class=EOS_CLI_CONFIG_GEN_SCHEMA_DIR.joinpath(PYTHON_CLASS_INIT_PATH),
        docs_path=SCHEMAS_DIR.joinpath("eos_config/docs"),
    ),
    "eos_designs": SchemaPaths(
        yaml_file=EOS_DESIGNS_SCHEMA_DIR.joinpath("eos_designs.schema.yml"),
        pickled_schema=EOS_DESIGNS_SCHEMA_DIR.joinpath("eos_designs.schema.pickle"),
        fragments_dir=EOS_DESIGNS_SCHEMA_DIR.joinpath("schema_fragments"),
        python_class_name="EosDesigns",
        python_class=EOS_DESIGNS_SCHEMA_DIR.joinpath(PYTHON_CLASS_INIT_PATH),
        docs_path=SCHEMAS_DIR.joinpath("avd_design/docs"),
    ),
    "eos_designs_facts_protocol": SchemaPaths(
        yaml_file=EOS_DESIGNS_FACTS_SCHEMA_DIR.joinpath("eos_designs_facts.schema.yml"),
        pickled_schema=EOS_DESIGNS_FACTS_SCHEMA_DIR.joinpath("eos_designs.schema.pickle"),
        python_class_name="EosDesignsFactsProtocol",
        python_class=EOS_DESIGNS_FACTS_SCHEMA_DIR.joinpath("protocol.py"),
        docs_path=REPO_ROOT.joinpath("docs/contribution/eos_designs_facts_internal"),
    ),
    "cv_deploy": SchemaPaths(
        yaml_file=SCHEMAS_DIR.joinpath("cv_deploy/cv_deploy.schema.yml"),
        pickled_schema=CV_DEPLOY_SCHEMA_DIR.joinpath("cv_deploy.schema.pickle"),
        fragments_dir=SCHEMAS_DIR.joinpath("cv_deploy/schema_fragments"),
        python_class_name="CvDeploy",
        python_class=CV_DEPLOY_SCHEMA_DIR.joinpath(PYTHON_CLASS_INIT_PATH),
        docs_path=SCHEMAS_DIR.joinpath("cv_deploy/docs"),
    ),
}

SCHEMA_STORE_GZ_FILE = PYAVD_DIR.joinpath("_schema/schemas.json.gz")
SCHEMA_STORE_ARCHIVE_FILE = PYAVD_DIR.joinpath("_schema/schemas.rkyv")
