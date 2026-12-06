#!/usr/bin/env python3
"""Capture read-only historical archive JSON-RPC binding proofs for indirect targets.

Performs read-only eth_getStorageAt, eth_call, eth_getCode, and
eth_getTransactionReceipt requests at the exact PoC fork block (and attack tx
where applicable). Relation responses are retained in full; large runtime
bytecodes and attack receipts use explicit summaries. These summaries do not
prove compiled-source/runtime bytecode equality.
Never sends transactions or replays exploits.
"""
from datetime import datetime, timezone
import argparse
import hashlib
import json
from pathlib import Path
import time
import urllib.request

EIP1967_IMPL_SLOT = "0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc"
ETH_RPC = "https://eth.drpc.org"
BSC_RPC = "https://bsc-mainnet.public.blastapi.io"
ARB_RPC = "https://arbitrum-one.public.blastapi.io"
AVAX_RPC = "https://api.avax.network/ext/bc/C/rpc"
POLY_RPC = "https://polygon.drpc.org"
OUT_DEFAULT = Path("report/notion_taxonomy_2026-12-06/historical_bindings_raw.json")


def rpc_call(url, method, params, req_id=1, retries=4):
    payload = {"jsonrpc": "2.0", "id": req_id, "method": method, "params": params}
    body = json.dumps(payload).encode("utf-8")
    last_err = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(
                url,
                data=body,
                headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"},
            )
            with urllib.request.urlopen(req, timeout=25) as resp:
                raw_resp = json.loads(resp.read().decode("utf-8"))
            if "error" in raw_resp:
                raise RuntimeError(f"RPC error {method}: {raw_resp['error']}")
            return payload, raw_resp
        except Exception as exc:
            last_err = exc
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"Failed RPC {method} on {url}: {last_err}")


def summarize_code_envelope(step, req, resp):
    hex_code = resp.get("result") or "0x"
    raw = bytes.fromhex(hex_code[2:]) if hex_code.startswith("0x") else b""
    digest = hashlib.sha256(raw).hexdigest()
    # Keep full raw result for small proxy/wallet bytecodes <= 4KB; summarize larger runtime bytecodes.
    if len(raw) <= 4096:
        stored_resp = resp
    else:
        stored_resp = {
            "jsonrpc": resp.get("jsonrpc", "2.0"),
            "id": resp.get("id"),
            "result_summary": {
                "code_length_bytes": len(raw),
                "code_sha256": digest,
                "code_prefix_hex": hex_code[:66],
            },
        }
    return {
        "step": step,
        "request": req,
        "response": stored_resp,
    }, {"length_bytes": len(raw), "sha256": digest, "hex": hex_code}


def addr_from_word(word_hex):
    clean = (word_hex or "").lower().removeprefix("0x")
    if len(clean) != 64:
        raise ValueError(f"Expected 32-byte word, got: {word_hex}")
    return "0x" + clean[-40:]


def capture_simple_slot(sample_id, project, chain, rpc_url, blk, entrypoint, slot, expected, relation_kind):
    bhex = hex(blk)
    envelopes = []
    req, resp = rpc_call(rpc_url, "eth_getStorageAt", [entrypoint, slot, bhex], 1)
    envelopes.append({"step": "proxy_storage_slot", "request": req, "response": resp})
    resolved = addr_from_word(resp["result"])
    req, resp = rpc_call(rpc_url, "eth_getCode", [expected, bhex], 2)
    env, impl_info = summarize_code_envelope("implementation_code", req, resp)
    envelopes.append(env)
    return {
        "sample_id": sample_id,
        "project": project,
        "chain": chain,
        "rpc_endpoint": rpc_url,
        "observed_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "block_number": blk,
        "block_hex": bhex,
        "relation_kind": relation_kind,
        "entrypoint_address": entrypoint,
        "storage_slot": slot,
        "expected_source_address": expected,
        "resolved_address": resolved,
        "binding_match": (resolved == expected.lower() and impl_info["length_bytes"] > 0),
        "implementation_code": {"address": expected, "length_bytes": impl_info["length_bytes"], "sha256": impl_info["sha256"]},
        "envelopes": envelopes,
    }


def capture_impl_getter(sample_id, project, chain, rpc_url, blk, entrypoint, expected, relation_kind="custom_implementation_getter_proxy"):
    bhex = hex(blk)
    envelopes = []
    req, resp = rpc_call(rpc_url, "eth_call", [{"to": entrypoint, "data": "0x5c60da1b"}, bhex], 1)
    envelopes.append({"step": "proxy_implementation_getter", "request": req, "response": resp})
    resolved = addr_from_word(resp["result"])
    req, resp = rpc_call(rpc_url, "eth_getCode", [expected, bhex], 2)
    env, impl_info = summarize_code_envelope("implementation_code", req, resp)
    envelopes.append(env)
    return {
        "sample_id": sample_id,
        "project": project,
        "chain": chain,
        "rpc_endpoint": rpc_url,
        "observed_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "block_number": blk,
        "block_hex": bhex,
        "relation_kind": relation_kind,
        "entrypoint_address": entrypoint,
        "expected_source_address": expected,
        "resolved_address": resolved,
        "binding_match": (resolved == expected.lower() and impl_info["length_bytes"] > 0),
        "implementation_code": {"address": expected, "length_bytes": impl_info["length_bytes"], "sha256": impl_info["sha256"]},
        "envelopes": envelopes,
    }


def capture_all():
    records = []

    # 1. Nomad Bridge (eth @ 15259100)
    blk = 15259100
    bhex = hex(blk)
    envelopes = []
    req, resp = rpc_call(ETH_RPC, "eth_getCode", ["0x5d94309e5a0090b165fa4181519701637b6daeba", bhex], 1)
    env, proxy_info = summarize_code_envelope("proxy_bytecode_embeds_beacon", req, resp)
    envelopes.append(env)
    beacon_addr = "0x0876dfe4acae0e1c0a43302716483f5752298b71"
    if beacon_addr[2:] not in proxy_info["hex"].lower():
        raise ValueError("Nomad proxy code does not embed expected beacon address")

    req, resp = rpc_call(ETH_RPC, "eth_getStorageAt", [beacon_addr, "0x0", bhex], 2)
    envelopes.append({"step": "beacon_slot0_implementation", "request": req, "response": resp})
    impl_from_slot = addr_from_word(resp["result"])

    req, resp = rpc_call(ETH_RPC, "eth_call", [{"to": beacon_addr, "data": "0x"}, bhex], 3)
    envelopes.append({"step": "beacon_fallback_implementation", "request": req, "response": resp})
    impl_from_call = addr_from_word(resp["result"])

    req, resp = rpc_call(ETH_RPC, "eth_call", [{"to": "0x5d94309e5a0090b165fa4181519701637b6daeba", "data": "0x71bfb7b8" + "0" * 64}, bhex], 4)
    envelopes.append({"step": "proxy_confirmAt_zero", "request": req, "response": resp})

    req, resp = rpc_call(ETH_RPC, "eth_call", [{"to": "0x5d94309e5a0090b165fa4181519701637b6daeba", "data": "0xa3f81d68" + "0" * 64}, bhex], 5)
    envelopes.append({"step": "proxy_acceptableRoot_zero", "request": req, "response": resp})

    expected = "0xb92336759618f55bd0f8313bd843604592e27bd8"
    req, resp = rpc_call(ETH_RPC, "eth_getCode", [expected, bhex], 6)
    env, impl_info = summarize_code_envelope("implementation_code", req, resp)
    envelopes.append(env)

    records.append({
        "sample_id": "eth_0xb92336759618f55bd0f8313bd843604592e27bd8.sol",
        "project": "Nomad Bridge",
        "chain": "eth",
        "rpc_endpoint": ETH_RPC,
        "observed_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "block_number": blk,
        "block_hex": bhex,
        "relation_kind": "upgrade_beacon_proxy_to_implementation",
        "entrypoint_address": "0x5d94309e5a0090b165fa4181519701637b6daeba",
        "beacon_address": beacon_addr,
        "expected_source_address": expected,
        "resolved_address": impl_from_slot,
        "binding_match": (impl_from_slot == impl_from_call == expected and impl_info["length_bytes"] > 0),
        "implementation_code": {"address": expected, "length_bytes": impl_info["length_bytes"], "sha256": impl_info["sha256"]},
        "envelopes": envelopes,
    })

    # 2. SNOOD (eth @ 14983660)
    records.append(capture_simple_slot(
        "eth_0xeac2a259f3ebb8fd1097aeccaa62e73b6e43d5bf.sol", "SNOOD", "eth", ETH_RPC,
        14983660, "0xd45740ab9ec920bedbd9bab2e863519e59731941", EIP1967_IMPL_SLOT,
        "0xeac2a259f3ebb8fd1097aeccaa62e73b6e43d5bf", "eip1967_proxy_to_implementation",
    ))

    # 3. Omni NFT (eth @ 15114361)
    blk = 15114361
    bhex = hex(blk)
    expected = "0x4e21f48add00e579b774cdad1656c6625c280381"
    envelopes = []
    calldata = "0x35ea6a75" + "0" * 24 + "8a90cab2b38dba80c64b7734e58ee1db38b8992e"
    req, resp = rpc_call(ETH_RPC, "eth_call", [{"to": "0xebe72cdafebc1abf26517dd64b28762df77912a9", "data": calldata}, bhex], 1)
    envelopes.append({"step": "pool_getReserveData_doodles", "request": req, "response": resp})
    raw_hex = resp["result"][2:]
    words = [raw_hex[64 * i:64 * (i + 1)] for i in range(len(raw_hex) // 64)]
    ntoken_proxy = "0x" + words[9][-40:].lower()
    req, resp = rpc_call(ETH_RPC, "eth_getStorageAt", [ntoken_proxy, EIP1967_IMPL_SLOT, bhex], 2)
    envelopes.append({"step": "ntoken_proxy_eip1967_impl_slot", "request": req, "response": resp})
    resolved = addr_from_word(resp["result"])
    req, resp = rpc_call(ETH_RPC, "eth_getCode", [expected, bhex], 3)
    env, impl_info = summarize_code_envelope("implementation_code", req, resp)
    envelopes.append(env)
    records.append({
        "sample_id": "eth_0x4e21f48add00e579b774cdad1656c6625c280381.sol",
        "project": "Omni NFT",
        "chain": "eth",
        "rpc_endpoint": ETH_RPC,
        "observed_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "block_number": blk,
        "block_hex": bhex,
        "relation_kind": "pool_getReserveData_word9_to_ntoken_eip1967_impl",
        "entrypoint_address": "0xebe72cdafebc1abf26517dd64b28762df77912a9",
        "decoded_ntoken_proxy": ntoken_proxy,
        "expected_source_address": expected,
        "resolved_address": resolved,
        "binding_match": (resolved == expected and impl_info["length_bytes"] > 0),
        "implementation_code": {"address": expected, "length_bytes": impl_info["length_bytes"], "sha256": impl_info["sha256"]},
        "envelopes": envelopes,
    })

    # 4. Orion Protocol (eth @ 16542147 + attack tx receipt @ 16542148)
    blk = 16542147
    bhex = hex(blk)
    expected = "0x420a50a62b17c18b36c64478784536ba980feac8"
    envelopes = []
    req, resp = rpc_call(ETH_RPC, "eth_getStorageAt", ["0xb5599f568d3f3e6113b286d010d2bca40a7745aa", EIP1967_IMPL_SLOT, bhex], 1)
    envelopes.append({"step": "exchange_proxy_eip1967_impl_slot", "request": req, "response": resp})
    exchange_impl = addr_from_word(resp["result"])

    req, resp = rpc_call(ETH_RPC, "eth_call", [{"to": "0xb5599f568d3f3e6113b286d010d2bca40a7745aa", "data": "0xcd118f80"}, bhex], 2)
    envelopes.append({"step": "exchange_proxy_poolFunctionality_getter", "request": req, "response": resp})
    resolved = addr_from_word(resp["result"])

    tx_hash = "0xa6f63fcb6bec8818864d96a5b1bb19e8bd85ee37b2cc916412e720988440b2aa"
    req, resp = rpc_call(ETH_RPC, "eth_getTransactionReceipt", [tx_hash], 3)
    rcpt = resp["result"]
    matching_logs = [lg for lg in rcpt.get("logs", []) if lg.get("address", "").lower() == expected]
    envelopes.append({
        "step": "attack_tx_receipt_filtered_logs",
        "request": req,
        "response": {
            "jsonrpc": resp.get("jsonrpc", "2.0"),
            "id": resp.get("id"),
            "result_summary": {
                "transactionHash": rcpt.get("transactionHash"),
                "blockNumber": rcpt.get("blockNumber"),
                "status": rcpt.get("status"),
                "to": rcpt.get("to"),
                "total_logs": len(rcpt.get("logs", [])),
                "matching_poolFunctionality_logs": matching_logs,
            },
        },
    })

    req, resp = rpc_call(ETH_RPC, "eth_getCode", [expected, bhex], 4)
    env, impl_info = summarize_code_envelope("module_code", req, resp)
    envelopes.append(env)
    records.append({
        "sample_id": "eth_0x420a50a62b17c18b36c64478784536ba980feac8.sol",
        "project": "Orion Protocol",
        "chain": "eth",
        "rpc_endpoint": ETH_RPC,
        "observed_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "block_number": blk,
        "block_hex": bhex,
        "relation_kind": "exchange_proxy_module_getter_and_tx_receipt",
        "entrypoint_address": "0xb5599f568d3f3e6113b286d010d2bca40a7745aa",
        "exchange_implementation": exchange_impl,
        "expected_source_address": expected,
        "resolved_address": resolved,
        "binding_match": (resolved == expected and len(matching_logs) > 0 and impl_info["length_bytes"] > 0),
        "implementation_code": {"address": expected, "length_bytes": impl_info["length_bytes"], "sha256": impl_info["sha256"]},
        "envelopes": envelopes,
    })

    # 5. HPAY (bsc @ 22280853 == 0x153fa95)
    records.append(capture_simple_slot(
        "bsc_0xe9bc03ef08e991a99f1bd095a8590499931dcc30.sol", "HPAY", "bsc", BSC_RPC,
        22280853, "0xf8bc1434f3c5a7af0be18c00c675f7b034a002f0", EIP1967_IMPL_SLOT,
        "0xe9bc03ef08e991a99f1bd095a8590499931dcc30", "eip1967_proxy_to_implementation",
    ))

    # 6. XBridge (eth @ 19723700 == 0x12cf5b4)
    records.append(capture_impl_getter(
        "eth_0x354cca2f55dde182d36fe34d673430e226a3cb8c.sol", "XBridge", "eth", ETH_RPC,
        19723700, "0x47ddb6a433b76117a98fbeab5320d8b67d468e31",
        "0x354cca2f55dde182d36fe34d673430e226a3cb8c",
    ))

    # 7. Parity Multisig Jul 2017 (eth @ 4043799 == 0x3db417)
    blk = 4043799
    bhex = hex(blk)
    expected = "0xbec591de75b8699a3ba52f073428822d0bfc0d7e"
    lib_addr = "0xa657491c1e7f16adb39b9b60e87bbb8d93988bc3"
    envelopes = []
    req, resp = rpc_call(ETH_RPC, "eth_getCode", [expected, bhex], 1)
    env, wallet_info = summarize_code_envelope("wallet_code_embeds_library", req, resp)
    envelopes.append(env)
    req, resp = rpc_call(ETH_RPC, "eth_getCode", [lib_addr, bhex], 2)
    env, lib_info = summarize_code_envelope("hardcoded_wallet_library_code", req, resp)
    envelopes.append(env)
    records.append({
        "sample_id": "eth_0xbec591de75b8699a3ba52f073428822d0bfc0d7e.sol",
        "project": "Parity Multisig",
        "chain": "eth",
        "rpc_endpoint": ETH_RPC,
        "observed_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "block_number": blk,
        "block_hex": bhex,
        "relation_kind": "wallet_embeds_hardcoded_delegatecall_library",
        "entrypoint_address": expected,
        "hardcoded_library_address": lib_addr,
        "expected_source_address": expected,
        "resolved_address": expected if lib_addr[2:] in wallet_info["hex"].lower() else "",
        "binding_match": (lib_addr[2:] in wallet_info["hex"].lower() and lib_info["length_bytes"] > 0),
        "implementation_code": {"address": lib_addr, "length_bytes": lib_info["length_bytes"], "sha256": lib_info["sha256"]},
        "wallet_code": {"address": expected, "length_bytes": wallet_info["length_bytes"], "sha256": wallet_info["sha256"]},
        "envelopes": envelopes,
    })

    # 8. Rico (arb @ 202973712, Diamond BankDiamond -> facet 0xc6d7...)
    blk = 202973712
    bhex = hex(blk)
    expected = "0xc6d7b37fe18a3dd007f9b1c3b339b8c6043b3ccf"
    entrypoint = "0x598c6c1cd9459f882530fc9d7da438cb74c6cb3b"
    envelopes = []
    req, resp = rpc_call(ARB_RPC, "eth_call", [{"to": entrypoint, "data": "0x52ef6b2c"}, bhex], 1)
    envelopes.append({"step": "diamond_facetAddresses", "request": req, "response": resp})
    has_facet = expected[2:] in (resp.get("result") or "").lower()
    req, resp = rpc_call(ARB_RPC, "eth_getCode", [expected, bhex], 2)
    env, impl_info = summarize_code_envelope("facet_implementation_code", req, resp)
    envelopes.append(env)
    records.append({
        "sample_id": "arb_0x598c6c1cd9459f882530fc9d7da438cb74c6cb3b.sol",
        "project": "Rico",
        "chain": "arb",
        "rpc_endpoint": ARB_RPC,
        "observed_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "block_number": blk,
        "block_hex": bhex,
        "relation_kind": "diamond_loupe_facetAddresses_to_facet",
        "entrypoint_address": entrypoint,
        "expected_source_address": expected,
        "resolved_address": expected if has_facet else "",
        "binding_match": (has_facet and impl_info["length_bytes"] > 0),
        "implementation_code": {"address": expected, "length_bytes": impl_info["length_bytes"], "sha256": impl_info["sha256"]},
        "envelopes": envelopes,
    })

    # 9. Platypusdefi (avax @ 26343613)
    records.append(capture_simple_slot(
        "avax_0xc007f27b757a782c833c568f5851ae1dfe0e6ec7.sol", "Platypusdefi", "avax", AVAX_RPC,
        26343613, "0xfF6934aAC9C94E1C39358D4fDCF70aeca77D0AB0", EIP1967_IMPL_SLOT,
        "0xc007f27b757a782c833c568f5851ae1dfe0e6ec7", "eip1967_proxy_to_implementation",
    ))

    # 10. OpenLeverage (bsc @ 32820951)
    records.append(capture_impl_getter(
        "bsc_0x7bacb1c805cbbf7c4f74556a4b34fde7793d0887.sol", "OpenLeverage", "bsc", BSC_RPC,
        32820951, "0x7bacb1c805cbbf7c4f74556a4b34fde7793d0887",
        "0x3d11015d9044cabbb2504448e37f20d0d56e36f8",
    ))

    # 11. Paraluni (bsc @ 16008280)
    records.append(capture_impl_getter(
        "bsc_0xa386f30853a7eb7e6a25ec8389337a5c6973421d.sol", "Paraluni", "bsc", BSC_RPC,
        16008280, "0x633fa755a83b015cccdc451f82c57ea0bd32b4b4",
        "0xa386f30853a7eb7e6a25ec8389337a5c6973421d",
    ))

    # 12. wKeyDao (bsc @ 47469059)
    records.append(capture_simple_slot(
        "bsc_0xd511096a73292a7419a94354d4c1c73e8a3cd851.sol", "wKeyDao", "bsc", BSC_RPC,
        47469059, "0xd511096a73292a7419a94354d4c1c73e8a3cd851", EIP1967_IMPL_SLOT,
        "0xc39c54868a4f842b02a99339f4a57a44efc310b8", "eip1967_proxy_to_implementation",
    ))

    # 13. ZkLinkNova (eth @ 26294187)
    records.append(capture_simple_slot(
        "eth_0x1ee09a2caa0813a5183f90f5a6d0e4871f4c6002.sol", "ZkLinkNova", "eth", ETH_RPC,
        26294187, "0x1ee09a2caa0813a5183f90f5a6d0e4871f4c6002", EIP1967_IMPL_SLOT,
        "0x7a0bb4805ecb7fd3c8dabbe4afa0e91cb1761e34", "eip1967_proxy_to_implementation",
    ))

    # 14. DEPUSDT_LEVUSDC (eth @ 17484161)
    records.append(capture_simple_slot(
        "eth_0x2a2b195558cf89aa617979ce28880bbf7e17bc45.sol", "DEPUSDT_LEVUSDC", "eth", ETH_RPC,
        17484161, "0x2a2b195558cf89aa617979ce28880bbf7e17bc45", EIP1967_IMPL_SLOT,
        "0x27c55a6bd85e79c70c9b2caa003d55a2ece01565", "eip1967_proxy_to_implementation",
    ))

    # 15. FILX DN404 (eth @ 19196685)
    records.append(capture_simple_slot(
        "eth_0x2c7112245fc4af701ebf90399264a7e89205dad4.sol", "FILX DN404", "eth", ETH_RPC,
        19196685, "0x2c7112245fc4af701ebf90399264a7e89205dad4", EIP1967_IMPL_SLOT,
        "0xe58acb560fc33e283ab70c700a0f2eed0e333e0a", "eip1967_proxy_to_implementation",
    ))

    # 16. Dexible (eth @ 16646022, custom implementation slot)
    records.append(capture_simple_slot(
        "eth_0x33e690aea97e4ef25f0d140f1bf044d663091daf.sol", "Dexible", "eth", ETH_RPC,
        16646022, "0xde62e1b0edaa55aac5ffbe21984d321706418024",
        "0x21b00fb42ba9970a2143fc9fb216ce19c58db008c8d83ff3a715bbc79598d7f0",
        "0x33e690aea97e4ef25f0d140f1bf044d663091daf", "custom_slot_proxy_to_implementation",
    ))

    # 17. BBT Token (eth @ 19417822)
    records.append(capture_simple_slot(
        "eth_0x3541499cda8ca51b24724bb8e7ce569727406e04.sol", "BBT Token", "eth", ETH_RPC,
        19417822, "0x3541499cda8ca51b24724bb8e7ce569727406e04", EIP1967_IMPL_SLOT,
        "0x74463ed91bfa45bca06d59e8b383a89709842f69", "eip1967_proxy_to_implementation",
    ))

    # 18. Aztec Connect (eth @ 25300000)
    records.append(capture_simple_slot(
        "eth_0xff1f2b4adb9df6fc8eafecdcbf96a2b351680455.sol", "Aztec Connect", "eth", ETH_RPC,
        25300000, "0xff1f2b4adb9df6fc8eafecdcbf96a2b351680455", EIP1967_IMPL_SLOT,
        "0x7d657ddcf7e2a5fd118dc8a6ddc3dc308adc2728", "eip1967_proxy_to_implementation",
    ))

    # 19. FireBirdPair (poly @ 48149137)
    records.append(capture_impl_getter(
        "poly_0x5d53c9f5017198333c625840306d7544516618e4.sol", "FireBirdPair", "poly", POLY_RPC,
        48149137, "0x5d53c9f5017198333c625840306d7544516618e4",
        "0xd01224268a0f2ff5659a14af96051701070a1211",
    ))

    for rec in records:
        if int(rec["block_hex"], 16) != rec["block_number"]:
            raise ValueError(f"Block hex mismatch for {rec['project']}")
        if not rec["binding_match"]:
            raise ValueError(f"Binding failed for {rec['project']}")

    return {
        "schema_version": 1,
        "method": "read_only_archive_json_rpc_envelopes",
        "transactions_sent": 0,
        "exploits_replayed": False,
        "record_count": len(records),
        "records": records,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=OUT_DEFAULT)
    args = parser.parse_args()
    data = capture_all()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "out": str(args.out),
        "record_count": data["record_count"],
        "all_matched": all(r["binding_match"] for r in data["records"]),
    }))


if __name__ == "__main__":
    main()
