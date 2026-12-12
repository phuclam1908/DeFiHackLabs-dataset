"""Offline verification of retained historical address-relation evidence.

Large runtime/receipt responses may be summaries. This validates the raw
relation responses and their linkage; it does not prove source/runtime equality.
"""
import hashlib
import re

READ_METHODS = {"eth_getStorageAt", "eth_call", "eth_getCode", "eth_getTransactionReceipt"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def address(word):
    require(isinstance(word, str) and re.fullmatch(r"0x[0-9a-fA-F]{64}", word), "Invalid raw address word")
    return "0x" + word[-40:].lower()


def validate(bindings, required_ids):
    require(bindings.get("transactions_sent") == 0 and bindings.get("exploits_replayed") is False,
            "Bindings must be read-only with zero transactions or exploit replay")
    records = bindings.get("records", [])
    require(bindings.get("record_count") == len(records), "Binding record_count mismatch")
    result = {}
    for rec in records:
        sid = rec["sample_id"]
        require(sid not in result, "Duplicate binding record: " + sid)
        require(rec.get("binding_match") is True, "Binding did not match: " + sid)
        require(int(rec["block_hex"], 16) == rec["block_number"], "Block hex mismatch: " + sid)
        expected = rec["expected_source_address"].lower()
        require(rec.get("resolved_address", "").lower() == expected, "Resolved binding address mismatch: " + sid)
        envelopes = rec.get("envelopes", [])
        require(bool(envelopes), "Missing raw JSON-RPC envelopes: " + sid)
        steps, ids = {}, set()
        for envelope in envelopes:
            req, resp = envelope["request"], envelope["response"]
            method = req.get("method")
            require(method in READ_METHODS, "Non-read-only RPC method: " + sid)
            require(req.get("jsonrpc") == resp.get("jsonrpc") == "2.0" and req.get("id") == resp.get("id"),
                    "RPC envelope ID/version mismatch: " + sid)
            require(req["id"] not in ids, "Duplicate RPC request ID: " + sid)
            ids.add(req["id"])
            require("error" not in resp and (("result" in resp) != ("result_summary" in resp)), "Invalid RPC response: " + sid)
            require(envelope["step"] not in steps, "Duplicate RPC step: " + sid)
            steps[envelope["step"]] = envelope
            if method != "eth_getTransactionReceipt":
                require(req["params"][-1].lower() == rec["block_hex"].lower(), "RPC request block mismatch: " + sid)
            if method == "eth_getCode":
                if envelope["step"] == "proxy_bytecode_embeds_beacon":
                    require(req["params"][0].lower() == rec["entrypoint_address"].lower() and
                            re.fullmatch(r"0x(?:[0-9a-fA-F]{2})+", resp.get("result", "")), "Invalid beacon proxy code evidence")
                    continue
                info = rec["wallet_code"] if envelope["step"] == "wallet_code_embeds_library" else rec["implementation_code"]
                require(req["params"][0].lower() == info["address"].lower(), "RPC code target mismatch: " + sid)
                if "result" in resp:
                    code = resp["result"]
                    require(isinstance(code, str) and re.fullmatch(r"0x(?:[0-9a-fA-F]{2})+", code), "Empty/invalid runtime code: " + sid)
                    raw = bytes.fromhex(code[2:])
                    require(len(raw) == info["length_bytes"] and hashlib.sha256(raw).hexdigest() == info["sha256"], "Runtime code summary mismatch: " + sid)
                else:
                    summary = resp["result_summary"]
                    require(summary["code_length_bytes"] == info["length_bytes"] > 0 and
                            summary["code_sha256"] == info["sha256"] and
                            re.fullmatch(r"[0-9a-f]{64}", info["sha256"]) and
                            re.fullmatch(r"0x(?:[0-9a-fA-F]{2})+", summary["code_prefix_hex"]), "Invalid retained runtime summary: " + sid)

        def step(name, method, target, argument=None):
            require(name in steps, "Missing binding relation step: " + name)
            env = steps[name];req = env["request"];params = req["params"]
            require(req["method"] == method, "Binding relation method mismatch: " + name)
            actual = params[0]["to"] if method == "eth_call" else params[0]
            require(actual.lower() == target.lower(), "Binding relation target mismatch: " + name)
            if argument is not None:
                actual_arg = params[0]["data"] if method == "eth_call" else params[1]
                require(actual_arg.lower() == argument.lower(), "Binding relation argument mismatch: " + name)
            require("result" in env["response"], "Relation needs unabridged RPC result: " + name)
            return env["response"]["result"]

        kind, entry = rec["relation_kind"], rec["entrypoint_address"]
        if kind in {"eip1967_proxy_to_implementation", "custom_slot_proxy_to_implementation"}:
            resolved = address(step("proxy_storage_slot", "eth_getStorageAt", entry, rec["storage_slot"]))
        elif kind == "custom_implementation_getter_proxy":
            resolved = address(step("proxy_implementation_getter", "eth_call", entry, "0x5c60da1b"))
        elif kind == "upgrade_beacon_proxy_to_implementation":
            beacon = rec["beacon_address"]
            code = step("proxy_bytecode_embeds_beacon", "eth_getCode", entry)
            require(beacon[2:].lower() in code.lower(), "Proxy does not embed recorded beacon")
            resolved = address(step("beacon_slot0_implementation", "eth_getStorageAt", beacon, "0x0"))
            require(address(step("beacon_fallback_implementation", "eth_call", beacon, "0x")) == resolved, "Beacon slot/getter disagreement")
            for name, selector in [("proxy_confirmAt_zero", "0x71bfb7b8"), ("proxy_acceptableRoot_zero", "0xa3f81d68")]:
                require(int(step(name, "eth_call", entry, selector + "0" * 64), 16) == 1, "Nomad zero-root evidence mismatch")
        elif kind == "pool_getReserveData_word9_to_ntoken_eip1967_impl":
            data = "0x35ea6a75" + "0" * 24 + "8a90cab2b38dba80c64b7734e58ee1db38b8992e"
            raw = step("pool_getReserveData_doodles", "eth_call", entry, data)
            require(len(raw) >= 2 + 10 * 64 and (len(raw) - 2) % 64 == 0, "Incomplete reserve-data ABI response")
            proxy = address("0x" + raw[2 + 9 * 64:2 + 10 * 64])
            require(proxy == rec["decoded_ntoken_proxy"].lower(), "Reserve nToken decode mismatch")
            resolved = address(step("ntoken_proxy_eip1967_impl_slot", "eth_getStorageAt", proxy,
                                    "0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc"))
        elif kind == "exchange_proxy_module_getter_and_tx_receipt":
            resolved = address(step("exchange_proxy_poolFunctionality_getter", "eth_call", entry, "0xcd118f80"))
            impl = step("exchange_proxy_eip1967_impl_slot", "eth_getStorageAt", entry,
                        "0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc")
            require(address(impl) == rec["exchange_implementation"].lower(), "Exchange implementation mismatch")
            receipt = steps["attack_tx_receipt_filtered_logs"]
            summary = receipt["response"]["result_summary"]
            require(summary["transactionHash"] == receipt["request"]["params"][0] and
                    int(summary["blockNumber"], 16) == rec["block_number"] + 1 and summary["status"] == "0x1" and
                    any(log["address"].lower() == expected for log in summary["matching_poolFunctionality_logs"]), "Attack receipt support mismatch")
        elif kind == "wallet_embeds_hardcoded_delegatecall_library":
            library = rec["hardcoded_library_address"]
            code = step("wallet_code_embeds_library", "eth_getCode", entry)
            require(library[2:].lower() in code.lower() and rec["implementation_code"]["address"].lower() == library.lower(), "Wallet/library relation mismatch")
            resolved = entry.lower()
        elif kind == "diamond_loupe_facetAddresses_to_facet":
            raw = step("diamond_facetAddresses", "eth_call", entry, "0x52ef6b2c")
            words = [raw[i:i + 64] for i in range(2, len(raw), 64)]
            require(len(words) >= 2 and int(words[0], 16) == 32 and len(words) == int(words[1], 16) + 2, "Invalid facetAddresses ABI array")
            require(expected in {address("0x" + word) for word in words[2:]}, "Expected facet absent from loupe response")
            resolved = expected  # Membership proof; selector-specific routing is not claimed.
        else:
            raise ValueError("Unsupported binding relation kind: " + str(kind))
        require(resolved == expected, "Raw RPC result does not match expected source: " + sid)
        require(rec["implementation_code"]["length_bytes"] > 0, "Missing runtime presence evidence: " + sid)
        result[sid] = rec
    require(set(required_ids) <= set(result), "Missing required historical RPC bindings")
    return result
