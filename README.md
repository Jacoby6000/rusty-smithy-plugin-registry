# [rusty-smithy](https://github.com/Smithplates/rusty-smithy) plugin registry

This is the default catalog of reviewed Smithy models and build plugins.
Publishers host the files on GitHub Releases.

## Find packages

First, [install the `rusty-smithy` CLI](https://github.com/Smithplates/rusty-smithy#install-from-source).
Then list all releases or search for `http`:

```sh
rusty-smithy plugin list
rusty-smithy plugin search http
```

Use the `OWNER/REPO` from a result without its `:tag`:

```sh
rusty-smithy plugin info OWNER/REPO
rusty-smithy plugin versions OWNER/REPO
```

Add `--json` to any query for structured output.

## Register your package

1. Publish a public GitHub release with [`rusty-smithy.json`](examples/rusty-smithy.json)
   and the models or executables it lists.
2. If [no request exists](https://github.com/Smithplates/rusty-smithy-plugin-registry/issues?q=is%3Aissue),
   [open a registration issue](https://github.com/Smithplates/rusty-smithy-plugin-registry/issues/new?template=register.yml)
   titled `[Register] owner/repo:tag`. Enter the same repository and tag in the form.

GitHub Actions verifies the release and opens a pull request. The package
appears when a maintainer merges it.

[Publisher guide](docs/publisher.md) · [Registry format](docs/v1.md) · [Maintenance](docs/maintenance.md)
