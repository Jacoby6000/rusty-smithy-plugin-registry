# Verify one GitHub release

Use [`verify_release`](https://github.com/Smithplates/rusty-smithy-registry-impl/blob/main/src/registry_tools/release_verifier.py)
in a trusted, read-only step. It returns a [v1 package](v1.md) with **one**
active release or raises `ValueError`. It never installs, unpacks, imports or
runs publisher code. From the trusted catalog root, run `uv sync --locked`,
then `uv run --locked --offline python -I` so the verifier loads the approved
`schemas/v1/`. Live verification needs GitHub access.

```python
import os

from registry_tools.contracts import parse
from registry_tools.release_verifier import verify_release


def candidate(request_bytes, reviewed_package_bytes):
    packages = {}
    for raw in reviewed_package_bytes:
        package = parse("package", raw)
        key = package["repository"].lower()
        if key in packages:
            raise ValueError(f"duplicate package: {key}")
        packages[key] = package
    return verify_release(
        parse("request", request_bytes),
        packages,
        token=os.environ.get("REGISTRY_READ_TOKEN"),
    )
```

Supply the complete validated catalog from one approved snapshot. Keys are
lowercase `owner/repo`; values are package dictionaries. Use `{}` for an
empty catalog. The verifier checks the repository name ↔ GitHub ID mapping
and each explicit dependency against this input. Dependency tags are exact;
deprecated releases qualify, withdrawn ones do not. No transitive resolution.

Anonymous access is the default. For higher rate limits, explicitly pass
a GitHub token with read access to public repository metadata and contents.
The example's environment variable is optional. The library reads no
credentials from the environment, CLI or disk. Only `api.github.com` receives
the token. Keep write credentials out of this step. Treat exception text
and all candidate fields as untrusted data when preparing summaries or logs.

## Evidence and limits

- [Exact tag cases](https://github.com/Smithplates/rusty-smithy-registry-impl/blob/main/tests/data/exact-tags.json)
  apply to requests, dependencies, package records and search results.
  Reject version wildcards (`rust-vX`, `rust-v1.2.x-beta`, `1.2.x+build`)
  and numeric versions ending in `+`
  (`1.3+`, `rust-v1.2.3+`). Preserve literal `x` in package names, prerelease
  text and build metadata (`x-v1.2.3`, `1.2.3-x.x.x`, `1.2.3+build.x`).
- Resolve the public repository and [release by tag](https://docs.github.com/en/rest/releases/releases#get-a-release-by-tag-name).
  Reject redirects for API metadata, drafts and mismatched identities.
  Published prereleases qualify. Resolve `refs/tags/<tag>` directly, peeling
  up to seven annotated tags to a commit. Never infer a commit from a branch
  or `target_commitish`.
- List release assets in pages of 100 (1,000 maximum). After a full page,
  request the next page by number. Never follow `Link` URLs. A short page
  ends the listing only if all `Link` fields are absent or contain only
  GitHub's `prev` and `first` links. Reject duplicate IDs or case-insensitive
  filename collisions. Only absence of an uploaded
  `rusty-smithy.json` permits fallback to a regular root blob in the tagged
  commit. A pending upload, wrong-case name, invalid file or failed download
  stops verification.
- Before parsing tagged metadata, compare the downloaded bytes' Git blob ID
  with the root tree entry. SHA-1 is used only for Git object compatibility.
  The v1 evidence remains the commit, byte count and SHA-256 of the raw file.
- Read each distinct declared model and executable by
  [GitHub asset ID](https://docs.github.com/en/rest/releases/assets#get-a-release-asset).
  Measure the raw size and SHA-256, check GitHub's size and any supplied
  digest, and compare payload digests with the manifest. Preserve declaration
  order. Shared executables appear once. Only explicit manifest targets
  qualify; v1 has no target overrides. Ignore unrelated uploads.
- For each `docsDir`, measure the [guide files](#plugin-guides) in the
  resolved commit before the final release and tag checks.
- Recheck repository, tag object, commit, published release and asset
  inventory after downloading. These observations cannot detect a change
  reversed between reads or a later change. Tagged metadata records its
  commit. For [plugin guides](v1.md#documentation-evidence), `docs.sourceCommit`
  records the commit even with uploaded metadata. An uploaded manifest
  without guides leaves no commit for detecting retags between runs.
- Local policy: 8 MiB per API JSON response, 256 KiB for the manifest,
  256 MiB per payload and 512 MiB of distinct payloads per candidate.
  Payloads stream in chunks of at most 64 KiB. Only asset downloads can
  redirect, at most three times, to the HTTPS GitHub CDN hosts listed in
  `CDNS`. Require one `Location` per redirect; reject raw commas, spaces
  and control characters. Signed URLs stay out of the evidence.
- Each generated `plugin_db/` file must fit the host's 8 MiB read limit.
  Count the serialized package history, including all documentation evidence.

## Plugin guides

`verify_release` reads regular Git blobs under each opted-in directory at
the resolved tag commit, including when the manifest is an upload. It checks
the [path, format and size limits](v1.md#plugin-documentation) and records
the [inventory](v1.md#documentation-evidence) in the reviewed release.
Guide files stay out of the release asset list and search index.

Each verification reads a Git tree or guide blob once per distinct object
ID. The tree budget covers the root and up to 12 directories for each of
128 files, with a 16 MiB limit on total tree responses. Large directories
along the path also count. Registration checks the requested release first,
then independently rechecks the complete candidate, including that release.

After approval, [website proposals](site-guides.md) use
`fetch_docs(repository, repository_id, release, token=...)` with the current
canonical publisher name, numeric ID and approved release from registry
`main`. It rechecks repository and release identity, the tag and source
commit, and every path, byte count and SHA-256. It returns original bytes
by plugin ID and guide-relative path. Investigate any mismatch before retrying.

## Retry and review

Socket operations time out after 15 seconds. Set a job deadline separately.
Network failures and HTTP 408, 500, 502, 503 or 504 restart the GET from
byte zero up to twice, after one and two seconds. Responses with
`Retry-After` and rate-limit failures stop the run. Wait for GitHub's
retry window before resubmitting. For incomplete uploads, wait until
publication finishes and rerun. Investigate changed IDs, hashes or sizes;
publish corrections under a new version and tag.

Repeating a request measures the bytes again. Compare the candidate with
the current approved snapshot before appending. An identical release needs
no change. Preserve existing status and advisories. Never replace a package
with the candidate. Version uniqueness, historical evidence comparisons
and reviewed renames belong to [history validation](history.md).
Revalidate the [complete PR head](registration.md#maintainers) against current
`main` before approval. Repeat verification and review if either SHA changes.

## Offline tests

From the [implementation root](https://github.com/Smithplates/rusty-smithy-registry-impl#development):

```sh
uv sync --locked
.venv/bin/python -I -m unittest discover -s tests -t . -p 'test_release_verifier.py' -v
```

After setup, tests need no credentials or network.
`transport=` accepts a trusted single-GET callable `(url, *, headers, timeout)`
returning a context manager with `status`, `headers` and `read(n)`.
`headers.items()` must expose every field as a string pair, including repeats.
Field names are case-insensitive. Leave redirects to the verifier and return
body bytes with any chunk framing removed. The verifier accepts only identity
content encoding and either a single `Content-Length`, chunked transfer or
EOF framing. [Fixtures](https://github.com/Smithplates/rusty-smithy-registry-impl/blob/main/tests/test_release_verifier.py)
also exercise the default HTTP adapter with a simulated HTTPS connection.

The [reference selector](https://github.com/Chiv2-Community/zero-infra-mod-registry/blob/c49f0850b91c8cfc6cdae0e147aa7207fa36d98d/packages/mod-registry-registration-core/src/mod_registry_registration_core/release_assets.py)
([GPL-3.0](https://github.com/Chiv2-Community/zero-infra-mod-registry/blob/c49f0850b91c8cfc6cdae0e147aa7207fa36d98d/LICENSE))
selects a DLL or a single PAK. This independent implementation uses
`registry_tools.contracts.advertised_assets` for v1 models and multi-target plugins.
