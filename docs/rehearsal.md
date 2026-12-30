# Rehearse the first registrations

To check your own staged files without Git, use the
[disposable catalog CLI](staged.md).

Use Git, Python 3.11 or newer, `uv` and an executable temporary directory.
Check the indexes from the
[catalog root](https://github.com/Smithplates/rusty-smithy-plugin-registry):

```sh
uv sync --locked
uv run --locked --offline python -I -m registry_tools.indexes --check
```

Run the [seven tests](https://github.com/Smithplates/rusty-smithy-registry-impl/blob/main/tests/test_rehearsal.py)
from the [implementation root](https://github.com/Smithplates/rusty-smithy-registry-impl#development):

```sh
uv sync --locked
.venv/bin/python -I -m unittest discover -s tests -t . -p 'test_rehearsal.py' -v
```

Only dependency setup may need network access. The tests use temporary Git
repositories and in-memory GitHub responses. All names, release IDs and
bytes are fixtures. The tests run no release assets and make no live requests.
Use [live registration](registration.md) only for real published releases.

## Author

The successful rehearsal simulates the [manual form](registration.md#publishers)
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

`propose` detaches `HEAD` at local `main` and commits only the proposed files.
Each first registration changes four paths: `registry/<owner>/<repo>.json`,
`plugin_db/packages/<owner>/<repo>.json`, `plugin_db/plugin_list_index.txt`
and `plugin_db/search-index.json`. The second version leaves the list alone.
An identical retry produces an empty diff.

While `HEAD` is detached, `approve` calls `validate_pr` with the current
`main` SHA and the candidate SHA. It rechecks history and indexes, then
verifies release evidence against simulated GitHub responses. On success
it switches back to `main` and fast-forwards to the approved commit.
In a live review the workflow stays on the trusted base and reads the PR
head as Git objects. Follow the [maintainer checklist](registration.md#maintainers)
before merging. The merge itself publishes the snapshot.

## Consumer

Resolve `main` once. Read all three types of `plugin_db` files at that SHA:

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

All seven tests must pass and the index check must exit silently.
`test_two_publishers_version_lookup_and_withdrawal` covers the successful
path above. Four independent rejection cases each start from the approved
`rust-v0.1.0` snapshot:

| Change | Expected rejection |
| --- | --- |
| Replace the approved executable with equal-length bytes after preparing the next PR | GitHub digest mismatch before merge |
| Replace the executable and update the manifest and GitHub digests to match | GitHub evidence differs from the approved record before merge |
| Submit `0.1.0` again as `other` | Duplicate package version during preparation |
| Restore the previous search index after adding `example/tools` | Stale `plugin_db` before merge |

Each failure leaves `main` at the original SHA. The test reads the package
again and verifies its active status, sizes and hashes.

The final two tests check moves and snapshot isolation:

- Move `demo/smithplates` to `other/smithplates`, reserve the old name and
  withdraw its only release. A lookup by ID `400` returning the old name
  blocks the merge. Once both GitHub lookups agree, the same head passes
  and the release remains withdrawn.
- Commit an `export-ignore` rule, a `registry_tools/validation.py` that
  raises on import and a package formatting change. Edit the package again
  without committing. `snapshot` copies only the committed catalog blobs,
  preserving their exact bytes. The copied indexes still pass validation.
