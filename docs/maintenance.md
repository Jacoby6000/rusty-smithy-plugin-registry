# Maintain the registry

Merging a catalog PR publishes a [snapshot](v1.md#consumer-snapshot) on
`main`. Follow the [review checklist](registration.md#maintainers) and
[history rules](history.md) before merging. See [intake settings](registration.md#operate-registration)
and [publisher enrollment](publisher-automation.md).

## Check a manifest

Maintainers can run these optional checks from the catalog root with
[uv](https://docs.astral.sh/uv/). The first command installs the pinned
[registry tools](https://github.com/Smithplates/rusty-smithy-registry-impl).
The remaining commands run offline and never execute release assets.

```sh
uv sync --locked
uv run --locked --offline python -I -m registry_tools.contracts release examples/rusty-smithy.json
uv run --locked --offline python -I -m registry_tools.contracts request examples/request.json
uv run --locked --offline python -I -m registry_tools.contracts package examples/package.json
uv run --locked --offline python -I -m registry_tools.contracts search examples/search-index.json
```

The checks are silent on success. `package` checks internal consistency.
[Registration](verification.md) verifies the original manifest and downloaded assets.
Use the [offline rehearsal](rehearsal.md) or [stage five packages](staged.md)
to test the full process without publishing.

## Rebuild the catalog

Keep one reviewed [package history](../examples/package.json) at
`registry/<owner>/<repo>.json`. Use lowercase ASCII path components.
Leave the repository's display spelling in the JSON. The empty `.gitkeep`
allows a checkout with no registrations. Example records stay outside the catalog.

Use a clean, dedicated checkout. Generation replaces the entire `plugin_db/`
directory. Check mode reports differences without writing.

```sh
uv run --locked --offline python -I -m registry_tools.indexes
uv run --locked --offline python -I -m registry_tools.indexes --check
```

Commit the generated changes alongside the reviewed input.

Search rows and package paths follow lowercase repository order. Within each
package, releases sort by UTC publication timestamp, then exact tag, both
descending. Asset evidence sorts by filename. Author and argument order stay
intact. Plugin targets and search keywords and languages sort in ascending
order. Withdrawn releases remain visible for diagnostics. Plugin IDs are scoped
to the package: two publishers may offer the same ID.

## Documents

| Document | Written by | Example | Schema |
| --- | --- | --- | --- |
| `rusty-smithy.json` | Publisher | [Two plugins and one model](../examples/rusty-smithy.json) | [Release](../schemas/v1/release.schema.json) |
| Registration request | Publisher | [Exact repository and tag](../examples/request.json) | [Request](../schemas/v1/request.schema.json) |
| Package history | Registry reviewer | [Release evidence](../examples/package.json) | [Package](../schemas/v1/package.schema.json) |
| Search index | Registry tooling | [Release summary](../examples/search-index.json) | [Search](../schemas/v1/search.schema.json) |

The [v1 contract](v1.md) is a draft. The examples use fictitious releases.
The [registration workflows](registration.md) follow the review process in
[zero-infra-mod-registry](https://github.com/Chiv2-Community/zero-infra-mod-registry).

## Update the registry tools

The [implementation repository](https://github.com/Smithplates/rusty-smithy-registry-impl#development)
owns the Python package, tests and Docker image. The [catalog workflows](../.github/workflows/),
[publisher actions](../actions/) and [registration templates](../templates/registration/)
use its setup action on GitHub-hosted Linux runners. Before the first release,
the action builds the reviewed source revision. For a tagged version it
verifies the GHCR image's provenance against that revision and runs by digest.
A failed pull or verification stops the job.

Keep the deployed workflows and issue form identical to their tested
templates. Update all implementation action pins and the `pyproject.toml` source to the
same full reviewed implementation commit. Match the package version, run
`uv lock`, and review the lock and CI results together. Align these pins
before tagging the first implementation release. Pin the publisher examples
to a reviewed catalog commit containing the updated actions. Keep that
commit reachable on `main` when merging. To roll back the tooling,
restore a compatible set of reviewed pins and its lock in a new PR.
