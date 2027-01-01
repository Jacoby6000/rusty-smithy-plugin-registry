# Register a plugin or model

Already published? [Request review](#manual-request) on GitHub.
No local setup or registry token required.

## Before tagging

In [`rusty-smithy.json`](../examples/rusty-smithy.json), set a new `X.Y.Z`
version and list each model or executable with its SHA-256. Pin
[dependencies](v1.md#publisher-manifest) to exact tags available in the registry.
If you want to include [plugin guides](#include-plugin-guides), check them
and commit the source files before tagging.

Choose a [tag without slashes](v1.md#identity-and-versioning), e.g.
`tools-v1.2.3` for version `1.2.3`. Attach the manifest and listed files
to a [public GitHub release](https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository#creating-a-release)
and publish it. Corrections need a new version and tag.

## Include plugin guides

Add `"docsDir": "docs/report/"` to the plugin object in `plugins`. The
[example manifest](../examples/docs/rusty-smithy.json) declares `report`
and `check-service` with separate guides. Omit `docsDir` for any plugin
without a guide. You can also keep the package-wide `documentation` HTTPS
link, even with no guides.

Use paths relative to the publisher repository root. The registry reads
the commit behind the release tag, even if you upload the manifest separately.
Keep the guides in source control and out of `dist/` and the asset lists.
The [Smithplates staging action](https://github.com/Smithplates/rusty-smithy-registry-impl#build-the-release-artifact)
accepts `docs-dir` for a single binary and checks the files before staging.

- Start each directory with `index.md`. The [report landing page](../examples/docs/docs/report/index.md)
  links to a nested guide and includes a local image with alt text.
- Use UTF-8 Markdown (up to 512 KiB each) and local PNG, JPEG, GIF or WebP
  images (up to 2 MiB each). The release limit is 128 files and 8 MiB
  across all guides. [Path and file rules](v1.md#plugin-documentation)
  also apply to nested files.
- **Setting `docsDir` confirms you have permission to redistribute every
  page and image with attribution.** Supply the correct `authors` and
  `license` in the manifest and include any required credits. Reviewers
  verify permission. Each guide needs a separate [website review](site-guides.md).

### Check guides locally

From the registry root, [install the pinned tools](maintenance.md#check-a-manifest)
once, then check the sample with the registry's schemas offline:

```sh
uv sync --locked
uv run --locked --offline python -I -m registry_tools.contracts release examples/docs/rusty-smithy.json \
  --source-root examples/docs
```

Expect three files each for `report` and `check-service`. The
[example](../examples/docs/) is a source tree for this check only.
For your own build, pass the manifest path and your repository root separately:

```sh
uv run --locked --offline python -I -m registry_tools.contracts release ../tools/dist/rusty-smithy.json \
  --source-root ../tools
```

`report: missing or unsafe docsDir: docs/report` means the check could
not reach that directory safely. Check the root, spelling, case and each
parent directory for symlinks. The check reads the working tree, including
untracked files. Confirm the same files are committed. Registration verifies
the actual Git blobs and release uploads. If registration reaches the
[Git tree limits](verification.md#plugin-guides), reduce the number of
entries in the guide directories or their parents.

### Preview before tagging

Give every Markdown page one nonempty `#` heading. Check nested links,
fragments and local images with the [website preview](https://github.com/Smithplates/smithplates.ai/blob/main/docs/plugin-guides.md#prepare-and-preview-a-guide).
Use meaningful alternative text for images and end directory links with `/`.
The registry checks the inventory and original bytes; the site also renders
the pages and checks the links.

From a [configured website checkout](https://github.com/Smithplates/smithplates.ai#preview-locally)
beside your `tools` checkout, use each plugin's actual `docsDir`:

```sh
node src/preview-plugin.mjs ../tools docs/report/
node src/preview-plugin.mjs ../tools docs/report/ --serve
```

Open `http://127.0.0.1:4173/preview/`. Check the page, image and links.
Stop with Ctrl+C. Repeat for `docs/check` if shipping the second example.

## Manual request

Search [open and closed issues](https://github.com/Smithplates/rusty-smithy-plugin-registry/issues?q=is%3Aissue)
for `owner/repo:tag`. If there’s no match, [open one request](https://github.com/Smithplates/rusty-smithy-plugin-registry/issues/new?template=register.yml):

- **Title:** `[Register] owner/repo:tag`
- **JSON:** Replace only `repository` and `tag`. Use the exact published tag.

## Follow the review

Opening the issue triggers [GitHub Actions](https://github.com/Smithplates/rusty-smithy-plugin-registry/actions/workflows/register.yml)
to check the manifest, dependencies and file hashes. Valid new releases get a
pull request for maintainer review. Merging it lists your release.

Find the run by issue number. Check the summary for the PR link or the
failed step’s log for errors. After a fix or when registration resumes,
comment `retry` on the same open issue. Edits alone don’t restart checks.

After registration, maintainers handle the site catalog refresh and guide
PRs. For a missing guide, share the merged registration PR with them.
Keep the tagged files unchanged. Publish corrections under a new version and tag.

<a name="verify-the-first-request"></a>

**Maintainers:** [Automate releases](publisher-automation.md) · [Verify the first request](publisher-automation.md#verify-the-first-request)
