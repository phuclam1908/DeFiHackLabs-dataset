"""Apply reviewed, sample-specific corrections on top of the strict snapshot.

Never relax the global annotation matcher. Historical queries are replayed from
the original response cache; replacement sources and compiler metadata are
content-bound. PoC-supported labels remain a separate export.
"""
from __future__ import annotations

import copy
import gzip
import json
from pathlib import Path
import re
import subprocess

try:
    from . import clean_notion_marked as cleaner, verify_excluded_external as verifier
except ImportError:
    import clean_notion_marked as cleaner
    import verify_excluded_external as verifier

SOURCE_CACHE = "restoration_sources.json.gz"
SOURCE_CACHE_SHA256 = "d583b750f36a00c7a5de122c97f1c8f5aa3265e34ccaa5301e7af01f3ab23f6b"
EXTERNAL_REPORT_SHA256 = "2469eb3646ba00771ba19711d5c50479ffb219ce3a1fb5be809f90c1f547cacf"
POC_GT = "vulnerabilities_poc_supported.json"
COMBINED_GT = "vulnerabilities_verified_combined.json"

# These are reviewed exceptions, not fuzzy matching or edits to Notion/source.
SAVED_RULES = {
    "0x0288fba0bf19072d30490a0f3c81cd9b0634258a": ([1866], "Notion duplicates the external keyword."),
    "0xd2869042e12a3506100af1d192b5b04d65137941": ([1170], "Notion adds a period after the opening brace."),
    "0x4e87880a72f6896e7e0a635a5838ffc89b13bd17": ([1260], "Notion adds a period after the opening brace."),
    "0x92d60629ff5d53a0098b51e9b1d59546d1d8e5b6": ([943], "Notion abbreviates _ethSignedMessageHash as hash."),
    "0xa7b5eabc3ee82c585f5f4ccc26b81c3bd62ff3a9": ([519], "Notion capitalizes stakeDetail; the else branch leaves lastProcessAt unchanged."),
    "0x7100cbca885905f922a19006cf7fd5d0e1bbb26c": ([1869], "Notion abbreviates the Exp struct initializer."),
    "0x8ce2f9286f50fbe2464bfd881fab8effc8dc584f": ([470], "Notion uses the UniswapV2 revert string instead of SwaposV2."),
    "0x7b8b944ab2f24c829504a7a6d70fce5298f2147c": ([7175, 7194, 7217], "Historical proxy and bytecode bind the external TradeLogic library."),
    "0x33e690aea97e4ef25f0d140f1bf044d663091daf": ([3806], "Notion has call.(routerData); historical logic() and delegatecall trace bind this implementation."),
    "0x598c6c1cd9459f882530fc9d7da438cb74c6cb3b": ([1038], "Historical Diamond facetAddress/facets bind flash to the saved Vat facet."),
    "0x58637aaac44e2a2f190d9e1976e236d86d691542": ([2474, 2620], "Export the two unique markers; retain the ambiguous data. fragment as unexported evidence."),
}

# Source-file positions refer to the verified historical bundle, before flatten.
REPLACEMENTS = {
    "SafeMoon": ("Safemoon.sol", [1733]),
    "PancakeBunny": ("contracts/dashboard/calculator/PriceCalculatorBSCV1.sol", [111]),
    "RL Token": ("contracts/demo/RLLpIncentive.sol", [54, 74]),
    "Rari Capital": ("CToken.sol", [812]),
    "GoodDollar": ("project:/contracts/staking/GoodFundManager.sol", [222]),
}


def evidence(root):
    return root / "smartbugs_format" / cleaner.EVIDENCE_DIR


def load_evidence(root):
    ev = evidence(root)
    report_path = ev / "external_verification_20.json"
    if cleaner.sha(report_path.read_bytes()) != EXTERNAL_REPORT_SHA256:
        raise ValueError("Historical verification report changed; reviewed restoration must be rebound")
    report = cleaner.load(report_path)
    verifier.validate_report(root, report, (ev / "EXTERNAL_VERIFICATION_20.md").read_text(encoding="utf-8"))
    raw = (ev / SOURCE_CACHE).read_bytes()
    if cleaner.sha(raw) != SOURCE_CACHE_SHA256:
        raise ValueError("Restoration source cache hash mismatch")
    extra = json.loads(gzip.decompress(raw))
    if extra.get("schema_version") != 1 or len(extra.get("entries", [])) != 3:
        raise ValueError("Invalid restoration source cache")
    for entry in extra["entries"]:
        resp = entry["response"]
        addr = resp["address"].lower()
        if (entry["url"] != f"https://sourcify.dev/server/v2/contract/56/{addr}?fields=all"
                or entry["method"] != "GET" or int(resp["chainId"]) != 56
                or resp["match"] not in {"match", "exact_match"}
                or verifier.canonical_sha256(resp) != entry["response_sha256"]):
            raise ValueError("Restoration source response identity/hash mismatch")
    cache = verifier.load_and_verify_response_cache(ev / verifier.OUT_CACHE_NAME, report["responses_cache_sha256"])
    # The source-only queries reviewed earlier must match the new metadata query.
    for entry in extra["entries"]:
        old = next(c for c in cache if c["url"] == entry["url"].replace("fields=all", "fields=sources"))
        if old["response"]["sources"] != entry["response"]["sources"]:
            raise ValueError("Historical source content differs between source and metadata queries")
    return report, cache, extra["entries"]


def compiler_metadata(version, settings):
    optimizer = settings.get("optimizer", {})
    return {"version": re.sub(r"^v|\+.*$", "", version),
            "optimize": bool(optimizer.get("enabled", False)),
            "runs": int(optimizer.get("runs", 200)),
            "via_ir": bool(settings.get("viaIR", False)), "evm": settings.get("evmVersion")}


def replacement_bundle(root, rec, strict, inputs, cache, extras):
    target = rec["recommended_target_address"].lower()
    if rec["project"] == "Uranium":
        cfg = cleaner.load(root / strict["config_path"])
        if cleaner.sha((root / strict["config_path"]).read_bytes()) != strict["config_sha256"]:
            raise ValueError("Uranium source config hash mismatch")
        files = {Path(cleaner.crawl.safe_rel(k)).as_posix(): v.replace("\r\n", "\n").replace("\r", "\n")
                 for k, v in cleaner.crawl.split_sources(cfg).items()}
        filename = next(k for k in files if k.endswith("/UraniumPair.sol"))
        metadata = {"name": "UraniumPair", "version": cfg["CompilerVersion"],
                    "compiler": cleaner.legacy.compiler_settings(cfg), "cache": strict["config_path"],
                    "response_sha256": strict["config_sha256"], "binding": "exact_runtime_bytecode"}
        lines = [180, 181, 182]
    elif rec["chain"] == "bsc":
        item = next(e for e in extras if e["response"]["address"].lower() == target)
        resp = item["response"]
        files = {k: v["content"].replace("\r\n", "\n").replace("\r", "\n") for k, v in resp["sources"].items()}
        compilation = resp["compilation"]
        filename, lines = REPLACEMENTS[rec["project"]]
        if compilation["fullyQualifiedName"] != filename + ":" + compilation["name"]:
            raise ValueError("Historical compilation target mismatch")
        metadata = {"name": compilation["name"], "version": compilation["compilerVersion"],
                    "compiler": compiler_metadata(compilation["compilerVersion"], compilation["compilerSettings"]),
                    "cache": SOURCE_CACHE, "response_sha256": item["response_sha256"], "url": item["url"]}
    else:
        item = next(c for c in cache if c["url"] == f"https://eth.blockscout.com/api/v2/smart-contracts/{target}")
        resp = item["response"]
        if not resp.get("is_verified"):
            raise ValueError("Historical Blockscout source is not verified")
        files = {resp["file_path"]: resp["source_code"]}
        for src in resp.get("additional_sources", []):
            if src["file_path"] in files:
                raise ValueError("Duplicate source path in historical bundle")
            files[src["file_path"]] = src["source_code"]
        files = {k: v.replace("\r\n", "\n").replace("\r", "\n") for k, v in files.items()}
        filename, lines = REPLACEMENTS[rec["project"]]
        metadata = {"name": resp["name"], "version": resp["compiler_version"],
                    "compiler": compiler_metadata(resp["compiler_version"], resp["compiler_settings"]),
                    "cache": verifier.OUT_CACHE_NAME, "response_sha256": item["response_sha256"], "url": item["url"]}
    roots = [k for k, content in files.items() if re.search(rf"\bcontract\s+{re.escape(metadata['name'])}\b", content)]
    if len(roots) != 1:
        raise ValueError("Historical source target is not unique")
    selected = cleaner.legacy.closure(files, roots)
    if filename not in selected:
        raise ValueError("Annotated source is outside the historical target closure")
    text, offsets = cleaner.legacy.flatten(selected)
    return selected, offsets, text, metadata, filename, lines


def replacement_path(strict, target):
    return (Path(strict["original_path"]).parent / f"{strict['chain']}_{target}.sol").as_posix()


def raw_paths(chain, target, files):
    return {filename: f"smartbugs_format/{cleaner.EVIDENCE_DIR}/restored_sources/{chain}_{target}/{i:03}.sol"
            for i, filename in enumerate(sorted(files))}


def materialize(root, inputs, strict_reports):
    """Write new historical source files only; leave every existing source intact."""
    report, cache, extras = load_evidence(root)
    strict_by_name = {r["name"]: r for r in strict_reports}
    for rec in report["records"]:
        if rec["verdict"] != "wrong_contract_or_impl_saved":
            continue
        strict = strict_by_name[rec["name"]]
        files, _, text, _, _, _ = replacement_bundle(root, rec, strict, inputs, cache, extras)
        target = rec["recommended_target_address"].lower()
        outputs = {root / "smartbugs_format" / replacement_path(strict, target): text}
        outputs.update({root / path: files[filename] for filename, path in raw_paths(rec["chain"], target, files).items()})
        for path, content in outputs.items():
            if not path.resolve().is_relative_to((root / "smartbugs_format").resolve()):
                raise ValueError("Historical source path escapes dataset")
            if path.exists() and path.read_text(encoding="utf-8") != content:
                raise ValueError("Refusing to overwrite changed historical source: " + str(path))
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")


def mapped_marker(point, files, offsets, text, filename, raw_line, raw_path, reason):
    content = files[filename]
    tokens, _, functions = cleaner.scopes(content)
    name = point["function"]
    scopes = [fn for fn in functions if fn["name"] == name and tokens[fn["start"]][1] <= raw_line <= tokens[fn["end"]][1]]
    if len(scopes) != 1:
        raise ValueError(f"Restored line is outside the annotated function: {filename}:{raw_line} {name}")
    fn = scopes[0]
    owner = fn["owner"]
    flat_line = offsets[filename] + raw_line
    result = copy.deepcopy(point)
    result.update({"match_status": "reviewed_external_correction", "mapping_reason": reason,
                   "matches": [{"source_file": filename, "source_line": raw_line, "source_end_line": raw_line,
                                "function": name, "function_line": fn["line"],
                                "owner": owner["name"], "owner_kind": owner["kind"]}],
                   "flatten_line": flat_line, "source_code": content.splitlines()[raw_line - 1],
                   "flatten_code": text.splitlines()[flat_line - 1], "source_sha256": cleaner.sha(content.encode()),
                   "raw_source_path": raw_path})
    result.pop("matches_outside_deployed_contract", None)
    return result


def entry_from_report(report):
    return {"name": report["name"], "path": report.get("path", report["original_path"]),
            "pragma": re.sub(r"^v|\+.*$", "", report["compiler_version"]), "source": report["source"],
            "vulnerabilities": [{"lines": report["clean_lines"], "category": cat} for cat in report["original_categories"]]}


def apply(root, inputs, strict_entries, strict_reports):
    external, cache, extras = load_evidence(root)
    initial = cleaner.load(evidence(root) / verifier.INITIAL_EXCLUDED_NAME)
    if initial != [r for r in strict_reports if r["status"] != "accepted"]:
        raise ValueError("Strict baseline no longer matches the reviewed initial 20 candidates")
    baseline = cleaner.load(evidence(root) / "strict_baseline_52.json")
    if strict_entries != baseline:
        raise ValueError("The 52 accepted baseline entries changed")
    records = {r["name"]: r for r in external["records"]}
    originals = {e["name"]: e for e in inputs["original_entries"]}
    reports = copy.deepcopy(strict_reports)
    for report in reports:
        if report["status"] == "accepted":
            continue
        rec = records[report["name"]]
        verdict = rec["verdict"]
        if verdict == "confirmed_fixed_not_vulnerable":
            report["disposition"] = "excluded_fixed_version"
            continue
        if verdict == "verified_vulnerable_no_notion_inline_marker":
            # Explicitly NOT a Notion annotation. No original comment is promoted.
            report.update({"status": "poc_supported", "evidence_origin": "poc_supported_statement",
                           "source": f"https://{cleaner.DOMAINS[report['chain']]}/address/{report['source_address']}#code",
                           "clean_lines": rec["verified_flatten_lines"],
                           "external_verification": rec["name"], "poc_replayed": False})
            report["poc_supported_entry"] = entry_from_report(report)
            report["poc_statement_checks"] = rec["local_flatten_checks"]
            continue
        report["strict_issues"] = report["issues"]
        report["strict_markers"] = copy.deepcopy(report["markers"])
        report["original_name"] = report["name"]
        report["issues"] = []
        report["external_verification"] = rec["name"]
        report["historical_block"] = rec["evidence_scope"]["historical_block"]
        report["evidence_origin"] = "notion_with_external_correction"
        report["poc_replayed"] = False
        if verdict == "wrong_contract_or_impl_saved":
            files, offsets, text, metadata, filename, lines = replacement_bundle(root, rec, report, inputs, cache, extras)
            target = rec["recommended_target_address"].lower()
            paths = raw_paths(report["chain"], target, files)
            for raw_file, path in paths.items():
                if (root / path).read_text(encoding="utf-8") != files[raw_file]:
                    raise ValueError("Historical raw source differs from response cache")
            for key in ("source_address", "source_contract_name", "compiler_version", "compiler", "config_path", "config_sha256", "etherscan_cache_sha256"):
                report["original_" + key] = report[key]
            # The original Etherscan config describes the former target/version.
            # Replacement source/compiler provenance is in replacement_metadata.
            for key in ("config_path", "config_sha256", "etherscan_cache_sha256"):
                report.pop(key)
            report.update({"name": f"{report['chain']}_{target}.sol", "path": replacement_path(report, target),
                           "source_address": target, "source_contract_name": metadata["name"],
                           "compiler_version": metadata["version"], "compiler": metadata["compiler"],
                           "replacement_metadata": metadata, "raw_source_paths": paths,
                           "flatten_sha256": cleaner.sha(text.encode())})
            reason = "Correct historical target/source; " + rec["summary"]
            if report["project"] == "PancakeBunny":
                reason += " Notion annotates the older balanceOf formula; map its LP valuation to historical PriceCalculatorBSCV1.valueOfAsset reserve0 formula. This is a reviewed semantic mapping, not an exact-token match."
            locations = [(filename, line) for line in lines]
            if len(locations) != len(report["markers"]):
                raise ValueError("Replacement marker count mismatch")
        else:
            original = originals[report["name"]]
            row = next(r for r in inputs["summary_rows"] if r["chain"] == report["chain"] and r["address"].lower() == report["address"].lower())
            files, offsets, text, impl, _, _ = cleaner.file_set(root, row, original)
            paths = {f: (Path(row["folder"]) / ("implementation" if impl else "") / f).as_posix() for f in files}
            lines, reason = SAVED_RULES[report["address"].lower()]
            if lines != rec["verified_flatten_lines"]:
                raise ValueError("Reviewed restoration lines differ from verified evidence")
            if report["project"] == "MixedSwapRouter":
                report["unexported_markers"] = [report["markers"][1]]
                report["markers"] = [report["markers"][0], report["markers"][2]]
            locations = []
            for line in lines:
                matches = [(f, line - off) for f, off in offsets.items() if 1 <= line - off <= len(files[f].splitlines())]
                if len(matches) != 1:
                    raise ValueError("Restoration flatten/source line mapping is ambiguous")
                locations.append(matches[0])
        report["markers"] = [mapped_marker(point, files, offsets, text, f, line, paths[f], reason)
                             for point, (f, line) in zip(report["markers"], locations, strict=True)]
        report.update({"status": "accepted", "source": f"https://{cleaner.DOMAINS[report['chain']]}/address/{report['source_address']}#code",
                       "clean_lines": sorted({m["flatten_line"] for m in report["markers"]})})
        path = root / "smartbugs_format" / report.get("path", report["original_path"])
        if path.read_text(encoding="utf-8") != text:
            raise ValueError("Historical flattened source differs from cached source bundle")
    entries = [entry_from_report(r) for r in reports if r["status"] == "accepted"]
    return entries, reports


def validate(root, entries, reports):
    # Rebuild from immutable evidence, including every query and actual source.
    inputs = cleaner.load(evidence(root) / "inputs.json")
    strict_entries, strict_reports = cleaner.build_strict(root, inputs)
    expected_entries, expected_reports = apply(root, inputs, strict_entries, strict_reports)
    if entries != expected_entries or reports != expected_reports:
        raise ValueError("Restored export/provenance differs from reviewed evidence")
    cleaner.validate_entries(root, entries, reports)


def supplementary(reports):
    return [r["poc_supported_entry"] for r in reports if r["status"] == "poc_supported"]


def verify_uranium_runtime(root, solc_binary):
    """Compile the original factory bundle and require an exact Pair runtime match."""
    external, cache, _ = load_evidence(root)
    record = next(r for r in external["records"] if r["project"] == "Uranium")
    initial = cleaner.load(evidence(root) / verifier.INITIAL_EXCLUDED_NAME)
    strict = next(r for r in initial if r["name"] == record["name"])
    config_path = root / strict["config_path"]
    if cleaner.sha(config_path.read_bytes()) != strict["config_sha256"]:
        raise ValueError("Uranium config changed")
    cfg = cleaner.load(config_path)
    src = cfg["SourceCode"]
    if not src.startswith("{{"):
        raise ValueError("Missing original Uranium compilation input")
    compilation = json.loads(src[1:-1])
    settings = copy.deepcopy(compilation["settings"])
    settings["outputSelection"] = {"*": {"*": ["evm.deployedBytecode.object"]}}
    compilation["settings"] = settings
    process = subprocess.run([solc_binary, "--standard-json"], input=json.dumps(compilation),
                             capture_output=True, text=True, timeout=60, check=True)
    output = json.loads(process.stdout)
    errors = [e for e in output.get("errors", []) if e["severity"] == "error"]
    if errors:
        raise ValueError("Uranium standard-json compilation failed: " + str(errors))
    artifacts = [(f, cs["UraniumPair"]["evm"]["deployedBytecode"]["object"])
                 for f, cs in output["contracts"].items() if "UraniumPair" in cs]
    if len(artifacts) != 1:
        raise ValueError("Missing unique compiled UraniumPair runtime")
    target = record["recommended_target_address"].lower()
    request = {"jsonrpc": "2.0", "method": "eth_getCode", "params": [target, hex(6920000)], "id": 1}
    responses = [c for c in cache if c["sample"] == record["name"] and c["request"] == request]
    if len(responses) != 1:
        raise ValueError("Missing exact historical Pair bytecode query")
    runtime = responses[0]["response"]["result"][2:]
    filename, bytecode = artifacts[0]
    if bytecode.lower() != runtime.lower():
        raise ValueError("Compiled UraniumPair runtime does not match the historical Pair")
    return {"target": target, "block": 6920000, "contract": "UraniumPair", "compiler": "0.5.16",
            "source_file": filename, "source_config_sha256": strict["config_sha256"],
            "solc_binary_sha256": cleaner.sha(Path(solc_binary).read_bytes()),
            "compiled_runtime_sha256": cleaner.sha(bytes.fromhex(bytecode)),
            "onchain_runtime_sha256": cleaner.sha(bytes.fromhex(runtime)), "exact_match": True}


def restoration_manifest(reports):
    poc = supplementary(reports)
    combined = [entry_from_report(r) for r in reports if r["status"] == "accepted" or r["status"] == "poc_supported"]
    return {
        "schema_version": 1, "external_report_sha256": EXTERNAL_REPORT_SHA256,
        "source_cache_sha256": SOURCE_CACHE_SHA256, "strict_baseline_contracts": 52,
        "notion_contracts": sum(r["status"] == "accepted" for r in reports), "poc_supported_contracts": len(poc), "combined_contracts": len(combined),
        "poc_replayed": False,
        "corrections": [{k: r[k] for k in ("original_name", "name", "project", "source_address", "source", "clean_lines", "historical_block", "strict_issues")}
                        for r in reports if "original_name" in r],
        "poc_supported": [{k: r[k] for k in ("name", "project", "evidence_origin", "poc", "source", "clean_lines", "poc_statement_checks")}
                          for r in reports if r["status"] == "poc_supported"],
        "excluded_fixed": [r["name"] for r in reports if r.get("disposition") == "excluded_fixed_version"]}


def export_supplements(root, reports):
    sb = root / "smartbugs_format"
    poc = supplementary(reports)
    combined = [entry_from_report(r) for r in reports if r["status"] in {"accepted", "poc_supported"}]
    for filename, entries in [(POC_GT, poc), (COMBINED_GT, combined)]:
        cleaner.dump(sb / filename, entries)
        cleaner.dump(root / filename, [{**e, "path": "smartbugs_format/" + e["path"]} for e in entries])
    cleaner.dump(evidence(root) / "restoration.json", restoration_manifest(reports))
    (evidence(root) / "RESTORATION.md").write_text(render_restoration(reports), encoding="utf-8")


def render_restoration(reports):
    lines = ["# Bản sửa toàn bộ 20 mẫu đã xác minh", "",
             "Theo chỉ đạo founder ngày 2026-12-04: khôi phục/sửa toàn bộ trường hợp có bằng chứng, giữ riêng nguồn nhãn.", "",
             "- Bộ Notion: **69 contract / 91 vị trí / 71 nhóm category** (52 mẫu strict giữ nguyên, 11 sửa mapping, 6 thay target/source lịch sử).",
             "- Bộ PoC bổ sung: **2 contract / 2 vị trí / 2 nhóm category**; không có inline marker Notion.",
             "- Bộ gộp: **71 contract / 93 vị trí / 73 nhóm category**. GYM `0xb131…` đã vá bị loại khỏi ba bộ xuất mới nêu trên; hai bộ legacy được giữ nguyên để đối chiếu.",
             "- Chưa chạy replay exploit PoC. Category kế thừa từ đầu vào, không phân loại lại.", "",
             "## 17 bản sửa trong bộ Notion", "",
             "| Project | Địa chỉ ban đầu | Địa chỉ source đúng | Compiler | Block bằng chứng | Dòng flatten mới |",
             "|---|---|---|---|---:|---|"]
    for r in reports:
        if "original_name" in r:
            lines.append(f"| {r['project']} | `{r['address']}` | [{r['source_address']}]({r['source']}) | `{r['compiler']['version']}` | {r['historical_block']} | {', '.join(map(str, r['clean_lines']))} |")
    lines += ["", "Chi tiết annotation gốc, câu lệnh được chọn, lý do sửa, file nguồn và hash ở `provenance.json`; chỉ mục sửa ở `restoration.json`.", "",
              "PancakeBunny là mapping ngữ nghĩa được review: Notion đánh dấu công thức `balanceOf` của bundle cũ; source lịch sử `PriceCalculatorBSCV1.valueOfAsset` dùng công thức `reserve0`. Không trình bày mapping này như so khớp token nguyên văn.", "",
              "MixedSwapRouter chỉ giữ hai marker duy nhất (2474, 2620); fragment `data.` khớp 8 chỗ được giữ ở `unexported_markers`, không tự chọn một dòng.", "",
              "## Bằng chứng và khả năng tái lập", "",
              "58 cặp request/response gốc và `external_verification_20.json` được giữ nguyên; verifier replay trên `excluded_initial_20.json`. `excluded.json` hiện chỉ chứa 3 mẫu ngoài bộ Notion.", "",
              "Source/compiler SafeMoon, PancakeBunny và RL Token bổ sung từ ba truy vấn Sourcify `fields=all`, lưu trong `restoration_sources.json.gz` và khóa hash. Nội dung source phải trùng cache `fields=sources` đã review trước đó. Rari Capital và GoodDollar lấy source/compiler từ phản hồi Blockscout gốc.", "",
              "UraniumPair lấy đúng dependency closure từ bundle factory gốc. Lệnh compile đồng thời build lại standard JSON bằng solc 0.5.16 và yêu cầu runtime bytecode khớp toàn bộ với Pair `0x9b9bad4c6513e0ff3fb77c739359d59601c7caff` tại block 6920000; kết quả ở `uranium_pair_binding.json`.", "",
              "Source cũ, config cũ, hai bộ legacy và `original.json` được giữ nguyên. Sáu target sửa có file flatten mới, tên file chứa đúng địa chỉ source; raw source thêm trong `restored_sources/`.", "",
              "```sh", "python3 _tools/clean_notion_marked.py --check",
              "python3 _tools/verify_excluded_external.py --check", "python3 -m unittest discover -s tests -v",
              "python3 _tools/check_notion_compile.py -j 3", "```", ""]
    return "\n".join(lines)


def check_supplements(root, reports):
    sb = root / "smartbugs_format"
    combined = [entry_from_report(r) for r in reports if r["status"] in {"accepted", "poc_supported"}]
    if cleaner.load(evidence(root) / "restoration.json") != restoration_manifest(reports):
        raise ValueError("Restoration manifest differs from reviewed evidence")
    if (evidence(root) / "RESTORATION.md").read_text(encoding="utf-8") != render_restoration(reports):
        raise ValueError("Restoration Markdown differs from reviewed evidence")
    for filename, expected in [(POC_GT, supplementary(reports)), (COMBINED_GT, combined)]:
        if cleaner.load(sb / filename) != expected:
            raise ValueError("Supplementary export differs from evidence: " + filename)
        if cleaner.load(root / filename) != [{**e, "path": "smartbugs_format/" + e["path"]} for e in expected]:
            raise ValueError("Supplementary root alias differs: " + filename)
        cleaner.validate_entries(root, expected, reports, allow_poc=True)
