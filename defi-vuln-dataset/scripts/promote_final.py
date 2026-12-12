#!/usr/bin/env python3
"""Add a manually reviewed, compiled contract to final.json without changing snapshots.

python3 promote_final.py --review review_receipt.json --dry-run
python3 promote_final.py --review review_receipt.json
"""
from datetime import datetime, timezone
from pathlib import Path
import argparse
import copy
import json
import os
import re
import shutil
import tempfile

try:
    import verify as runtime
except ImportError:
    import bundle_runtime as runtime


def atomic_json(path, value):
    temporary = path.with_name(path.name + ".new")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(temporary, path)


def promote(root, receipt_path, dry_run=False, replace_existing=False, artifacts=None):
    root, receipt_path = Path(root).resolve(), Path(receipt_path).resolve()
    manifest, _, _ = runtime.validate(root)
    receipt = runtime.load(receipt_path)
    checks = {"source_verified", "target_binding_verified", "statement_lines_verified", "category_verified"}
    if any(receipt.get("checks", {}).get(k) is not True for k in checks):
        raise ValueError("Review must explicitly confirm source, target binding, statement positions and category")
    if not isinstance(receipt.get("reviewer"), str) or not receipt["reviewer"].strip():
        raise ValueError("A reviewer must be recorded")
    evidence = receipt.get("evidence")
    if not isinstance(evidence, list) or not evidence or any(not isinstance(e, str) or not e.strip() for e in evidence):
        raise ValueError("Record the evidence used for the manual review")
    entry = copy.deepcopy(receipt["entry"])
    chain, address = receipt["chain"], receipt["address"].lower()
    if chain not in runtime.DOMAINS or re.fullmatch(r"0x[0-9a-f]{40}", address) is None:
        raise ValueError("Invalid sample chain/address")
    sample = chain + "_" + address + ".sol"
    if Path(entry["name"]).name != entry["name"] or not entry["name"].endswith(".sol"):
        raise ValueError("name must retain the original Solidity filename")
    if sample in runtime.load(root / "excluded_ids.json"):
        raise ValueError("This is a known excluded old/fixed target; use the correct vulnerable target ID")
    source_address = receipt["source_address"].lower()
    if not re.fullmatch(r"0x[0-9a-f]{40}", source_address):
        raise ValueError("Invalid source/implementation address")
    source_url = f"https://{runtime.DOMAINS[chain]}/address/{source_address}#code"
    if entry["source"] != source_url:
        raise ValueError("source must identify the reviewed source/implementation on its explorer")
    settings = receipt["compiler"]
    required_settings = {"version", "optimize", "runs", "via_ir", "evm"}
    if (set(settings) != required_settings or settings["version"] != entry["pragma"]
            or type(settings["optimize"]) is not bool or type(settings["via_ir"]) is not bool
            or type(settings["runs"]) is not int or settings["runs"] < 0
            or not (settings["evm"] is None or isinstance(settings["evm"], str))):
        raise ValueError("Record exact compiler settings, including optimizer runs=0 where applicable")
    source = Path(receipt["source_file"])
    if not source.is_absolute():
        source = receipt_path.parent / source
    if source.name != entry["name"]:
        raise ValueError("Source filename must be the original filename declared in name")
    raw = source.read_bytes()
    if runtime.sha(raw) != receipt["source_sha256"]:
        raise ValueError("Review source hash does not match the provided file")
    categories = sorted({v["category"] for v in entry["vulnerabilities"]})
    if not categories:
        raise ValueError("No reviewed vulnerability labels provided")
    entry["path"] = f"contracts/{categories[0]}/{chain}/{address}/{entry['name']}"
    metadata = {"project": receipt.get("project", ""), "chain": chain, "address": address,
                "original_source_filename": entry["name"],
                "expected_source": source_url, "source_address": source_address,
                "source_sha256": receipt["source_sha256"], "compiler": settings,
                "contract_path": entry["path"], "label_verified": True,
                "source_binding_scope": "explicit manual review receipt", "exploit_replayed": receipt.get("exploit_replayed") is True,
                "label_origin": "manual_review_promotion"}
    prior = manifest["cases"].get(sample)
    if prior and any(prior[k] != metadata[k] for k in ["expected_source", "source_sha256", "compiler", "original_source_filename"]):
        raise ValueError("Existing snapshot identity has different source/compiler; do not silently rewrite it")
    final = runtime.load(root / "final.json")
    existing = next((e for e in final if runtime.sample_id(e) == sample), None)
    if existing and not replace_existing:
        raise ValueError("Contract is already final; use --replace-existing for a deliberately reviewed label update")
    if "expected_final_sha256" in receipt and receipt["expected_final_sha256"] != runtime.sha((root / "final.json").read_bytes()):
        raise ValueError("final.json changed since this receipt was prepared")
    with tempfile.TemporaryDirectory(prefix="defi-final-review-") as temporary:
        stage = Path(temporary)
        staged_source = stage / entry["path"]
        staged_source.parent.mkdir(parents=True)
        staged_source.write_bytes(raw)
        runtime.validate_entry(stage, entry, metadata)
        positions = {n for v in entry["vulnerabilities"] for n in v["lines"]}
        if positions & runtime.header_lines(raw.decode("utf-8")):
            raise ValueError("final policy requires statement/body locations, not header/parameter labels")
        compiled = runtime.compile_entry(stage, entry, metadata, artifacts)
        if compiled["solc_ok"] != 1:
            raise ValueError("Reviewed contract must compile before promotion: " + compiled["error"])
    final = sorted([e for e in final if runtime.sample_id(e) != sample] + [entry], key=runtime.sample_id)
    referenced = {e["path"] for e in final}
    for spec in manifest["ground_truth_files"]:
        if spec["path"] != "final.json":
            referenced.update(e["path"] for e in runtime.load(root / spec["path"]))
    retired = {existing["path"]} - referenced if existing else set()
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    proof = {"reviewer": receipt["reviewer"], "evidence": evidence, "checks": receipt["checks"],
             "reviewed_at_utc": stamp, "label_sha256": runtime.label_hash(entry),
             "source_sha256": receipt["source_sha256"], "compile": compiled,
             "exploit_replayed": receipt.get("exploit_replayed") is True,
             "notes": receipt.get("notes", "")}
    if dry_run:
        return {"dry_run": True, "sample_id": sample, "name": entry["name"], "final_count_after": len(final), "compiled": True}
    destination = root / entry["path"]
    if destination.exists() and destination.read_bytes() != raw:
        raise ValueError("Refusing to overwrite a different contract source")
    backup = root / "history" / stamp
    backup.mkdir(parents=True)
    for filename in ["final.json", "final_reviews.json", "manifest.json"]:
        shutil.copyfile(root / filename, backup / filename)
    destination.parent.mkdir(parents=True, exist_ok=True)
    created_destination = not destination.exists()
    if created_destination:
        destination.write_bytes(raw)
    if prior:
        metadata = {**prior, "contract_path": entry["path"], "latest_final_review": proof,
                    "label_verified": True, "semantic_verification_status": "manual_receipt_verified",
                    "label_verification_scope": "explicit manual review receipt"}
    else:
        metadata["latest_final_review"] = proof
    metadata["source_files"] = sorted((set(metadata.get("source_files", [])) - retired) | {entry["path"]})
    manifest["cases"][sample] = metadata
    manifest["source_files"][entry["path"]] = receipt["source_sha256"]
    for relative in retired:
        saved = backup / relative
        saved.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root / relative, saved)
        del manifest["source_files"][relative]
    for spec in manifest["ground_truth_files"]:
        if spec["path"] == "final.json":
            spec.setdefault("initial_count", spec["count"])
            spec["count"] = len(final)
            spec["sha256"] = runtime.sha((json.dumps(final, ensure_ascii=False, indent=2) + "\n").encode())
    reviews = runtime.load(root / "final_reviews.json")
    reviews["contracts"][sample] = proof
    receipt_output = root / "review_receipts" / (stamp + "_" + sample + ".json")
    receipt_output.parent.mkdir(exist_ok=True)
    try:
        atomic_json(receipt_output, receipt)
        atomic_json(root / "manifest.json", manifest)
        atomic_json(root / "final_reviews.json", reviews)
        atomic_json(root / "final.json", final)
        for relative in retired:
            (root / relative).unlink()
        runtime.validate(root)
    except Exception:
        for filename in ["final.json", "final_reviews.json", "manifest.json"]:
            shutil.copyfile(backup / filename, root / filename)
        for relative in retired:
            shutil.copyfile(backup / relative, root / relative)
        if created_destination:
            destination.unlink(missing_ok=True)
        receipt_output.unlink(missing_ok=True)
        raise
    return {"dry_run": False, "sample_id": sample, "name": entry["name"], "final_count": len(final), "backup": str(backup)}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--review", type=Path, required=True)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--replace-existing", action="store_true")
    ap.add_argument("--artifacts", type=Path)
    args = ap.parse_args()
    print(json.dumps(promote(Path(__file__).resolve().parent, args.review, args.dry_run,
                             args.replace_existing, args.artifacts), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
