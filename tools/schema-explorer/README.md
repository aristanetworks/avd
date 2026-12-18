<!--
  ~ Copyright (c) 2026 Arista Networks, Inc.
  ~ Use of this source code is governed by the Apache License 2.0
  ~ that can be found in the LICENSE file.
  -->

# AVD Schema Explorer

A static, [sql.js](https://github.com/sql-js/sql.js)-based browser of the AVD
`eos_designs` and `eos_cli_config_gen` schemas, integrated into the AVD MkDocs
docs site. All queries run in the browser against a local SQLite file —
no backend, no managed runtime, no live database.

## Two ways to consume it

| Mode | Syntax / URL | When to use |
| ---- | ------------ | ----------- |
| **Standalone SPA** | `/_assets/schema-explorer/index.html` | Full-screen browser experience: landing -> module -> variable detail, with the SPA's own chrome. Reached from the Data Models overview card. |
| **Markdown embed** | ```` ```schema-explorer ```` fenced block | Drop a focused, scoped reference such as `router_bgp` or `platform_settings` inline next to the prose that explains it. Material header, left nav, and right-rail TOC stay intact. |

Both modes share one set of static assets and one SQLite for the current docs build.

### Markdown embed syntax

Use a `schema-explorer` fenced block in any MkDocs page:

````markdown
```schema-explorer
module: eos_designs
root: platform_settings
height: 500px
```
````

The Markdown formatter renders the block as a `<schema-explorer>` custom element, and the browser-side app mounts the interactive explorer into that element.

| Option | Default | Notes |
| ------ | ------- | ----- |
| `module` | `eos_designs` | `eos_designs`, `eos_cli_config_gen`, or `all`. |
| `root` | *(none)* | Optional key_path prefix; only render that subtree, for example `router_bgp` or `platform_settings`. |
| `view` | `reference` | `reference` or `yaml`. |
| `height` | `600px` | CSS max-height for the embed scroll container. |
| `chrome` | `compact` | `compact` shows the embed filters; `none` hides the results toolbar. |

## Components

| Path                                                                    | What it is                                                                                                                                                                |
| ----------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `tools/schema-explorer/generate.py`                                     | CLI: exports field rows using pyavd-utils-gen, imports JSONL into `schema.sqlite`, and copies the SPA assets.                                                             |
| `tools/schema-explorer/static/index.html`                               | Standalone SPA shell — sql.js loader, layout, navigation.                                                                                                                 |
| `tools/schema-explorer/static/css/style.css`                            | Schema Explorer styles + dark-mode rules. Body-level styles are scoped to `.schema-spa-host` / `.schema-embed`.                                                           |
| `tools/schema-explorer/static/js/app.js`                                | Hash router + views for standalone mode; embed mounter for any `<schema-explorer>` element on the page. Lazy-loads runtime JS and icon CSS only when the explorer mounts. |
| `tools/schema-explorer/mkdocs_hook.py`                                  | MkDocs `on_config` + `on_post_build` hook — registers the SPA CSS/JS loader and rebuilds the SPA directly into `<site_dir>/_assets/schema-explorer/`.                     |
| `tools/schema_explorer_markdown.py`                                     | Markdown formatter registered through `pymdownx.superfences`; converts `schema-explorer` fenced blocks into `<schema-explorer>` custom elements.                          |
| `tools/schema-explorer/build/`                                          | **Gitignored.** Manual output of `make schema-explorer-build`; not used by the MkDocs hook.                                                                               |
| `Makefile` (`schema-explorer-build`, `docs-serve`, `docs-serve-docker`) | Build + serve targets.                                                                                                                                                    |
| `development/entrypoint.sh`                                             | Webdoc container entrypoint — installs docs dependencies and starts `mkdocs serve`; the hook rebuilds the explorer in MkDocs output.                                      |
| `mkdocs.yml` (`markdown_extensions:`, `hooks:`, `exclude_docs:`)        | Registers the Markdown formatter and hook; excludes `tools/*` from the docs build.                                                                                        |
| `pyproject.toml` (`doc` group)                                          | Build-time deps for the generator.                                                                                                                                        |

## Build pipeline

```text
 combined YAML schemas
          │
          ▼
 mkdocs build / serve → on_post_build → generate.py
                                            │
                                            ▼
                         <site_dir>/_assets/schema-explorer/
                         ├── index.html
                         ├── css/style.css
                         ├── js/app.js
                         └── data/schema.sqlite
```

The explorer is rebuilt on every documentation build, directly into MkDocs'
`site_dir`. MkDocs cleans that directory before a normal build. During
`mkdocs serve`, MkDocs supplies a temporary output directory outside the watched
repository and removes it when the server exits. The hook needs no separate
cache or staging directory.

Assets live under `_assets/` as a shared resource for embedded explorers and the
standalone page. The hook registers only the SPA's CSS and JS loader globally;
Bootstrap Icons, Bootstrap JS, and sql.js are loaded when an explorer mounts.

### What `generate.py` does

Passes the combined source schemas to `pyavd_utils_gen.schema_generation.generate_schema_explorer_jsonl_from_paths`:

- `python-avd/pyavd/_eos_cli_config_gen/schema/eos_cli_config_gen.schema.yml`
- `python-avd/pyavd/_eos_designs/schema/eos_designs.schema.yml`

It does not read or regenerate `schemas.json.gz`, `schemas.rkyv`, or the
resolved schema pickles. The generator compiles the source schemas in memory;
it does not require the authoring metaschema. Generation does not alter the
runtime validation archive.

The generator exports one JSONL row per visible field occurrence:

- `dynamic_keys` placeholders (`<node_type_keys.key>`,
  `<connected_endpoints_keys.key>`, …) are fully expanded.
- Same-schema `$ref` blocks are resolved.
- Dictionary `documentation_options.hide_keys: true` stops child traversal,
  including for local schemas, same-schema references, and dictionary list items.
  The dictionary's effective properties are retained. Hidden cross-schema
  references (for example `structured_config` → `eos_cli_config_gen#`) also
  appear as a `cross_ref` link. Other cross-schema `$ref` values (for example reuse under
  `aaa_settings.authentication.login`) are resolved so children appear under the
  `eos_designs` path in reference and YAML views.
- List-item dictionaries supply path, primary-key, and documentation-table
  context without producing their own rows. Deprecated lists retain item
  restrictions. Removed fields remain in the reference database and are
  excluded from browser-generated YAML examples.

The script streams those rows into SQLite in their exported order, preserving
schema-order row IDs. Defaults and constraints are encoded as JSON text columns.
Module names and cross-reference targets use the existing browser IDs
`eos_designs` and `eos_cli_config_gen`. The script owns the database tables and
indexes, and pyavd-utils-gen interprets the schemas. The JSONL and intermediate database live in a temporary
directory. A successful build replaces only the requested database, never
cleans its parent directory, and leaves the old database intact on failure.

Browser presentation remains in the static assets:

- Reference search keeps the hierarchical nav (segment labels and indentation),
  loads ancestor rows for each match, auto-expands branches on the path, and
  mutes ancestor-only rows that matched only as context.
- The reference detail header renders the key path as an ANTA-style breadcrumb;
  each ancestor segment is clickable and selects that key in the tree.

### What the Markdown formatter does

`tools/schema_explorer_markdown.py` is registered as a `pymdownx.superfences` custom formatter for `schema-explorer` fenced blocks. It validates the supported options and emits a `<schema-explorer>` custom element. This gives docs authors a reusable Markdown-native interface while keeping the browser runtime in one JavaScript component.

### What `mkdocs_hook.py` does

Two callbacks:

- **`on_config`** — registers the Markdown fence formatter and appends the SPA's
  `style.css` and `app.js` to `extra_css` / `extra_javascript`. Every page gets
  the lightweight loader; `app.js` does nothing on pages without an explorer.
  Bootstrap Icons, Bootstrap JS, and sql.js are loaded when an explorer mounts.
- **`on_post_build`** — runs `generate.py` on every build to write the SPA assets
  and SQLite database directly into `<site_dir>/_assets/schema-explorer/`.

## Local development

```bash
# Run `mkdocs serve`; the hook rebuilds the explorer on each docs build
make docs-serve

# Same, but inside the webdoc container (no host Python deps required)
make docs-serve-docker

# Manual persistent build for local inspection
make schema-explorer-build
```

URLs once `mkdocs serve` is up:

- `http://127.0.0.1:8000/_assets/schema-explorer/index.html` — standalone SPA
- `http://127.0.0.1:8000/data-models/` — page with embed demo
- `http://127.0.0.1:8000/_assets/schema-explorer/data/schema.sqlite` —
  the SQLite the browser fetches

## Schema refresh

The docs publishing workflow builds each docs version from the relevant branch.
The MkDocs hook publishes one SQLite bundle for that docs build under
`<site_dir>/_assets/schema-explorer/data/` on every build. Local `mkdocs serve`
writes into MkDocs' temporary site directory, outside the watched repository.

The SPA fetches the SQLite with `cache: "no-cache"` so newly published files
are picked up via a conditional GET on the next page load — no hard reload
required.

## Troubleshooting

### Local schema changes are not showing up

Schema Explorer reads the compiled full schema files, not individual schema
fragments. If you changed files under `schema_fragments/`, regenerate the full
schemas before rebuilding the explorer:

```bash
prek run schemas --all-files
make schema-explorer-build
```

Each documentation build regenerates the explorer from the combined YAML
sources. Fragment-only edits appear after the repository schema workflow
regenerates those combined files.

## Vendored runtime dependencies

Same-origin copies under `static/vendor/`. See [SECURITY.md](SECURITY.md) for
threat model and update expectations.

| Asset | Version | Source | Loaded from |
| ----- | ------- | ------ | ----------- |
| Bootstrap CSS/JS | 5.3.3 | [getbootstrap.com](https://getbootstrap.com/) | Standalone `index.html`; JS lazy-loaded in embeds |
| Bootstrap Icons | 1.11.3 | [icons.getbootstrap.com](https://icons.getbootstrap.com/) | Lazy-loaded when an explorer mounts |
| sql.js (WASM) | 1.10.3 (`sql-wasm.js` + `sql-wasm.wasm`) | [sql-js/sql.js v1.10.3](https://github.com/sql-js/sql.js/releases/tag/v1.10.3) | Lazy-loaded when an explorer mounts |

**Update policy:** bump vendored files deliberately (not via live CDN), refresh
`integrity=` attributes in `static/index.html` and the matching `RUNTIME_DEPS`
entries in `static/js/app.js`. When updating `sql-wasm.wasm`, also refresh its
separate `SQL_WASM.integrity` hash in `static/js/app.js`; the runtime verifies
that hash before initializing sql.js. Document the version in this table and
run the syntax and build checks documented in [SECURITY.md](SECURITY.md#verification).

## Architecture decisions

- **MkDocs static + sql.js**, not App Engine — picked at the May 8th
  maintainers call.
- **Schema interpretation through `pyavd-utils-gen`.** The Explorer and
  generated schema documentation share reference resolution, dynamic-key
  expansion, and hidden-key boundaries. AVD owns the JSONL-to-SQLite import
  and browser assets. Hidden cross-schema references remain leaf `cross_ref`
  links; visible cross-schema reuse is expanded.
- **Embedded views via a Markdown fence**, not iframe / template override
  — picked at the May 15th maintainers call. Docs authors use
  `schema-explorer` fenced blocks, which the Markdown formatter renders into
  custom elements. Each embed is a single DOM node to MkDocs, so Material
  TOC, headings nav, and search stay native. Earlier iframe and
  Jinja-override variants were collapsed into the current Material-hosted
  entry page, `docs/schema-explorer.md`.
- **Source under `tools/`, generated assets in MkDocs output.** The hook
  rebuilds directly into `<site_dir>/_assets/schema-explorer/`; only the manual
  build target writes under `tools/schema-explorer/build/`.
