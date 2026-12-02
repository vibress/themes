# Official theme catalog — review foundation

Core remains the only runtime, installer, manifest/settings validator and
certification authority. This repository contains editorial metadata and
an optional offline first-pass ZIP screening tool, not a theme engine.

## Version and trust boundaries

Reference contract: published Core tag `v1.1.0`, [Theme API v1 specification](https://github.com/vibress/vibress/blob/v1.1.0/docs/themes/specification.md), [developer guide](https://github.com/vibress/vibress/blob/v1.1.0/docs/themes/developer-guide.md), and [actual ZIP validator](https://github.com/vibress/vibress/blob/v1.1.0/packages/theme-core/src/zip-validator.ts).
The code is the reference for admission checks: it prohibits arbitrary JS
and uses a 20:1 aggregate expansion limit, unlike parts of the older security
prose. Recheck the actual target version before changing the policy. No
claim about unreleased Core candidates is made here.

The catalog records the upstream starter ZIP's name, size and digest as
observed in the GitHub Releases API for [v1.1.0](https://github.com/vibress/vibress/releases/tag/v1.1.0).
Its bytes, provenance, license and rendered output have not been verified
by this repository. It is an upstream reference, not a certified catalog
entry. Do not treat the digest from the API as independent authorization.
No official theme is approved in this schema: all submitted items must have
`status: candidate`. Do not add install links for unreviewed themes.

## Submit a candidate

Use the published developer guide and public Liquid, settings and asset
contracts. Do not rely on private runtime internals. Use a root-level
`theme.json`, Liquid home (or index), post and page templates, semantic
body markup, static assets, and locale dictionaries for every claimed
locale. Prefer CSS logical properties; avoid arbitrary client or server code.
Use original or appropriately licensed assets and fonts. Do not claim
ownership of upstream themes. Record applicable licenses and attribution.

Add a candidate to `catalog/themes.json` with the exact theme identity,
version, Theme API (1), target Core stable tag, source Git revision,
archive SHA-256, license declaration, locale list, RTL declaration and
`candidate` status. The revision identifies theme source, not Core source.
The metadata is an editorial declaration; verify it against source and
review evidence. Catalog uniqueness is per theme ID and version. Reference
artifacts are separate from candidates. Schema changes must be versioned.

From a reviewed checkout, with Python 3.11+ on Linux:

```sh
python3 -B scripts/check_catalog.py lint
python3 -B scripts/check_catalog.py screen \
  --id "$CANDIDATE_ID" --version "$CANDIDATE_VERSION" --archive "$LOCAL_ZIP"
python3 -B -m unittest discover -s tests -v
```

The optional screen checks an exact catalog digest, bounded ZIP metadata,
root package convention, member types/paths, required templates, manifest
identity, claimed locale files and preview reference. It never extracts,
renders, executes, downloads or publishes anything. Its root-only Liquid
convention and filename rules are intentionally stricter editorial rules,
not a replacement for the broader Core upload contract. The screen reads
only manifest and locale JSON; it does not verify the CRC or contents of
all members, parse CSS/Liquid, validate settings, scan SVG or assess asset
licenses. It does not prove origin, safe rendering, RTL or accessibility.
Treat unknown or malicious archives as untrusted; use isolated CI/review
and Core's authoritative validator before any installation. A successful
screen always reports `certified: false`.

## Acceptance before a public catalog entry

| Gate | Evidence on exact theme digest and supported Core revision |
| --- | --- |
| Source and rights | Authenticated source, package provenance, reviewed licenses/attribution |
| Runtime validation | Core manifest, ZIP, settings, template and asset validation; no prohibited code |
| Localization | Core locale key and variable parity; Arabic/mixed direction and fallback behavior |
| Rendering | Home, post, page, tag/author/archive if claimed, empty/error states, long content and media |
| Accessibility | Keyboard navigation, focus, names, contrast, zoom/reflow and screen-reader checks |
| SEO and performance | Correct semantic markup, Core-managed metadata, canonical routes, loading and layout |
| Lifecycle | Upload, preview, activate, switch and restore previous version; persisted settings |
| Isolation | Publication-specific assets, preview authorization, member/privacy behavior and failure paths |

Record the artifact digest, exact Core version/revision, test commands,
results and outstanding limitations in the review. Core certification alone
is not evidence of actual browser/accessibility QA. No candidate becomes
installable through this repository without a reviewed publication and
trust policy approved by the owner. Catalog CI only validates metadata and
synthetic archive fixtures. Real runtime tests remain mandatory.

[العربية](CATALOG.ar.md) · [Scope](SCOPE.md)
