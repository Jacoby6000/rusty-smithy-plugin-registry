# Two plugins, two guides

Treat this directory as a publisher repository. The example manifest
declares two commands that share a binary. Each command has its own
`docsDir`, with a landing page, a nested guide and a local image.

| Plugin | Landing page | Linked page |
| --- | --- | --- |
| `report` | [Generate a report](docs/report/index.md) | [Choose columns](docs/report/guides/setup.md) |
| `check-service` | [Check services](docs/check/index.md) | [Select a rule](docs/check/guides/setup.md) |

The [publisher guide](../../docs/publisher.md) covers release preparation.
This example contains no executable or release. The publisher, license and
digests in [the manifest](rusty-smithy.json) illustrate a fictional package.
Use your own metadata and verify permission to redistribute every file.
