# rusty-smithy-plugin-registry

This repository defines how a Git-backed catalog describes Smithy models
and executable build plugins hosted on GitHub Releases. The v1 contract
is a draft. Registration and a live catalog are still in development.
The files under `examples/` contain fictitious releases.

## Check a manifest

Install [uv](https://docs.astral.sh/uv/) and run these commands from the
repository root. The first command installs the locked Python dependencies.
The checks run offline and never execute release assets.

```sh
uv sync --locked
uv run --locked --offline python contracts.py release examples/rusty-smithy.json
uv run --locked --offline python contracts.py request examples/request.json
uv run --locked --offline python contracts.py package examples/package.json
uv run --locked --offline python contracts.py search examples/search-index.json
uv run --locked --offline python -m unittest -v
```

Replace `examples/rusty-smithy.json` with your manifest. Success is silent.
Validation errors print a diagnostic and return a nonzero exit status.
`package` checks the record's internal consistency. Verifying the original
manifest bytes and every downloaded asset is a separate registration step.

## Documents

| Document | Written by | Example | Schema |
| --- | --- | --- | --- |
| `rusty-smithy.json` | Publisher | [Two plugins and one model](examples/rusty-smithy.json) | [Release](schemas/v1/release.schema.json) |
| Registration request | Publisher | [Exact repository and tag](examples/request.json) | [Request](schemas/v1/request.schema.json) |
| Package history | Registry reviewer | [Release evidence](examples/package.json) | [Package](schemas/v1/package.schema.json) |
| Search index | Registry tooling | [Release summary](examples/search-index.json) | [Search](schemas/v1/search.schema.json) |

See the [v1 contract](docs/v1.md) for protocol, identity and integrity rules.
The planned workflow follows [zero-infra-mod-registry](https://github.com/Chiv2-Community/zero-infra-mod-registry):
a publisher requests registration, automation opens a verified PR, a
maintainer approves it, and a validated `db` snapshot serves consumers.
Follow [registration](https://github.com/Jacoby6000/rusty-smithy-plugin-registry/issues/5)
and [snapshot publication](https://github.com/Jacoby6000/rusty-smithy-plugin-registry/issues/6).
