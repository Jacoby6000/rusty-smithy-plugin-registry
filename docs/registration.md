# Request and review a release

The [trusted PR validator](../.github/workflows/validate.yml) runs on PRs to
`main`. Issue registration is still closed. The publisher steps below apply
once the [form and intake workflow](../templates/registration/) are enabled.
In [Smithplates/rusty-smithy-plugin-registry](https://github.com/Smithplates/rusty-smithy-plugin-registry),
merging a reviewed catalog PR to `main` publishes the snapshot. Consumers
read only `main`, [pinned to one commit](v1.md#consumer-snapshot).

## Publishers

1. Confirm all [exact prerequisites](staged.md#registration-order) are
   selectable on catalog `main` before publishing a [v1 release](v1.md).
   Enrolled packages should use the [protected tag workflow](publisher.md#protected-tag-workflow).
   If automation opened the issue, verify the request below and go to step 3.
2. For a [manual request](publisher.md#manual-request), open **Register a release**.
   Keep `[Register] ` at the start of the title.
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

Each job checks out the trusted workflow commit (`github.workflow_sha`) and
requires it to match current `main`. The jobs use that commit's schemas,
catalog and [implementation pin](publisher.md#action-pins-and-runner).

The read job verifies the requested release, appends it in a temporary snapshot,
regenerates indexes and rechecks the complete candidate. Job outputs carry
the proposal digest and the verifier's attempt number. The one-day artifact
contains the issue body, number, base and generated UTF-8 changes. The writer
checks the digest, current issue and base. It creates Git objects, a new
branch and a PR linked by `Closes #…`. It never moves an existing ref,
approves or merges. Neither job executes release assets.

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
empty map. Keep `registry/.gitkeep` unchanged. Separate tooling edits.
Regenerate indexes from the catalog root and include them in the same PR:

```sh
uv sync --locked
uv run --locked --offline python -I -m registry_tools.indexes
uv run --locked --offline python -I -m registry_tools.indexes --check
```

The trusted `pull_request_target` job stays at the detached `main` commit.
It fetches `refs/pull/<number>/head` from the public registry, checks the
fetched SHA against the event and reads the committed catalog blobs from
both SHAs. It never checks out the candidate or runs its code. It verifies
the live base and PR head before and after validation.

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

Before merging, the workflow calls
[`registry_tools.registration.validate_pr(base, head)`](https://github.com/Smithplates/rusty-smithy-registry-impl/blob/main/src/registry_tools/registration.py)
with the current `main` SHA and exact PR head SHA. A `False` result means
**No catalog changes**. For a catalog PR, the validator checks paths and
reads `registry/`, `plugin_db/` and optional `history/aliases.json` into
separate clean snapshots.

[`registry_tools.validation.validate_candidate(before, after)`](https://github.com/Smithplates/rusty-smithy-registry-impl/blob/main/src/registry_tools/validation.py)
checks both index trees, paths, identities, immutable history, both alias maps
and prerequisites. A new release needs canonical dependency names and tags
already approved on `main`. Existing manifests can retain former names bound
by ID. Keep every selectable dependency active or deprecated. Withdraw affected
dependents together if necessary. Never introduce a withdrawn record.

The [verifier](verification.md) checks each move by repository name and ID,
even when all releases are withdrawn. It remeasures **every** active and
deprecated release in the candidate, including unchanged releases. Withdrawn
releases retain their historical evidence even if the files disappeared.
Reviewers supply optional release notes; approval freezes them.

For an offline audit, compare consecutive first-parent snapshots in order with
`registry_tools.validation.validate_transition(before, after)`. This skips
live GitHub checks. Neither offline replay nor an index check establishes
maintainer approval or replaces pre-merge validation.

Run the offline fixtures from the
[implementation root](https://github.com/Smithplates/rusty-smithy-registry-impl#development):

```sh
uv sync --locked
.venv/bin/python -I -m unittest discover -s tests -t . -p 'test_registration.py' -v
.venv/bin/python -I -m unittest discover -s tests -t . -p 'test_validation.py' -v
```

The offline fixtures exercise simulated GitHub responses, local Git refs,
issue edits, retries and the review diff.

## Separate activation

1. Review the code, action pins and lockfile on the protected default branch
   `main`. Require current branches, independent maintainer approval and
   dismissal of stale reviews. Disable rebase merges. Allow squash merges,
   merge commits or both. Prevent force pushes, direct pushes and bot bypass.
   Restrict edits to registration branches. Enforce the manual SHA
   comparison above. Keep publisher secrets out of these jobs.
2. Enable Issues and Actions. Allow GitHub Actions to create PRs in repository
   settings. The verifier needs `contents: read` and `issues: read`; the
   writer needs `contents: write`, `pull-requests: write` and `issues: read`.
   Direct validation needs read access to contents and PRs only. Use the
   job-scoped `GITHUB_TOKEN` and GitHub-hosted `ubuntu-24.04` runners with
   Bash, Docker, Python 3.11+, Git and `gh`.
3. Check that `.github/workflows/validate.yml` matches its tested template.
   Confirm trusted validation and the human reopen procedure before accepting
   issues. Then copy `register.yml`
   to `.github/workflows/register.yml` and `issue.yml` to
   `.github/ISSUE_TEMPLATE/register.yml`. Keep all checkout refs pinned to
   `github.workflow_sha` with credential persistence disabled. Pin actions,
   including `Smithplates/rusty-smithy-registry-impl`, to full reviewed commit
   IDs. Keep the implementation pin, local uv dependency and lockfile in sync.
