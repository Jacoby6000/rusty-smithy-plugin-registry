# rusty-smithy-plugin-registry

This repository defines how a Git-backed catalog describes Smithy models
and executable build plugins hosted on GitHub Releases. The v1 contract
is a draft. Registration and a live catalog are still in development.
The files under `examples/` contain fictitious releases.

## Check a manifest

Install [uv](https://docs.astral.sh/uv/) and run these commands from the
repository root. The first command installs the locked Python dependencies.
The checks run offline and never execute release assets.

```sh
uv sync --locked
uv run --locked --offline python contracts.py release examples/rusty-smithy.json
uv run --locked --offline python contracts.py request examples/request.json
uv run --locked --offline python contracts.py package examples/package.json
uv run --locked --offline python contracts.py search examples/search-index.json
uv run --locked --offline python -m unittest -v
```

Replace `examples/rusty-smithy.json` with your manifest. Success is silent.
Validation errors print a diagnostic and return a nonzero exit status.
`package` checks the record's internal consistency. Verifying the original
manifest bytes and every downloaded asset is a separate registration step.

See [publisher checks and requests](docs/publisher.md) to test staged
uploads, generate a manual request and evaluate the inactive Actions examples.

## Rehearse a set of releases

Stage each manifest and its assets in a separate directory under
`ROOT/releases/Smithplates/`. Run `uv run --locked python rehearse.py ROOT`
to verify the uploads and build disposable requests, records and indexes.
See [staging and offline lookup](docs/staged.md) for the layout and checks.

## Rebuild the catalog

Keep one reviewed [package history](examples/package.json) at
`registry/<owner>/<repo>.json`. Use lowercase ASCII path components.
Leave the repository's display spelling in the JSON. The empty `.gitkeep`
allows a checkout with no registrations. Example records stay outside the catalog.

```sh
uv run --locked --offline python indexes.py
uv run --locked --offline python indexes.py --check
```

Run in a clean, dedicated checkout. Generation replaces the entire `plugin_db/`
directory, including obsolete files. Check mode reports differences without
writing. Commit the generated changes alongside the reviewed input. Only
publish a commit after history and release verification.

Search rows and package paths follow lowercase repository order. Within each
package, releases sort by UTC publication timestamp, then exact tag, both
descending. Asset evidence sorts by filename. Author and argument order stay
intact. Plugin targets and search keywords and languages sort in ascending
order. Withdrawn releases remain visible for diagnostics. Plugin IDs are scoped
to the package: two publishers may offer the same ID.

## Documents

| Document | Written by | Example | Schema |
| --- | --- | --- | --- |
| `rusty-smithy.json` | Publisher | [Two plugins and one model](examples/rusty-smithy.json) | [Release](schemas/v1/release.schema.json) |
| Registration request | Publisher | [Exact repository and tag](examples/request.json) | [Request](schemas/v1/request.schema.json) |
| Package history | Registry reviewer | [Release evidence](examples/package.json) | [Package](schemas/v1/package.schema.json) |
| Search index | Registry tooling | [Release summary](examples/search-index.json) | [Search](schemas/v1/search.schema.json) |

See the [v1 contract](docs/v1.md) for protocol, identity and integrity rules.
The [inactive registration templates](docs/registration.md) follow the review process in
[zero-infra-mod-registry](https://github.com/Chiv2-Community/zero-infra-mod-registry):
a publisher requests registration, automation opens a verified PR, a
maintainer approves it, and a validated `db` snapshot serves consumers.
See [snapshot publication](docs/publishing.md) for the offline rehearsal,
activation checklist and recovery procedure. Publication is inactive.
