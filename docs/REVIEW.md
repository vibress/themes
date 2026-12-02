# Theme review and evidence — preview

Submit the candidate described in [the catalog guide](CATALOG.md) before
recording review results. Keep source and licensing evidence with the review.
Use a disposable installation of the exact supported Core tag and record its
resolved commit SHA. Test with synthetic content and separate publications;
never use production credentials or member data.

`catalog/reviews.json` is an editorial ledger (schemaVersion 1). Each record
copies the candidate's id, version, coreTag, sourceRevision and archiveSha256,
and adds the exact `coreRevision`, `status: review-only`, and `gates` object.
The eight required gate keys are:

| Gate | Evidence to retain |
| --- | --- |
| source-rights | Source provenance, license/asset attribution and reproducible package evidence |
| runtime-validation | Core upload, settings and template/asset validation results |
| localization | Locale key/variable parity, Arabic, RTL and mixed-direction rendering |
| rendering | Required and claimed routes, empty/error states, mobile and desktop browser checks |
| accessibility | Keyboard, focus, accessible names, contrast, zoom and screen-reader results |
| seo-performance | Metadata, canonical paths, loading and layout measurements |
| lifecycle | Upload, preview, explicit activation, version switch and settings preservation |
| isolation | Cross-publication denial, authorized preview and member/privacy behavior |

Every gate has `result` (not-run, reported-pass or reported-fail) and an
`evidence` array. Each evidence object contains a description (including
where the retained report can be reviewed) and lowercase SHA-256 of that
report. Leave evidence empty for not-run; actual results require evidence.
Re-run relevant tests when source, archive or Core revision changes. Do not
reuse reports for a different artifact. Record failures and limitations in
the retained report, including command, environment, exact revisions and
artifact digest. Independent reviewers must inspect the actual reports and
confirm identity, provenance and results; lint does not fetch or authenticate
reports, check tag-to-commit resolution or certify any theme. A digest is not
an approval or signature. Even all reported-pass records remain review-only.

Run from a reviewed checkout using Python 3.11+:

```sh
python3 -B scripts/check_catalog.py lint
python3 -B scripts/check_reviews.py
python3 -B -m unittest discover -s tests -v
```

Do not add public installation links, claim certification, activate themes
or publish packages on the basis of this ledger. The owner's separately
approved publication policy and Core runtime evidence remain mandatory.

[العربية](REVIEW.ar.md)
