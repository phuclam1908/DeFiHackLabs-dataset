#!/usr/bin/env python3
"""Capture public, already downloaded evidence for all package identities.

Offline only. This does not crawl, compile, replay exploits or change labels.
The local cache is an input only; portable evidence is saved in inputs.json.gz.
"""
from pathlib import Path
import argparse
import csv
import gzip
import hashlib
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import clean_notion_marked as clean

BASELINE = "1e9a20a54884a1d934fd1d2bfa08338572a5ee3a"
REPORT = Path("report/evidence_expansion_2026-12-06")
BUCKETS = ["01_verified", "02_ai_labels_need_verification", "03_missing_evidence_manual_review",
           "04_no_ground_truth", "05_excluded_reference"]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def cache(root, key):
    return root / "_cache" / (hashlib.sha1(key.encode()).hexdigest() + ".json")


def capture(repo, source):
    tree_path = cache(source, "github:tree")
    tree = load(tree_path)
    tree_blobs = {x["path"]: x["sha"] for x in tree["tree"] if x["type"] == "blob"}
    collection_path = cache(source, "notion:collection")
    collection = load(collection_path)
    schema = clean.crawl.val(collection["recordMap"]["collection"][clean.crawl.COLLECTION_ID])["schema"]
    props_by_name = {v["name"]: k for k, v in schema.items()}
    with (repo / "summary.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    locked = {"summary.csv": sha((repo / "summary.csv").read_bytes())}
    cases, pocs, pages = {}, {}, {}
    for bucket in BUCKETS:
        base = Path("dataset_bundles_2026-12-05") / bucket
        manifest = load(repo / base / "manifest.json")
        for relative in [base / "manifest.json", base / "provenance.json", base / "verify.py"]:
            locked[str(relative)] = sha((repo / relative).read_bytes())
        for relative in sorted((repo / base).glob("*.json")):
            locked[str(relative.relative_to(repo))] = sha(relative.read_bytes())
        for relative in sorted((repo / base).glob("*compile_report.csv")):
            locked[str(relative.relative_to(repo))] = sha(relative.read_bytes())
        for key, meta in manifest["cases"].items():
            if key in cases:
                raise ValueError("Duplicate package identity: " + key)
            case = {"bucket": bucket, "metadata": meta, "poc_key": None, "page_id": None,
                    "summary_claims": [r for r in rows if r["chain"] == meta["chain"] and
                                       (r["address"].lower() == meta["address"] or
                                        (r["poc_url"] == meta.get("poc") and r["project"] == meta["project"]))]}
            url = meta.get("poc", "")
            if "/blob/main/" in url:
                poc_key = url.split("/blob/main/", 1)[1]
                path = cache(source, "github:" + poc_key)
                if path.exists():
                    value = load(path)
                    text = value.get("t")
                    if isinstance(text, str):
                        raw = text.encode()
                        blob = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
                        pocs[poc_key] = {"url": url, "text": text, "sha256": sha(raw),
                                         "git_blob_sha": blob, "tree_blob_sha": tree_blobs.get(poc_key),
                                         "cache_file_sha256": sha(path.read_bytes())}
                        case["poc_key"] = poc_key
            url = meta.get("notion", "")
            if url:
                try:
                    pid = clean.page_id(url)
                    path = cache(source, "notion:page:" + pid)
                    if path.exists():
                        page = load(path)
                        properties = clean.crawl.val(collection["recordMap"]["block"].get(pid)).get("properties", {})
                        pages[pid] = {"url": url, "cache_file_sha256": sha(path.read_bytes()),
                                      "blocks": clean.ordered_blocks(page, pid),
                                      "collection": {name: clean.crawl.text_of(properties.get(props_by_name.get(name, "?")))
                                                     for name in ["Type", "POC", "Title", "Date", "Root cause"]}}
                        case["page_id"] = pid
                except (ValueError, KeyError):
                    pass
            cases[key] = case
    return {"schema_version": 1, "baseline_commit": BASELINE,
            "method": "Capture of existing public cache; no network request, compile or exploit execution.",
            "github_tree_sha": tree["sha"], "github_tree_cache_sha256": sha(tree_path.read_bytes()),
            "github_tree_truncated": tree.get("truncated", False),
            "notion_collection_cache_sha256": sha(collection_path.read_bytes()),
            "locked_baseline_inputs": locked, "cases": cases, "pocs": pocs, "pages": pages}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--cache-root", type=Path, required=True)
    args = parser.parse_args()
    destination = args.root / REPORT / "inputs.json.gz"
    if destination.exists():
        raise ValueError("Refusing to overwrite the captured evidence snapshot")
    value = capture(args.root, args.cache_root)
    raw = (json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n").encode()
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(gzip.compress(raw, mtime=0))
    print(json.dumps({"cases": len(value["cases"]), "unique_pocs": len(value["pocs"]),
                      "unique_notion_pages": len(value["pages"]), "snapshot_sha256": sha(destination.read_bytes()),
                      "bytes": destination.stat().st_size}))


if __name__ == "__main__":
    main()
