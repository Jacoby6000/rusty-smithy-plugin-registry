# Check a release and request review

**Inactive examples.** Registration requires [separate activation](registration.md).
Keep the [test publisher](../examples/publisher/) outside `.github/workflows/`.
These checks do not publish a release. Every registration still requires an
independent registry verification and maintainer approval of the resulting PR.

## Before tagging

From this repository's root, with Python 3.11+ and uv:

```sh
uv sync --locked
uv run --locked --offline python publisher.py check examples/publisher/dist example/tools
uv run --locked --offline python publisher.py check examples/publisher/broken example/tools
```

The first check succeeds silently. The second must exit nonzero: `latest` is
invalid for the manifest version. For a detailed schema error on a trusted
local file, run:

```sh
uv run --locked --offline python contracts.py release examples/publisher/broken/rusty-smithy.json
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

The [check-release action](../actions/check-release/action.yml) reads `dist/`
in the publisher workspace. The [PR example](../examples/publisher/check-release.yml)
needs `contents: read` and no secrets. It checks out the files with credential
persistence disabled. Keep this job separate from submission. Both examples
pin registry code **and the catalog** to a full commit. Review and
update those pins together when new dependencies or corrections land. A
successful local check cannot establish current GitHub release evidence.

## Manual request (available to every publisher after activation)

Generate the form value offline. Use the exact published tag, which may differ
from the numeric package version:

```sh
uv run --locked --offline python publisher.py request example/tools tools-v1.2.3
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
   `Jacoby6000/rusty-smithy-plugin-registry` alone. Rotate or revoke it on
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
and commit. The writer posts the same JSON as manual registration to a fixed
registry. Its `issue-url` output is the created issue URL.

Keep the concurrency group per release. The action rejects reruns and scans
open and closed issues for the repository/tag or the numeric repository and
release marker in the title. It skips PRs, stops after 100 pages of 30 rows
and never retries a POST. The scan and POST are separate GitHub operations.
Concurrent manual submissions, deleted issues or edits to both identity fields
can defeat deduplication. The registry's create-only proposal branches and
immutable history checks remain authoritative.

### Failures

Action errors use fixed guidance. They omit tokens, raw metadata, response
bodies and signed asset URLs. Keep debug logging off. Never paste credentials
or full API responses into issues.

| Failure | Recovery |
| --- | --- |
| Staged files fail | Inspect the manifest locally. Recompute digests from the exact output files. |
| Workflow or identity rejected | Check enrollment, fork status, protected tag, workflow path and commit. After a transfer, review enrollment again. |
| Release verification fails | Check publication, exact tag, uploads, dependencies, action pin, read permissions and rate limits. Never replace approved bytes. |
| Issue creation fails or times out | Check open **and closed** requests before using the manual form. Check token expiry, scopes and quotas. For an existing open issue, correct it and comment `retry`. |

Run `uv run --locked --offline python -m unittest -v test_publisher` to exercise
the sample publisher through simulated release reads, issue submission and
review preparation. Fixtures use no live credentials or submissions.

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
