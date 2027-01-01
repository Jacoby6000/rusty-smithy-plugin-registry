# Propose plugin guides for the website

[Propose plugin guides](../.github/workflows/site-guides.yml) is **disabled
by default**. [Registration](registration.md) publishes the catalog entry.
Each plugin with a [guide](publisher.md#include-plugin-guides) needs a
separate PR in [Smithplates/smithplates.ai](https://github.com/Smithplates/smithplates.ai).
The workflow never merges or deploys.

## Review a run

1. Identify the **approval**: the first commit in the first-parent history
   of registry `main` containing the release ID. A push covers every new
   approval in `before..after`. A manual run covers one approval or one of
   its guides.
   Only active and deprecated releases with `docsDir` qualify. Withdrawal
   stops new proposals. Only active versions qualify for `latest`.
2. Check `collect`. Both jobs use full history at `github.workflow_sha`,
   which must match current registry `main`. They replay catalog changes,
   including [moves](history.md#verify-a-move), from an empty catalog.
   `collect` [verifies the original files](verification.md#plugin-guides)
   once per release. It uploads `proposal.json` for one day and passes its
   SHA-256 and attempt number to `open`. An empty selection skips the upload
   and `open`. Neither job checks out publisher or PR code.
3. Before approving `open`, inspect `sources/registry/` on **site `main`**.
   In `metadata.json`, `registryCommit` pins the catalog. Each entry in
   `approvals` maps a release ID to its first approval SHA and original
   repository name. Check `plugin_db/packages/<owner>/<repo>.json` at the
   current lowercase name for matching identity, evidence, status and
   advisory. The pin can trail unrelated registry changes. If the catalog
   is missing or stale, withhold approval, merge a separate
   [site catalog refresh](https://github.com/Smithplates/smithplates.ai/blob/main/docs/catalog.md#refresh-a-pin)
   and [reconcile the approval](#reconcile-an-approval).
4. `open` checks the artifact digest, approved metadata, exact file list,
   sizes and hashes. It checks both catalog files against registry history
   for **every** selected proposal at one site commit before writing. It
   rechecks registry and site `main` before each write. A change to either
   branch stops the batch. The job summary records each completed proposal.

## Reconcile an approval

For a missed or rejected run, a refreshed site catalog, expired artifact or
changed `main`, start a **fresh dispatch** for each affected approval:

1. In a current full registry clone, use `git log --first-parent --format='%H %s' origin/main`.
   Compare the package at the merge or squash commit with its first parent.
   Copy the full 40-character lowercase SHA of the commit that introduced
   the release ID. Do not use the PR head, tag or `docs.sourceCommit`.
2. In the registry, select **Actions → Propose plugin guides → Run workflow**.
   Select `main` and enter the original SHA in `approval`. The workflow looks
   up the release in current history even after a rename or transfer.
3. Leave `guide` blank to reconcile all eligible guides. If one review
   stopped the batch, enter a different guide's exact `<releaseId>/<plugin>`
   from the approved record, for example `200/check-service`. The workflow
   still verifies that whole release. Repeat for each unaffected guide.
   This cannot reopen a rejected review.
4. Review the new run and each site PR. A registration issue `retry` only
   repeats registration.

For a transient writer failure with unchanged registry `main` and an available
artifact, rerun **only `open`**. Review the environment request again. The
writer downloads the artifact from the successful `collect` attempt in the
same run and repeats its checks without fetching publisher files again.
Check for partial results before retrying:

- Only one writer runs at a time. GitHub can replace a pending job with a
  newer one. Reconcile any skipped approvals. A run budgets 200 site writes
  and reserves enough to finish each new branch and PR before starting it.
  After a budget stop, dispatch the same approval to continue. For API rate
  limits, wait for GitHub's retry window first.
- Each repository ID, plugin ID and manifest version has one branch. The
  writer can open a PR for a branch left by an interruption or reuse an
  open PR. It checks the branch's single trusted parent, complete diff,
  modes, refs and repository IDs. An identical snapshot on site `main`
  needs no PR. Automatic branch recovery checks up to 128 first-parent
  commits. If the original parent is older, review the full diff manually.
- Stop on conflicting files, a changed branch or a closed, unmerged review.
  Inspect the branch, PR history and current destination. Never force-push,
  overwrite a snapshot or bypass a rejection.

### Update an open review

Redispatch never updates a branch. After a move, status change or new
advisory, the writer stops on a branch with stale release data. Check
current eligibility and refresh site `main` first. For an eligible open
review, merge current site `main` into its branch without changing the
proposed files. If the writer stopped before opening a PR, inspect the
branch and its review history first. Open a manual PR only if no previous
review exists. Rerun site checks and obtain fresh approval on the new head.
Handle an ordinary **Update branch** merge the same way.

A branch with a merge commit requires manual review through completion.
Automatic recovery requires a single parent. After merging the verified PR,
retire that branch so retries can recognize the accepted snapshot on `main`.
Use the `guide` input for other plugins while the review is pending.

## Review the site PR

Require successful site checks for the exact PR head against current site
`main`. Accept only a new snapshot under
`content/plugins/<repositoryId>/<plugin>/<version>/`: `metadata.json` and
the original files under `docs/`. Use the manifest version independently of
the tag. Check the approval SHA, original repository name, release ID,
source commit and [file inventory](v1.md#documentation-evidence). Verify
current status and advisories again before merging. Preview links and images,
check license coverage and attribution, and reject edits to existing snapshots,
the catalog, workflows or site code. Corrections to released files require a
new version and tag.

## Protections

- Before activation, verify that the site's `main` includes both the
  [renderer and local preview](https://github.com/Smithplates/smithplates.ai/blob/main/docs/plugin-guides.md)
  and [PR checks](https://github.com/Smithplates/smithplates.ai/blob/main/docs/review.md).
  Require a successful preview of the exact proposed commit and a maintainer
  review before merging any import.
- Leave the repository Actions variable `SITE_GUIDES_ENABLED` unset or
  `false`. Only `true` permits either job. Keep it unset at organization and
  environment scope. Both jobs require the public registry name and ID,
  protected `main` and a push or manual dispatch. Both registry tokens have
  only `contents: read`. Review the [tools pins](maintenance.md#update-the-registry-tools)
  with the workflow.
- Restrict the `site-guides` environment for `open` to registry `main`.
  Require independent approval. Disable self-review and bypass. Keep
  `SITE_GUIDES_APP_ID` (variable) and `SITE_GUIDES_APP_PRIVATE_KEY` (secret)
  confined to that environment. Leave credentials absent while disabled.
- The dedicated GitHub App must be limited to `Smithplates/smithplates.ai`
  (ID `1520922802`) with **Contents: write** and **Pull requests: write** only.
  Only the writer receives its short-lived installation token. Protect site
  `main` against direct writes and bypass, including by the App.
- To pause proposals, disable the workflow, set the repository variable to
  `false`, cancel pending runs and inspect any branches and PRs already created.
