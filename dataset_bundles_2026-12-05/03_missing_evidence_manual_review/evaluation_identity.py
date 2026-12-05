"""Keep original source names while matching evaluation records by chain/address.

Prediction JSON must contain one contract per file. Files can be stored beneath
<chain>/<address>/, carry input_path/contract_path (or chain and address), or be
listed in evaluation_manifest.json: {"results": {"relative/result.json": "GT path"}}.
An ambiguous basename is an error, never a last-write-wins match.
"""
from collections import defaultdict
import json
from pathlib import Path
import re
import shutil
import tempfile

CHAINS = r"eth|bsc|poly|arb|avax|gnosis|base|opt|linea"
PATH_ID = re.compile(r"(?:^|/)(" + CHAINS + r")/(0x[0-9a-f]{40})(?:/|$)", re.I)
LEGACY_ID = re.compile(r"(?:^|/)(" + CHAINS + r")[_@](0x[0-9a-f]{40})(?=[./_]|$)", re.I)
IDENTITY_FIELDS = ("input_path", "contract_path", "source_path", "file_path", "filename", "file", "path", "name", "sample_id")


def explicit_id(value):
    text = str(value).replace("\\", "/")
    hits = {(m[0].lower() + "_" + m[1].lower()) for pattern in (PATH_ID, LEGACY_ID)
            for m in pattern.findall(text)}
    if len(hits) > 1:
        raise ValueError("Conflicting chain/address identities: " + text)
    return next(iter(hits), None)


def basename(value):
    name = Path(str(value).replace("\\", "/")).name.casefold()
    for suffix in (".json", ".sol"):
        if name.endswith(suffix):
            name = name[:-len(suffix)]
    return name


class Catalog:
    def __init__(self, entries):
        self.entries, self.aliases = {}, defaultdict(set)
        for entry in entries:
            identity = explicit_id(entry.get("path", "")) or explicit_id(entry.get("name", ""))
            if not identity:
                # Old non-address corpora still work, but duplicate basenames fail.
                identity = basename(entry.get("path") or entry["name"])
            if identity in self.entries:
                raise ValueError("Duplicate GT identity: " + identity)
            self.entries[identity] = entry
            for value in (entry.get("name"), entry.get("path"), identity):
                if value:
                    self.aliases[basename(value)].add(identity)

    def resolve(self, values):
        identities = {identity for value in values if value and (identity := explicit_id(value))}
        if len(identities) > 1:
            raise ValueError("Conflicting prediction identities: " + repr(sorted(identities)))
        if identities:
            return next(iter(identities))
        matches = set().union(*(self.aliases.get(basename(v), set()) for v in values if v))
        if len(matches) != 1:
            raise ValueError("Ambiguous or unknown prediction identity; include chain/address or evaluation_manifest.json: " + repr(values))
        return next(iter(matches))


def payload_identities(data):
    if isinstance(data, list):
        if len(data) != 1 or not isinstance(data[0], dict):
            raise ValueError("Evaluation requires one contract per result file, not a multi-record JSON array")
        data = data[0]
    if not isinstance(data, dict):
        raise ValueError("Result JSON must describe one contract")
    # A dictionary of contract records can collapse inside an external loader too.
    if any(explicit_id(k) or str(k).lower().endswith(".sol") for k in data):
        raise ValueError("Split a dictionary of contract records into one file per contract")
    values = []
    for block in (data, data.get("metadata", {}), data.get("input", {})):
        if not isinstance(block, dict):
            continue
        if block.get("chain") and block.get("address"):
            identity = explicit_id(str(block["chain"]) + "/" + str(block["address"]))
            if not identity:
                raise ValueError("Invalid prediction chain/address")
            values.append(identity)
        values.extend(block[k] for k in IDENTITY_FIELDS if isinstance(block.get(k), str))
    for key in ("results", "contracts"):
        if isinstance(data.get(key), (dict, list)) and len(data[key]) > 1:
            raise ValueError("Split multi-contract results before evaluation: " + key)
    return values


def load_model_results(loader, directory, catalog, *args, **kwargs):
    """Decode files separately so a basename-keyed external loader cannot lose cases.

    Keep each file's relative directory/name for the external loader's run filters.
    Refuse multiple selected result files for the same case rather than guessing
    which run is intended. A manifest also permits selecting a subset of files.
    """
    root = Path(directory).resolve()
    manifest_path = root / "evaluation_manifest.json"
    mapping = json.loads(manifest_path.read_text(encoding="utf-8"))["results"] if manifest_path.exists() else None
    if mapping is not None and not isinstance(mapping, dict):
        raise ValueError("evaluation_manifest.json results must map relative filenames to GT paths/IDs")
    files = [(root / name, identity) for name, identity in mapping.items()] if mapping is not None else [(path, None) for path in sorted(root.rglob("*.json"))]
    results = {}
    with tempfile.TemporaryDirectory(prefix="defi-evaluation-") as temporary:
        stage = Path(temporary)
        for path, hint in files:
            if path == manifest_path:
                continue
            resolved = path.resolve()
            if not resolved.is_relative_to(root) or not resolved.is_file():
                raise ValueError("Prediction file must be inside its result directory: " + str(path))
            relative = resolved.relative_to(root)
            target = stage / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, target)
            decoded = loader(str(stage), *args, **kwargs)
            target.unlink()
            if not decoded:
                continue  # External loader rejected this file/run.
            if len(decoded) != 1:
                raise ValueError("One contract per result file required: " + str(relative))
            values = payload_identities(json.loads(path.read_text(encoding="utf-8-sig")))
            values += [relative.as_posix()]
            if mapping is not None:
                values.append(hint)
            identity = catalog.resolve(values)
            if identity in results:
                raise ValueError("Multiple selected prediction files for " + identity + "; select one run or use evaluation_manifest.json")
            results[identity] = next(iter(decoded.values()))
    return results
