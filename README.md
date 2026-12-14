# Vibress themes

Official theme catalog and compatibility guidance · كتالوج الثيمات الرسمية

**Status:** Reserved foundation; not a released product.

Own reviewed theme catalog metadata and contributions after public theme contracts are stable; do not duplicate built-in themes.

Read the [scope and entry gates](docs/SCOPE.md).

## Ecosystem

- [Core](https://github.com/vibress/vibress) — authoritative implementation and release assets.
- [Core releases](https://github.com/vibress/vibress/releases) — select an explicitly supported version.
- [Core self-hosting](https://github.com/vibress/vibress/blob/main/docs/deployment/SELF_HOSTING.md)
- [Security reporting](SECURITY.md) · [Contributing](CONTRIBUTING.md)

No download URL, package name, install command or compatibility claim is advertised as available until the corresponding artifact has been authorized and verified. This repository foundation does not authorize publication.

## بالعربية

كتالوج الثيمات الرسمية. هذا المستودع في مرحلة التأسيس؛ لا يمثل إصدارًا متاحًا للتثبيت. المصدر الأساسي للتنفيذ والإصدارات هو مستودع Core.

## License

Proposed MIT license: see [LICENSE.proposed](LICENSE.proposed). Adoption and publication require the repository owner's decision.

## Theme catalog and package review (preview)

The [catalog](catalog/themes.json) separates upstream reference artifacts
from unapproved theme candidates. The initial catalog records the published
Core starter asset as a reference only. See [catalog and developer review](docs/CATALOG.md)
or [دليل الكتالوج بالعربية](docs/CATALOG.ar.md). Offline metadata lint and
ZIP screening do not replace Core validation or prove rendering/security.
No theme is certified by this catalog and no new package is published.

## Review evidence (preview)

Use [the review guide](docs/REVIEW.md) or [دليل المراجعة](docs/REVIEW.ar.md)
to record evidence against exact candidate and Core revisions. Review lint
checks structure and identity only; it does not verify reports or authorize
publication. The ledger initially contains no reviews.

## Imported theme sources and designer kit

Imported from `vibress/vibress` @ `9b45e0278845c80448744e3a3926ef91d0acdab7` (source files only; generated `.zip` archives are not committed and no release is published):

- `themes/morrowe-magazine/` — Morrowe Magazine editorial theme source (`v1.1.0`, Theme API v1).
- `VIBRESS_THEME_DESIGNER_PACKAGE/` — Theme Designer Package guides, examples, `starter-theme/`, and offline `scripts/validate-theme.mjs`.
- `scripts/pack-morrowe-theme.js` and `scripts/pack-theme-designer-package.js` — Local packaging helpers writing to `dist/` (gitignored).
