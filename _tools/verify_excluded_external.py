#!/usr/bin/env python3
"""Verify the 20 excluded Notion-marked candidates against DeFiHackLabs PoCs, archive/public RPCs, Sourcify v2, and Blockscout."""

from __future__ import annotations

import argparse
import copy
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
import re
import time
from typing import Callable
import urllib.error
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE_DIR = ROOT / "smartbugs_format" / "notion_marked_evidence"
# Immutable input to the historical investigation. The current excluded.json
# shrinks as reviewed corrections are published and must not invalidate replay.
INITIAL_EXCLUDED_NAME = "excluded_initial_20.json"
EXCLUDED_PATH = EVIDENCE_DIR / INITIAL_EXCLUDED_NAME
INPUTS_PATH = EVIDENCE_DIR / "inputs.json"
OUT_JSON_PATH = EVIDENCE_DIR / "external_verification_20.json"
OUT_CACHE_NAME = "external_verification_20_responses.json.gz"
OUT_CACHE_PATH = EVIDENCE_DIR / OUT_CACHE_NAME
OUT_MD_PATH = EVIDENCE_DIR / "EXTERNAL_VERIFICATION_20.md"

EIP1967_IMPL_SLOT = "0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc"
UPGRADED_TOPIC0 = "0xbc7cd75a20ee27fd9adebab32041f755214dbc6bffa90cc0225b39da2e5c2d3b"

RPCS = {
    "eth": "https://ethereum-rpc.publicnode.com",
    "bsc": "https://bsc-rpc.publicnode.com",
    "arb": "https://arbitrum-one-rpc.publicnode.com",
    "opt": "https://optimism-rpc.publicnode.com",
}
ARCHIVE_RPCS = {
    "eth": ["https://eth.drpc.org"],
    "bsc": ["https://bsc-mainnet.public.blastapi.io"],
    "arb": ["https://arb-pokt.nodies.app"],
    "opt": ["https://mainnet.optimism.io", "https://optimism.drpc.org"],
}
CHAIN_IDS = {"eth": 1, "bsc": 56, "arb": 42161, "opt": 10}
BLOCKSCOUT_BASES = {
    "eth": "https://eth.blockscout.com/api/v2",
    "arb": "https://arbitrum.blockscout.com/api/v2",
    "opt": "https://optimism.blockscout.com/api/v2",
}

HEADERS = {"User-Agent": "curl/8.0"}

VERDICT_LABELS = {
    "verified_on_saved_source_with_line": "Xác minh đúng lỗi trên file .sol đang lưu (có số dòng chính xác)",
    "verified_vulnerable_no_notion_inline_marker": "Xác minh lỗi có thật qua PoC, nhưng Notion không gắn marker vào dòng trong thân hàm",
    "wrong_contract_or_impl_saved": "Lỗi có thật nhưng repo lưu sai contract / sai phiên bản implementation",
    "confirmed_fixed_not_vulnerable": "Xác nhận là bản đã vá lỗi (không vulnerable)",
    "unresolved_verification_failed": "Chưa xác minh được (lỗi API/RPC hoặc bằng chứng bắt buộc không khớp)",
}

SAMPLE_LINE_SPECS: dict[str, list[tuple[int, str]]] = {
    "bsc_0x0288fba0bf19072d30490a0f3c81cd9b0634258a.sol": [(1866, ") external  {")],
    "bsc_0xb131c1cc89d209fb5c7250f68d31eff0fb5640d3.sol": [(1925, ") external onlyBank {")],
    "eth_0xd2869042e12a3506100af1d192b5b04d65137941.sol": [(1170, "function migrateStake(address oldStaking, uint256 amount) external {")],
    "bsc_0x4e87880a72f6896e7e0a635a5838ffc89b13bd17.sol": [(1260, "function swapAndLiquifyStepv1() public {")],
    "bsc_0x42981d0bfbaf196529376ee702f2a9eb9092fcb5.sol": [(1763, "function burn(uint256 amount) public whenNotPaused onlyWhitelistMint {")],
    "bsc_0x92d60629ff5d53a0098b51e9b1d59546d1d8e5b6.sol": [
        (936, "function recoverSigner(bytes32 _ethSignedMessageHash, bytes memory _signature)"),
        (943, "return ecrecover(_ethSignedMessageHash, v, r, s);"),
    ],
    "bsc_0x6f50cffecd4e00ecf7e442774c08c089450b62ca.sol": [
        (3656, "function triggerAutoBurn() external {"),
        (3657, "_autoBurn(true);"),
    ],
    "bsc_0xa943ea143cd7e79806d670f4a7cf08f8922a454f.sol": [
        (471, "uint balance0Adjusted = balance0.mul(10000).sub(amount0In.mul(16));"),
        (472, "uint balance1Adjusted = balance1.mul(10000).sub(amount1In.mul(16));"),
        (473, "require(balance0Adjusted.mul(balance1Adjusted) >= uint(_reserve0).mul(_reserve1).mul(1000**2), 'UraniumSwap: K');"),
    ],
    "bsc_0x819eea71d3f93bb604816f1797d4828c90219b5d.sol": [
        (1614, "valueInBNB = amount.mul(IBEP20(WBNB).balanceOf(address(asset))).mul(2).div(IPancakePair(asset).totalSupply());"),
        (2172, "PriceCalculatorBSC public constant priceCalculator = PriceCalculatorBSC(0x542c06a5dc3f27e0fbDc9FB7BC6748f26d54dDb0);"),
    ],
    "bsc_0x4bbfae575dd47bcfd5770ab4bc54eb83db088888.sol": [
        (1112, "uint256 rewards = getUserUnclaimedRewards(user);"),
        (1132, "return userUnclaimedRewards[user] + (newIndex - userIndex) * lpToken.balanceOf(user) / PRECISION;"),
    ],
    "bsc_0xa7b5eabc3ee82c585f5f4ccc26b81c3bd62ff3a9.sol": [
        (513, "stakeDetail.principal = stakeDetail.principal.add(_stakeAmount);"),
        (517, "stakeDetail.lastProcessAt = block.timestamp;"),
        (519, "stakeDetail.principal = stakeDetail.principal.add(_stakeAmount);"),
    ],
    "opt_0x7100cbca885905f922a19006cf7fd5d0e1bbb26c.sol": [
        (1869, "(vars.mathErr, vars.redeemTokens) = divScalarByExpTruncate(redeemAmountIn, Exp({mantissa: vars.exchangeRateMantissa}));"),
    ],
    "eth_0x8ce2f9286f50fbe2464bfd881fab8effc8dc584f.sol": [
        (470, "require(balance0Adjusted.mul(balance1Adjusted) >= uint(_reserve0).mul(_reserve1).mul(1000**2), 'SwaposV2: K');"),
    ],
    "bsc_0xc748673057861a797275cd8a068abb95a902e8de.sol": [
        (1061, "swapTokensForEth(half); // <- this breaks the ETH -> HATE swap when swap+liquify is triggered"),
    ],
    "eth_0xe16db319d9da7ce40b666dd2e365a4b8b3c18217.sol": [
        (2335, "doTransferOut(borrower, borrowAmount);"),
    ],
    "eth_0x0c6c80d2061afa35e160f3799411d83bdeea0a5a.sol": [
        (8754, "address[] calldata _stakingContracts,"),
        (8756, ") external nonReentrant {"),
    ],
    "arb_0x7b8b944ab2f24c829504a7a6d70fce5298f2147c.sol": [
        (7175, ") external returns (IPredyPool.TradeResult memory tradeResult) {"),
        (7194, "callTradeAfterCallback(globalData, tradeParams, tradeResult);"),
        (7217, "IHooks(msg.sender).predyTradeAfterCallback(tradeParams, tradeResult);"),
    ],
    "eth_0x33e690aea97e4ef25f0d140f1bf044d663091daf.sol": [
        (3806, "(bool s, ) = rr.router.call(rr.routerData);"),
    ],
    "arb_0x598c6c1cd9459f882530fc9d7da438cb74c6cb3b.sol": [
        (1038, "(ok, result) = code.call(data);"),
    ],
    "arb_0x58637aaac44e2a2f190d9e1976e236d86d691542.sol": [
        (2474, "bytes calldata data"),
        (2487, 'require(msg.sender == data.pool, "Invalid caller");'),
        (2620, "(int256 amount0Delta, int256 amount1Delta) = IUniswap(data.pool).swap("),
    ],
}


def sha256_bytes(data: bytes) -> str:
    """Return hex SHA-256 digest of raw bytes."""
    return hashlib.sha256(data).hexdigest()


def canonical_sha256(obj: object) -> str:
    """Return SHA-256 digest of canonical JSON serialization."""
    raw = json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return sha256_bytes(raw)


def request_sha256(url: str, method: str, request_body: dict | None) -> str:
    """Return SHA-256 digest binding endpoint URL, HTTP method, and request payload."""
    return canonical_sha256({"url": url, "method": method, "request": request_body})


def http_json(url: str, data: dict | None = None, retries: int = 2, timeout: int = 15) -> dict | list:
    """Perform an HTTP GET or POST JSON request with retries and structured error metadata."""
    payload = json.dumps(data).encode("utf-8") if data is not None else None
    headers = dict(HEADERS)
    if payload is not None:
        headers["Content-Type"] = "application/json"
    last_err = ""
    last_status: int | None = None
    for attempt in range(retries + 1):
        if "blastapi.io" in url:
            time.sleep(0.35)
        req = urllib.request.Request(url, data=payload, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            last_status = exc.code
            last_err = f"HTTP {exc.code}: {exc.reason}"
            if exc.code in (400, 403, 404):
                return {"_error": last_err, "_status": last_status}
        except Exception as exc:  # noqa: BLE001
            last_status = None
            last_err = str(exc)
        if attempt < retries:
            time.sleep(1.2 * (attempt + 1))
    return {"_error": last_err, "_status": last_status}


def extract_rpc_block_tag(method: str, params: list) -> str:
    """Extract the block tag or query mode from JSON-RPC params."""
    if method in ("eth_call", "eth_getCode") and len(params) >= 2:
        return str(params[1])
    if method == "eth_getStorageAt" and len(params) >= 3:
        return str(params[2])
    if method == "eth_getTransactionReceipt":
        return "receipt"
    return "unknown"


def record_rpc_call(
    queries: list[dict],
    label: str,
    chain: str,
    method: str,
    params: list,
    *,
    archive: bool = False,
    allow_null_result: bool = False,
    raw_collector: list[dict] | None = None,
    sample_name: str = "",
    transport: Callable[[str, dict | None], dict | list] | None = None,
) -> tuple[dict, bool]:
    """Execute a JSON-RPC call, record full provenance, and return (response_dict, ok)."""
    urls = ARCHIVE_RPCS[chain] if archive else [RPCS[chain]]
    payload = {"jsonrpc": "2.0", "method": method, "params": params, "id": 1}
    block_tag = extract_rpc_block_tag(method, params)
    fetch = transport if transport is not None else http_json

    final_resp: dict = {"_error": "No RPC endpoint configured", "_status": None}
    final_url = urls[-1]
    final_ok = False
    final_status: int | None = None
    final_err: str | None = None

    for url in urls:
        raw_resp = fetch(url, payload)
        final_url = url
        if not isinstance(raw_resp, dict):
            final_resp = {"_error": f"Unexpected RPC response type: {type(raw_resp).__name__}", "_status": None}
            final_status = None
            final_err = final_resp["_error"]
            continue

        final_resp = raw_resp
        if raw_resp.get("_error"):
            final_status = raw_resp.get("_status")
            final_err = str(raw_resp["_error"])
            continue
        if raw_resp.get("error") is not None:
            err_obj = raw_resp["error"]
            final_status = 200
            if isinstance(err_obj, dict):
                final_err = f"JSON-RPC {err_obj.get('code')}: {err_obj.get('message')}"
            else:
                final_err = f"JSON-RPC error: {err_obj}"
            continue
        if "result" not in raw_resp:
            final_status = 200
            final_err = "JSON-RPC response missing 'result'"
            continue
        if raw_resp["result"] is None and not allow_null_result:
            final_status = 200
            final_err = "JSON-RPC returned null result"
            continue

        final_ok = True
        final_status = 200
        final_err = None
        break

    req_sha = request_sha256(final_url, "POST", payload)
    resp_sha = canonical_sha256(final_resp) if final_ok else None
    queries.append({
        "label": label,
        "kind": "rpc",
        "chain": chain,
        "url": final_url,
        "method": "POST",
        "rpc_method": method,
        "params": params,
        "block_tag": block_tag,
        "ok": final_ok,
        "status_code": final_status,
        "error": final_err,
        "request_sha256": req_sha,
        "response_sha256": resp_sha,
    })
    if raw_collector is not None and final_ok:
        raw_collector.append({
            "sample": sample_name,
            "label": label,
            "kind": "rpc",
            "chain": chain,
            "url": final_url,
            "method": "POST",
            "request": copy.deepcopy(payload),
            "response": copy.deepcopy(final_resp),
            "request_sha256": req_sha,
            "response_sha256": resp_sha,
        })
    return final_resp, final_ok


def record_http_get(
    queries: list[dict],
    label: str,
    kind: str,
    chain: str,
    url: str,
    *,
    expect_list: bool = False,
    raw_collector: list[dict] | None = None,
    sample_name: str = "",
    transport: Callable[[str, dict | None], dict | list] | None = None,
) -> tuple[dict | list, bool]:
    """Execute an HTTP GET JSON call, record provenance, and return (response, ok)."""
    fetch = transport if transport is not None else http_json
    raw_resp = fetch(url, None) if transport is not None else http_json(url)
    ok = False
    status_code: int | None = None
    error: str | None = None

    if expect_list:
        if isinstance(raw_resp, list):
            ok = True
            status_code = 200
        elif isinstance(raw_resp, dict) and raw_resp.get("_error"):
            status_code = raw_resp.get("_status")
            error = str(raw_resp["_error"])
        else:
            status_code = 200
            error = f"Expected JSON list, got {type(raw_resp).__name__}"
    else:
        if isinstance(raw_resp, dict):
            if raw_resp.get("_error"):
                status_code = raw_resp.get("_status")
                error = str(raw_resp["_error"])
            else:
                ok = True
                status_code = 200
        else:
            status_code = 200
            error = f"Expected JSON object, got {type(raw_resp).__name__}"

    req_sha = request_sha256(url, "GET", None)
    resp_sha = canonical_sha256(raw_resp) if ok else None
    queries.append({
        "label": label,
        "kind": kind,
        "chain": chain,
        "url": url,
        "method": "GET",
        "ok": ok,
        "status_code": status_code,
        "error": error,
        "request_sha256": req_sha,
        "response_sha256": resp_sha,
    })
    if raw_collector is not None and ok:
        raw_collector.append({
            "sample": sample_name,
            "label": label,
            "kind": kind,
            "chain": chain,
            "url": url,
            "method": "GET",
            "request": None,
            "response": copy.deepcopy(raw_resp),
            "request_sha256": req_sha,
            "response_sha256": resp_sha,
        })
    return raw_resp, ok


def slot_to_addr(hex_val: str | None) -> str | None:
    """Extract 20-byte Ethereum address from a 32-byte storage slot hex value."""
    if not isinstance(hex_val, str) or not hex_val.startswith("0x") or len(hex_val) < 42:
        return None
    addr = "0x" + hex_val[-40:].lower()
    return None if addr == "0x" + "0" * 40 else addr


def code_bytes_len(rpc_resp: dict, ok: bool) -> int | None:
    """Return deployed bytecode length in bytes when eth_getCode succeeded, else None."""
    if not ok:
        return None
    res = rpc_resp.get("result")
    if not isinstance(res, str) or not res.startswith("0x"):
        return None
    return max(0, (len(res) - 2) // 2)


def hex_block_to_int(hex_val: str | None) -> int | None:
    """Convert hex block string to int if valid."""
    if not isinstance(hex_val, str) or not hex_val.startswith("0x"):
        return None
    try:
        return int(hex_val, 16)
    except ValueError:
        return None


def sourcify_contract(
    queries: list[dict],
    label: str,
    chain: str,
    addr: str,
    fields: str = "sources",
    *,
    raw_collector: list[dict] | None = None,
    sample_name: str = "",
    transport: Callable[[str, dict | None], dict | list] | None = None,
) -> tuple[dict, bool]:
    """Query Sourcify v2 API for a verified contract with query provenance."""
    cid = CHAIN_IDS[chain]
    url = f"https://sourcify.dev/server/v2/contract/{cid}/{addr}"
    if fields:
        url += f"?fields={urllib.parse.quote(fields)}"
    resp, ok = record_http_get(
        queries,
        label,
        "sourcify",
        chain,
        url,
        raw_collector=raw_collector,
        sample_name=sample_name,
        transport=transport,
    )
    return (resp if isinstance(resp, dict) else {}), ok


def blockscout_contract(
    queries: list[dict],
    label: str,
    chain: str,
    addr: str,
    *,
    raw_collector: list[dict] | None = None,
    sample_name: str = "",
    transport: Callable[[str, dict | None], dict | list] | None = None,
) -> tuple[dict, bool]:
    """Query Blockscout REST API v2 smart-contracts endpoint with query provenance."""
    base = BLOCKSCOUT_BASES.get(chain)
    if not base:
        raise ValueError(f"No Blockscout base for {chain}")
    resp, ok = record_http_get(
        queries,
        label,
        "blockscout_contract",
        chain,
        f"{base}/smart-contracts/{addr}",
        raw_collector=raw_collector,
        sample_name=sample_name,
        transport=transport,
    )
    return (resp if isinstance(resp, dict) else {}), ok


def find_needles_in_sources(sources: dict, needles: list[str]) -> list[dict]:
    """Locate exact lines containing each needle inside Sourcify sources dict."""
    hits = []
    for fpath, meta in (sources or {}).items():
        content = meta.get("content", "")
        for ln, line in enumerate(content.splitlines(), 1):
            for needle in needles:
                if needle in line:
                    hits.append({"file": fpath, "line": ln, "needle": needle, "text": line.strip()})
    return hits


def find_needles_in_blockscout(sc_json: dict, needles: list[str]) -> list[dict]:
    """Locate exact lines containing needles inside Blockscout smart-contract payload."""
    files: list[tuple[str, str]] = []
    if sc_json.get("source_code"):
        files.append((sc_json.get("file_path") or sc_json.get("name") or "main.sol", sc_json["source_code"]))
    for extra in sc_json.get("additional_sources") or []:
        if extra.get("source_code"):
            files.append((extra.get("file_path") or "extra.sol", extra["source_code"]))
    hits = []
    for fpath, content in files:
        for ln, line in enumerate(content.splitlines(), 1):
            for needle in needles:
                if needle in line:
                    hits.append({"file": fpath, "line": ln, "needle": needle, "text": line.strip()})
    return hits


def parse_poc_evidence(item: dict, inputs: dict) -> dict:
    """Extract PoC metadata, fork blocks, tx hashes, and addresses from inputs.json."""
    poc_url = item.get("poc", "")
    poc_key = poc_url.split("/blob/main/")[-1] if "/blob/main/" in poc_url else ""
    poc_entry = inputs.get("pocs", {}).get(poc_key) or {}
    text = poc_entry.get("text", "")
    target_lower = item["address"].lower()

    forks = re.findall(r"createSelectFork\([^)]+\)", text)
    tx_hashes = sorted(set(re.findall(r"0x[0-9a-fA-F]{64}", text)))
    addrs: list[str] = []
    seen = set()
    for m in re.findall(r"0x[0-9a-fA-F]{40}", text):
        if m.lower() not in seen:
            seen.add(m.lower())
            addrs.append(m)

    return {
        "poc_key": poc_key,
        "poc_sha256": item.get("poc_sha256"),
        "poc_length": len(text),
        "target_in_poc": target_lower in seen,
        "fork_calls": forks,
        "tx_hashes_in_poc": tx_hashes[:5],
        "unique_addresses_count": len(addrs),
        "addresses_sample": addrs[:12],
    }


def flatten_line_check(item: dict, line_specs: list[tuple[int, str]], root: Path = ROOT) -> list[dict]:
    """Verify specific 1-based lines in the saved flatten Solidity file."""
    path = root / "smartbugs_format" / item["original_path"]
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    results = []
    for ln, expected in line_specs:
        actual = lines[ln - 1].strip() if 1 <= ln <= len(lines) else ""
        results.append({
            "line": ln,
            "expected_substring": expected,
            "matched": expected in actual,
            "actual": actual,
        })
    return results


def decode_diamond_facets(raw_hex: str | None) -> list[dict]:
    """Decode IDiamondLoupe.facets() return bytes into [(facet_address, selectors)]."""
    if not isinstance(raw_hex, str) or not raw_hex.startswith("0x") or len(raw_hex) < 130:
        return []
    try:
        data = bytes.fromhex(raw_hex[2:])
        off = int.from_bytes(data[0:32], "big")
        n = int.from_bytes(data[off : off + 32], "big")
        out = []
        for i in range(n):
            elem_off = off + 32 + int.from_bytes(data[off + 32 + i * 32 : off + 32 + (i + 1) * 32], "big")
            faddr = "0x" + data[elem_off + 12 : elem_off + 32].hex()
            sels_off = elem_off + int.from_bytes(data[elem_off + 32 : elem_off + 64], "big")
            sn = int.from_bytes(data[sels_off : sels_off + 32], "big")
            sels = ["0x" + data[sels_off + 32 + j * 32 : sels_off + 32 + j * 32 + 4].hex() for j in range(sn)]
            out.append({"facet": faddr, "selector_count": sn, "selectors": sels})
        return out
    except Exception:  # noqa: BLE001
        return []


def fetch_gooddollar_upgrades(
    queries: list[dict],
    *,
    raw_collector: list[dict] | None = None,
    sample_name: str = "",
    transport: Callable[[str, dict | None], dict | list] | None = None,
) -> tuple[list[dict], bool]:
    """Paginate Blockscout logs for GoodDollar proxy Upgraded(address) events."""
    url = f"{BLOCKSCOUT_BASES['eth']}/addresses/0x0c6c80d2061afa35e160f3799411d83bdeea0a5a/logs"
    upgrades = []
    for page in range(1, 6):
        res, ok = record_http_get(
            queries,
            f"gooddollar_upgrades_page_{page}",
            "blockscout_logs",
            "eth",
            url,
            raw_collector=raw_collector,
            sample_name=sample_name,
            transport=transport,
        )
        if not ok or not isinstance(res, dict):
            return upgrades, False
        for lg in res.get("items", []):
            topics = lg.get("topics") or []
            if topics and topics[0].lower() == UPGRADED_TOPIC0 and len(topics) > 1:
                upgrades.append({
                    "block_number": lg.get("block_number"),
                    "implementation": slot_to_addr(topics[1]),
                })
        nxt = res.get("next_page_params")
        if not nxt:
            return upgrades, True
        url = (
            f"{BLOCKSCOUT_BASES['eth']}/addresses/0x0c6c80d2061afa35e160f3799411d83bdeea0a5a/logs?"
            + urllib.parse.urlencode(nxt)
        )
    return upgrades, False


class _QueryRunner:
    """Bind query provenance tracking, optional raw response capture, and transport injection."""

    def __init__(
        self,
        sample_name: str = "",
        raw_collector: list[dict] | None = None,
        transport: Callable[[str, dict | None], dict | list] | None = None,
    ) -> None:
        self.sample_name = sample_name
        self.raw_collector = raw_collector
        self.transport = transport
        self.queries: list[dict] = []

    def rpc(
        self,
        label: str,
        chain: str,
        method: str,
        params: list,
        *,
        archive: bool = False,
        allow_null_result: bool = False,
    ) -> tuple[dict, bool]:
        return record_rpc_call(
            self.queries,
            label,
            chain,
            method,
            params,
            archive=archive,
            allow_null_result=allow_null_result,
            raw_collector=self.raw_collector,
            sample_name=self.sample_name,
            transport=self.transport,
        )

    def http_get(self, label: str, kind: str, chain: str, url: str, *, expect_list: bool = False) -> tuple[dict | list, bool]:
        return record_http_get(
            self.queries,
            label,
            kind,
            chain,
            url,
            expect_list=expect_list,
            raw_collector=self.raw_collector,
            sample_name=self.sample_name,
            transport=self.transport,
        )

    def sourcify(self, label: str, chain: str, addr: str, fields: str = "sources") -> tuple[dict, bool]:
        return sourcify_contract(
            self.queries,
            label,
            chain,
            addr,
            fields=fields,
            raw_collector=self.raw_collector,
            sample_name=self.sample_name,
            transport=self.transport,
        )

    def blockscout(self, label: str, chain: str, addr: str) -> tuple[dict, bool]:
        return blockscout_contract(
            self.queries,
            label,
            chain,
            addr,
            raw_collector=self.raw_collector,
            sample_name=self.sample_name,
            transport=self.transport,
        )

    def gooddollar_upgrades(self) -> tuple[list[dict], bool]:
        return fetch_gooddollar_upgrades(
            self.queries,
            raw_collector=self.raw_collector,
            sample_name=self.sample_name,
            transport=self.transport,
        )


def _same_addr(a: str | None, b: str | None) -> bool:
    return isinstance(a, str) and isinstance(b, str) and a.lower() == b.lower()


def _gt_zero(v: int | None) -> bool:
    return isinstance(v, int) and v > 0


def evaluate_sample_predicates(
    name: str,
    item: dict,
    poc_ev: dict,
    onchain: dict,
    explorer: dict,
    local_checks: list[dict],
    external_queries: list[dict],
) -> tuple[str, list[int], str | None, dict[str, bool]]:
    """Pure deterministic evaluator deciding verdict from evidence and query success."""
    addr = item["address"]
    queries_ok = bool(external_queries) and all(bool(q.get("ok")) for q in external_queries)
    local_ok = bool(local_checks) and all(bool(c.get("matched")) for c in local_checks)

    checks: dict[str, bool] = {
        "all_external_queries_succeeded": queries_ok,
        "all_local_flatten_checks_matched": local_ok,
    }

    if name == "bsc_0x0288fba0bf19072d30490a0f3c81cd9b0634258a.sol":
        checks["proxy_impl_at_fork_matches_target"] = _same_addr(onchain.get("proxy_impl_at_fork"), addr)
        checks["target_code_nonempty_at_fork"] = _gt_zero(onchain.get("target_code_bytes_at_fork"))
        checks["proxy_latest_upgraded_to_fixed"] = _same_addr(
            onchain.get("proxy_latest_impl"),
            "0xb131c1cc89d209fb5c7250f68d31eff0fb5640d3",
        )
        candidate = ("verified_on_saved_source_with_line", [1866], addr)

    elif name == "bsc_0xb131c1cc89d209fb5c7250f68d31eff0fb5640d3.sol":
        checks["notion_marks_address_bug_fixed"] = "notion_identifies_this_address_as_bug_fixed" in (item.get("issues") or [])
        checks["proxy_impl_at_fork_was_old_vuln"] = _same_addr(
            onchain.get("proxy_impl_at_fork"),
            "0x0288fba0bf19072d30490a0f3c81cd9b0634258a",
        )
        checks["proxy_latest_impl_matches_fixed_target"] = _same_addr(onchain.get("proxy_latest_impl"), addr)
        checks["target_code_nonempty"] = _gt_zero(onchain.get("target_code_bytes_latest"))
        candidate = ("confirmed_fixed_not_vulnerable", [], None)

    elif name == "eth_0xd2869042e12a3506100af1d192b5b04d65137941.sol":
        checks["target_in_poc"] = bool(poc_ev.get("target_in_poc"))
        checks["target_code_nonempty_at_fork"] = _gt_zero(onchain.get("target_code_bytes_at_fork"))
        checks["blockscout_contract_name_matches"] = explorer.get("blockscout_name") == "StaxLPStaking"
        checks["blockscout_line_hit_present"] = bool(explorer.get("blockscout_hits"))
        candidate = ("verified_on_saved_source_with_line", [1170], addr)

    elif name == "bsc_0x4e87880a72f6896e7e0a635a5838ffc89b13bd17.sol":
        checks["target_in_poc"] = bool(poc_ev.get("target_in_poc"))
        checks["target_code_nonempty_at_fork"] = _gt_zero(onchain.get("target_code_bytes_at_fork"))
        candidate = ("verified_on_saved_source_with_line", [1260], addr)

    elif name == "bsc_0x42981d0bfbaf196529376ee702f2a9eb9092fcb5.sol":
        vuln_burn_impl = "0xeb11a0a0bef1ac028b8c2d4cd64138dd5938ca7a"
        checks["target_in_poc"] = bool(poc_ev.get("target_in_poc"))
        checks["proxy_impl_at_testMint_block_26854757_matches"] = _same_addr(
            onchain.get("proxy_impl_at_fork_mint"),
            "0x8e7877fe58bc2a979692862df9e84e1bf7ec94ae",
        )
        checks["proxy_impl_at_testBurn_block_26864889_matches_notion"] = _same_addr(
            onchain.get("proxy_impl_at_fork_burn"),
            vuln_burn_impl,
        )
        checks["saved_source_is_different_later_impl"] = (
            bool(onchain.get("saved_source_address"))
            and not _same_addr(onchain.get("saved_source_address"), vuln_burn_impl)
            and _same_addr(onchain.get("proxy_latest_impl"), onchain.get("saved_source_address"))
        )
        checks["sourcify_historical_burn_impl_verified"] = bool(explorer.get("sourcify_match")) and bool(explorer.get("sourcify_hits"))
        candidate = ("wrong_contract_or_impl_saved", [], vuln_burn_impl)

    elif name == "bsc_0x92d60629ff5d53a0098b51e9b1d59546d1d8e5b6.sol":
        checks["target_in_poc"] = bool(poc_ev.get("target_in_poc"))
        checks["target_code_nonempty_at_fork"] = _gt_zero(onchain.get("target_code_bytes_at_fork"))
        candidate = ("verified_on_saved_source_with_line", [943], addr)

    elif name == "bsc_0x6f50cffecd4e00ecf7e442774c08c089450b62ca.sol":
        checks["target_in_poc"] = bool(poc_ev.get("target_in_poc"))
        checks["target_code_nonempty_at_fork"] = _gt_zero(onchain.get("target_code_bytes_at_fork"))
        checks["no_explicit_notion_source_marker"] = (
            "no_explicit_source_annotation" in (item.get("issues") or []) and not (item.get("markers") or [])
        )
        candidate = ("verified_vulnerable_no_notion_inline_marker", [3656], addr)

    elif name == "bsc_0xa943ea143cd7e79806d670f4a7cf08f8922a454f.sol":
        pair_addr = onchain.get("getPair_WBNB_BUSD_at_fork")
        checks["factory_getPair_non_zero_at_fork"] = bool(pair_addr) and not _same_addr(pair_addr, addr)
        checks["pair_code_nonempty_at_fork"] = _gt_zero(onchain.get("pair_code_bytes_at_fork"))
        candidate = ("wrong_contract_or_impl_saved", [471, 472, 473], pair_addr)

    elif name == "bsc_0x819eea71d3f93bb604816f1797d4828c90219b5d.sol":
        calc_impl = "0x81ef2bc1e02fee5414e46accc6ae14d833eebba0"
        checks["vault_minter_at_fork_matches_proxy"] = _same_addr(
            onchain.get("vault_minter_at_fork"),
            "0x8cb88701790f650f273c8bb2cc4c5f439cd65219",
        )
        checks["minter_proxy_impl_at_fork_matches_saved_bunny_minter"] = _same_addr(
            onchain.get("minter_proxy_impl_at_fork"),
            addr,
        )
        checks["price_calc_impl_at_fork_matches_v1"] = _same_addr(
            onchain.get("price_calc_proxy_impl_at_fork"),
            calc_impl,
        )
        checks["sourcify_vault_and_calc_v1_verified"] = (
            bool(explorer.get("notion_link_0xed1443_is_vault"))
            and bool(explorer.get("price_calc_hist_impl_sourcify"))
            and bool(explorer.get("price_calc_hist_impl_hits"))
        )
        candidate = ("wrong_contract_or_impl_saved", [], calc_impl)

    elif name == "bsc_0x4bbfae575dd47bcfd5770ab4bc54eb83db088888.sol":
        lp_addr = "0x335ddce3f07b0bdafc03f56c1b30d3b269366666"
        checks["lp_incentive_code_nonempty_at_fork"] = _gt_zero(onchain.get("lpincentive_code_bytes_at_fork"))
        checks["sourcify_exact_match_and_both_hits"] = (
            explorer.get("sourcify_match") == "exact_match" and len(explorer.get("sourcify_hits") or []) == 2
        )
        candidate = ("wrong_contract_or_impl_saved", [1112, 1132], lp_addr)

    elif name == "bsc_0xa7b5eabc3ee82c585f5f4ccc26b81c3bd62ff3a9.sol":
        checks["target_in_poc"] = bool(poc_ev.get("target_in_poc"))
        checks["target_code_nonempty_at_fork"] = _gt_zero(onchain.get("target_code_bytes_at_fork"))
        candidate = ("verified_on_saved_source_with_line", [519], addr)

    elif name == "opt_0x7100cbca885905f922a19006cf7fd5d0e1bbb26c.sol":
        checks["hwbtc_impl_at_fork_matches_target"] = _same_addr(onchain.get("hWBTC_impl_at_fork"), addr)
        checks["blockscout_contract_name_matches"] = explorer.get("blockscout_name") == "CErc20Delegate"
        checks["blockscout_line_hit_present"] = bool(explorer.get("blockscout_hits"))
        candidate = ("verified_on_saved_source_with_line", [1869], addr)

    elif name == "eth_0x8ce2f9286f50fbe2464bfd881fab8effc8dc584f.sol":
        checks["target_in_poc"] = bool(poc_ev.get("target_in_poc"))
        checks["target_code_nonempty_at_fork"] = _gt_zero(onchain.get("poc_pair_code_bytes_at_fork"))
        checks["notion_linked_contract_nonempty_at_fork"] = _gt_zero(onchain.get("notion_link_0x2df0_code_bytes_at_fork"))
        checks["blockscout_contract_name_matches"] = explorer.get("blockscout_name") == "SwaposV2Pair"
        checks["blockscout_line_hit_present"] = bool(explorer.get("blockscout_hits"))
        candidate = ("verified_on_saved_source_with_line", [470], addr)

    elif name == "bsc_0xc748673057861a797275cd8a068abb95a902e8de.sol":
        checks["target_in_poc"] = bool(poc_ev.get("target_in_poc"))
        checks["target_code_nonempty_at_fork"] = _gt_zero(onchain.get("target_code_bytes_at_fork"))
        checks["no_explicit_notion_source_marker"] = (
            "no_explicit_source_annotation" in (item.get("issues") or []) and not (item.get("markers") or [])
        )
        candidate = ("verified_vulnerable_no_notion_inline_marker", [1061], addr)

    elif name == "eth_0xe16db319d9da7ce40b666dd2e365a4b8b3c18217.sol":
        hist_feth_impl = "0xd77e28a1b9a9cfe1fc2eee70e391c05d25853cbf"
        checks["saved_addr_is_comptroller"] = explorer.get("saved_addr_name") == "Comptroller"
        checks["feth_impl_at_fork_matches_cether_delegate"] = _same_addr(
            onchain.get("poc_fETH_127_impl_at_fork"),
            hist_feth_impl,
        )
        checks["fusdc_impl_at_fork_matches_cerc20_delegate"] = _same_addr(
            onchain.get("poc_fusdc_127_impl_at_fork"),
            "0x67db14e73c2dce786b5bbbfa4d010deab4bbfcf9",
        )
        checks["blockscout_hist_feth_impl_hits_present"] = (
            explorer.get("feth_hist_impl_name") == "CEtherDelegate"
            and bool(explorer.get("feth_hist_impl_hits"))
        )
        candidate = ("wrong_contract_or_impl_saved", [2335], hist_feth_impl)

    elif name == "eth_0x0c6c80d2061afa35e160f3799411d83bdeea0a5a.sol":
        hist_impl = "0x4a37a8d7cdb43d89b4dbd7ecfaeaf9bd39e24929"
        upgrades = onchain.get("upgrade_history") or []
        sig_lines = explorer.get("historical_collectInterest_lines_221_224") or []
        checks["proxy_impl_at_fork_matches_hist_vuln"] = _same_addr(
            onchain.get("proxy_impl_at_fork"),
            hist_impl,
        )
        checks["upgrade_logs_confirm_before_and_after_hack"] = (
            any(u.get("block_number") == 18190480 and _same_addr(u.get("implementation"), hist_impl) for u in upgrades)
            and any(u.get("block_number") == 22165594 and _same_addr(u.get("implementation"), onchain.get("saved_source_address")) for u in upgrades)
        )
        checks["saved_source_differs_from_hist_impl"] = (
            bool(onchain.get("saved_source_address"))
            and not _same_addr(onchain.get("saved_source_address"), hist_impl)
            and _same_addr(onchain.get("proxy_latest_impl"), onchain.get("saved_source_address"))
        )
        checks["hist_source_lacks_nonReentrant"] = (
            explorer.get("historical_impl_name") == "GoodFundManager"
            and bool(explorer.get("historical_impl_hits"))
            and len(sig_lines) == 4
            and ") external {" in sig_lines[-1]
            and "nonReentrant" not in "\n".join(sig_lines)
        )
        candidate = ("wrong_contract_or_impl_saved", [], hist_impl)

    elif name == "arb_0x7b8b944ab2f24c829504a7a6d70fce5298f2147c.sol":
        checks["poc_proxy_impl_at_fork_matches_target"] = _same_addr(onchain.get("poc_proxy_impl_at_fork"), addr)
        checks["target_code_nonempty_at_fork"] = _gt_zero(onchain.get("target_code_bytes_at_fork"))
        checks["tradelogic_linked_in_bytecode_at_fork"] = bool(onchain.get("tradelogic_linked_in_bytecode_at_fork"))
        checks["sourcify_libraries_present"] = bool(explorer.get("sourcify_match")) and bool(explorer.get("linked_libraries"))
        candidate = ("verified_on_saved_source_with_line", [7175, 7194, 7217], addr)

    elif name == "eth_0x33e690aea97e4ef25f0d140f1bf044d663091daf.sol":
        trace_addrs = onchain.get("attack_tx_proxy_delegatecall_trace_addresses") or []
        checks["proxy_logic_at_fork_matches_target"] = _same_addr(onchain.get("proxy_logic_at_fork"), addr)
        checks["attack_tx_confirmed_block_16646023"] = (
            onchain.get("attack_tx_block") == 16646023 and onchain.get("attack_tx_status") == "ok"
        )
        checks["attack_tx_raw_trace_has_proxy_to_logic_delegatecall"] = (
            bool(onchain.get("attack_tx_raw_trace_sha256"))
            and [3, 0] in trace_addrs
            and [3, 0, 0, 0] in trace_addrs
        )
        checks["blockscout_logic_hits_present"] = (
            explorer.get("logic_blockscout_name") == "Dexible"
            and explorer.get("proxy_blockscout_name") == "DexibleProxy"
            and bool(explorer.get("logic_hits"))
        )
        candidate = ("verified_on_saved_source_with_line", [3806], addr)

    elif name == "arb_0x598c6c1cd9459f882530fc9d7da438cb74c6cb3b.sol":
        vat_facet = "0xc6d7b37fe18a3dd007f9b1c3b339b8c6043b3ccf"
        checks["diamond_facetAddress_flash_at_fork_matches_vat"] = _same_addr(
            onchain.get("facetAddress_for_flash_at_fork"),
            vat_facet,
        )
        checks["diamond_facets_at_fork_routes_flash_to_vat"] = bool(onchain.get("vat_facet_has_flash_at_fork"))
        checks["attack_tx_receipt_succeeded"] = (
            onchain.get("attack_tx_receipt_status") == "0x1"
            and onchain.get("attack_tx_receipt_block") == 202973713
        )
        checks["vat_bytecode_at_fork_contains_flash_selector"] = bool(onchain.get("vat_bytecode_at_fork_contains_flash"))
        candidate = ("verified_on_saved_source_with_line", [1038], addr)

    elif name == "arb_0x58637aaac44e2a2f190d9e1976e236d86d691542.sol":
        checks["poc_proxy_impl_at_fork_matches_target"] = _same_addr(onchain.get("poc_proxy_impl_at_fork"), addr)
        checks["poc_proxy_latest_impl_matches_target"] = _same_addr(onchain.get("poc_proxy_latest_impl"), addr)
        candidate = ("verified_on_saved_source_with_line", [2474, 2620], addr)

    else:
        raise ValueError(f"Unhandled excluded item: {name}")

    if all(checks.values()):
        verdict, lines, target = candidate
        return verdict, lines, target, checks
    return "unresolved_verification_failed", [], None, checks


def verify_sample(
    item: dict,
    inputs: dict,
    root: Path = ROOT,
    *,
    raw_collector: list[dict] | None = None,
    transport: Callable[[str, dict | None], dict | list] | None = None,
) -> dict:
    """Run targeted live & local verification for one excluded entry with full query provenance."""
    name = item["name"]
    chain = item["chain"]
    addr = item["address"]
    sol_path = root / "smartbugs_format" / item["original_path"]
    flatten_sha256 = sha256_bytes(sol_path.read_bytes()) if sol_path.is_file() else None
    poc_ev = parse_poc_evidence(item, inputs)
    runner = _QueryRunner(sample_name=name, raw_collector=raw_collector, transport=transport)
    queries = runner.queries
    onchain: dict = {}
    explorer: dict = {}
    local_checks = flatten_line_check(item, SAMPLE_LINE_SPECS[name], root=root)

    if name == "bsc_0x0288fba0bf19072d30490a0f3c81cd9b0634258a.sol":
        fork_block = 18_501_049
        proxy = "0xA8987285E100A8b557F06A7889F79E0064b359f2"
        slot_fork, _ = runner.rpc("proxy_impl_at_fork", chain, "eth_getStorageAt", [proxy, EIP1967_IMPL_SLOT, hex(fork_block)], archive=True)
        slot_latest, _ = runner.rpc("proxy_impl_latest", chain, "eth_getStorageAt", [proxy, EIP1967_IMPL_SLOT, "latest"])
        code_fork, code_ok = runner.rpc("target_code_at_fork", chain, "eth_getCode", [addr, hex(fork_block)], archive=True)
        onchain = {
            "proxy_from_poc": proxy,
            "fork_block": fork_block,
            "proxy_impl_at_fork": slot_to_addr(slot_fork.get("result")),
            "proxy_latest_impl": slot_to_addr(slot_latest.get("result")),
            "target_code_bytes_at_fork": code_bytes_len(code_fork, code_ok),
        }
        evidence_scope = {
            "historical_block": fork_block,
            "proven_onchain_at_block": f"Tại block PoC `{fork_block}`, proxy `{proxy}` trỏ tới `{onchain['proxy_impl_at_fork']}` và target có `{onchain['target_code_bytes_at_fork']}` bytes bytecode.",
            "proven_from_static_or_notion": "Dòng `1866` trong file `.sol` đang lưu là `) external  {`, khớp snippet Notion (Notion gõ dư từ `external`).",
        }
        summary = f"Tại block PoC `{fork_block}`, EIP-1967 slot của proxy `{proxy}` trỏ đúng về `0x0288…` (hiện đã nâng cấp lên bản vá `0xb131…`). File `.sol` dòng 1866 là `) external  {{` (Notion chép dư từ `external`)."
        action = "Có thể khôi phục về dòng 1866 nếu chấp nhận override typo `external external` -> `external`."

    elif name == "bsc_0xb131c1cc89d209fb5c7250f68d31eff0fb5640d3.sol":
        fork_block = 18_501_049
        proxy = "0xA8987285E100A8b557F06A7889F79E0064b359f2"
        slot_fork, _ = runner.rpc("proxy_impl_at_fork", chain, "eth_getStorageAt", [proxy, EIP1967_IMPL_SLOT, hex(fork_block)], archive=True)
        slot_latest, _ = runner.rpc("proxy_impl_latest", chain, "eth_getStorageAt", [proxy, EIP1967_IMPL_SLOT, "latest"])
        code_latest, code_ok = runner.rpc("target_code_latest", chain, "eth_getCode", [addr, "latest"])
        onchain = {
            "proxy_from_poc": proxy,
            "fork_block": fork_block,
            "proxy_impl_at_fork": slot_to_addr(slot_fork.get("result")),
            "proxy_latest_impl": slot_to_addr(slot_latest.get("result")),
            "target_code_bytes_latest": code_bytes_len(code_latest, code_ok),
        }
        evidence_scope = {
            "historical_block": fork_block,
            "proven_onchain_at_block": f"Tại block PoC `{fork_block}`, proxy `{proxy}` đang dùng `{onchain['proxy_impl_at_fork']}` (KHÔNG phải `0xb131…`); sau vụ hack mới nâng cấp lên `0xb131…`.",
            "proven_from_static_or_notion": "Notion gắn nhãn `0xb131…` là 'Bug fixed', và dòng `1925` có modifier `onlyBank`.",
        }
        summary = f"Xác nhận là bản đã vá lỗi: tại block PoC `{fork_block}`, proxy `{proxy}` vẫn trỏ bản lỗi `0x0288…`; sau đó mới nâng cấp lên `0xb131…` (Notion ghi 'Bug fixed', dòng 1925 có `onlyBank`)."
        action = "Loại vĩnh viễn khỏi tập vulnerable (không phải mẫu lỗi)."

    elif name == "eth_0xd2869042e12a3506100af1d192b5b04d65137941.sol":
        fork_block = 15_725_066
        code_fork, code_ok = runner.rpc("target_code_at_fork", chain, "eth_getCode", [addr, hex(fork_block)], archive=True)
        sc, _ = runner.blockscout("blockscout_target", chain, addr)
        onchain = {"fork_block": fork_block, "target_code_bytes_at_fork": code_bytes_len(code_fork, code_ok)}
        explorer = {
            "blockscout_name": sc.get("name"),
            "blockscout_hits": find_needles_in_blockscout(sc, ["function migrateStake(address oldStaking, uint256 amount) external {"]),
        }
        evidence_scope = {
            "historical_block": fork_block,
            "proven_onchain_at_block": f"Tại block PoC `{fork_block}`, contract `{addr}` tồn tại trực tiếp on-chain với `{onchain['target_code_bytes_at_fork']}` bytes bytecode.",
            "proven_from_static_or_notion": "Blockscout xác nhận contract `StaxLPStaking` và file `.sol` dòng `1170` chứa chính xác chữ ký hàm (Notion chỉ thừa dấu `.`).",
        }
        summary = f"PoC gọi trực tiếp `0xd286…` (đã xác minh bytecode tại block `{fork_block}`); Blockscout và file `.sol` dòng 1170 đều là `function migrateStake(address oldStaking, uint256 amount) external {{` (Notion chỉ thừa dấu `.`)."
        action = "Có thể khôi phục về dòng 1170 nếu chấp nhận override typo dấu chấm `.`."

    elif name == "bsc_0x4e87880a72f6896e7e0a635a5838ffc89b13bd17.sol":
        fork_block = 23_474_460
        code_fork, code_ok = runner.rpc("target_code_at_fork", chain, "eth_getCode", [addr, hex(fork_block)], archive=True)
        onchain = {"fork_block": fork_block, "target_code_bytes_at_fork": code_bytes_len(code_fork, code_ok)}
        evidence_scope = {
            "historical_block": fork_block,
            "proven_onchain_at_block": f"Tại block PoC `{fork_block}`, contract `{addr}` tồn tại on-chain với `{onchain['target_code_bytes_at_fork']}` bytes bytecode.",
            "proven_from_static_or_notion": "PoC gọi trực tiếp địa chỉ này; file `.sol` dòng `1260` khớp chữ ký hàm (Notion chỉ thừa dấu `.`).",
        }
        summary = f"PoC gọi trực tiếp `IMBC(0x4E87880A…)` (xác minh bytecode tại block `{fork_block}`); file `.sol` dòng 1260 là `function swapAndLiquifyStepv1() public {{` (Notion chỉ thừa dấu `.`)."
        action = "Có thể khôi phục về dòng 1260 nếu chấp nhận override typo dấu chấm `.`."

    elif name == "bsc_0x42981d0bfbaf196529376ee702f2a9eb9092fcb5.sol":
        fork_block_mint = 26_854_757
        fork_block_burn = 26_864_889
        vuln_impl = "0xeb11a0a0bef1ac028b8c2d4cd64138dd5938ca7a"
        slot_mint, _ = runner.rpc("proxy_impl_at_testMint", chain, "eth_getStorageAt", [addr, EIP1967_IMPL_SLOT, hex(fork_block_mint)], archive=True)
        slot_burn, _ = runner.rpc("proxy_impl_at_testBurn", chain, "eth_getStorageAt", [addr, EIP1967_IMPL_SLOT, hex(fork_block_burn)], archive=True)
        slot_latest, _ = runner.rpc("proxy_impl_latest", chain, "eth_getStorageAt", [addr, EIP1967_IMPL_SLOT, "latest"])
        sr, _ = runner.sourcify("sourcify_vuln_burn_impl", chain, vuln_impl, "sources")
        hits = find_needles_in_sources(sr.get("sources"), ["function burn(address from, uint256 amount) public {"])
        onchain = {
            "fork_block_mint": fork_block_mint,
            "fork_block_burn": fork_block_burn,
            "proxy_impl_at_fork_mint": slot_to_addr(slot_mint.get("result")),
            "proxy_impl_at_fork_burn": slot_to_addr(slot_burn.get("result")),
            "proxy_latest_impl": slot_to_addr(slot_latest.get("result")),
            "saved_source_address": item.get("source_address"),
            "notion_vulnerable_impl": vuln_impl,
        }
        explorer = {
            "sourcify_match": sr.get("match"),
            "sourcify_hits": hits,
        }
        evidence_scope = {
            "historical_block": fork_block_burn,
            "proven_onchain_at_block": f"Tại `testMint` block `{fork_block_mint}`, proxy trỏ `0x8e7877fe…`; tại `testBurn` block `{fork_block_burn}` (vụ hack public burn), proxy trỏ đúng `{vuln_impl}`.",
            "proven_from_static_or_notion": "Sourcify xác nhận `0xeb11a0…` chứa `function burn(address from, uint256 amount) public {` (`Safemoon.sol:1733`); repo đang lưu bản vá sau này `0xa35aae…` (`onlyWhitelistMint` ở dòng `1763`).",
        }
        summary = f"Archive RPC chứng minh tại block hack `testBurn` `{fork_block_burn}`, proxy `0x4298…` trỏ implementation `{vuln_impl}` (Sourcify `Safemoon.sol:1733` có `burn(address,uint256)` công khai); repo lưu nhầm bản vá sau này `0xa35aae…`."
        action = f"Thay source của proxy `0x4298…` bằng source implementation lịch sử `{vuln_impl}`."

    elif name == "bsc_0x92d60629ff5d53a0098b51e9b1d59546d1d8e5b6.sol":
        fork_block = 100_937_038
        code_fork, code_ok = runner.rpc("target_code_at_fork", chain, "eth_getCode", [addr, hex(fork_block)], archive=True)
        onchain = {"fork_block": fork_block, "target_code_bytes_at_fork": code_bytes_len(code_fork, code_ok)}
        evidence_scope = {
            "historical_block": fork_block,
            "proven_onchain_at_block": f"Tại block PoC `{fork_block}`, contract `{addr}` tồn tại on-chain với `{onchain['target_code_bytes_at_fork']}` bytes bytecode.",
            "proven_from_static_or_notion": "PoC gọi trực tiếp địa chỉ này; file `.sol` dòng `943` khớp logic `ecrecover`, chỉ khác tên biến `hash` vs `_ethSignedMessageHash`.",
        }
        summary = f"PoC gọi trực tiếp `0x92D60629…` (xác minh bytecode tại block `{fork_block}`); file `.sol` dòng 943 là `return ecrecover(_ethSignedMessageHash, v, r, s);` (Notion viết rút gọn tên biến thành `hash`)."
        action = "Có thể khôi phục về dòng 943 nếu chấp nhận override tên biến `hash` -> `_ethSignedMessageHash`."

    elif name == "bsc_0x6f50cffecd4e00ecf7e442774c08c089450b62ca.sol":
        fork_block = 102_329_718
        code_fork, code_ok = runner.rpc("target_code_at_fork", chain, "eth_getCode", [addr, hex(fork_block)], archive=True)
        onchain = {"fork_block": fork_block, "target_code_bytes_at_fork": code_bytes_len(code_fork, code_ok)}
        evidence_scope = {
            "historical_block": fork_block,
            "proven_onchain_at_block": f"Tại block PoC `{fork_block}`, contract `{addr}` tồn tại on-chain với `{onchain['target_code_bytes_at_fork']}` bytes bytecode.",
            "proven_from_static_or_notion": "PoC khai thác `triggerAutoBurn()` (dòng `3656–3658`), nhưng snapshot Notion không có annotation trong thân source.",
        }
        summary = f"PoC và bytecode tại block `{fork_block}` xác nhận `BYToken(0x6f50…).triggerAutoBurn()` (dòng 3656–3658), nhưng block code trên Notion chỉ viết interface + kịch bản gọi hàm chứ không gắn dấu annotation vào thân source."
        action = "Lỗi có thật trên đúng contract; muốn đưa vào tập Notion-marked cần tự quy ước gán dòng 3656 (hoặc tách làm tập PoC-verified)."

    elif name == "bsc_0xa943ea143cd7e79806d670f4a7cf08f8922a454f.sol":
        fork_block = 6_920_000
        wbnb_pad = "000000000000000000000000bb4cdb9cbd36b01bd1cbaebf2de08d9173bc095c"
        busd_pad = "000000000000000000000000e9e7cea3dedca5984780bafc599bd69add087d56"
        pair_res, _ = runner.rpc(
            "factory_getPair_at_fork",
            chain,
            "eth_call",
            [{"to": addr, "data": "0xe6a43905" + wbnb_pad + busd_pad}, hex(fork_block)],
            archive=True,
        )
        pair_addr = slot_to_addr(pair_res.get("result"))
        pair_code_bytes = None
        if pair_addr:
            pair_code_resp, pair_ok = runner.rpc(
                "pair_code_at_fork", chain, "eth_getCode", [pair_addr, hex(fork_block)], archive=True
            )
            pair_code_bytes = code_bytes_len(pair_code_resp, pair_ok)
        onchain = {
            "fork_block": fork_block,
            "factory_address": addr,
            "getPair_WBNB_BUSD_at_fork": pair_addr,
            "pair_code_bytes_at_fork": pair_code_bytes,
        }
        evidence_scope = {
            "historical_block": fork_block,
            "proven_onchain_at_block": f"Tại block PoC `{fork_block}`, `UraniumFactory.getPair(WBNB,BUSD)` trả `{pair_addr}` với `{pair_code_bytes}` bytes bytecode.",
            "proven_from_static_or_notion": "3 dòng lỗi Notion đánh dấu thuộc `UraniumPair.swap` (dòng `471–473` trong file flatten của Factory).",
        }
        summary = f"Địa chỉ dataset `0xA943…` là `UraniumFactory`, nhưng 3 dòng lỗi thuộc `UraniumPair.swap` (có sẵn trong file flatten tại dòng 471–473). Gọi on-chain `getPair(WBNB,BUSD)` tại block `{fork_block}` ra đúng Pair `{pair_addr}`."
        action = f"Đổi target sang `UraniumPair` (`{pair_addr}`) hoặc tách rõ contract bị khai thác là `UraniumPair` (dòng 471–473)."

    elif name == "bsc_0x819eea71d3f93bb604816f1797d4828c90219b5d.sol":
        fork_block = 7_556_330
        poc_vault = "0x633e538EcF0bee1a18c2EDFE10C4Da0d6E71e77B"
        notion_vault_addr = "0xed1443def66e4e8901377467d449499eaba1559a"
        price_calc_proxy = "0x542c06a5dc3f27e0fbDc9FB7BC6748f26d54dDb0"

        minter_res, _ = runner.rpc(
            "vault_minter_at_fork", chain, "eth_call", [{"to": poc_vault, "data": "0x07546172"}, hex(fork_block)], archive=True
        )
        minter_proxy = slot_to_addr(minter_res.get("result"))
        minter_impl_res, _ = (
            runner.rpc("minter_proxy_impl_at_fork", chain, "eth_getStorageAt", [minter_proxy, EIP1967_IMPL_SLOT, hex(fork_block)], archive=True)
            if minter_proxy else ({}, False)
        )
        calc_impl_fork_res, _ = runner.rpc(
            "price_calc_impl_at_fork", chain, "eth_getStorageAt", [price_calc_proxy, EIP1967_IMPL_SLOT, hex(fork_block)], archive=True
        )
        calc_impl_fork = slot_to_addr(calc_impl_fork_res.get("result"))
        sr_vault, _ = runner.sourcify("sourcify_notion_vault", chain, notion_vault_addr, "sources")
        sr_calc, _ = (
            runner.sourcify("sourcify_price_calc_hist_impl", chain, calc_impl_fork, "sources")
            if calc_impl_fork else ({}, False)
        )
        calc_hits = find_needles_in_sources(
            sr_calc.get("sources"),
            ["function valueOfAsset(address asset, uint amount)", "valueInBNB = amount.mul(reserve0)"],
        )
        onchain = {
            "fork_block": fork_block,
            "saved_addr_contract": "BunnyMinterV2",
            "poc_vault": poc_vault,
            "vault_minter_at_fork": minter_proxy,
            "minter_proxy_impl_at_fork": slot_to_addr(minter_impl_res.get("result")),
            "price_calc_proxy_from_source": price_calc_proxy,
            "price_calc_proxy_impl_at_fork": calc_impl_fork,
        }
        explorer = {
            "notion_link_0xed1443_sourcify_match": sr_vault.get("match"),
            "notion_link_0xed1443_is_vault": "contracts/vaults/VaultFlipToFlip.sol" in (sr_vault.get("sources") or {}),
            "price_calc_hist_impl_sourcify": sr_calc.get("match"),
            "price_calc_hist_impl_hits": calc_hits[:2],
        }
        evidence_scope = {
            "historical_block": fork_block,
            "proven_onchain_at_block": f"Tại block `{fork_block}`, `VaultFlipToFlip.minter()` trỏ proxy `0x8cb887…` -> impl `BunnyMinterV2` (`0x819e…`); còn proxy `PriceCalculatorBSC` (`0x542c06…`) đã trỏ impl `{calc_impl_fork}` (`PriceCalculatorBSCV1`).",
            "proven_from_static_or_notion": "Sourcify xác nhận `0x81ef2bc1…` dùng `reserve0`/`reserve1` (`PriceCalculatorBSCV1.sol:111`), trong khi `BunnyMinterV2` bundle chỉ import file cũ `PriceCalculatorBSC.sol` (dòng `1614` dùng `WBNB.balanceOf(asset)`).",
        }
        summary = f"Archive RPC tại block `{fork_block}` xác nhận `0x819e…` là implementation của `BunnyMinterV2` nhưng proxy oracle `0x542c06…` thực tế lúc đó trỏ tới `PriceCalculatorBSCV1` (`{calc_impl_fork}`, dùng `reserve0`/`reserve1` trên Sourcify), còn dòng 1614 trong file `.sol` đang lưu chỉ là file cũ `PriceCalculatorBSC.sol` được import trong bundle."
        action = f"Tách rõ contract target: lỗi price oracle thuộc `PriceCalculatorBSCV1` (`{calc_impl_fork}` qua proxy `0x542c06a5…`), không phải `BunnyMinterV2` `0x819e…`."

    elif name == "bsc_0x4bbfae575dd47bcfd5770ab4bc54eb83db088888.sol":
        fork_block = 21_794_289
        lp_addr = "0x335ddce3f07b0bdafc03f56c1b30d3b269366666"
        lp_code, lp_ok = runner.rpc("lpincentive_code_at_fork", chain, "eth_getCode", [lp_addr, hex(fork_block)], archive=True)
        sr, _ = runner.sourcify("sourcify_lpincentive", chain, lp_addr, "sources")
        hits = find_needles_in_sources(
            sr.get("sources"),
            [
                "uint256 rewards = getUserUnclaimedRewards(user);",
                "return userUnclaimedRewards[user] + (newIndex - userIndex) * lpToken.balanceOf(user) / PRECISION;",
            ],
        )
        onchain = {"fork_block": fork_block, "lpincentive_code_bytes_at_fork": code_bytes_len(lp_code, lp_ok)}
        explorer = {"sourcify_lpincentive_addr": lp_addr, "sourcify_match": sr.get("match"), "sourcify_hits": hits}
        evidence_scope = {
            "historical_block": fork_block,
            "proven_onchain_at_block": f"Tại block PoC `{fork_block}`, `LpIncentive` `{lp_addr}` tồn tại on-chain với `{onchain['lpincentive_code_bytes_at_fork']}` bytes bytecode.",
            "proven_from_static_or_notion": "Sourcify `exact_match` xác nhận cả 2 dòng lỗi thuộc `RLLpIncentive.sol` (khớp dòng `1112, 1132` trong bundle của `RLToken` `0x4bbf…`).",
        }
        summary = f"Địa chỉ dataset `0x4bbf…` là `RLToken`, nhưng tại block `{fork_block}` PoC và Sourcify v2 (`exact_match`) xác nhận 2 dòng lỗi nằm ở `LpIncentive` (`0x335ddc…`, trùng dòng 1112 và 1132 file flatten)."
        action = f"Đổi target sang `LpIncentive` (`{lp_addr}`) và map 2 dòng 1112, 1132."

    elif name == "bsc_0xa7b5eabc3ee82c585f5f4ccc26b81c3bd62ff3a9.sol":
        fork_block = 25_879_486
        code_fork, code_ok = runner.rpc("target_code_at_fork", chain, "eth_getCode", [addr, hex(fork_block)], archive=True)
        onchain = {"fork_block": fork_block, "target_code_bytes_at_fork": code_bytes_len(code_fork, code_ok)}
        evidence_scope = {
            "historical_block": fork_block,
            "proven_onchain_at_block": f"Tại block PoC `{fork_block}`, `StakingDYNA` `{addr}` tồn tại trực tiếp với `{onchain['target_code_bytes_at_fork']}` bytes bytecode.",
            "proven_from_static_or_notion": "Dòng `519` trong `deposit` đúng là nhánh `else` không cập nhật `lastProcessAt` (Notion gõ hoa chữ `S` ở `StakeDetail`).",
        }
        summary = f"PoC gọi trực tiếp `IStakingDYNA(0xa7B5…)` (xác minh bytecode tại block `{fork_block}`). Trong `deposit`, nhánh `else` dòng 519 (`stakeDetail.principal = ...`) đúng là nhánh bỏ sót `lastProcessAt` (Notion gõ `StakeDetail`)."
        action = "Có thể khôi phục chính xác về dòng 519 bằng override thủ công."

    elif name == "opt_0x7100cbca885905f922a19006cf7fd5d0e1bbb26c.sol":
        fork_block = 90_760_765
        hwbtc = "0x35594E4992DFefcB0C20EC487d7af22a30bDec60"
        hwbtc_impl, _ = runner.rpc(
            "hwbtc_impl_at_fork", chain, "eth_call", [{"to": hwbtc, "data": "0x5c60da1b"}, hex(fork_block)], archive=True
        )
        sc, _ = runner.blockscout("blockscout_target", chain, addr)
        onchain = {
            "fork_block": fork_block,
            "hWBTC_from_poc": hwbtc,
            "hWBTC_impl_at_fork": slot_to_addr(hwbtc_impl.get("result")),
        }
        explorer = {
            "blockscout_name": sc.get("name"),
            "blockscout_hits": find_needles_in_blockscout(
                sc, ["(vars.mathErr, vars.redeemTokens) = divScalarByExpTruncate(redeemAmountIn, Exp({mantissa: vars.exchangeRateMantissa}));"]
            ),
        }
        evidence_scope = {
            "historical_block": fork_block,
            "proven_onchain_at_block": f"Tại block PoC `{fork_block}`, `hWBTC({hwbtc}).implementation()` trả về chính xác `{addr}`.",
            "proven_from_static_or_notion": "Blockscout và file `.sol` dòng `1869` dùng `Exp({mantissa: vars.exchangeRateMantissa})` (Notion viết tắt `Exp(...)`).",
        }
        summary = f"Tại block PoC `{fork_block}`, on-chain `hWBTC.implementation()` trả về chính xác `0x7100cbca…`; Blockscout và file `.sol` dòng 1869 đều là `Exp({{mantissa: vars.exchangeRateMantissa}})` (Notion viết tắt `Exp(...)`)."
        action = "Có thể khôi phục chính xác về dòng 1869 bằng override cú pháp."

    elif name == "eth_0x8ce2f9286f50fbe2464bfd881fab8effc8dc584f.sol":
        fork_block = 17_057_419
        notion_ref = "0x2df07c054138bf29348f35a12a22550230bd1405"
        c1, ok1 = runner.rpc("poc_pair_code_at_fork", chain, "eth_getCode", [addr, hex(fork_block)], archive=True)
        c2, ok2 = runner.rpc("notion_ref_code_at_fork", chain, "eth_getCode", [notion_ref, hex(fork_block)], archive=True)
        sc, _ = runner.blockscout("blockscout_target", chain, addr)
        onchain = {
            "fork_block": fork_block,
            "poc_pair_code_bytes_at_fork": code_bytes_len(c1, ok1),
            "notion_link_0x2df0_code_bytes_at_fork": code_bytes_len(c2, ok2),
        }
        explorer = {
            "blockscout_name": sc.get("name"),
            "blockscout_hits": find_needles_in_blockscout(
                sc, ["require(balance0Adjusted.mul(balance1Adjusted) >= uint(_reserve0).mul(_reserve1).mul(1000**2), 'SwaposV2: K');"]
            ),
        }
        evidence_scope = {
            "historical_block": fork_block,
            "proven_onchain_at_block": f"Tại block PoC `{fork_block}`, cả pair `{addr}` và contract link trên Notion `{notion_ref}` đều có bytecode on-chain.",
            "proven_from_static_or_notion": "Blockscout và file `.sol` dòng `470` đều ghi `'SwaposV2: K'` (Notion gõ nhầm `'UniswapV2: K'`).",
        }
        summary = f"PoC gọi trực tiếp `0x8ce2F928…` (xác minh bytecode tại block `{fork_block}`); Blockscout và file `.sol` dòng 470 đều là `'SwaposV2: K'` (Notion để nhầm chuỗi `'UniswapV2: K'`)."
        action = "Có thể khôi phục chính xác về dòng 470 bằng override string literal."

    elif name == "bsc_0xc748673057861a797275cd8a068abb95a902e8de.sol":
        fork_block = 29_295_010
        code_fork, code_ok = runner.rpc("target_code_at_fork", chain, "eth_getCode", [addr, hex(fork_block)], archive=True)
        onchain = {"fork_block": fork_block, "target_code_bytes_at_fork": code_bytes_len(code_fork, code_ok)}
        evidence_scope = {
            "historical_block": fork_block,
            "proven_onchain_at_block": f"Tại block PoC `{fork_block}`, `CoinToken` `{addr}` tồn tại on-chain với `{onchain['target_code_bytes_at_fork']}` bytes bytecode.",
            "proven_from_static_or_notion": "Comment `// <- this breaks...` ở dòng `1061` là comment gốc của dev (`CoinToken.sol:1060`), Notion không thêm annotation mới.",
        }
        summary = f"PoC và bytecode tại block `{fork_block}` xác nhận `0xc748…` bị khai thác; tuy nhiên comment `// <- this breaks...` tại dòng 1061 là comment gốc của dev trong `CoinToken.sol:1060`, không phải dấu đánh dấu mới do Notion thêm."
        action = "Giữ loại khỏi tập Notion-marked (không có marker mới trên Notion); nếu thu thập nhãn dựa trên PoC thì lỗi tại `swapAndLiquify` (dòng 1049–1070)."

    elif name == "eth_0xe16db319d9da7ce40b666dd2e365a4b8b3c18217.sol":
        fork_block = 14_684_813
        feth_proxy = "0x26267e41CeCa7C8E0f143554Af707336f27Fa051"
        fusdc_proxy = "0xEbE0d1cb6A0b8569929e062d67bfbC07608f0A47"
        feth_fork_resp, _ = runner.rpc("feth_impl_at_fork", chain, "eth_call", [{"to": feth_proxy, "data": "0x5c60da1b"}, hex(fork_block)], archive=True)
        fusdc_fork_resp, _ = runner.rpc("fusdc_impl_at_fork", chain, "eth_call", [{"to": fusdc_proxy, "data": "0x5c60da1b"}, hex(fork_block)], archive=True)
        feth_latest_resp, _ = runner.rpc("feth_impl_latest", chain, "eth_call", [{"to": feth_proxy, "data": "0x5c60da1b"}, "latest"])
        feth_hist_impl = slot_to_addr(feth_fork_resp.get("result"))
        fusdc_hist_impl = slot_to_addr(fusdc_fork_resp.get("result"))
        sc_comp, _ = runner.blockscout("blockscout_comptroller", chain, addr)
        sc_feth, _ = (
            runner.blockscout("blockscout_feth_hist_impl", chain, feth_hist_impl)
            if feth_hist_impl else ({}, False)
        )
        onchain = {
            "fork_block": fork_block,
            "saved_addr_contract": sc_comp.get("name"),
            "poc_fETH_127": feth_proxy,
            "poc_fETH_127_impl_at_fork": feth_hist_impl,
            "poc_fETH_127_impl_latest": slot_to_addr(feth_latest_resp.get("result")),
            "poc_fusdc_127": fusdc_proxy,
            "poc_fusdc_127_impl_at_fork": fusdc_hist_impl,
        }
        explorer = {
            "saved_addr_name": sc_comp.get("name"),
            "feth_hist_impl_name": sc_feth.get("name"),
            "feth_hist_impl_hits": find_needles_in_blockscout(sc_feth, ["doTransferOut(borrower, borrowAmount);"]),
        }
        evidence_scope = {
            "historical_block": fork_block,
            "proven_onchain_at_block": f"Tại block `{fork_block}`, `fETH_127` trỏ `CEtherDelegate` `{feth_hist_impl}` (hiện đã nâng cấp lên `{onchain['poc_fETH_127_impl_latest']}`), còn `fusdc_127` trỏ `{fusdc_hist_impl}`.",
            "proven_from_static_or_notion": f"Blockscout xác nhận `0xe16d…` là `Comptroller`, còn `CToken.sol:812` trong `{feth_hist_impl}` chứa `doTransferOut(borrower, borrowAmount);` (khớp dòng `2335` bundle).",
        }
        summary = f"Địa chỉ dataset `0xe16d…` là `Comptroller`, nhưng archive RPC tại block `{fork_block}` chứng minh PoC tấn công `fETH_127` (impl `CEtherDelegate` `{feth_hist_impl}`) và `fusdc_127` (`{fusdc_hist_impl}`). Blockscout xác nhận `CToken.sol:812` của `{feth_hist_impl}` chứa dòng lỗi `2335`."
        action = f"Đổi target sang cToken/implementation lịch sử bị khai thác (`fETH_127` impl `{feth_hist_impl}` hoặc `fusdc_127` impl `{fusdc_hist_impl}`)."

    elif name == "eth_0x0c6c80d2061afa35e160f3799411d83bdeea0a5a.sol":
        fork_block = 18_802_014
        slot_fork, _ = runner.rpc("proxy_impl_at_fork", chain, "eth_getStorageAt", [addr, EIP1967_IMPL_SLOT, hex(fork_block)], archive=True)
        slot_latest, _ = runner.rpc("proxy_impl_latest", chain, "eth_getStorageAt", [addr, EIP1967_IMPL_SLOT, "latest"])
        upgrades, upgrades_ok = runner.gooddollar_upgrades()
        hist_impl = slot_to_addr(slot_fork.get("result")) or ""
        sc_hist, _ = (
            runner.blockscout("blockscout_hist_impl", chain, hist_impl)
            if hist_impl else ({}, False)
        )
        hist_src = sc_hist.get("source_code") or ""
        hist_sig_excerpt = [
            f"{ln}: {line}"
            for ln, line in enumerate(hist_src.splitlines(), 1)
            if 221 <= ln <= 224
        ]
        onchain = {
            "fork_block": fork_block,
            "proxy_impl_at_fork": hist_impl or None,
            "proxy_latest_impl": slot_to_addr(slot_latest.get("result")),
            "saved_source_address": item.get("source_address"),
            "upgrade_history": upgrades if upgrades_ok else upgrades,
            "historical_impl_at_block_18802014": hist_impl or None,
        }
        explorer = {
            "historical_impl_name": sc_hist.get("name"),
            "historical_impl_hits": find_needles_in_blockscout(sc_hist, ["address[] calldata _stakingContracts,"]),
            "historical_collectInterest_lines_221_224": hist_sig_excerpt,
        }
        evidence_scope = {
            "historical_block": fork_block,
            "proven_onchain_at_block": f"Archive RPC tại block `{fork_block}` + log `Upgraded` chứng minh proxy `{addr}` đang trỏ `{hist_impl}` (nâng cấp từ block `18,190,480`), đến block `22,165,594` mới lên bản repo đang lưu.",
            "proven_from_static_or_notion": f"Blockscout của `{hist_impl}` dòng `221–224` là `) external {{` (không có `nonReentrant`), đối lập bản repo dòng `8756` (`) external nonReentrant {{`).",
        }
        summary = f"Archive RPC tại block hack `{fork_block}` và log `Upgraded` chứng minh proxy `0x0c6c…` đang dùng implementation `{hist_impl}` (không có `nonReentrant`), đến block `22,165,594` mới nâng cấp lên `{onchain['proxy_latest_impl']}` (bản có `nonReentrant` đang lưu)."
        action = f"Thay source trong repo bằng source implementation lịch sử `{hist_impl}` từ Blockscout."

    elif name == "arb_0x7b8b944ab2f24c829504a7a6d70fce5298f2147c.sol":
        fork_block = 211_107_441
        poc_proxy = "0x9215748657319B17fecb2b5D086A3147BFBC8613"
        sr, _ = runner.sourcify("sourcify_predy_pool", chain, addr, "all")
        libs = ((sr.get("stdJsonInput") or {}).get("settings") or {}).get("libraries") or {}
        tradelogic_addr = (libs.get("src/libraries/logic/TradeLogic.sol") or {}).get("TradeLogic")
        predy_code_resp, predy_ok = runner.rpc("target_code_at_fork", chain, "eth_getCode", [addr, hex(fork_block)], archive=True)
        predy_code = (predy_code_resp.get("result") or "").lower() if predy_ok else ""
        proxy_fork_slot, _ = runner.rpc("poc_proxy_impl_at_fork", chain, "eth_getStorageAt", [poc_proxy, EIP1967_IMPL_SLOT, hex(fork_block)], archive=True)
        proxy_latest_slot, _ = runner.rpc("poc_proxy_impl_latest", chain, "eth_getStorageAt", [poc_proxy, EIP1967_IMPL_SLOT, "latest"])
        onchain = {
            "fork_block": fork_block,
            "poc_proxy": poc_proxy,
            "poc_proxy_impl_at_fork": slot_to_addr(proxy_fork_slot.get("result")),
            "poc_proxy_latest_impl": slot_to_addr(proxy_latest_slot.get("result")),
            "target_code_bytes_at_fork": code_bytes_len(predy_code_resp, predy_ok),
            "tradelogic_linked_in_bytecode_at_fork": bool(tradelogic_addr and tradelogic_addr[2:].lower() in predy_code),
        }
        explorer = {"sourcify_match": sr.get("match"), "linked_libraries": libs}
        evidence_scope = {
            "historical_block": fork_block,
            "proven_onchain_at_block": f"Tại block PoC `{fork_block}`, proxy `{poc_proxy}` trỏ đúng `{addr}` (sau này mới nâng cấp lên `{onchain['poc_proxy_latest_impl']}`), và bytecode `{addr}` lúc đó link cứng `TradeLogic` `{tradelogic_addr}`.",
            "proven_from_static_or_notion": "Sourcify `stdJsonInput.settings.libraries` xác nhận địa chỉ `TradeLogic`; 3 dòng Notion khớp `7175, 7194, 7217` trong `TradeLogic.sol`.",
        }
        summary = f"Tại block `{fork_block}`, proxy PoC `{poc_proxy}` trỏ đúng `PredyPool` (`0x7b8b…`) và bytecode on-chain lúc đó link cứng library `TradeLogic` (`{tradelogic_addr}`, khớp Sourcify `stdJsonInput`). Cả 3 marker khớp dòng 7175, 7194, 7217."
        action = "Có thể khôi phục bằng chứng liên kết library `TradeLogic` để chấp nhận dòng 7175, 7194, 7217 cho `PredyPool`."

    elif name == "eth_0x33e690aea97e4ef25f0d140f1bf044d663091daf.sol":
        fork_block = 16_646_022
        proxy = "0xDE62E1b0edAa55aAc5ffBE21984D321706418024"
        attack_tx = "0x138daa4cbeaa3db42eefcec26e234fc2c89a4aa17d6b1870fc460b2856fd11a6"
        logic_fork, _ = runner.rpc("proxy_logic_at_fork", chain, "eth_call", [{"to": proxy, "data": "0xd7dfa0dd"}, hex(fork_block)], archive=True)
        sc_impl, _ = runner.blockscout("blockscout_logic", chain, addr)
        sc_proxy, _ = runner.blockscout("blockscout_proxy", chain, proxy)
        tx_meta, tx_ok = runner.http_get("blockscout_attack_tx", "blockscout_tx", chain, f"{BLOCKSCOUT_BASES[chain]}/transactions/{attack_tx}")
        raw_trace, trace_ok = runner.http_get(
            "blockscout_attack_raw_trace", "blockscout_raw_trace", chain, f"{BLOCKSCOUT_BASES[chain]}/transactions/{attack_tx}/raw-trace", expect_list=True
        )
        dc_traces = []
        if trace_ok and isinstance(raw_trace, list):
            for entry in raw_trace:
                act = entry.get("action") or {}
                if act.get("callType") == "delegatecall" and _same_addr(act.get("from"), proxy) and _same_addr(act.get("to"), addr):
                    dc_traces.append(entry.get("traceAddress"))
        onchain = {
            "fork_block": fork_block,
            "poc_calls_proxy": proxy,
            "proxy_logic_at_fork": slot_to_addr(logic_fork.get("result")),
            "attack_tx_hash": attack_tx,
            "attack_tx_block": tx_meta.get("block_number") if tx_ok and isinstance(tx_meta, dict) else None,
            "attack_tx_status": tx_meta.get("status") if tx_ok and isinstance(tx_meta, dict) else None,
            "attack_tx_raw_trace_count": len(raw_trace) if trace_ok and isinstance(raw_trace, list) else 0,
            "attack_tx_raw_trace_sha256": canonical_sha256(raw_trace) if trace_ok and isinstance(raw_trace, list) else None,
            "attack_tx_proxy_delegatecall_trace_addresses": dc_traces,
        }
        explorer = {
            "logic_blockscout_name": sc_impl.get("name"),
            "proxy_blockscout_name": sc_proxy.get("name"),
            "logic_hits": find_needles_in_blockscout(sc_impl, ["(bool s, ) = rr.router.call(rr.routerData);"]),
        }
        evidence_scope = {
            "historical_block": fork_block,
            "proven_onchain_at_block": f"Tại block `{fork_block}`, `DexibleProxy.logic()` trả `{addr}`; và raw-trace giao dịch hack `{attack_tx}` (block `16,646,023`, `status=ok`) chứng minh `delegatecall` từ proxy `{proxy}` tới `{addr}` tại `traceAddress` `[3, 0]` và `[3, 0, 0, 0]`.",
            "proven_from_static_or_notion": "Blockscout `Dexible` và file `.sol` dòng `3806` đều là `(bool s, ) = rr.router.call(rr.routerData);` (Notion gõ nhầm `call.(routerData)`).",
        }
        summary = f"Tại block `{fork_block}`, `DexibleProxy.logic()` trả đúng `{addr}`, và trace giao dịch hack `{attack_tx}` (block `16,646,023`) ghi nhận trực tiếp `delegatecall` từ `DexibleProxy` sang `Dexible` tại `[3, 0]`, `[3, 0, 0, 0]`. Dòng 3806 khớp (Notion gõ nhầm `call.(routerData)`)."
        action = "Có thể khôi phục chính xác về dòng 3806 nếu chấp nhận override typo `call.(routerData)` -> `call(rr.routerData)`."

    elif name == "arb_0x598c6c1cd9459f882530fc9d7da438cb74c6cb3b.sol":
        fork_block = 202_973_712
        vat_facet = "0xc6d7b37fe18a3dd007f9b1c3b339b8c6043b3ccf"
        attack_tx = "0x5d2a94785d95a740ec5f778e79ff014c880bcefec70d1a7c2440e611f84713d6"
        flash_facet_fork, _ = runner.rpc(
            "diamond_facetAddress_flash_at_fork", chain, "eth_call", [{"to": addr, "data": "0xcdffacc6a0a7930a" + "0" * 56}, hex(fork_block)], archive=True
        )
        raw_facets_fork, _ = runner.rpc(
            "diamond_facets_at_fork", chain, "eth_call", [{"to": addr, "data": "0x7a0ed627"}, hex(fork_block)], archive=True
        )
        facets_fork = decode_diamond_facets(raw_facets_fork.get("result"))
        vat_entry_fork = next((f for f in facets_fork if _same_addr(f["facet"], vat_facet)), None)
        flash_facet_latest, _ = runner.rpc(
            "diamond_facetAddress_flash_latest", chain, "eth_call", [{"to": addr, "data": "0xcdffacc6a0a7930a" + "0" * 56}, "latest"]
        )
        vat_code_resp, vat_ok = runner.rpc("vat_code_at_fork", chain, "eth_getCode", [vat_facet, hex(fork_block)], archive=True)
        vat_code = (vat_code_resp.get("result") or "").lower() if vat_ok else ""
        rcpt_resp, rcpt_ok = runner.rpc(
            "rico_attack_tx_receipt", chain, "eth_getTransactionReceipt", [attack_tx], archive=True
        )
        rcpt = (rcpt_resp.get("result") or {}) if rcpt_ok else {}
        onchain = {
            "fork_block": fork_block,
            "vat_facet": vat_facet,
            "facetAddress_for_flash_at_fork": slot_to_addr(flash_facet_fork.get("result")),
            "diamond_facets_count_at_fork": len(facets_fork),
            "vat_facet_selector_count_at_fork": vat_entry_fork["selector_count"] if vat_entry_fork else 0,
            "vat_facet_has_flash_at_fork": bool(vat_entry_fork and "0xa0a7930a" in (vat_entry_fork.get("selectors") or [])),
            "facetAddress_for_flash_latest": slot_to_addr(flash_facet_latest.get("result")),
            "vat_bytecode_at_fork_contains_flash": "a0a7930a" in vat_code,
            "attack_tx_hash": attack_tx,
            "attack_tx_receipt_status": rcpt.get("status"),
            "attack_tx_receipt_block": hex_block_to_int(rcpt.get("blockNumber")),
        }
        evidence_scope = {
            "historical_block": fork_block,
            "proven_onchain_at_block": f"Archive RPC tại block PoC `{fork_block}` chứng minh `BankDiamond.facetAddress(0xa0a7930a)` và `facets()` đều định tuyến trực tiếp `flash` tới `Vat` `{vat_facet}` (sau hack đã gỡ về `0x0`), và receipt tx `{attack_tx}` thành công tại block `{onchain['attack_tx_receipt_block']}`.",
            "proven_from_static_or_notion": "File `.sol` của `Vat` dòng `1038` khớp chính xác annotation Notion `(ok, result) = code.call(data);`.",
        }
        summary = f"Archive RPC tại block PoC `{fork_block}` chứng minh `BankDiamond.facetAddress(0xa0a7930a)` và `facets()` đều định tuyến `flash(address,bytes)` tới đúng `Vat` (`{vat_facet}`), cùng receipt giao dịch hack block `{onchain['attack_tx_receipt_block']}` (`status=0x1`). Dòng lỗi 1038 khớp chính xác."
        action = "Có thể khôi phục chính xác về dòng 1038 nhờ bằng chứng định tuyến Diamond <-> Facet tại block vụ hack."

    elif name == "arb_0x58637aaac44e2a2f190d9e1976e236d86d691542.sol":
        fork_block = 216_881_055
        poc_proxy = "0xE3E98241CB99AF7a452e94B9cf219aAa766e0869"
        slot_fork, _ = runner.rpc("poc_proxy_impl_at_fork", chain, "eth_getStorageAt", [poc_proxy, EIP1967_IMPL_SLOT, hex(fork_block)], archive=True)
        slot_latest, _ = runner.rpc("poc_proxy_impl_latest", chain, "eth_getStorageAt", [poc_proxy, EIP1967_IMPL_SLOT, "latest"])
        onchain = {
            "fork_block": fork_block,
            "poc_proxy": poc_proxy,
            "poc_proxy_impl_at_fork": slot_to_addr(slot_fork.get("result")),
            "poc_proxy_latest_impl": slot_to_addr(slot_latest.get("result")),
        }
        evidence_scope = {
            "historical_block": fork_block,
            "proven_onchain_at_block": f"Tại block PoC `{fork_block}` (và hiện tại), EIP-1967 slot của proxy `{poc_proxy}` trỏ đúng về `{addr}`.",
            "proven_from_static_or_notion": "2 marker chính (`2474`, `2620`) khớp duy nhất; marker thứ 2 (`data.`) ngắn nên khớp 8 chỗ trong `_processV3Callback`.",
        }
        summary = f"Tại block PoC `{fork_block}` (và `latest`), proxy `{poc_proxy}` trỏ đúng về `0x5863…`. Hai marker chính (`2474`, `2620`) khớp duy nhất; marker thứ 2 (`data.`) chỉ bị ngắn nên khớp 8 chỗ trong `_processV3Callback`."
        action = "Có thể khôi phục dòng 2474 & 2620 (và làm rõ dòng 2487/2492 trong `_processV3Callback`)."

    else:
        raise ValueError(f"Unhandled excluded item: {name}")

    verdict, verified_lines, correct_addr, checks = evaluate_sample_predicates(
        name, item, poc_ev, onchain, explorer, local_checks, queries
    )
    if verdict == "unresolved_verification_failed":
        failed = [k for k, v in checks.items() if not v]
        summary = f"Xác minh thất bại (fail-closed) cho `{name}` tại các điều kiện: {', '.join(failed)}."
        action = "Không chấp nhận kết luận xác minh; kiểm tra lỗi API/RPC hoặc bằng chứng không khớp trước khi cập nhật."

    return {
        "name": name,
        "project": item["project"],
        "chain": chain,
        "address": addr,
        "source_address": item.get("source_address"),
        "original_path": item["original_path"],
        "flatten_sha256": flatten_sha256,
        "verdict": verdict,
        "verdict_label": VERDICT_LABELS[verdict],
        "verified_flatten_lines": verified_lines,
        "recommended_target_address": correct_addr,
        "summary": summary,
        "recommended_action": action,
        "evidence_scope": evidence_scope,
        "verification_checks": checks,
        "external_queries": queries,
        "poc_evidence": poc_ev,
        "onchain_evidence": onchain,
        "explorer_evidence": explorer,
        "local_flatten_checks": local_checks,
    }


def render_markdown(report: dict) -> str:
    """Render concise, verifiable Vietnamese Markdown report from external_verification_20.json."""
    records = report["records"]
    counts = report["counts"]
    lines = [
        "# Kết quả xác minh độc lập 20 contract bị tách (PoC + Archive/Public RPC + Sourcify + Blockscout)",
        "",
        f"- **Schema version**: `{report['schema_version']}`",
        f"- **Thời điểm chạy xác minh (UTC)**: `{report['verified_at_utc']}`",
        f"- **Công cụ tái lập**: [`_tools/verify_excluded_external.py`](../../_tools/verify_excluded_external.py)",
        f"- **Dữ liệu máy đọc được**: [`external_verification_20.json`](external_verification_20.json)",
        f"- **Cache phản hồi gốc (gzip)**: [`{OUT_CACHE_NAME}`]({OUT_CACHE_NAME}) (`{report.get('responses_cache_sha256', '')}`)",
        "",
        "## 1. Tóm tắt kết quả xác minh",
        "",
        "| Kết luận xác minh | Số lượng | Ý nghĩa |",
        "|---|---:|---|",
        f"| **Xác minh đúng lỗi trên file `.sol` đang lưu (có dòng chính xác)** | **{counts.get('verified_on_saved_source_with_line', 0)}** | Hợp đồng tại block PoC, trace/proxy/diamond/library và dòng code trên `.sol` đều đã xác minh (bị pipeline strict loại vì typo Notion, external library/diamond chưa nối hoặc 1 marker ngắn). |",
        f"| **Xác minh lỗi có thật qua PoC, nhưng Notion không gắn marker vào thân hàm** | **{counts.get('verified_vulnerable_no_notion_inline_marker', 0)}** | `BYToken` & `BabyDogeCoin02`: PoC + bytecode tại block fork chứng minh contract bị hack, nhưng trang Notion không có annotation dòng lỗi mới trong source. |",
        f"| **Lỗi có thật nhưng repo lưu sai contract / sai phiên bản implementation** | **{counts.get('wrong_contract_or_impl_saved', 0)}** | `SafeMoon`, `Uranium`, `PancakeBunny`, `RL Token`, `Rari Capital`, `GoodDollar`: đã xác minh địa chỉ/implementation đúng tại block PoC bằng archive RPC / Sourcify / Blockscout. |",
        f"| **Xác nhận là bản đã vá lỗi (không vulnerable)** | **{counts.get('confirmed_fixed_not_vulnerable', 0)}** | `GYMNetwork (0xb131…)`: tại block PoC proxy vẫn trỏ `0x0288…`; Notion ghi 'Bug fixed', dòng 1925 có `onlyBank`. Phải loại vĩnh viễn. |",
        f"| **Chưa xác minh được (lỗi API/RPC hoặc bằng chứng không khớp)** | **{counts.get('unresolved_verification_failed', 0)}** | Bất kỳ lỗi truy vấn hoặc bằng chứng phủ định nào đều bị giữ ở trạng thái unresolved. |",
        f"| **Tổng cộng** | **{len(records)}** | |",
        "",
        "## 2. Bảng tổng hợp 20 contract sau khi xác minh",
        "",
        "| # | Project | Chain | Địa chỉ trong dataset | Kết luận xác minh | Dòng `.sol` xác minh / Địa chỉ đúng | Bằng chứng xác minh chính |",
        "|---:|---|---|---|---|---|---|",
    ]
    for i, r in enumerate(records, 1):
        lines_str = ", ".join(str(x) for x in r["verified_flatten_lines"]) if r["verified_flatten_lines"] else "—"
        if r["verdict"] == "wrong_contract_or_impl_saved" and r["recommended_target_address"]:
            addr_note = f"Đổi target -> `{r['recommended_target_address']}`" + (f" (flatten dòng `{lines_str}`)" if r["verified_flatten_lines"] else "")
        elif r["verified_flatten_lines"]:
            addr_note = f"Dòng `{lines_str}`"
        else:
            addr_note = "Chưa xác minh" if r["verdict"] == "unresolved_verification_failed" else "Loại (đã vá)"
        lines.append(
            f"| {i} | [{r['project']}](#{i}-{r['project'].lower().replace(' ', '-')}-{r['address'][:10].lower()}) "
            f"| `{r['chain']}` | `{r['address']}` | {r['verdict_label']} | {addr_note} | {r['summary'].replace('|', '\\|')} |"
        )

    lines.extend([
        "",
        "## 3. Phương án cập nhật dataset cho Founder quyết định",
        "",
        "1. **Giữ nguyên 52 mẫu (chuẩn zero-guesswork)**: Không sửa dữ liệu sạch hiện có.",
        "2. **Khôi phục thêm 11 mẫu đã xác minh trên chính source hiện tại → 63/72**: Thêm override có kiểm chứng cho nhóm 8 mẫu typo/cú pháp/tên biến (`GYMNetwork 0x0288…`, `Templedao`, `MBC`, `LegendaryMoneyMonNft`, `DYNA`, `HundredFinance`, `Swapos V2`, `Dexible` — kèm bằng chứng `logic()` tại block `16,646,022` & `delegatecall` trace `[3,0]`, `[3,0,0,0]`), `PredyFinance` (external library `TradeLogic` + proxy tại block `211,107,441`), `Rico` (Diamond `facetAddress(flash)` -> `Vat` tại block `202,973,712`) và `MixedSwapRouter` (2 marker duy nhất).",
        "3. **Hoàn thiện luôn 6 mẫu sai contract/implementation (nhưng vẫn loại `#2 GYMNetwork 0xb131…` đã vá) → 69/72 (hoặc 71/72 nếu tính cả `BYToken`, `BabyDogeCoin02` theo PoC)**: Cập nhật đúng target/implementation lịch sử từ Sourcify/Blockscout/archive RPC cho `SafeMoon` (`0xeb11a0…` tại block `26,864,889`), `GoodDollar` (`0x4a37a8…` tại block `18,802,014`), `Uranium` (`UraniumPair`), `PancakeBunny` (`PriceCalculatorBSCV1` `0x81ef2bc1…` tại block `7,556,330`), `RL Token` (`0x335ddc…`), `Rari Capital` (`fETH_127` impl lịch sử `0xd77e28a1…` tại block `14,684,813`).",
        "",
        "## 4. Chi tiết bằng chứng từng mẫu (`#1` → `#20`)",
        "",
    ])

    for i, r in enumerate(records, 1):
        scope = r["evidence_scope"]
        ok_q = sum(1 for q in r["external_queries"] if q.get("ok"))
        lines.append(f"### #{i}. {r['project']} (`{r['address'][:10]}`)")
        lines.append("")
        lines.append(f"- **Kết luận**: `{r['verdict']}` — {r['verdict_label']}")
        lines.append(f"- **Tóm tắt**: {r['summary']}")
        lines.append(f"- **Hành động đề xuất**: {r['recommended_action']}")
        lines.append(f"- **Phạm vi bằng chứng (`block {scope['historical_block']}`)**:")
        lines.append(f"  - On-chain tại block: {scope['proven_onchain_at_block']}")
        lines.append(f"  - Tĩnh / Notion / Explorer: {scope['proven_from_static_or_notion']}")
        lines.append(f"- **Truy vấn ngoài**: `{ok_q}/{len(r['external_queries'])} OK` | **Predicates**: `{sum(1 for v in r['verification_checks'].values() if v)}/{len(r['verification_checks'])} PASS`")
        lines.append(f"- **PoC (`inputs.json`)**: `{r['poc_evidence']['poc_key']}` | `target_in_poc={r['poc_evidence']['target_in_poc']}` | `fork={r['poc_evidence']['fork_calls']}` | `tx={r['poc_evidence']['tx_hashes_in_poc']}`")
        if r["onchain_evidence"]:
            lines.append(f"- **On-chain RPC**: `{json.dumps(r['onchain_evidence'], ensure_ascii=False)}`")
        if r["explorer_evidence"]:
            lines.append(f"- **Sourcify / Blockscout**: `{json.dumps(r['explorer_evidence'], ensure_ascii=False)}`")
        if r["local_flatten_checks"]:
            lines.append("- **Kiểm tra dòng trong `.sol` đang lưu**:")
            for chk in r["local_flatten_checks"]:
                status = "MATCH" if chk["matched"] else "MISMATCH"
                lines.append(f"  - Dòng `{chk['line']}` [{status}]: `{chk['actual']}`")
        lines.append("")

    lines.extend([
        "## 5. Lệnh tái lập",
        "",
        "```sh",
        "python3 _tools/verify_excluded_external.py          # chạy lại live qua PoC + Archive/Public RPC + Sourcify + Blockscout",
        "python3 _tools/verify_excluded_external.py --check  # kiểm tra offline toàn diện tính nhất quán và bằng chứng",
        "```",
        "",
    ])
    return "\n".join(lines)


def serialize_response_cache(entries: list[dict]) -> bytes:
    """Serialize raw HTTP/RPC responses into a deterministic gzipped JSON archive."""
    payload = {
        "schema_version": 3,
        "total_entries": len(entries),
        "entries": entries,
    }
    raw_bytes = (json.dumps(payload, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    return gzip.compress(raw_bytes, compresslevel=6, mtime=0)


def load_and_verify_response_cache(cache_path: Path, expected_sha256: object) -> list[dict]:
    """Load gzipped raw response archive and verify file hash plus per-entry request/response hashes."""
    if not isinstance(expected_sha256, str) or len(expected_sha256) != 64:
        raise ValueError(f"Invalid responses_cache_sha256: {expected_sha256}")
    if not cache_path.is_file():
        raise ValueError(f"Missing response cache file: {cache_path}")
    cache_bytes = cache_path.read_bytes()
    if sha256_bytes(cache_bytes) != expected_sha256:
        raise ValueError("responses_cache_sha256 mismatch against gzipped cache file")

    try:
        cache_obj = json.loads(gzip.decompress(cache_bytes).decode("utf-8"))
    except Exception as exc:  # noqa: BLE001
        raise ValueError(f"Corrupt gzipped response cache: {exc}") from exc

    if not isinstance(cache_obj, dict) or cache_obj.get("schema_version") != 3:
        raise ValueError("Invalid response cache schema_version")
    entries = cache_obj.get("entries")
    if not isinstance(entries, list) or cache_obj.get("total_entries") != len(entries):
        raise ValueError("Invalid response cache entries/total_entries")

    seen_labels: set[tuple[str, str]] = set()
    required_keys = (
        "sample",
        "label",
        "kind",
        "chain",
        "url",
        "method",
        "request",
        "response",
        "request_sha256",
        "response_sha256",
    )
    for idx, entry in enumerate(entries):
        if not isinstance(entry, dict):
            raise ValueError(f"Non-dict cache entry #{idx}")
        for key in required_keys:
            if key not in entry:
                raise ValueError(f"Missing key {key} in cache entry #{idx}")
        pair = (entry["sample"], entry["label"])
        if pair in seen_labels:
            raise ValueError(f"Duplicate cache entry for {pair}")
        seen_labels.add(pair)
        if request_sha256(entry["url"], entry["method"], entry["request"]) != entry["request_sha256"]:
            raise ValueError(f"Cache request_sha256 mismatch for {pair}")
        if canonical_sha256(entry["response"]) != entry["response_sha256"]:
            raise ValueError(f"Cache response_sha256 mismatch for {pair}")
    return entries


def _validate_queries_schema(queries: object, name: str) -> None:
    if not isinstance(queries, list) or not queries:
        raise ValueError(f"Missing or empty external_queries for {name}")
    seen_labels: set[str] = set()
    for idx, q in enumerate(queries):
        if not isinstance(q, dict):
            raise ValueError(f"Non-dict query #{idx} for {name}")
        for key in ("label", "kind", "chain", "url", "method", "ok", "status_code", "error", "request_sha256", "response_sha256"):
            if key not in q:
                raise ValueError(f"Missing query key {key} in query #{idx} for {name}")
        if q["label"] in seen_labels:
            raise ValueError(f"Duplicate query label {q['label']} for {name}")
        seen_labels.add(q["label"])
        if not isinstance(q["ok"], bool):
            raise ValueError(f"Non-bool ok in query #{idx} for {name}")
        if not isinstance(q["request_sha256"], str) or len(q["request_sha256"]) != 64:
            raise ValueError(f"Invalid request_sha256 in query {q['label']} for {name}")
        chain = q["chain"]
        if chain not in RPCS:
            raise ValueError(f"Unknown chain {chain} in query {q['label']} for {name}")
        if q["kind"] == "rpc":
            for key in ("rpc_method", "params", "block_tag"):
                if key not in q:
                    raise ValueError(f"Missing RPC query key {key} in query #{idx} for {name}")
            if q["url"] not in ([RPCS[chain]] + ARCHIVE_RPCS[chain]):
                raise ValueError(f"Unexpected RPC URL {q['url']} for chain {chain} in {name}")
            expected_tag = extract_rpc_block_tag(q["rpc_method"], q["params"])
            if q["block_tag"] != expected_tag:
                raise ValueError(f"block_tag mismatch in {name} {q['label']}: {q['block_tag']} != {expected_tag}")
        if q["ok"]:
            digest = q["response_sha256"]
            if not isinstance(digest, str) or len(digest) != 64 or q["error"] is not None:
                raise ValueError(f"Invalid ok query metadata for {q['label']} in {name}")


REPLAY_COMPARED_FIELDS = (
    "flatten_sha256",
    "verdict",
    "verdict_label",
    "verified_flatten_lines",
    "recommended_target_address",
    "summary",
    "recommended_action",
    "evidence_scope",
    "verification_checks",
    "external_queries",
    "poc_evidence",
    "onchain_evidence",
    "explorer_evidence",
    "local_flatten_checks",
)


def validate_report(
    root: Path,
    report: dict,
    md_text: str,
    *,
    allow_unresolved: bool = False,
    cache_entries: list[dict] | None = None,
) -> None:
    """Zero-trust offline verification with full replay against the hash-bound raw response cache."""
    evidence_dir = root / "smartbugs_format" / "notion_marked_evidence"
    excluded_path = evidence_dir / INITIAL_EXCLUDED_NAME
    inputs_path = evidence_dir / "inputs.json"

    excluded_bytes = excluded_path.read_bytes()
    inputs_bytes = inputs_path.read_bytes()
    excluded = json.loads(excluded_bytes.decode("utf-8"))
    inputs = json.loads(inputs_bytes.decode("utf-8"))

    if report.get("schema_version") != 3:
        raise ValueError(f"Expected schema_version 3, got {report.get('schema_version')}")
    if report.get("excluded_sha256") != sha256_bytes(excluded_bytes):
        raise ValueError("excluded_sha256 mismatch against excluded.json")
    if report.get("inputs_sha256") != sha256_bytes(inputs_bytes):
        raise ValueError("inputs_sha256 mismatch against inputs.json")
    if report.get("responses_cache_path") != OUT_CACHE_NAME:
        raise ValueError(f"responses_cache_path mismatch: {report.get('responses_cache_path')}")

    if cache_entries is None:
        cache_entries = load_and_verify_response_cache(
            evidence_dir / OUT_CACHE_NAME,
            report.get("responses_cache_sha256"),
        )
    cache_index: dict[tuple[str, str, str, str], dict] = {}
    for entry in cache_entries:
        ckey = (entry["sample"], entry["url"], entry["method"], entry["request_sha256"])
        if ckey in cache_index:
            raise ValueError(f"Duplicate cache lookup key: {ckey}")
        cache_index[ckey] = entry
    used_cache_keys: set[tuple[str, str, str, str]] = set()

    records = report.get("records")
    if not isinstance(records, list) or len(records) != len(excluded) or len(records) != 20:
        raise ValueError(f"Expected 20 records, got {len(records) if isinstance(records, list) else None} vs excluded {len(excluded)}")
    if report.get("total") != len(records):
        raise ValueError(f"total mismatch: {report.get('total')} vs {len(records)}")

    expected_counts: dict[str, int] = {}
    for i, (r, ex) in enumerate(zip(records, excluded), 1):
        name = ex["name"]
        for fld in ("name", "project", "chain", "address", "original_path", "source_address"):
            if r.get(fld) != ex.get(fld):
                raise ValueError(f"Identity mismatch on field {fld} for #{i} {name}: {r.get(fld)} != {ex.get(fld)}")

        smartbugs_dir = (root / "smartbugs_format").resolve()
        sol_path = (smartbugs_dir / ex["original_path"]).resolve()
        if not sol_path.is_relative_to(smartbugs_dir) or not sol_path.is_file():
            raise ValueError(f"Invalid or missing Solidity file for {name}: {ex['original_path']}")

        actual_sol_sha = sha256_bytes(sol_path.read_bytes())
        if r.get("flatten_sha256") != actual_sol_sha or actual_sol_sha != ex.get("flatten_sha256"):
            raise ValueError(f"flatten_sha256 mismatch for {name}")

        poc_ev = parse_poc_evidence(ex, inputs)
        poc_entry = inputs.get("pocs", {}).get(poc_ev["poc_key"])
        if not isinstance(poc_entry, dict) or "text" not in poc_entry:
            raise ValueError(f"Missing PoC text in inputs.json for {name}: {poc_ev['poc_key']}")
        actual_poc_sha = sha256_bytes(poc_entry["text"].encode("utf-8"))
        if actual_poc_sha != ex.get("poc_sha256") or r.get("poc_evidence") != poc_ev:
            raise ValueError(f"poc_evidence / poc_sha256 mismatch for {name}")

        recomputed_local = flatten_line_check(ex, SAMPLE_LINE_SPECS[name], root=root)
        if r.get("local_flatten_checks") != recomputed_local:
            raise ValueError(f"local_flatten_checks mismatch against disk .sol for {name}")

        _validate_queries_schema(r.get("external_queries"), name)

        scope = r.get("evidence_scope")
        if not isinstance(scope, dict) or not isinstance(scope.get("historical_block"), int):
            raise ValueError(f"Missing/invalid evidence_scope.historical_block for {name}")
        for skey in ("proven_onchain_at_block", "proven_from_static_or_notion"):
            if not isinstance(scope.get(skey), str) or not scope[skey].strip():
                raise ValueError(f"Missing evidence_scope.{skey} for {name}")

        def replay_transport(url: str, data: dict | None = None, *, _sample: str = name) -> dict | list:
            method = "POST" if data is not None else "GET"
            req_sha = request_sha256(url, method, data)
            ckey = (_sample, url, method, req_sha)
            entry = cache_index.get(ckey)
            if entry is None:
                return {"_error": f"No cached response for {_sample} {method} {url} ({req_sha[:12]})", "_status": None}
            used_cache_keys.add(ckey)
            return copy.deepcopy(entry["response"])

        replayed = verify_sample(ex, inputs, root=root, transport=replay_transport)
        for field in REPLAY_COMPARED_FIELDS:
            if r.get(field) != replayed.get(field):
                raise ValueError(f"Offline replay mismatch on '{field}' for {name}")

        matched_lines = {c["line"] for c in recomputed_local if c["matched"]}
        if not set(replayed["verified_flatten_lines"]).issubset(matched_lines):
            raise ValueError(f"verified_flatten_lines not backed by matched local checks for {name}")

        if not allow_unresolved:
            if replayed["verdict"] == "unresolved_verification_failed":
                raise ValueError(f"Unresolved sample not permitted in verified report: {name}")
            if not all(q["ok"] for q in replayed["external_queries"]):
                raise ValueError(f"Failed external query present in verified report for {name}")
            if not any(q.get("kind") == "rpc" and q.get("block_tag") not in (None, "latest", "receipt") for q in replayed["external_queries"]):
                raise ValueError(f"Missing block-specific historical RPC query for {name}")

        expected_counts[replayed["verdict"]] = expected_counts.get(replayed["verdict"], 0) + 1

    if not allow_unresolved and len(used_cache_keys) != len(cache_index):
        raise ValueError(f"Unreferenced entries in response cache: used {len(used_cache_keys)} vs total {len(cache_index)}")

    if report.get("counts") != expected_counts:
        raise ValueError(f"counts mismatch: {report.get('counts')} vs expected {expected_counts}")

    expected_md = render_markdown(report)
    if md_text != expected_md:
        raise ValueError("EXTERNAL_VERIFICATION_20.md does not match render_markdown(report)")


def check_existing(root: Path = ROOT) -> None:
    """Offline consistency and integrity verification for saved verification artifacts."""
    evidence_dir = root / "smartbugs_format" / "notion_marked_evidence"
    report = json.loads((evidence_dir / "external_verification_20.json").read_text(encoding="utf-8"))
    md_text = (evidence_dir / "EXTERNAL_VERIFICATION_20.md").read_text(encoding="utf-8")
    validate_report(root, report, md_text, allow_unresolved=False)
    print(f"OK: {len(report['records'])}/20 verified records valid (offline replay passed); counts={report['counts']}")


def build_and_write_report(root: Path = ROOT) -> dict:
    """Run live verification across all 20 excluded items; fail closed without overwriting on error."""
    evidence_dir = root / "smartbugs_format" / "notion_marked_evidence"
    excluded_path = evidence_dir / INITIAL_EXCLUDED_NAME
    inputs_path = evidence_dir / "inputs.json"
    out_json_path = evidence_dir / "external_verification_20.json"
    out_cache_path = evidence_dir / OUT_CACHE_NAME
    out_md_path = evidence_dir / "EXTERNAL_VERIFICATION_20.md"

    excluded_bytes = excluded_path.read_bytes()
    inputs_bytes = inputs_path.read_bytes()
    excluded = json.loads(excluded_bytes.decode("utf-8"))
    inputs = json.loads(inputs_bytes.decode("utf-8"))

    raw_entries: list[dict] = []
    records = []
    for idx, item in enumerate(excluded, 1):
        print(f"[{idx:2d}/{len(excluded)}] Verifying {item['project']} ({item['chain']} {item['address'][:10]})...", flush=True)
        records.append(verify_sample(item, inputs, root=root, raw_collector=raw_entries))

    unresolved = [r for r in records if r["verdict"] == "unresolved_verification_failed"]
    if unresolved:
        details = "; ".join(
            f"{r['name']} (failed={[k for k, v in r['verification_checks'].items() if not v]})"
            for r in unresolved
        )
        raise RuntimeError(f"Refusing to overwrite saved report because {len(unresolved)} sample(s) failed verification: {details}")

    counts: dict[str, int] = {}
    for r in records:
        counts[r["verdict"]] = counts.get(r["verdict"], 0) + 1

    cache_gz = serialize_response_cache(raw_entries)
    report = {
        "schema_version": 3,
        "verified_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "excluded_sha256": sha256_bytes(excluded_bytes),
        "inputs_sha256": sha256_bytes(inputs_bytes),
        "responses_cache_path": OUT_CACHE_NAME,
        "responses_cache_sha256": sha256_bytes(cache_gz),
        "total": len(records),
        "counts": counts,
        "records": records,
    }
    md_text = render_markdown(report)
    validate_report(root, report, md_text, allow_unresolved=False, cache_entries=raw_entries)

    out_cache_path.write_bytes(cache_gz)
    out_json_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    out_md_path.write_text(md_text, encoding="utf-8")
    check_existing(root=root)
    return report


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true", help="Verify existing external verification artifacts offline.")
    args = ap.parse_args()

    if args.check:
        check_existing()
        return

    try:
        build_and_write_report(ROOT)
    except RuntimeError as exc:
        print(f"ERROR: {exc}")
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
