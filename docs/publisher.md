# Check a release and request review

Any publisher can [request review](#manual-request) of a public GitHub
release. Run the [local checks](#before-tagging) first. Keep the
[test publisher](../examples/publisher/) and [rehearsal data](staged.md)
out of live submissions. Smithplates publisher enrollment, tagging,
publication and catalog approval are separate decisions.

## Protected tag workflow

For enrolled Smithplates packages, use one tag `push` workflow for the
build, publication and request. A release created with `GITHUB_TOKEN` can
suppress a downstream `release: published` event. Use only one submission
path per release. The [published-event action](#published-release-event)
and [manual request](#manual-request) are also available.

### Enroll a publisher

Keep `SMITHPLATES_RELEASES_ENABLED` unset or false. The five publishers
still need release tag rules and protected environments. Check each gate
before enabling either privileged job:

1. Verify the canonical public, non-fork repository and numeric repository
   and owner IDs on GitHub. Review those literals, the workflow and full
   action commit pins on protected `main`. Use `.github/workflows/rust-distribution.yml`
   and `rust-v*` for `Smithplates/Smithplates`; use `.github/workflows/release.yml`
   and `v*` for the other four. Restrict workflow changes and tag creation
   to trusted maintainers. Block tag updates and deletions. Enable immutable
   releases.
2. Limit both `plugin-release` and `registry-request` environments to the
   matching protected tags. Require independent reviewers, prevent self-review
   and disable bypass. Keep the registry Issues credential solely in
   `registry-request`. Pin the tag actions to one reviewed commit of
   `Smithplates/rusty-smithy-registry-impl`. See the [implementation README](https://github.com/Smithplates/rusty-smithy-registry-impl/blob/main/README.md)
   for inputs and credential setup.
3. Rehearse the build without write access. Confirm PRs and manual runs
   cannot publish or submit. Serialize runs per tag. Both privileged jobs
   must require `vars.SMITHPLATES_RELEASES_ENABLED == 'true'` and the first
   attempt of a new protected tag push. Use fresh runners without publisher
   checkout or scripts. Grant `contents: write` only for publication and
   `contents: read` for the request.
4. Confirm [registration is enabled](registration.md#operate-registration)
   with a registry maintainer. The repository switch is separate from workflow state.
   The tag actions require `main` as default branch, Issues enabled, and
   `validate.yml` and `register.yml` active.
5. Require fresh release approval and the publisher's full checks. Smoke-test
   the staged executables and retain the independent codec check. The
   generator's [pre-tag review](https://github.com/Smithplates/Smithplates/blob/main/docs/contributing/release.md#before-tagging)
   requires the verified candidate archive and matching checkout. Check that
   the paired benchmark qualifies for HTTP, SQL and combined builds and that
   upgrade and rollback both pass. Keep publication disabled until all
   checks and required approvals are complete.

### Verify the first request

Start with one [package without prerequisites](staged.md#registration-order).
For a provider, confirm every exact dependency is selectable on catalog
`main` **before tagging**. The publish and request jobs each read current
catalog `main` once, log its SHA and check prerequisites against that
read-only snapshot. The two SHAs can differ.

1. After approval, set `SMITHPLATES_RELEASES_ENABLED` to `true` in that
   repository. A release maintainer creates the protected tag for the exact
   crate version (`rust-vX.Y.Z` for the generator, `vX.Y.Z` elsewhere) on a
   reviewed first-parent commit of `main`. Confirm the live tag resolves to
   that commit and the run uses the reviewed workflow at that SHA.
2. Before approving `plugin-release`, check the tag build's tests, artifact
   ID, manifest, filenames and SHA-256 digests. The four smaller packages use
   `actions/stage`; the generator uses its distribution verifier.
   `actions/publish-release` takes that run's release artifact by ID.
   It verifies every draft upload, publishes that draft and compares the
   immutable release downloads with the build. Inspect any failed draft
   before taking further action.
3. Before approving `registry-request`, compare the public release ID,
   publication time, tag commit, manifest digest and downloaded files with
   the publish job summary. Include the generator archives and checksums.
   `actions/request-registration` rechecks the public release without the
   build artifact. Follow `issue-url` and confirm one `[Register]` issue
   with the exact repository and tag.
4. Follow **Prepare release review** to the PR. Require independent
   [maintainer review](registration.md#maintainers) and a **Validate registry PR**
   summary showing `Validated` for current `main` and the exact PR head.
   If the run is missing, have a maintainer close and reopen the PR. Recheck
   both SHAs before merging.
5. Resolve catalog `main` once after merge. In that [snapshot](v1.md#consumer-snapshot),
   find the lowercase repository in the list and the exact active tag in the
   search index. Compare the package record's release ID, prerequisites,
   sizes and hashes with the public manifest and declared uploads before
   proceeding to the next package.

## Before tagging

From the [catalog root](https://github.com/Smithplates/rusty-smithy-plugin-registry),
with Python 3.11+ and uv:

```sh
uv sync --locked
uv run --locked --offline python -I -m registry_tools.publisher check examples/publisher/dist example/tools
uv run --locked --offline python -I -m registry_tools.publisher check examples/publisher/broken example/tools
```

The first check succeeds silently. The second must exit nonzero: `latest` is
invalid for the manifest version. For a detailed schema error on a trusted
local file, run:

```sh
uv run --locked --offline python -I -m registry_tools.contracts release examples/publisher/broken/rusty-smithy.json
```

Replace the directory and `example/tools` with your upload directory and
repository. Stage `rusty-smithy.json` and **only** its declared models and
executables as regular files in one directory. The checker uses the catalog
in this checkout to validate exact dependency tags and reject reserved
repository aliases. Each manifest version must be new for that repository.
Even a withdrawn release reserves its version, regardless of tag.

The checker also validates the [v1 contract](v1.md), filenames, nonempty
bytes, [size limits](verification.md) and SHA-256. It never executes the
payloads. Avoid line-ending conversion after hashing. Publish the same bytes
if you decide to release.

## Action pins and runner

The PR check and published-event examples use these **catalog** actions.
Before using either, confirm that the pinned commit belongs to catalog
`main`, contains the required dependencies and uses the expected
`Smithplates` issue destination.

- `Smithplates/rusty-smithy-plugin-registry/actions/check-release@<commit>`
- `Smithplates/rusty-smithy-plugin-registry/actions/request-registration@<commit>`

Each pin selects the action **and the catalog**. Review and update both pins
together when new dependencies or corrections land. Use GitHub-hosted
`ubuntu-24.04` with Bash, Docker, Python 3.11+, Git and the GitHub CLI (`gh`).

Both actions pin the [Smithplates/rusty-smithy-registry-impl setup action](https://github.com/Smithplates/rusty-smithy-registry-impl/blob/main/action.yml)
to a full reviewed implementation commit. Setup reads the package version
from that commit and checks for the matching `vX.Y.Z` tag:

- Only a confirmed absent tag permits a local build using the Dockerfile
  from that same pinned source. The job runs the resulting image by ID.
- If the tag exists, setup pulls `ghcr.io/smithplates/rusty-smithy-registry-impl:X.Y.Z`
  and verifies the immutable digest's GitHub provenance against the
  implementation repository, release workflow, tag and pinned source commit.
  The job runs only the verified digest. A failed lookup, pull or verification
  stops the job. Never fall back to a local build on error.

The [check-release action](../actions/check-release/action.yml) mounts the
pinned catalog and the publisher's `dist/` read-only. The check runs without
network access. The [PR example](../examples/publisher/check-release.yml)
needs `contents: read` and no secrets. It checks out the files with credential
persistence disabled. Keep this job separate from submission. A successful
local check cannot establish current GitHub release evidence.

## Manual request

From the catalog root, generate the form value offline. Use the exact
published tag, which may differ from the numeric package version:

```sh
uv sync --locked
uv run --locked --offline python -I -m registry_tools.publisher request example/tools tools-v1.2.3
```

Search open and closed registry issues for this repository and tag. If no
request exists, paste just the JSON into
[Register a release](https://github.com/Smithplates/rusty-smithy-plugin-registry/issues/new?template=register.yml).
Use a title like `[Register] example/tools:tools-v1.2.3` with your own
repository and tag. The form supplies the heading and code fence.
See [review and retry](registration.md) for the rendered body and next steps.
No registry token, publisher workflow or external service is required.

## Published release event

Only use this path in an enrolled publisher repository trusted to hold a
registry Issues credential. The token can also edit and close registry issues.
Do not distribute it to third-party publishers. Use the manual form when
that trust or permission is unavailable.

A maintainer can adapt
[request-registration.yml](../examples/publisher/request-registration.yml):

1. Review the [action](../actions/request-registration/action.yml) and pin
   its full commit. Replace `example/tools`, `100` and `20` in **both** the
   job condition and action inputs with the canonical public repository name,
   repository ID and owner ID from GitHub. Use reviewed literals. Keep the
   workflow path `.github/workflows/request-registration.yml` in the
   publisher. Restrict workflow changes and tag creation to trusted
   maintainers. Block tag updates and deletions.
2. Protect the publisher's `registry-request` environment. Allow only
   protected release tags. Require independent reviewers and prevent
   self-approval and bypass. Before approving, inspect the tagged commit,
   workflow path and contents, action pins and release. Environment protection
   is essential: an edited workflow could bypass action checks entirely.
3. Store `REGISTRY_ISSUE_TOKEN` only in this environment. Use a short-lived
   or expiring credential restricted to **Issues: write** on
   `Smithplates/rusty-smithy-plugin-registry` alone. Rotate or revoke it on
   access changes. The publisher's `GITHUB_TOKEN` needs `contents: read`;
   it cannot create cross-repository issues. No `id-token` permission.
   Keep the submission job free of checkout, publisher scripts and artifacts.
4. The example listens for `release: published`, including prereleases.
   Publication using `GITHUB_TOKEN` can suppress the downstream event.
   Use the manual form if the workflow did not run.

The action checks a first-attempt release event, workflow path and revision,
protected tag, public non-fork repository, immutable repository and owner IDs,
release ID and publication time. It checks the live tag commit even for
uploaded metadata and verifies the manifest and assets against the pinned
catalog. The read step and issue step compare a digest of the event, run ID
and commit. Only the issue step receives `REGISTRY_ISSUE_TOKEN`. It posts
the same JSON as manual registration to the fixed registry. Its `issue-url`
output is the created issue URL.

Keep the concurrency group per release. The action rejects reruns and scans
open and closed issues for the repository/tag or the numeric repository and
release marker in the title. It skips PRs, checks at most 100 pages of 30
rows and requires an empty page to confirm the end. It never retries a POST.
The scan and POST are separate GitHub operations.
Concurrent manual submissions, deleted issues or edits to both identity fields
can defeat deduplication. The registry's create-only proposal branches and
immutable history checks remain authoritative.

## Failures and rollback

Stop further tags, disable `SMITHPLATES_RELEASES_ENABLED` and withhold
pending approvals. Check running jobs and reconcile GitHub state before
any manual action. Revoke a suspect credential. Restore reviewed workflow
and [tool pins](../README.md#update-the-registry-tools) by PR and rehearse
again before re-enabling. Never rerun privileged publisher jobs, move a
tag or replace uploaded files. Use a new version and tag for corrections.
For registered releases follow the [advisory and withdrawal rules](history.md#maintainer-runbook).

Publisher command errors use fixed guidance. They omit tokens, raw metadata, response
bodies and signed asset URLs. Keep debug logging off. Never paste credentials
or full API responses into issues.

| Failure | Recovery |
| --- | --- |
| Image setup fails | Check runner tools, the implementation pin, tag, image availability and attestation. Keep verification enabled. |
| Staged files fail | Inspect the manifest locally. Recompute digests from the exact output files. |
| Workflow or identity rejected | Check enrollment, fork status, protected tag, workflow path and commit. After a transfer, review enrollment again. |
| Publication fails or times out | Inspect the live tag, drafts, published release and uploads. Do not repeat the write. Verify a complete release independently before requesting review. |
| Release verification fails | Check publication, exact tag, uploads, dependencies, action pin, read permissions and rate limits. Never replace approved bytes. |
| Issue creation fails or times out | Check open **and closed** issues, PRs and catalog `main` for the release. Check token expiry, scopes and quotas. Use the manual form only for a verified release with no prior request or registration. For an existing open issue, correct it and comment `retry`. |

From the [implementation root](https://github.com/Smithplates/rusty-smithy-registry-impl#development),
exercise the sample publisher through simulated release reads, issue submission
and review preparation. Fixtures use no live credentials or submissions.

```sh
uv sync --locked
.venv/bin/python -I -m unittest discover -s tests -t . -p 'test_publisher.py' -v
```

## Optional OIDC gateway assessment

The [reference publisher](https://github.com/Chiv2-Community/zero-infra-mod-registry/blob/c49f0850b91c8cfc6cdae0e147aa7207fa36d98d/docs/plugin/release-requests.md)
also supports a [gateway](https://github.com/Chiv2-Community/zero-infra-mod-registry/blob/c49f0850b91c8cfc6cdae0e147aa7207fa36d98d/docs/registry/automated-registry-gateway.md).
It would keep registry credentials out of publisher repositories, at the cost
of an HTTPS service, signing-key rotation, durable replay state and monitoring.
[Issue #28](https://github.com/Smithplates/rusty-smithy-plugin-registry/issues/28)
tracks the proposed OIDC submission service.

A separate proposal would need `id-token: write` only on the protected job,
an established OIDC verifier for GitHub signatures, issuer, exact audience
and expiry, and server-side enrollment by owner/repository IDs and reviewed
workflow path and revision. Require the published event and protected tag,
reject forks, and recheck GitHub's current IDs, commit and release evidence.
Atomically consume each token ID through expiry, serialize by repository ID
and tag, persist outcomes, reconcile uncertain issue writes, rate-limit and
redact logs. Scope an App installation to registry Issues only. Preserve
manual submission and independent maintainer review.
