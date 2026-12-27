# Review package history

Compare complete snapshots at the approved base and proposed head. Use trusted
tooling and pin both commits. Repeat the check and review if either changes.
Keep the request, reason, evidence and reviewer decision on the PR. Link the
PR from the approved commit so earlier decisions can be audited.

## Offline check

Load every [v1 package](v1.md) from `registry/<owner>/<repo>.json` with
`contracts.parse("package", raw_bytes)`. Require exact lowercase paths, reject
duplicates, symlinks and unexpected files, and key each dictionary by lowercase
`owner/repo`. Use the same input as the [index builder](https://github.com/Jacoby6000/rusty-smithy-plugin-registry/issues/2).
Use separate objects for base and head. Never edit the approved copy in place.

```python
from contracts import parse
from history import check_history

# Before the first move, with no alias file in either tree:
check_history(before, after)

# For a move and every subsequent review, including unrelated changes:
check_history(
    before, after,
    before_aliases=parse("aliases", base_bytes) if base_bytes is not None else None,
    after_aliases=parse("aliases", head_bytes) if head_bytes is not None else None,
)
```

Choose one call. Read `history/aliases.json` at **both** commits. Pass `None`
only for a confirmed absent file. Fail on read or parse errors. Two package
dictionaries alone cannot detect a name retired before the base commit.
Compare each approved change in order when replaying several revisions.

`check_history` raises `ValueError` on invalid documents, conflicting IDs,
lost history or unauthorized edits. It accepts release and asset reordering.
It checks neither GitHub nor reviewer approval. Run the offline fixtures with
`uv run --locked --offline python -m unittest -v test_history`.

## Maintainer runbook

1. **New package or version.** Verify ownership and the exact published tag
   with the [registration checks](https://github.com/Jacoby6000/rusty-smithy-plugin-registry/issues/3).
   Confirm the GitHub repository ID, release ID, metadata source, manifest,
   dependencies and measured asset bytes. Add a fresh tag and version. Keep
   every prior tag, version, release ID, publication time, release note,
   manifest, metadata proof and asset record. Never repair bytes in place.
   Repository, release and upload IDs are each unique across the catalog.
2. **Advisory.** Identify the affected repository ID, tag and release ID on
   the PR. Cite the upstream report or public incident reference, verification
   date and recommended action. Put the reason and reference in `advisory`,
   e.g. `Linux output may be incomplete; see publisher issue #42.` Leave
   `status` as `active` for an informational warning. Correct or mark an
   advisory resolved with new text; retain the field. Git preserves each
   revision. Reviewers verify the source and reason; the offline check only
   validates the text and requires a changed advisory for a status change.
3. **Deprecation.** Set `status` to `deprecated`, explain the migration and
   name a verified replacement if available. The release remains selectable
   with a warning. To restore `active`, document why support resumed.
4. **Withdrawal (yank).** Set `status` to `withdrawn`. Explain the risk,
   scope and remediation. Retain all evidence even when upstream assets are
   gone. Withdrawal is permanent; publish a new version for a replacement.
5. **Deletion request.** Verify the requester and affected coordinates.
   Use withdrawal for each affected release. Escalate legal or sensitive
   material privately to the maintainers; record a safe public reason and
   case reference. Stop publication if ordinary retention is in dispute.
   This check has no deletion override.
6. **Rename or transfer.** Follow the procedure below. Rebuild indexes from
   the proposed packages, inspect the diff and require maintainer approval
   before publication. Apply the same checks to direct PRs and corrections.

## Verify a move

Resolve the existing numeric ID through GitHub's `GET /repositories/{id}`.
Confirm the new canonical name and ID via `GET /repos/{owner}/{repo}`.
Verify publisher authority after a transfer. Recheck release IDs, tags,
upload IDs and available bytes against the approved record. Stop and
investigate conflicting evidence. Record the old and new names, ID, reason,
API evidence and review date on the PR. A redirect is insufficient proof.

For `example/tools` moving to `publisher/reports` with repository ID `100`:

- Move the package to `registry/publisher/reports.json`. Change `repository`
  and the repository segment of every uploaded asset URL, including uploaded
  metadata. For asset `300` the only valid URL is
  `https://api.github.com/repos/publisher/reports/releases/assets/300`.
  Leave tagged metadata commits and manifest contents untouched. A case-only
  spelling change updates the URLs but keeps the lowercase path.
- Reserve the old lowercase name in [history/aliases.json](../schemas/v1/aliases.schema.json)
  on the first move. Keep this file outside the package and generated trees:

  ```json
  {"schemaVersion": 1, "aliases": {"example/tools": 100}}
  ```

- Add exactly the former name for each move. Retain all older aliases mapped
  directly to the same ID. A case-only change adds none. Reject swaps,
  returns to reserved names and claims by a new ID, even after further moves.
  Never generate a second package for an alias or silently redirect requests.
  Check new dependencies against canonical names during registration.

## Consumer signals

- **Online:** Pin a single `db` revision. Search includes deprecated and
  withdrawn releases. Read the package for advisories, including active
  warnings. Warn on deprecation. Exclude withdrawals from new installs;
  report them explicitly for existing locks and stop automatic refresh.
  Report a missing release as unknown. Never interpret absence as a yank.
- **Moved lock:** If the old path is absent, locate the locked repository ID
  in the same search snapshot. Check the full package against the exact tag,
  release ID, metadata evidence, asset IDs, sizes and digests before proposing
  a coordinate update. Require explicit review. Reject any identity mismatch.
  Inspect the pinned historical snapshot for original URLs and coordinates.
- **Offline:** Report the cached snapshot revision and last known status.
  Honor known withdrawals. If metadata is absent, report status unknown;
  a stale cache cannot prove current availability. Retain the original lock
  and evidence. Verify any cached bytes against the lock and require separate
  execution authorization.
