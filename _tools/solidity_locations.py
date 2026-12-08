"""Source locations and ABI selectors without a compiler or network access."""
import re

import clean_notion_marked as clean

_MASK = (1 << 64) - 1
_RC = [
    0x0000000000000001, 0x0000000000008082, 0x800000000000808A,
    0x8000000080008000, 0x000000000000808B, 0x0000000080000001,
    0x8000000080008081, 0x8000000000008009, 0x000000000000008A,
    0x0000000000000088, 0x0000000080008009, 0x000000008000000A,
    0x000000008000808B, 0x800000000000008B, 0x8000000000008089,
    0x8000000000008003, 0x8000000000008002, 0x8000000000000080,
    0x000000000000800A, 0x800000008000000A, 0x8000000080008081,
    0x8000000000008080, 0x0000000080000001, 0x8000000080008008,
]
_ROT = [[0, 36, 3, 41, 18], [1, 44, 10, 45, 2], [62, 6, 43, 15, 61],
        [28, 55, 25, 21, 56], [27, 20, 39, 8, 14]]


def keccak256(raw):
    """Legacy Keccak-256 used by Ethereum, not NIST SHA3-256."""
    def rol(v, n):
        return ((v << n) | (v >> (64 - n))) & _MASK if n else v

    state = [0] * 25
    padded = bytearray(raw)
    padded.append(1)
    padded.extend(b"\0" * ((136 - len(padded) % 136) % 136))
    padded[-1] |= 0x80
    for offset in range(0, len(padded), 136):
        block = padded[offset:offset + 136]
        for i in range(17):
            state[i] ^= int.from_bytes(block[i * 8:i * 8 + 8], "little")
        for rc in _RC:
            c = [state[x] ^ state[x + 5] ^ state[x + 10] ^ state[x + 15] ^ state[x + 20] for x in range(5)]
            d = [c[(x - 1) % 5] ^ rol(c[(x + 1) % 5], 1) for x in range(5)]
            for x in range(5):
                for y in range(5):
                    state[x + 5 * y] ^= d[x]
            b = [0] * 25
            for x in range(5):
                for y in range(5):
                    b[y + 5 * ((2 * x + 3 * y) % 5)] = rol(state[x + 5 * y], _ROT[x][y])
            for x in range(5):
                for y in range(5):
                    state[x + 5 * y] = b[x + 5 * y] ^ ((~b[(x + 1) % 5 + 5 * y]) & b[(x + 2) % 5 + 5 * y])
            state[0] ^= rc
    return b"".join(n.to_bytes(8, "little") for n in state)[:32]


def abi_type(param):
    t = param["type"]
    return "(" + ",".join(abi_type(p) for p in param["components"]) + ")" + t[5:] if t.startswith("tuple") else t


def abi_selectors(abi):
    result = {}
    for item in abi:
        if item.get("type") != "function":
            continue
        sig = item["name"] + "(" + ",".join(abi_type(p) for p in item["inputs"]) + ")"
        selector = "0x" + keccak256(sig.encode()).hex()[:8]
        result.setdefault(selector, []).append({"name": item["name"], "signature": sig})
    return result


def parse(text):
    tokens, owners, funcs = clean.scopes(text)
    vals = [t[0] for t in tokens]
    stack, pairs = [], {}
    for i, value in enumerate(vals):
        if value == "{":
            stack.append(i)
        elif value == "}" and stack:
            pairs[stack.pop()] = i
    # clean.scopes handles named functions, including old-style constructors.
    # Add modern constructor/receive/fallback and pre-0.6 anonymous fallback.
    for i, value in enumerate(vals[:-1]):
        modifier=value=='modifier' and i+2<len(vals) and re.fullmatch(r'[A-Za-z_]\w*',vals[i+1]) and vals[i+2] in {'(','{'}
        if not modifier and (value not in {"constructor", "receive", "fallback", "function"} or vals[i + 1] != "("):
            continue
        owner = next((o for o in owners if o["open"] < i < o["end"]), None)
        if owner is None:
            continue
        start = next((j for j in range(i + 2, owner["end"]) if vals[j] in {"{", ";"}), None)
        if start not in pairs:
            continue
        funcs.append({"name":vals[i+1] if modifier else "fallback" if value == "function" else value,
                      "kind":'modifier' if modifier else 'fallback' if value=='function' else value,
                      "start": i, "open": start, "end": pairs[start],
                      "owner": owner, "line": tokens[i][1]})
    return {"tokens": tokens, "owners": owners, "functions": funcs, "lines": text.splitlines()}


def function_at(data, line):
    ts = data["tokens"]
    matches = [f for f in data["functions"] if ts[f["open"]][1] <= line <= ts[f["end"]][1]]
    if not matches:
        return None
    f = min(matches, key=lambda x: x["end"] - x["start"])
    owner = f["owner"]
    start, end = ts[f["start"]][1], ts[f["end"]][1]
    signature = " ".join(t[0] for t in ts[f["start"]:f["open"]])
    kind=f.get('kind','constructor' if owner and f['name']==owner['name'] else 'function')
    return {"name": f["name"], "kind":kind,"contract": owner["name"] if owner else None,
            "owner_kind": owner["kind"] if owner else None, "signature": signature,
            "start_line": start, "body_start_line":ts[f['open']][1],"end_line": end}


def raw_location(data, line, verified_files):
    headers = [(n, s[len("// File: "):]) for n, s in enumerate(data["lines"], 1)
               if n < line and s.startswith("// File: ") and s[len("// File: "):] in verified_files]
    if not headers:
        return None
    offset, name = headers[-1]
    return {"path": name, "line": line - offset,
            "method": "line_preserving_flatten_header_offset"}
