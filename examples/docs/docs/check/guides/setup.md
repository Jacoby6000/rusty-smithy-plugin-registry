# Configure service checks

## Rules

To require a description on each operation, enable the `description` rule.

```json
{ "rules": ["description"] }
```

For an undocumented operation, expect `CreateItem: missing description`.
Add a documentation comment above `CreateItem` and rerun the check.

[Service checks](../index.md) · [Package overview](../../../README.md)
