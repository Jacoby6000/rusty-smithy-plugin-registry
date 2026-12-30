# Automate release requests

Use one submission method per release. Reserve automation for trusted
publishers: the credential can also edit and close issues. Other publishers
can [submit manually](publisher.md#manual-request). [OIDC support](https://github.com/Smithplates/rusty-smithy-plugin-registry/issues/28)
is proposed.

## Enroll a publisher

Keep `SMITHPLATES_RELEASES_ENABLED` unset or false during setup.

- **Repository:** Verify the public repository is not a fork. Pin its canonical
  name, repository ID, owner ID and full action SHAs in the workflow on protected `main`.
- **Releases:** Restrict workflow edits and tag creation to maintainers.
  Block tag updates and deletion. Enable immutable releases.
- **Environments:** Limit `plugin-release` and `registry-request` to matching
  protected tags. Require independent approval. Disable self-review and bypass.
- **Credential:** Store an expiring `REGISTRY_ISSUE_TOKEN` only in `registry-request`.
  Grant **Issues: write** on `Smithplates/rusty-smithy-plugin-registry` alone.
  Pass it only to the request action. Rotate it on access changes.
- **Registry:** Confirm [intake](registration.md#operate-registration) with
  a maintainer. The tag actions check default branch `main`, Issues and active
  `register.yml` and `validate.yml` workflows. They cannot see `REGISTRY_REGISTRATION_ENABLED`.

## Protected tag workflow

Pin the [implementation actions](https://github.com/Smithplates/rusty-smithy-registry-impl#publish-a-plugin-and-request-registration)
to one reviewed commit. Serialize runs per tag without cancellation.
Run the three jobs in order on fresh GitHub-hosted `ubuntu-24.04` runners.

| Job | `contents` | Environment | Verify |
| --- | --- | --- | --- |
| Build | `read` | None | Tests, staged executables and artifact ID |
| Publish | `write` | `plugin-release` | Same-run artifact, manifest, filenames and SHA-256 against draft and immutable public downloads |
| Request | `read` | `registry-request` | Tag commit, downloads, `release-id`, `published-at` and `manifest-sha256` against the publish summary |

Keep checkout, scripts and smoke tests in the build. Both protected jobs require
`vars.SMITHPLATES_RELEASES_ENABLED == 'true'`, the enrolled identity and the
first attempt of a new protected tag push. Each logs and checks its own
snapshot of registry `main`.

Before enabling releases, rehearse without writes. Confirm PRs and manual
runs can only build. Require fresh approval, [registered prerequisites](staged.md#registration-order)
and all package tests, including the independent codec check. For the generator,
[check the candidate archive](https://github.com/Smithplates/Smithplates/blob/main/docs/contributing/release.md#before-tagging)
against its checkout. Require eligible HTTP, SQL and combined benchmarks
and successful upgrade and rollback.

## Verify the first request

1. Enable `SMITHPLATES_RELEASES_ENABLED` for one approved package without
   prerequisites. Tag a reviewed first-parent commit of `main` for the crate
   version: `rust-vX.Y.Z` and `rust-distribution.yml` for `Smithplates/Smithplates`;
   `vX.Y.Z` and `release.yml` for the other four packages.
2. Check the live tag, workflow commit and jobs above, including generator
   archives and checksums. Follow `issue-url` to one `[Register]` issue for
   the exact repository and tag.
3. Require [independent review](registration.md#maintainers) and `Validated`
   for the current base and PR head SHAs. For missing validation, close and
   reopen the PR and check the new run.
4. In [one merged snapshot](v1.md#consumer-snapshot), check the repository
   list, active tag in search and package record. Match the release ID,
   prerequisites, sizes and hashes before tagging the next package.

## Action pins and runner

The [PR check](../examples/publisher/check-release.yml) and
[published-event example](../examples/publisher/request-registration.yml)
pin both the **catalog** actions and data. Update both pins together to a
reviewed registry `main` commit with the dependencies and correct issue destination.

Use GitHub-hosted `ubuntu-24.04` with Bash, Docker, Python 3.11+, Git and `gh`.
[Setup](../README.md#update-the-registry-tools) builds pinned source only
when the implementation tag is confirmed absent. Otherwise require the
verified image digest. Stop on lookup, pull or attestation failure.

The [check-release action](../actions/check-release/action.yml) checks
`dist/` offline with read-only mounts, `contents: read` and no secrets.
Disable checkout credential persistence. The [sample files](../examples/publisher/dist/)
pass the [local check](publisher.md#before-tagging); the [broken manifest](../examples/publisher/broken/)
fails because `latest` is invalid.

## Published release event

Publication with `GITHUB_TOKEN` can suppress `release: published`.
Check for existing requests before falling back to the manual form.

- Install the [example](../examples/publisher/request-registration.yml) at `.github/workflows/request-registration.yml`.
  Replace `example/tools`, `100` and `20` in both the job condition and action
  inputs. Apply the enrollment protections above.
- Serialize by release ID. Use `registry-request`, `contents: read`, no
  `id-token` permission and no checkout, artifacts or publisher scripts.
- Review the tagged workflow and release before approval.
  The [catalog action](../actions/request-registration/action.yml) checks
  the first attempt, live tag, repository IDs, published release (including
  prereleases), manifest and assets. Only the issue step receives the credential.

## Failures and rollback

Stop tagging, disable the publisher switch and withhold pending approvals.
Check running jobs. Never rerun privileged publisher jobs, move tags or
replace published files. Keep debug logs off and credentials, signed URLs
and API responses out of issues.

| Failure | Recovery |
| --- | --- |
| Identity or setup | Check enrollment, workflow, tag, runner, pins and image provenance. Revoke suspect credentials. Recheck IDs after transfers. |
| Publication | Inspect drafts, release and uploads before acting. Verify all public files independently. For corrections, use a new version and tag. |
| Verification | Check permissions, rate limits, dependencies and [download evidence](verification.md#retry-and-review). |
| Uncertain submission | Search open and closed issues, PRs and catalog `main`. Check token expiry and scope. Submit manually only for a verified release with no request or registration. For an open request, [retry on the issue](publisher.md#follow-the-review). |

Restore [reviewed pins](../README.md#update-the-registry-tools) and workflows
by PR and rehearse before resuming. For registered releases, follow the
[withdrawal procedure](history.md#maintainer-runbook).
