# Contributing

## Scope

Own reviewed theme catalog metadata and contributions after public theme contracts are stable; do not duplicate built-in themes.

Use a focused branch, preserve existing contracts and keep changes reviewable. Do not copy runtime security logic from Core, publish unverified commands or depend on private internals. Use public APIs and versioned contracts. For Arabic or UI changes, verify RTL, keyboard use, text expansion and accessibility.

## Review

Document the exact Core version or revision, changes, validation results, compatibility impact and known gaps. Do not include secrets or generated runtime state. Follow [Core contributor guidance](https://github.com/vibress/vibress/blob/main/CONTRIBUTING.md) where relevant. Publication and production actions require explicit owner authorization.

For theme candidates, follow the [catalog guide](docs/CATALOG.md) and
[review evidence guide](docs/REVIEW.md) ([العربية](docs/REVIEW.ar.md)).
Keep review evidence tied to the exact archive and Core revision. Do not
promote a theme on the basis of structural lint or self-reported results.
