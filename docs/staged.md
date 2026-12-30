# Rehearse a staged catalog

Use a disposable directory outside this checkout, with no `.git` or
`history` directory. Keep its contents private.
The rehearsal creates synthetic release evidence. It never contacts GitHub,
runs an upload, creates a tag or submits a request.

## Stage and verify

Use one directory per repository, preserving its display case. Include
`rusty-smithy.json` and exactly its declared uploads as flat regular files.
For example:

```text
ROOT/releases/Smithplates/
  smithplates-cli/
    rusty-smithy.json
    smithplates.cli.smithy
  smithplates-cli-rust/
    rusty-smithy.json
    smithplates-cli-rust-x86_64-unknown-linux-gnu
```

Use [v1 manifests](v1.md) with version `0.1.0`. The rehearsal assigns the
exact tag `v0.1.0` to every package. In the example, include this entry in
the executable's `dependencies` array:

```json
{"repository": "Smithplates/smithplates-cli", "tag": "v0.1.0"}
```

Stage every prerequisite. Missing tags and dependency cycles fail. Keep
the files unchanged throughout the run. From the
[catalog root](https://github.com/Smithplates/rusty-smithy-plugin-registry),
replace `ROOT` with the path to the disposable directory:

```sh
uv sync --locked
uv run --locked --offline python -I -m registry_tools.rehearse ROOT
uv run --locked --offline python -I -m registry_tools.indexes --root ROOT --check
```

The CLI is silent on success. It starts with an empty catalog, checks
uploads with the [publisher checks](publisher.md) and prepares one
[registration](registration.md) at a time, prerequisites first. Local
responses supply synthetic IDs, tag commits and timestamps. The
[release verifier](verification.md) streams each original file again.
Each proposal checks the entire candidate, including history and indexes.

| Output under `ROOT` | Contents |
| --- | --- |
| `requests/smithplates/<repo>.json` | One v1 request per repository |
| `registry/smithplates/<repo>.json` | Verified manifest, metadata and asset evidence |
| `plugin_db/` | Generated list, search index and `packages/smithplates/<repo>.json` |

Output paths use lowercase names. JSON retains the directory spelling.
Rerunning the command checks for identical output and leaves existing
files intact. Use a fresh directory for a different set or changed bytes.
Never copy synthetic records, requests or API URLs into a live catalog.

Run the [staging tests](https://github.com/Smithplates/rusty-smithy-registry-impl/blob/main/tests/test_rehearse.py)
from the [implementation root](https://github.com/Smithplates/rusty-smithy-registry-impl#development):

```sh
uv sync --locked
.venv/bin/python -I -m unittest discover -s tests -t . -p 'test_rehearse.py' -v
```

## Check the consumer

Point the consumer's fixture reader at `ROOT/plugin_db` and `ROOT/releases`
for one snapshot, for example `fixture=example/catalog@main`. Look up each
lowercase package path and exact tag. Read files under
`releases/<repository>/<asset>` using the record's case. Explicitly pin
every prerequisite. Check status, sizes and hashes before caching.
Review each executable, approve the complete execution plan, disconnect
the fixture source and repeat the build offline. Compare outputs byte for byte.
The registry tests use fixture payloads; the build requires working executables.
For [live lookups](v1.md#consumer-snapshot), resolve `main` once and use the
same commit SHA for every catalog file.

## Before requesting real registration

These are upload requirements for the proposed Smithplates packages.
Any other repository with eligible assets can join the rehearsal.

| Repository under `Smithplates` | Required uploads besides the manifest | Register first |
| --- | --- | --- |
| `Smithplates` | Five Smithy models and standalone `smithplates` builds | Any declared prerequisites |
| `smithplates-cli` | `smithplates.cli.smithy` | Any declared prerequisites |
| `smithplates-cli-rust` | Standalone `smithplates-cli-rust` builds | `smithplates-cli`; also `Smithplates` when using its traits |
| `smithplates-capn-proto-core` | `smithplates.capnp.smithy` | Any declared prerequisites |
| `smithplates-capn-proto-rust` | Standalone `smithplates-capn-proto-rust` builds | `smithplates-capn-proto-core` |

Omit source-only repositories until they offer a model or standalone
executable. Give each selected provider a distinct base ID and test every
advertised target. Verify the canonical public repository and publisher,
the real tag and commit, a new version, uploaded bytes and exact selectable
prerequisite tags. For a [move](history.md#verify-a-move), retain the
reviewed ID, evidence and former names. Check withdrawals before installing.

Only after authorization and [activation](registration.md#separate-activation)
should a publisher request review of an actual published release. Generate a
fresh request and verify its live evidence independently.
