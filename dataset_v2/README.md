# Incident evidence dataset v2

Start with [the review guide](../DATASET_V2_REVIEW.md) and [the 265-ID catalog](CATALOG.md).

This is a proposed release. It preserves every source ID and its prior disposition, imports candidate findings without claiming human approval, and retains the original `01_verified/final.json` separately.

`dataset.json` is the canonical model: provisional incident groups, immutable contract versions, findings, per-contract assessments and hash-bound evidence locators. `manifest.json` records counts, input/source hashes and generated output hashes. Source paths in canonical records are relative to repository root. SmartBugs export paths are relative to each export JSON.

Use `curation.json` to add findings, revise or hold imported claims, review incident identity, and supply reviewed multi-contract packages. Use `review_decisions.json` only for actual independent-review receipts matching the generated label digest. Imported preconditions remain explicitly unadjudicated until a review update supplies them. Templates are not loaded as approvals.

```sh
python3 -B _tools/build_dataset_v2.py --check
```

`views/*proposed*` are candidates. `views/*confirmed*` remain empty until the explicit approval gates are satisfied. Neither empty exports nor held/rejected assessments mean the code is safe. GT scope is the identified incident claim, not an exhaustive list of vulnerabilities in each contract.
