# DeFiHackLabs-dataset

Smart-contract vulnerability dataset built from **real DeFi exploits**, labelled with the 9 DASP categories used by
[SmartBugs-curated](https://github.com/smartbugs/smartbugs-curated), plus a ground truth in the SmartBugs
`vulnerabilities.json` format for evaluating analysis tools and LLMs.

Sources:
- [DeFiHackLabs](https://github.com/SunWeb3Sec/DeFiHackLabs) — incident list (README) and Foundry PoCs (`src/test/`).
- [DeFi Hacks Analysis – Root Cause Analysis](https://web3sec.notion.site/c582b99cd7a84be48d972ca2126a2a1f) (Notion, by SunSec et al.) — vulnerability type, root cause, and often the marked vulnerable line.
- Verified source code from Etherscan API V2 (multi-chain).

Snapshot: 2026-11-23.

## Contents

| | Count |
|---|---|
| Incidents in DeFiHackLabs ∪ Notion | 994 |
| Incidents in the 9 DASP categories | 450 |
| Incidents with verified source in this dataset | 283 |
| Contracts (category × address) | 325 |
| Contracts with a labelled vulnerable function/line | 281 |

| Category | Contracts |
|---|---|
| access_control | 113 |
| arithmetic | 91 |
| reentrancy | 57 |
| unchecked_low_level_calls | 38 |
| front_running | 17 |
| bad_randomness | 7 |
| denial_of_service | 1 |
| time_manipulation | 1 |
| short_addresses | 0 |

## Layout

```
<category>/<chain>@<address>/      original verified source files from Etherscan (+ implementation/ for proxies)
    config.json                    raw Etherscan getsourcecode result (compiler, optimizer, ABI, ...)
<category>/summary.csv             contracts of that category
summary.csv                        all contracts (one row per category × contract)
skipped.csv                        incidents/addresses not included, with the reason
report/                            skipped items by reason (unverified, no_address, no_poc, unsupported_chain, infra_filtered),
                                   coverage_audit.csv, audit_*.csv
labels/manual_labels.csv           manual labels for contracts the automatic pipeline could not label (status, confidence, reason)
labels/address_overrides.csv       manual corrections of the vulnerable-contract address
smartbugs_format/                  ground truth in SmartBugs-curated format (see below)
```

### `summary.csv` columns (main ones)

| Column | Meaning |
|---|---|
| `contract_name`, `chain`, `address`, `folder` | the vulnerable contract |
| `vuln_type` | DASP category |
| `root_cause`, `root_cause_detail` | from Notion, otherwise DeFiHackLabs README / PoC description |
| `vuln_function`, `vuln_lines`, `vuln_files` | vulnerable function(s); line = line of the `function` declaration in the original file |
| `attack_chain_functions`, `attack_chain_lines`, `attack_chain_files` | other functions used in the attack (Notion snippet / analysis + functions the PoC calls) |
| `line_source` | where the vulnerable line comes from: `notion_marked` (Notion marks `<-- vulnerable point`) > `root_cause_text` > `poc_description` > empty |
| `address_source` | where the address comes from: `poc_header` (`// Vulnerable Contract` in the PoC) > `notion_code_link` > `manual_override` > `poc_header_other` > `poc_body_name_match` |
| `poc_url`, `notion_url`, `date`, `lost`, `compiler`, `proxy`, `implementation` | metadata |

Contracts whose `vuln_lines` is empty may still have a manual label in `labels/manual_labels.csv`.

## Ground truth (`smartbugs_format/`)

Each contract is flattened into one `.sol` file (`dataset/<category>/<chain>_<address>.sol`) and the vulnerable
lines are remapped to that file. Line = declaration line of the vulnerable function.

| File | Files | Labels | What is included |
|---|---|---|---|
| `vulnerabilities_high_confidence.json` | 148 | 182 | Notion-marked lines + manual labels with confidence `high`. **Exactly the SmartBugs-curated format.** Recommended for reported results. |
| `vulnerabilities.json` | 266 | 421 | Every label (Notion-marked, root-cause text, PoC description, manual high + medium). Extra keys: `function_range`, `project`, `address`, `line_source`, `compiler`, ... |
| `vulnerabilities_notion_marked.json` | 72 | 87 | Only lines marked in Notion (no manual labels). |

Notes:
- SmartBugs-curated labels the vulnerable *statement*; here the label is the *function declaration*. A line-tolerance
  metric (±1) will under-count; use `function_range` (start–end line of the vulnerable function) for function-level matching.
- `compile_report.csv`: 265/266 flattened files compile with the original solc version and settings. Exception:
  `access_control/arb_0x45df5ea836a15b561937ae8373ab9ee984aea531.sol` (Premia) — PRB-Math's overloaded free functions
  used with `using {...} for T global` cannot be flattened into one source unit; exclude it when running compiler-based tools.

## Not included (see `report/`)

- 108 addresses whose source is not verified on Etherscan (bytecode only).
- 42 incidents whose vulnerable-contract address could not be determined.
- 28 incidents without a PoC (mostly non-EVM chains or no PoC in DeFiHackLabs).
- 5 addresses on chains not supported by Etherscan V2 (Fantom, Blast).
- 4 infrastructure contracts (pairs/pools) filtered out.
- 24 contracts in `summary.csv` are proxies whose implementation is unverified (only proxy code available).

## Tiếng Việt (tóm tắt)

Dataset lỗ hổng smart contract từ các vụ hack DeFi thật (DeFiHackLabs + Notion RCA), phân theo 9 loại DASP như
SmartBugs-curated. Thư mục `<loại>/<chain>@<address>/` chứa source gốc từ Etherscan; `smartbugs_format/` chứa ground truth
định dạng SmartBugs (file `.sol` đã gộp + `vulnerabilities*.json`). Nên dùng `vulnerabilities_high_confidence.json` cho kết
quả chính. Số dòng lỗi là dòng khai báo hàm lỗi; dùng `function_range` khi chấm ở mức hàm.
