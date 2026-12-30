# Rehearse a staged catalog

Use a disposable directory outside this checkout, with no `.git` or
`history` directory. Keep its contents private.
The rehearsal creates synthetic release evidence. It never contacts GitHub,
runs an upload, creates a tag or submits a request.

## Stage and verify

Use the original build outputs for the five proposed `0.1.0` releases.
Copy each [v1 manifest](v1.md) and exactly its declared uploads as flat
regular files. Preserve the repository spelling, filenames and bytes:

```text
ROOT/releases/Smithplates/
  Smithplates/
    rusty-smithy.json
    smithplates-x86_64-unknown-linux-gnu
    smithplates.codegen.http.client-bindings.smithy
    smithplates.codegen.http.model-policies.smithy
    smithplates.codegen.http.smithy
    smithplates.codegen.sql.service.smithy
    smithplates.codegen.sql.smithy
  smithplates-cli/
    rusty-smithy.json
    smithplates.cli.smithy
  smithplates-capn-proto-core/
    rusty-smithy.json
    smithplates.capnp.smithy
  smithplates-cli-rust/
    rusty-smithy.json
    smithplates-cli-rust-x86_64-unknown-linux-gnu
  smithplates-capn-proto-rust/
    rusty-smithy.json
    smithplates-capn-proto-rust-x86_64-unknown-linux-gnu
```

The generator's release artifact also includes the Linux and source archives
and their two `.sha256` files. Verify those four files separately against the
[distribution build](https://github.com/Smithplates/Smithplates/blob/main/docs/contributing/rust-distribution.md).
Only the seven files above belong in the generator's rehearsal directory.
Keep `smithplates-assets.json` as internal build evidence.

Check the provider manifests against the [registration order](#registration-order).
`smithplates-cli-rust` always needs **both** entries in `dependencies`:

```json
[
  {"repository": "Smithplates/Smithplates", "tag": "rust-v0.1.0"},
  {"repository": "Smithplates/smithplates-cli", "tag": "v0.1.0"}
]
```

The rehearsal defaults to `v0.1.0` for each package. `--tag` overrides
the generator's tag without rewriting any dependencies. Keep the files
unchanged throughout the run. From the
[catalog root](https://github.com/Smithplates/rusty-smithy-plugin-registry),
replace `ROOT` with the path to the disposable directory:

```sh
uv sync --locked
uv run --locked --offline python -I -m registry_tools.rehearse ROOT --tag Smithplates/Smithplates:rust-v0.1.0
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

Expect five requests, five package histories and five search rows. Check
the exact tags and dependencies below. Output paths use lowercase names.
JSON retains the directory spelling. Rerunning the command checks for
identical output and leaves existing files intact. Never copy synthetic
records, requests or API URLs into a live catalog.

For rejection checks, use a fresh disposable directory each time:

- Stage only `smithplates-cli-rust`. Run the rehearsal command above
  without `--tag` and its value. Expect a nonzero exit for a missing prerequisite.
- Stage all five and omit the override again. The generator defaults to `v0.1.0`,
  leaving `Smithplates/Smithplates:rust-v0.1.0` unavailable. Expect failure
  even though every manifest says `0.1.0`.

Neither failure should leave `requests/`, `registry/` or `plugin_db/`.
Dependency cycles also fail.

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

## Registration order

These are proposed coordinates. Start with an independently approved
generator or model package. Verify its [first request](publisher.md#verify-the-first-request)
through consumer lookup before proceeding. Each provider must wait until
its exact prerequisites are merged and selectable on catalog `main`:

| Proposed release | Catalog prerequisites before tagging |
| --- | --- |
| `Smithplates/Smithplates:rust-v0.1.0` | None |
| `Smithplates/smithplates-cli:v0.1.0` | None |
| `Smithplates/smithplates-capn-proto-core:v0.1.0` | None |
| `Smithplates/smithplates-cli-rust:v0.1.0` | `Smithplates/Smithplates:rust-v0.1.0` and `Smithplates/smithplates-cli:v0.1.0` |
| `Smithplates/smithplates-capn-proto-rust:v0.1.0` | `Smithplates/smithplates-capn-proto-core:v0.1.0` |

Check the package record for each exact tag. Active and deprecated releases
qualify. A GitHub Release alone, an open catalog PR or a withdrawn record
cannot satisfy a dependency.

Omit source-only repositories until they offer a model or standalone
executable. Give each selected provider a distinct base ID and test every
advertised target. Verify the canonical public repository and publisher,
the real tag and commit, a new version, uploaded bytes and exact selectable
prerequisite tags. For a [move](history.md#verify-a-move), retain the
reviewed ID, evidence and former names. Check withdrawals before installing.

Only after authorization and [activation](registration.md#separate-activation)
should a publisher request review of an actual published release. Generate a
fresh request and verify its live evidence independently.
