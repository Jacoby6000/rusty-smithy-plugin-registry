# Request and review a release

**Inactive.** The [form and workflows](../templates/registration/) are templates.
The following procedure applies after a separate activation decision.

## Publishers

1. Publish a [v1 release](v1.md) and register its prerequisites first.
2. Open **Register a release**. Keep `[Register] ` at the start of the title.
   Replace the example repository and tag with the exact release coordinate.
   Submit one request. The rendered issue body looks like this:

   ````text
   ### Registration request

   ```json
   {
     "schemaVersion": 1,
     "action": "add-release",
     "repository": "example/tools",
     "tag": "tools-v1.2.3"
   }
   ```
   ````

3. Check **Actions → Prepare release review** for the review PR link, an
   already-registered result or a diagnostic. Correct the issue or finish the
   release uploads. The opener or a repository owner, member or collaborator
   can comment `retry` on the open issue. Each attempt reads the **current**
   issue. Edits alone and comments on PRs do not start registration.
4. For conflicting evidence, stop and investigate. Use a new version and tag
   for corrections. Follow the [download retry guidance](verification.md).

## Maintainers

The read job pins tooling and data to the workflow commit on `main`. It verifies
the requested release, appends in a temporary snapshot, regenerates indexes and
rechecks the complete candidate. Job outputs carry the proposal digest and
the verifier's attempt number. The one-day artifact contains the issue body,
number, base and generated UTF-8 changes. The writer checks the digest, current
issue and base. It creates Git objects, a new branch and a PR linked by
`Closes #…`. It never updates refs, approves or merges. Neither job executes
release assets.

After a transient writer failure, rerun the `review` job to reuse the verified
proposal. This repeats the digest, issue and base checks without downloading
the release again. If the artifact expired or the issue or release changed,
comment `retry` on the open issue for fresh verification.

Identical registrations preserve status and advisories. A repository ID,
version and base share one proposal branch. An identical retry reuses the
open PR, which links the original issue. Close duplicate requests manually.
A conflicting tree, different parent or closed review needs inspection. If
two writers race, only one can create the ref; retry after checking the result.
If `main` advances, use `retry` on the issue and close the superseded PR.
A late race or interrupted write may leave an unused branch or stale PR.
Reconcile the issue with the actual diff before approval.

The validator identifies PR edits from the unique merge base with `main`.
Direct catalog PRs must include current `main` and change only package records,
generated files and `history/aliases.json`. Only [moves](history.md) can change
the alias map. Reformatting is allowed, and an absent file is equivalent to an
empty map. Keep `registry/.gitkeep` unchanged. Regenerate indexes with
`indexes.py`. Separate tooling edits.

The trusted `pull_request_target` job fetches the PR head from
the public registry as Git objects. It compares pinned blobs without checking
out the candidate. It verifies the live base and PR head again at the end.

**Before merging any catalog PR:**

- Require a successful **Validate registry PR** run showing `Validated` and
  the exact current `main` and PR head SHAs in its summary. A target workflow
  runs in the base context. Its green status alone cannot certify a PR head.
  [Events from `GITHUB_TOKEN`](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/trigger-a-workflow)
  can suppress downstream runs or require approval. If absent, have a human
  maintainer close and reopen the PR. Check the new run. Never bypass a
  missing, stale or failed validation.
- Confirm publisher authority, the exact release and dependency coordinates,
  metadata provenance, hashes, plugin arguments and targets. Inspect the
  generated diff and follow the [history runbook](history.md). Review all
  changed SHAs again. Only a maintainer should approve and merge.
- Use **Squash and merge** or **Create a merge commit**. Validation covers
  the final PR tree. Both methods put that tree on `main` as one first-parent
  transition. **Rebase and merge** can expose unvalidated intermediate trees,
  such as a package addition before its indexes, and break replay.

## Checks and replay

Use trusted code with separate, clean Git snapshots. Each contains `registry/`,
`plugin_db/` and optional `history/aliases.json`. Compare each first-parent
transition in order with `validation.validate_transition(before, after)`.
This checks both index trees, paths, identities, immutable history, both alias
maps and prerequisites offline. A new release needs a canonical dependency
name and an already approved tag. Existing manifests can retain former names
bound by ID. Keep every selectable dependency active or deprecated. Withdraw
affected dependents together if necessary. Never introduce a withdrawn record.

Collect the moved repository IDs returned by each offline transition. For
the final transition, call `validation.validate_candidate(before, after,
earlier_moves=moved_ids, token=...)`. This confirms the latest name and ID
for moves across the [publication interval](publishing.md#publication-checks)
and measures all active and deprecated
releases using the [verifier](verification.md). Withdrawn releases retain
their historical evidence even if the files disappeared. Reviewers supply
optional release notes; approval freezes them. Neither function enforces PR
path policy or decides whether a human approved the change.

```sh
uv sync --locked
uv run --locked --offline python -m unittest -v
uv run --locked --offline python indexes.py --check
```

The offline fixtures exercise simulated GitHub responses, local Git refs,
issue edits, retries, workflow permissions and the review diff.

## Separate activation

1. Review the code, action pins and lockfile on the protected default branch
   `main`. Require current branches, independent maintainer approval and
   dismissal of stale reviews. Disable rebase merges. Allow squash merges,
   merge commits or both. Prevent force pushes, direct pushes and bot bypass.
   Restrict edits to registration branches. Enforce the manual SHA
   comparison above. Keep release and publication credentials out of these jobs.
2. Enable Issues and Actions. Allow GitHub Actions to create PRs in repository
   settings. The verifier needs `contents: read` and `issues: read`; the
   writer needs `contents: write`, `pull-requests: write` and `issues: read`.
   Direct validation needs read access to contents and PRs only. Use the
   job-scoped `GITHUB_TOKEN` and GitHub-hosted Linux runners.
3. In a separately reviewed change copy `templates/registration/validate.yml`
   to `.github/workflows/validate.yml`. Confirm trusted validation and the
   human reopen procedure before accepting issues. Then copy `register.yml`
   to `.github/workflows/register.yml` and `issue.yml` to
   `.github/ISSUE_TEMPLATE/register.yml`. Keep all checkout refs pinned to
   `github.workflow_sha` and actions pinned to full commit IDs.
