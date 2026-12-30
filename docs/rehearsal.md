# Rehearse the first registrations

To check your own staged files without Git, use the
[disposable catalog CLI](staged.md).

Use a local checkout with Git, Python 3.11 or newer, `uv` and an executable
temporary directory. From the repository root:

```sh
uv sync --locked
uv run --locked --offline python -m unittest -v test_rehearsal
uv run --locked --offline python indexes.py --check
```

The [five tests](../test_rehearsal.py) use temporary Git repositories and
in-memory GitHub responses. Only dependency setup may need network access.
All names, release IDs and bytes are fixtures. The tests run no release
assets and delete their local branches with the temporary repositories.
Live registration and publication require separate approval.

## Author

The rehearsal submits the [manual form](registration.md#publishers) once
for each repository and tag below. For example, the first request is:

```json
{
  "schemaVersion": 1,
  "action": "add-release",
  "repository": "demo/smithplates",
  "tag": "rust-v0.1.0"
}
```

| Repository | Tag | Version | Author | Advertised plugins |
| --- | --- | --- | --- | --- |
| `demo/smithplates` | `rust-v0.1.0` | `0.1.0` | Demo Publisher | `smithplates` |
| `example/tools` | `tools-v1.2.3` | `1.2.3` | A. Publisher | `report`, `check-service` |
| `demo/smithplates` | `rust-v0.1.1` | `0.1.1` | Demo Publisher | `smithplates` |

The Smithplates fixture models five IDLs and one Linux x86-64 executable.
The [second publisher](../examples/rusty-smithy.json) shares one executable
between two plugins and offers an ARM64 build of `report`.

## Reviewer

`register` applies only the proposed files to a temporary checkout. Each
first registration changes four paths: `registry/<owner>/<repo>.json`,
`plugin_db/packages/<owner>/<repo>.json`, `plugin_db/plugin_list_index.txt`
and `plugin_db/search-index.json`. The second version leaves the list alone.
An identical retry produces an empty diff.

`approve` checks the candidate commit against the current base before a
local fast-forward. In a live review, follow the
[maintainer checklist](registration.md#maintainers) before merging.
`publish` validates every intervening change, checks release bytes again
and pushes the exact approved commit to the disposable `db` branch.

## Consumer

Resolve `db` once. Read all three types of `plugin_db` files at that SHA:

1. `plugin_list_index.txt` contains `demo/smithplates` and `example/tools`.
2. In `search-index.json`, find `smithplates` under `plugins` or look up
   `A. Publisher` in `authors`. The test checks all three rows, including
   both tag spellings for the generator.
3. In `packages/demo/smithplates.json`, select by exact `tag`. The test
   compares each manifest and payload size and SHA-256 against the original
   upload bytes for both publishers. Unadvertised `extras.zip` is excluded.

A subsequent reviewed change withdraws `rust-v0.1.0`. Its search row becomes
`withdrawn`; the details retain the hashes and add `Use rust-v0.1.1.`
The earlier SHA still reproduces the original records. Check current
withdrawals before using an older pin.

## Expected results

All five tests must pass and the index check must exit silently.
`test_two_publishers_version_lookup_and_withdrawal` covers the successful
path. Four independent failure cases
each start from the approved `rust-v0.1.0` snapshot:

| Change | Expected rejection |
| --- | --- |
| Replace the executable with equal-length bytes after review | GitHub digest mismatch during publication |
| Replace the executable after review and update the manifest and GitHub digests to match | GitHub evidence differs from the approved record during publication |
| Submit `0.1.0` again as `other` | Duplicate package version during preparation |
| Restore the previous search index after adding `example/tools` | Stale `plugin_db` during publication |

Each failure leaves `db` at the original SHA. The test reads the package
again and verifies its active status, sizes and hashes.
