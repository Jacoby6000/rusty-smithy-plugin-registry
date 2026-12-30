# rusty-smithy-plugin-registry

This catalog lists reviewed Smithy models and executable build plugins from
GitHub Releases. The v1 contract is a draft.
[Register a release](https://github.com/Smithplates/rusty-smithy-plugin-registry/issues/new?template=register.yml)
to request review. The files under `examples/` contain fictitious releases.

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

## Request review

Run the [local upload checks](docs/publisher.md#before-tagging) before tagging.
When intake is enabled, [submit the published repository and tag](docs/publisher.md#manual-request)
once. Find your issue number in [Prepare release review](https://github.com/Smithplates/rusty-smithy-plugin-registry/actions/workflows/register.yml).
Check the summary for the PR link and failed step logs for diagnostics.
If intake was paused, comment `retry` on the same issue when it resumes.
See [request status and retries](docs/registration.md#publishers).

Enrolled publishers can use the [protected tag workflow](docs/publisher.md#protected-tag-workflow).
The [implementation actions](https://github.com/Smithplates/rusty-smithy-registry-impl/blob/main/README.md)
let one tag push build, publish and request review in separate jobs.
If automation submitted the request, skip the manual form. Existing integrations can use the
[published release event](docs/publisher.md#published-release-event).
Only an independently reviewed catalog merge makes a release selectable.

## Rehearse a set of releases

Follow the [five-package rehearsal](docs/staged.md) to stage the manifests
and declared assets under `ROOT/releases/Smithplates/` outside this checkout.
After `uv sync --locked`, build disposable requests, records and indexes:

```sh
uv run --locked --offline python -I -m registry_tools.rehearse ROOT --tag Smithplates/Smithplates:rust-v0.1.0
uv run --locked --offline python -I -m registry_tools.indexes --root ROOT --check
```

The generator uses `rust-v0.1.0`. The other four packages use the default
`v0.1.0`. Check the [exact prerequisites](docs/staged.md#registration-order)
before releasing a provider.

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
The [registration workflows](docs/registration.md) follow the review process in
[zero-infra-mod-registry](https://github.com/Chiv2-Community/zero-infra-mod-registry):
a publisher requests registration, automation opens a verified PR, a
maintainer approves it, and consumers read the merged snapshot.
See the [offline rehearsal](docs/rehearsal.md) and
[operating checklist](docs/registration.md#operate-registration).

## Update the registry tools

The [implementation repository](https://github.com/Smithplates/rusty-smithy-registry-impl#development)
owns the Python package, tests and Docker image. The [catalog workflows](.github/workflows/),
[publisher actions](actions/) and [registration templates](templates/registration/)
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
