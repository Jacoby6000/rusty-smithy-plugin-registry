# Publish a plugin or model

[Submit a public GitHub release](#manual-request) without enrollment or a registry token.

## Before tagging

Create [`rusty-smithy.json`](../examples/rusty-smithy.json) with a new `X.Y.Z`
version and each asset’s SHA-256. Pin [dependencies](v1.md#publisher-manifest)
to exact tags available in the registry. Put only the manifest and listed
models and executables in one directory.

With [uv](https://docs.astral.sh/uv/) and Python 3.11+, substitute your
directory’s absolute path and GitHub `owner/repo`:

```sh
git clone --depth 1 https://github.com/Smithplates/rusty-smithy-plugin-registry.git
cd rusty-smithy-plugin-registry
uv sync --locked
uv run --locked --offline python -I -m registry_tools.publisher check "/path/to/dist" owner/repo
```

The check succeeds silently. Choose a [valid tag](v1.md#identity-and-versioning)
without slashes, e.g. `tools-v1.2.3` for version `1.2.3`. Attach the files
unchanged and [publish the release](https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository#creating-a-release).
Corrections need a new version and tag.

## Manual request

Search [open and closed issues](https://github.com/Smithplates/rusty-smithy-plugin-registry/issues?q=is%3Aissue)
for `owner/repo:tag`. If there’s no match, [open one request](https://github.com/Smithplates/rusty-smithy-plugin-registry/issues/new?template=register.yml):

- **Title:** `[Register] owner/repo:tag`
- **JSON:** Replace only `repository` and `tag`. Use the exact published tag.

## Follow the review

Find [your run](https://github.com/Smithplates/rusty-smithy-plugin-registry/actions/workflows/register.yml)
by issue number. The summary links to the pull request. Your release appears
in the registry after independent approval and merge.

Check the failed step’s log for errors. After a fix or when registration
resumes, comment `retry` on your open issue. Edits alone don’t restart checks.

<a name="verify-the-first-request"></a>

**Maintainers:** [Automate releases](publisher-automation.md) · [Verify the first request](publisher-automation.md#verify-the-first-request)
