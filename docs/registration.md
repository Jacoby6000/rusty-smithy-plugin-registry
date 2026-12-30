# Request and review a release

Use [Register a release](https://github.com/Smithplates/rusty-smithy-plugin-registry/issues/new?template=register.yml)
for one public GitHub release. Each request needs independent review.
In [Smithplates/rusty-smithy-plugin-registry](https://github.com/Smithplates/rusty-smithy-plugin-registry),
merging a reviewed catalog PR to `main` publishes the snapshot. Consumers
read only `main`, [pinned to one commit](v1.md#consumer-snapshot).

## Publishers

1. Confirm all [exact prerequisites](staged.md#registration-order) are
   selectable on catalog `main` before publishing a [v1 release](v1.md).
   Enrolled packages should use the [protected tag workflow](publisher.md#protected-tag-workflow).
   If automation opened the issue, verify the request below and go to step 3.
2. For a [manual request](publisher.md#manual-request), open the form above.
   Title it `[Register] owner/repo:tag` using the published repository and tag.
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

3. Find your issue number in [Prepare release review](https://github.com/Smithplates/rusty-smithy-plugin-registry/actions/workflows/register.yml).
   The summary links to the review PR or reports an existing registration.
   For failures, open the failed step's log. Correct the issue or finish the
   release uploads. If the run is missing or both jobs were skipped, check
   the title prefix and ask a maintainer to confirm intake is enabled.
4. To try again, the opener or a repository owner, member or collaborator
   can comment `retry` on the open issue. Requests submitted during a pause
   need this comment after intake resumes. Each attempt reads the **current**
   issue. Edits alone and comments on PRs do not start registration.
5. For conflicting evidence, stop and investigate. Use a new version and tag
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
  can suppress downstream runs or require approval. If prompted, inspect
  the PR and select **Approve workflows to run**. For missing validation,
  have a maintainer close and reopen the PR. Check the new run. Never bypass a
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

## Operate registration

Before enabling intake, confirm these settings in the public registry:

1. Protect default branch `main` with current PRs, required `contracts` and
   `validate` checks from GitHub Actions, one independent approval, last-push
   approval and dismissal of stale reviews. Require resolved conversations.
   Disable rebase merges, direct pushes, force pushes, deletion and bypass.
   Allow creation of `registration/*` branches and block updates and deletion.
2. Keep Issues and Actions enabled. In **Actions → General**, keep the token
   default read-only. Enable **Allow GitHub Actions to create and approve
   pull requests** where permitted by the organization. The writer uses this
   combined setting only for creation. It needs `contents: write`,
   `pull-requests: write` and `issues: read`. Verification needs read access
   to contents and issues. Validation needs read access to contents and PRs.
   Use only the job-scoped `GITHUB_TOKEN` on GitHub-hosted runners.
3. In **Actions → Policies**, allow `pull_request_target` specifically for
   [validate.yml](../.github/workflows/validate.yml). GitHub
   [blocks this event by default](https://docs.github.com/en/actions/reference/security/securely-using-pull_request_target#default-policy-for-pull_request_target)
   on public repositories. Verify that organization policies permit outside
   publishers to trigger issue and PR checks. Confirm the trusted SHAs on a
   fresh PR and after a maintainer closes and reopens it.
4. Check that the [form](../.github/ISSUE_TEMPLATE/register.yml) and both
   workflows match their [tested templates](../templates/registration/).
   Keep trusted checkouts pinned to `github.workflow_sha` with credential
   persistence disabled. Review the [implementation pins and lock](../README.md#update-the-registry-tools).
5. Enable [register.yml](../.github/workflows/register.yml) and set the
   **repository** Actions variable `REGISTRY_REGISTRATION_ENABLED` to `true`.
   Leave the organization variable unset. Check the first real request
   through [consumer lookup](publisher.md#verify-the-first-request).

To pause intake, disable **Prepare release review** and set the variable
to `false`. The publisher preflight checks workflow state. Cancel pending
intake runs, reconcile any created branches and PRs, and leave trusted
validation enabled. After restoring the checks above, resume with `retry`
on each outstanding request. Never replay an uncertain write blindly.
