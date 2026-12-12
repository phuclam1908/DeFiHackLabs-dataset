#!/usr/bin/env python3
"""Validate a portable SmartBugs package; optionally compile its exact source files.

python3 verify.py
python3 verify.py --compile --gt final.json
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import argparse
import csv
import hashlib
import json
import re
import subprocess
from urllib.parse import urlsplit

CATEGORIES = {"access_control", "arithmetic", "bad_randomness", "denial_of_service",
              "front_running", "reentrancy", "short_addresses", "time_manipulation", "unchecked_low_level_calls"}
DOMAINS = {"eth": "etherscan.io", "bsc": "bscscan.com", "arb": "arbiscan.io", "poly": "polygonscan.com",
           "base": "basescan.org", "opt": "optimistic.etherscan.io", "avax": "snowtrace.io",
           "gnosis": "gnosisscan.io", "linea": "lineascan.build"}


def source_roots(root):
    return [root / "contracts", root / "snapshots/body_only/contracts", root / "snapshots/with_declarations/contracts"]


def sample_id(entry):
    """Identify a sample by its chain/address directory, never by its filename."""
    path = Path(entry["path"])
    if path.is_absolute() or ".." in path.parts:
        raise ValueError("path must be a relative source file")
    for prefix in [("contracts",), ("snapshots", "body_only", "contracts"), ("snapshots", "with_declarations", "contracts")]:
        if path.parts[:len(prefix)] != prefix:
            continue
        rest = path.parts[len(prefix):]
        if (len(rest) < 4 or rest[0] not in CATEGORIES or rest[1] not in DOMAINS
                or re.fullmatch(r"0x[0-9a-f]{40}", rest[2]) is None):
            raise ValueError("Expected category/chain/address/original_filename.sol below contracts/")
        return rest[1] + "_" + rest[2] + ".sol"
    raise ValueError("Source path is outside the package contract trees")


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def label_hash(entry):
    pairs = sorted({(v["category"], n) for v in entry["vulnerabilities"] for n in v["lines"]})
    return sha(json.dumps(pairs, separators=(",", ":")).encode())


def header_lines(text):
    """Conservatively identify signature lines, including multiline parameters."""
    pattern = re.compile(r'//[^\n]*|/\*[\s\S]*?\*/|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|\w+|[^\s]')
    tokens = []
    line, end = 1, 0
    for match in pattern.finditer(text):
        line += text[end:match.start()].count("\n")
        token = match.group()
        if not token.startswith(("//", "/*")):
            tokens.append((token, line))
        line += token.count("\n")
        end = match.end()
    found = set()
    for i, (token, start) in enumerate(tokens):
        if token not in {"function", "constructor", "modifier", "fallback", "receive"}:
            continue
        j = next((j for j in range(i + 1, len(tokens)) if tokens[j][0] in {"{", ";"}), None)
        if j is not None and tokens[j][0] == "{":
            found.update(range(start, tokens[j][1] + 1))
    return found


def validate_entry(root, entry, metadata=None):
    if set(entry) != {"name", "path", "pragma", "source", "vulnerabilities"}:
        raise ValueError("Ground truth must use exactly the five SmartBugs fields")
    identity = sample_id(entry)
    chain = identity.split("_", 1)[0]
    rel = Path(entry["path"])
    if rel.is_absolute() or ".." in rel.parts or not rel.parts:
        raise ValueError("path must be a relative source file")
    path = (root / rel).resolve()
    if not any(path.is_relative_to(base.resolve()) for base in source_roots(root)) or not path.is_file() or path.suffix != ".sol":
        raise ValueError("path must resolve to an actual Solidity source file")
    if path.name != entry["name"] or Path(entry["name"]).name != entry["name"]:
        raise ValueError("name and source filename differ")
    url = urlsplit(entry["source"])
    if (url.scheme != "https" or url.netloc != DOMAINS[chain] or url.query
            or not re.fullmatch(r"/address/0x[0-9a-fA-F]{40}", url.path) or url.fragment != "code"):
        raise ValueError("source must identify source code on the correct explorer, not a PoC URL")
    if re.fullmatch(r"\d+\.\d+\.\d+", entry["pragma"]) is None:
        raise ValueError("pragma must be a specific recorded compiler version")
    lines = path.read_text(encoding="utf-8").splitlines()
    if not entry["vulnerabilities"]:
        raise ValueError("Unlabeled contracts must stay outside ground truth, not become negative examples")
    categories = set()
    for vuln in entry["vulnerabilities"]:
        if set(vuln) != {"category", "lines"} or vuln["category"] not in CATEGORIES:
            raise ValueError("Invalid vulnerability schema/category")
        if vuln["category"] in categories:
            raise ValueError("Merge line positions into one group per category")
        categories.add(vuln["category"])
        positions = vuln["lines"]
        if (not positions or any(type(n) is not int or n < 1 or n > len(lines) for n in positions)
                or positions != sorted(set(positions))):
            raise ValueError("lines must contain unique sorted 1-based positions inside the exact source")
    if metadata:
        if entry["name"] != metadata["original_source_filename"]:
            raise ValueError("Source filename differs from the original verified source filename")
        if entry["source"] != metadata["expected_source"]:
            raise ValueError("source differs from the bound implementation/target")
        if sha(path.read_bytes()) != metadata["source_sha256"]:
            raise ValueError("Copied source hash differs from recorded source")
        if entry["pragma"] != metadata["compiler"]["version"]:
            raise ValueError("Compiler version differs from source metadata")
    return path


def validate(root, gt=None):
    root = Path(root).resolve()
    manifest = load(root / "manifest.json")
    for rel, digest in manifest["source_files"].items():
        path = (root / rel).resolve()
        if not any(path.is_relative_to(base.resolve()) for base in source_roots(root)) or not path.is_file():
            raise ValueError("Missing/escaping source inventory file: " + rel)
        if sha(path.read_bytes()) != digest:
            raise ValueError("Source inventory hash mismatch: " + rel)
    selected = [g for g in manifest["ground_truth_files"] if gt is None or g["path"] == gt]
    if not selected:
        raise ValueError("Unknown ground truth filename")
    all_entries, counts = {}, {}
    for spec in selected:
        entries = load(root / spec["path"])
        if not isinstance(entries, list):
            raise ValueError("Ground truth must be a JSON array")
        if not spec.get("mutable") and (len(entries) != spec["count"] or sha((root / spec["path"]).read_bytes()) != spec["sha256"]):
            raise ValueError("Snapshot ground truth changed: " + spec["path"])
        names = set()
        for entry in entries:
            identity = sample_id(entry)
            if identity in names:
                raise ValueError("Duplicate chain/address contract entry")
            names.add(identity)
            metadata = manifest["cases"][identity]
            path = validate_entry(root, entry, metadata)
            if spec.get("body_only"):
                positions = {n for v in entry["vulnerabilities"] for n in v["lines"]}
                if positions & header_lines(path.read_text(encoding="utf-8")):
                    raise ValueError("Body-only ground truth contains a function-header label")
            all_entries[(identity, entry["path"])] = entry
        if spec["path"] == "final.json":
            if any(Path(e["path"]).parts[0] != "contracts" for e in entries):
                raise ValueError("final.json must use its own contracts/ tree")
            reviews = load(root / "final_reviews.json")["contracts"]
            if set(reviews) != names:
                raise ValueError("final.json differs from its review ledger")
            for entry in entries:
                identity = sample_id(entry)
                rec = reviews[identity]
                if rec["label_sha256"] != label_hash(entry) or rec["source_sha256"] != manifest["cases"][identity]["source_sha256"]:
                    raise ValueError("Final entry has no matching label/source review record")
        counts[spec["path"]] = len(entries)
    return manifest, list(all_entries.values()), counts


def solc_path(version, artifacts=None):
    base = Path(artifacts) if artifacts else Path.home() / ".solc-select" / "artifacts"
    for filename in ["solc-" + version, "solc-" + version + ".exe"]:
        candidate = base / ("solc-" + version) / filename
        if candidate.is_file():
            return candidate
    return None


def compiler_args(settings):
    flags = []
    if settings["optimize"]:
        flags += ["--optimize", "--optimize-runs", str(settings["runs"])]
    if settings["via_ir"]:
        flags += ["--via-ir"]
    if settings["evm"]:
        flags += ["--evm-version", settings["evm"]]
    return flags


def compile_entry(root, entry, metadata, artifacts=None):
    binary = solc_path(entry["pragma"], artifacts)
    result = {"sample_id": sample_id(entry), "name": entry["name"], "path": entry["path"], "version": entry["pragma"],
              "source_sha256": sha((root / entry["path"]).read_bytes()), "solc_ok": 0,
              "solc_binary_sha256": "", "compiler_flags": " ".join(compiler_args(metadata["compiler"])), "error": ""}
    if binary is None:
        result["error"] = "Missing compiler " + entry["pragma"]
        return result
    result["solc_binary_sha256"] = sha(binary.read_bytes())
    try:
        p = subprocess.run([str(binary), *compiler_args(metadata["compiler"]), "--bin", str(root / entry["path"])],
                           capture_output=True, text=True, errors="replace", timeout=120)
        result["solc_ok"] = int(p.returncode == 0)
        if p.returncode:
            result["error"] = (p.stderr or p.stdout)[:6000]
    except (OSError, subprocess.TimeoutExpired) as error:
        result["error"] = str(error)
    return result


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--gt", help="Only validate/compile this ground truth filename")
    ap.add_argument("--compile", action="store_true")
    ap.add_argument("--artifacts", type=Path, help="solc-select artifacts directory; no downloads")
    ap.add_argument("-j", type=int, default=3)
    args = ap.parse_args()
    root = Path(__file__).resolve().parent
    manifest, entries, counts = validate(root, args.gt)
    print(json.dumps({"schema_path_source_hash_checks": "passed", "ground_truth_counts": counts,
                      "inventory_cases": len(manifest["cases"]), "label_scope": manifest["role"]}, ensure_ascii=False))
    if args.compile:
        # Snapshot views have separate source trees, with equal recorded bytes.
        entries = list({sample_id(e): e for e in entries}.values())
        with ThreadPoolExecutor(max_workers=args.j) as pool:
            results = list(pool.map(lambda e: compile_entry(root, e, manifest["cases"][sample_id(e)], args.artifacts), entries))
        if results:
            with (root / "compile_report.csv").open("w", encoding="utf-8", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=list(results[0]), lineterminator="\n")
                writer.writeheader()
                writer.writerows(results)
        success = sum(r["solc_ok"] for r in results)
        print(f"Compiled {success}/{len(results)} distinct source files. Exploit PoCs were not executed.")
        return int(success != len(results))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
