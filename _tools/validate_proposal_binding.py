"""Check static PoC addresses and retained legacy archive relation responses."""
import re

from validate_historical_bindings import address, require

TOKENS = re.compile(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|//[^\n]*|/\*[\s\S]*?\*/')
IMPL_SLOT = "0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc"


def live_addresses(text):
    """Ignore comments/strings and normalize zero-padded uint160 literals."""
    code = TOKENS.sub(lambda m: " " * len(m[0]), text)
    return {f"0x{int(h, 16):040x}" for h in re.findall(r"\b0x[0-9a-fA-F]+\b", code)
            if int(h, 16) < 2 ** 160}


def validate_legacy(data):
    result = {}
    for rec in data["records"]:
        sid = rec["sample_id"]
        require(sid not in result, "Duplicate legacy binding")
        steps = {}
        for env in rec["envelopes"]:
            req, resp = env["request"], env["response"]
            require(req["jsonrpc"] == resp["jsonrpc"] == "2.0" and req["id"] == resp["id"], "Legacy RPC ID/version mismatch")
            require(req["method"] in {"eth_getStorageAt", "eth_call"} and "error" not in resp and "result" in resp,
                    "Legacy relation must have a read-only raw response")
            require(int(req["params"][-1], 16) == rec["block_number"], "Legacy relation block mismatch")
            require(env["label"] not in steps, "Duplicate legacy relation label")
            steps[env["label"]] = env

        def step(label, target, method, argument):
            require(label in steps, "Missing legacy relation step")
            env = steps[label]; req = env["request"]; params = req["params"]
            to = params[0]["to"] if method == "eth_call" else params[0]
            arg = params[0]["data"] if method == "eth_call" else params[1]
            require(req["method"] == method and to.lower() == target.lower() and arg.lower() == argument.lower(),
                    "Legacy relation target/argument mismatch")
            return address(env["response"]["result"])

        kind, entry = rec["relation_kind"], rec["entrypoint_address"]
        if kind == "eip1967":
            resolved = step(rec["primary_label"], entry, "eth_getStorageAt", IMPL_SLOT)
        elif kind == "implementation_getter":
            resolved = step(rec["primary_label"], entry, "eth_call", "0x5c60da1b")
        elif kind == "factory_getPair":
            resolved = step(rec["primary_label"], entry, "eth_call", rec["call_data"])
        elif kind == "pancake_bunny_vault_minter_oracle":
            minter = step("vault_minter_at_fork", entry, "eth_call", "0x07546172")
            require(step("minter_proxy_impl_at_fork", minter, "eth_getStorageAt", IMPL_SLOT) == rec["minter_implementation"],
                    "Legacy minter implementation mismatch")
            resolved = step("price_calc_impl_at_fork", rec["oracle_proxy_from_saved_minter_source"], "eth_getStorageAt", IMPL_SLOT)
        elif kind == "diamond_flash_selector":
            resolved = step(rec["primary_label"], entry, "eth_call", "0xcdffacc6a0a7930a" + "0" * 56)
        else:
            raise ValueError("Unsupported legacy relation kind")
        require(resolved == rec["source_address"].lower(), "Legacy relation resolved source mismatch")
        result[sid] = rec
    return result


def source_binding_scope(meta, poc_text, current, legacy):
    if current:
        return "retained_archive_relation"
    if legacy:
        require(legacy["source_address"].lower() == meta["source_address"].lower() and
                legacy["source_sha256"] == meta["source_sha256"], "Legacy evidence/source mismatch")
        require(legacy["entrypoint_address"].lower() in live_addresses(poc_text), "Legacy caller absent from executable PoC")
        require(legacy["block_number"] == meta["historical_block"], "Legacy fork differs from source metadata")
        return "retained_legacy_archive_relation"
    direct = (not meta.get("uses_implementation") and meta["address"].lower() == meta["source_address"].lower()
              and meta["source_address"].lower() in live_addresses(poc_text))
    return "direct_static_literal" if direct else "unresolved_historical_relation"
