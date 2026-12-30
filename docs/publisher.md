# Check a release and request review

**Inactive examples.** Registration requires [separate activation](registration.md).
Keep the [test publisher](../examples/publisher/) outside `.github/workflows/`.
These checks do not publish a release. Every registration still requires an
independent registry verification and maintainer approval of the resulting PR.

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

Both examples use full commit IDs from the registry. Before using either,
confirm that the pinned commit belongs to `main`, contains the required
dependencies and uses the expected `Smithplates` issue destination.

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

## Manual request (available to every publisher after activation)

From the catalog root, generate the form value offline. Use the exact
published tag, which may differ from the numeric package version:

```sh
uv sync --locked
uv run --locked --offline python -I -m registry_tools.publisher request example/tools tools-v1.2.3
```

Search open and closed registry issues for this repository and tag. If no
request exists, paste just the JSON into **Register a release**. Keep the
`[Register] ` title prefix. The form supplies the heading and code fence.
See [review and retry](registration.md) for the rendered body and next steps.
No registry token, publisher workflow or external service is required.

## Opt-in direct submission

Only use this path in an enrolled publisher repository trusted to hold a
registry Issues credential. The token can also edit and close registry issues.
Do not distribute it to third-party publishers. Use the manual form when
that trust or permission is unavailable.

After registration activation, a maintainer can adapt
[request-registration.yml](../examples/publisher/request-registration.yml):

1. Review the [action](../actions/request-registration/action.yml) and pin
   its full commit. Replace `example/tools`, `100` and `20` in **both** the
   job condition and action inputs with the canonical public repository name,
   repository ID and owner ID from GitHub. Use reviewed literals. Keep the
   workflow path `.github/workflows/request-registration.yml` in the
   publisher. Restrict workflow changes and release tag creation, updates
   and deletion to trusted maintainers.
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
release marker in the title. It skips PRs, stops after 100 pages of 30 rows
and never retries a POST. The scan and POST are separate GitHub operations.
Concurrent manual submissions, deleted issues or edits to both identity fields
can defeat deduplication. The registry's create-only proposal branches and
immutable history checks remain authoritative.

### Failures

Publisher command errors use fixed guidance. They omit tokens, raw metadata, response
bodies and signed asset URLs. Keep debug logging off. Never paste credentials
or full API responses into issues.

| Failure | Recovery |
| --- | --- |
| Image setup fails | Check runner tools, the implementation pin, tag, image availability and attestation. Keep verification enabled. |
| Staged files fail | Inspect the manifest locally. Recompute digests from the exact output files. |
| Workflow or identity rejected | Check enrollment, fork status, protected tag, workflow path and commit. After a transfer, review enrollment again. |
| Release verification fails | Check publication, exact tag, uploads, dependencies, action pin, read permissions and rate limits. Never replace approved bytes. |
| Issue creation fails or times out | Check open **and closed** requests before using the manual form. Check token expiry, scopes and quotas. For an existing open issue, correct it and comment `retry`. |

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
No gateway is implemented or deployed here.

A separate proposal would need `id-token: write` only on the protected job,
an established OIDC verifier for GitHub signatures, issuer, exact audience
and expiry, and server-side enrollment by owner/repository IDs and reviewed
workflow path and revision. Require the published event and protected tag,
reject forks, and recheck GitHub's current IDs, commit and release evidence.
Atomically consume each token ID through expiry, serialize by repository ID
and tag, persist outcomes, reconcile uncertain issue writes, rate-limit and
redact logs. Scope an App installation to registry Issues only. Preserve
manual submission and independent maintainer review.
