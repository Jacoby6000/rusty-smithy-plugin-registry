# Register a plugin or model

Already published? [Request review](#manual-request) on GitHub.
No local setup or registry token required.

## Before tagging

In [`rusty-smithy.json`](../examples/rusty-smithy.json), set a new `X.Y.Z`
version and list each model or executable with its SHA-256. Pin
[dependencies](v1.md#publisher-manifest) to exact tags available in the registry.

Choose a [tag without slashes](v1.md#identity-and-versioning), e.g.
`tools-v1.2.3` for version `1.2.3`. Attach the manifest and listed files
to a [public GitHub release](https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository#creating-a-release)
and publish it. Corrections need a new version and tag.

## Manual request

Search [open and closed issues](https://github.com/Smithplates/rusty-smithy-plugin-registry/issues?q=is%3Aissue)
for `owner/repo:tag`. If there’s no match, [open one request](https://github.com/Smithplates/rusty-smithy-plugin-registry/issues/new?template=register.yml):

- **Title:** `[Register] owner/repo:tag`
- **JSON:** Replace only `repository` and `tag`. Use the exact published tag.

## Follow the review

Opening the issue triggers [GitHub Actions](https://github.com/Smithplates/rusty-smithy-plugin-registry/actions/workflows/register.yml)
to check the manifest, dependencies and file hashes. Valid new releases get a
pull request for independent review. Merging it lists your release.

Find the run by issue number. Check the summary for the PR link or the
failed step’s log for errors. After a fix or when registration resumes,
comment `retry` on the same open issue. Edits alone don’t restart checks.

<a name="verify-the-first-request"></a>

**Maintainers:** [Automate releases](publisher-automation.md) · [Verify the first request](publisher-automation.md#verify-the-first-request)
