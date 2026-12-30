# rusty-smithy-plugin-registry

This catalog lists reviewed Smithy models and executable build plugins from
GitHub Releases. The v1 contract is a draft. Registration is inactive and
the catalog is empty. The files under `examples/` contain fictitious releases.

Consumers resolve `Smithplates/rusty-smithy-plugin-registry@main` once and
read the [search index](plugin_db/search-index.json), package list and
package records at that commit. Merging a reviewed change to `main` makes
the new snapshot available. See the [consumer contract](docs/v1.md#consumer-snapshot).

## Check a manifest

Install [uv](https://docs.astral.sh/uv/) and run these commands from the
repository root. The first command installs the pinned
[registry tools](https://github.com/Smithplates/rusty-smithy-registry-impl).
The remaining commands run offline and never execute release assets.

```sh
uv sync --locked
uv run --locked --offline python -I -m registry_tools.contracts release examples/rusty-smithy.json
uv run --locked --offline python -I -m registry_tools.contracts request examples/request.json
uv run --locked --offline python -I -m registry_tools.contracts package examples/package.json
uv run --locked --offline python -I -m registry_tools.contracts search examples/search-index.json
```

Replace `examples/rusty-smithy.json` with your manifest. Success is silent.
Validation errors print a diagnostic and return a nonzero exit status.
`package` checks the record's internal consistency. Verifying the original
manifest bytes and every downloaded asset is a separate registration step.

See [publisher checks and requests](docs/publisher.md) to test staged
uploads, generate a manual request and evaluate the inactive Actions examples.

## Rehearse a set of releases

Stage each manifest and its assets in a separate directory under
`ROOT/releases/Smithplates/`. Run `uv run --locked python -I -m registry_tools.rehearse ROOT`
to verify the uploads and build disposable requests, records and indexes.
See [staging and offline lookup](docs/staged.md) for the layout and checks.

## Rebuild the catalog

Keep one reviewed [package history](examples/package.json) at
`registry/<owner>/<repo>.json`. Use lowercase ASCII path components.
Leave the repository's display spelling in the JSON. The empty `.gitkeep`
allows a checkout with no registrations. Example records stay outside the catalog.

```sh
uv run --locked --offline python -I -m registry_tools.indexes
uv run --locked --offline python -I -m registry_tools.indexes --check
```

Run in a clean, dedicated checkout. Generation replaces the entire `plugin_db/`
directory, including obsolete files. Check mode reports differences without
writing. Commit the generated changes alongside the reviewed input. Before
merging, require [validation of the exact proposal](docs/registration.md#maintainers)
against current `main` and independent approval. Reject stale evidence and
regenerate outdated indexes. For corrections, submit a new proposal following
the [history and withdrawal rules](docs/history.md).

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
maintainer approves it, and consumers read the merged snapshot.
See the [offline rehearsal](docs/rehearsal.md) and
[activation checklist](docs/registration.md#separate-activation).

## Update the registry tools

The [implementation repository](https://github.com/Smithplates/rusty-smithy-registry-impl#development)
owns the Python package, tests and Docker image. The [catalog workflow](.github/workflows/contracts.yml),
[publisher actions](actions/) and [registration templates](templates/registration/)
use its setup action on GitHub-hosted Linux runners. Before the first release,
the action builds the reviewed source revision. For a tagged version it
verifies the GHCR image's provenance against that revision and runs by digest.
A failed pull or verification stops the job.

Update all implementation action pins and the `pyproject.toml` source to the
same full release commit. Match the package version, run `uv lock`, and
review the lock and CI results together. To roll back the tooling, restore
the preceding pins and lock in a new PR. Refresh the publisher example pins
after the registry changes merge.
