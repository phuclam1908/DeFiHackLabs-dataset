#!/usr/bin/env python3
"""Run a name/stem-keyed SmartBugs evaluator through a lossless identity adapter.

python3 _tools/evaluate_identity_safe.py --evaluate-py /path/evaluate.py \
    --gt dataset_bundles_2026-12-05/01_verified/final.json [original evaluator flags]

The temporary GT changes only name to a unique chain/address ID; original source
files, published GT and predictions stay untouched. The evaluator must expose
main(), normalize_stem(), and load_model_results(directory, run=...).
"""
import argparse
import copy
import json
from pathlib import Path
import sys
import tempfile

from evaluate_function import load_evaluate
from evaluation_identity import Catalog, load_model_results


def main():
    parser = argparse.ArgumentParser(description=__doc__, add_help=False)
    parser.add_argument("--evaluate-py", required=True)
    parser.add_argument("--gt", required=True)
    args, rest = parser.parse_known_args()
    gt_path = Path(args.gt).resolve()
    entries = json.loads(gt_path.read_text(encoding="utf-8"))
    catalog = Catalog(entries)
    ev = load_evaluate(args.evaluate_py)
    normalized = {identity: ev.normalize_stem(identity + ".sol") for identity in catalog.entries}
    if any(value != identity for identity, value in normalized.items()):
        raise ValueError("External normalize_stem discards chain/address; use an identity-preserving evaluator")
    original_loader = ev.load_model_results

    def safe_loader(directory, *positional, **keywords):
        records = load_model_results(original_loader, directory, catalog, *positional, **keywords)
        if any(ev.normalize_stem(identity + ".sol") != identity for identity in records):
            raise ValueError("External normalize_stem must preserve each chain/address identity")
        return records

    ev.load_model_results = safe_loader
    rewritten = []
    for identity, entry in catalog.entries.items():
        record = copy.deepcopy(entry)
        record["name"] = identity + ".sol"
        record["path"] = str(gt_path.parent / entry["path"])
        rewritten.append(record)
    with tempfile.TemporaryDirectory(prefix="defi-evaluation-gt-") as temporary:
        prepared = Path(temporary) / "ground_truth.json"
        prepared.write_text(json.dumps(rewritten), encoding="utf-8")
        sys.argv = [str(args.evaluate_py), "--gt", str(prepared), *rest]
        print(f"Identity-safe GT: {len(catalog.entries)} contracts; original names/files preserved")
        ev.main()


if __name__ == "__main__":
    main()
