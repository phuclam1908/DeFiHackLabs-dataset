# Báo Cáo Rà Soát Mở Rộng Toàn Bộ Dataset (Bundles 01 + 02 + 03)

- **Ngày tạo:** `2026-12-06` (UTC `2026-12-05T21:20Z`)
- **Nhánh làm việc:** `review/expansion-audit-2026-12-06` (tách biệt hoàn toàn khỏi `main` và `review/dataset-bundles-2026-12-05`)
- **Chính sách rà soát:** `static-proposal-v1` (chỉ giữ nhãn body-only 1-based executable lines; không giữ function signature/comment/blank/brace; không sửa `01_verified/final.json` (33); mọi đề xuất mở rộng đều giữ `human_approved: false` chờ người dùng duyệt).
- **Xác minh toàn vẹn:** `0` lỗi dòng thực thi trên toàn bộ `110` mẫu đề xuất (`197` dòng), `0` trùng lặp `(chain, address)`, `0` trùng lặp SHA-256, `0` chồng lấn với `01_verified`, `01_verified/verify.py` vẫn nguyên vẹn PASS.

---

## 1. Tổng Quan 265 Mẫu Trên Cả 3 Bundle

| Bundle | Tổng mẫu | Được ủng hộ tĩnh (unique) | Trong đó `prior_compile == passed` | `missing_compiler` | Chờ taxonomy / scope / binding | Loại (patched / wrong target / stub / key / dup) |
|---|---:|---:|---:|---:|---:|---:|
| `01_verified` (PR #2 baseline) | 55 | 36 *(+3 RPC = 39)* | 36 *(+3 = 39)* | 0 | 18 *(15 sau RPC)* | 1 (`SATX`, không nhận `access_control`) |
| `02_ai_labels_need_verification` | 101 | **53** (`36` giữ + `17` đổi nhãn) | **41** | 12 | 31 (`21` tax, `7` scope, `2` bind, `1` compile_fail) | 17 (`2` dup_src, `2` patched, `3` wrong_cat, `10` dup_inc) |
| `03_missing_evidence_manual_review` | 109 | **57** (`44` giữ + `13` đổi nhãn) | **41** | 16 | 29 (`24` tax, `4` scope, `1` bind) | 23 (`2` dup_src, `8` wrong_tgt, `3` patched, `2` stub, `2` key, `6` dup_inc) |
| **Tổng mở rộng mới (B02 + B03)** | **210** | **110** (`197` dòng) | **82** (`145` dòng) | **28** | **60** | **40** |

> **Lưu ý quan trọng về số đếm:**
> - `01_verified/final.json` vẫn giữ nguyên **33** mẫu (chưa chỉnh sửa).
> - PR #2 (`ground_truth_proposed_36.json`) có **36** mẫu đề xuất tĩnh; với **6 bằng chứng archive RPC mới** trong `historical_bindings_01_verified.json`, 3 mẫu ETH (`Nomad`, `Omni NFT`, `Orion Protocol`) đủ điều kiện đóng `hold_binding` (có thể nâng đề xuất `01_verified` lên **39** sau khi đối chiếu; `SNOOD` đã đóng binding nhưng vẫn giữ hold taxonomy).
> - Hai tệp GT đề xuất mở rộng mới tách riêng hoàn toàn:
>   - **Tier-1 sẵn sàng biên dịch (`prior_compile == passed`):** `proposed_expansion_gt_compile_passed.json` — **82** mẫu unique (`145` dòng body).
>   - **Full được ủng hộ tĩnh (gồm 28 mẫu cần solc bổ sung `0.5.7/0.5.12/0.7.3/0.8.21–0.8.30`):** `proposed_expansion_gt.json` — **110** mẫu unique (`197` dòng body).

---

## 2. Phân Bổ Đề Xuất Mở Rộng (B02 + B03) Theo DASP Category

| DASP Category | Full Static-Supported (110) | Tier-1 Compile-Passed (82) | Bundle 02 (All / Passed) | Bundle 03 (All / Passed) |
|---|---:|---:|---:|---:|
| `access_control` | **65** | **49** | 31 / 25 | 34 / 24 |
| `reentrancy` | **24** | **19** | 10 / 8 | 14 / 11 |
| `arithmetic` | **16** | **10** | 11 / 7 | 5 / 3 |
| `bad_randomness` | **5** | **4** | 1 / 1 | 4 / 3 |
| `unchecked_low_level_calls` | **0** | **0** | 0 / 0 | 0 / 0 |
| `time_manipulation` | **0** | **0** | 0 / 0 | 0 / 0 |
| `front_running` | **0** *(hold taxonomy)* | **0** | 0 / 0 | 0 / 0 |
| **Tổng** | **110** | **82** | **53 / 41** | **57 / 41** |

*(Ghi chú: trong Bundle 02 có `41` passed = `25` access_control + `8` reentrancy + `7` arithmetic + `1` bad_randomness; trong Bundle 03 có `41` passed = `24` access_control + `11` reentrancy + `3` arithmetic + `3` bad_randomness -> tổng Tier-1 = `49 + 19 + 10 + 4 = 82`.)*

---

## 3. Năm Phát Hiện Hệ Thống Quan Trọng Nhất

### 3.1. Nhãn `unchecked_low_level_calls` (0/35 đúng) & `time_manipulation` (0/1 đúng)
- **Toàn bộ 35 mẫu** gắn nhãn `unchecked_low_level_calls` xuyên suốt Bundle 02 (16 mẫu) và Bundle 03 (19 mẫu) **không có mẫu nào bỏ qua giá trị trả về của low-level `.call()`**. Nguyên nhân hệ thống là `crawl.py` ánh xạ mô tả `"Arbitrary external call"` vào DASP-4, trong khi source đều kiểm tra `require(success)` / `if (!ok) revert`.
  - **26 mẫu** hợp lệ đã được chuyển nhãn chuẩn sang **`access_control`** (ví dụ: `MixedSwapRouter`, `Rico vat`, `Aave ParaSwapRepayAdapter`, `Dexible`, `BMIZapper`, `TIME TokenERC20` Thirdweb ERC2771+Multicall, `Seneca Chamber2`, `Dough Finance`, `LeverageSIR` transient `tstore(1)` spoof, `Auctus ACOWriter`, `SizeCredit`, `Unistreet`, cùng 13 mẫu Bundle 02).
  - **1 mẫu** (`Bundle 02 #77 1inch Fusion V1`) thực chất là **`arithmetic`** (Yul overflow L1684, L1688).
  - Số còn lại bị loại (`DxSale` key compromise/backdoor, `CowSwap GPv2Settlement` wrong target, `FIL314` inverted timestamp check).
- **Mẫu `time_manipulation` duy nhất toàn dataset (`Bundle 03 #91 FlippazOne.sol`)** không có bất kỳ logic timestamp nào: `ownerWithdrawAllTo(address toAddress)` chỉ đơn thuần thiếu `onlyOwner` (`L1361`) -> chuẩn hóa thành **`access_control`**.

### 3.2. Phát Hiện 5 Nguồn Bị Patch Hậu Sự Cố Bằng Archive RPC
Thay vì dựa vào source đang hiển thị trên explorer tại thời điểm crawl, đối chiếu bằng chứng lịch sử tại đúng block sự cố đã loại ra **5 mẫu nguồn đã vá lỗi**:
1. **`Bundle 02 #74 Cream Finance` (`eth`, `0x96cc...`):** tại block `13125070`, proxy trỏ tới `0x3c71...`, không phải `0x96cc...`.
2. **`Bundle 02 #44 MidasCapitalXYZ` (`bsc`, `0x13a2eb85...`):** tại block `29185768`, proxy trỏ tới `0xf3c8...`; bản `0x13a2eb85...` trong dataset đã chứa đoạn vá dust-check `< 1000`.
3. **`Bundle 03 #14 MidasCapital` (`bsc`, `0x13a2eb85...`):** cùng bản implementation đã vá `< 1000` (L2564), đồng thời bị gán nhầm sang `reentrancy`.
4. **`Bundle 03 #80 Bacon Protocol` (`eth`, `Pool13.sol` `0xb827b209...`):** tại block hack `14326931`, proxy `0xb8919522...` trỏ EIP-1967 tới **`0x781ad73f...`**, còn `0xb827b209...` có **`0 byte` bytecode** (chưa tồn tại lúc hack) và đã thêm `nonReentrant` vào `lend()` (L9030).
5. **`Bundle 03 #67 Audius` (`eth`, `Governance.sol` `0x4deca517...`):** tại block hack `15201793`, proxy `0x4deca517...` trỏ EIP-1967 tới **`0x35dd16df...`**, còn `Governance.sol` trong dataset chứa bản vá hậu sự cố `require(msg.sender == proxyAdmin, "Only proxy admin can initialize")` (L431, từ `0x1c91af03...` vốn có **`0 byte` bytecode** tại block `15201793`).

### 3.3. Đóng 6/6 Indirect Bindings của `01_verified` & 26 Bản Ghi Archive RPC Mở Rộng
- **`historical_bindings_01_verified.json` (6/6 đã chứng minh on-chain):**
  - `Nomad Bridge` (ETH `@15259100`): proxy `0x5d94...` -> UpgradeBeacon `0x0876...` -> `0xb9233675...` (`11780B`), kèm `confirmAt(0x0) = 1` và `acceptableRoot(0x0) = true`.
  - `SNOOD` (ETH `@14983660`): proxy `0xd457...` EIP-1967 -> `0xeac2a259...` (`16389B`).
  - `Omni NFT` (ETH `@15114361`): pool `0xebe7...` `getReserveData(Doodles)[9]` = `0x2186...` EIP-1967 -> `0x4e21f48a...` (`23870B`).
  - `Orion Protocol` (ETH `@16542148`): receipt tx `0xa6f6...` `logIndex 0x28` phát trực tiếp từ `0x420a50a6...` (`17260B`).
  - `HPAY` (BSC `@22280853`): `0xf8bc...` EIP-1967 -> `0xe9bc03ef...`.
  - `XBridge` (ETH `@19723700`): `0x47dd...` `implementation()` -> `0x354cca2f...`.
- **`historical_bindings_expansion.json` (26 bản ghi: 11 Bundle 02 + 15 Bundle 03):** xác minh lịch sử proxy/contract trên 6 chain (`eth`, `bsc`, `base`, `arb`, `opt`, `poly`), gồm cả `Dexible` qua custom storage slot `0x21b00fb4...` trên proxy `0xDE62E1b0... -> 0x33e690ae...` (`eth @16646022`), `LimitOrderProtocol` (`base @26231299`), `SubQuery Settings` (`base @44590468`), `RewardsChain` (`bsc @51488106`), `JoeAgentToken` (`bsc @100812530`), `SuperRare` (`eth @23016422`), `ArcadiaFi` (`opt @106676495`).

### 3.4. Chỉnh Sửa Dòng & Nhãn Lệch Điển Hình Từ Nhãn AI
| Mẫu | Nhãn/dòng gốc | Kết luận sau đối chiếu source + PoC |
|---|---|---|
| `B02 #83 Pandora` (`pandorasblock404.sol`) | `arithmetic` L368 (`_transfer`) | Thực tế PoC khai thác **unchecked allowance underflow** trong `transferFrom` tại **`L291`** (`Solidity 0.7.6`). |
| `B03 #93 Alkimiya SilicaPools.sol` | `arithmetic` L6526, 6585, 7050 (header) | Root là unsafe downcast `sState.sharesMinted += uint128(shares)` tại **`L7201`** (PoC truyền `type(uint128).max + 2`). |
| `B03 #96 KyberSwap Elastic Pool.sol` | `arithmetic` L2893 (header `_updateLiquidityAndCrossTick`) | Root kinh điển ($46M): `SwapMath.estimateIncrementalLiquidity` gọi `FullMath.mulDivFloor` tại **`L1715`** trái ngược comment `"round up deltaL"`. |
| `B03 #85 Visor RewardsHypervisor.sol` | `reentrancy` L1720 | **Không có reentrancy**: PoC truyền hợp đồng giả làm `from` với `owner()==msg.sender` & `delegatedTransferERC20` rỗng -> đổi sang **`access_control` `[1720, 1721]`**. |
| `B03 #100 SuperRare RareStakingV1.sol` | `access_control` L2407, 2443 (header) | Lỗi tautology đảo dấu `require(msg.sender != owner() \|\| msg.sender != 0xc2F3...)` tại **`L2444`**. |
| `B03 #74 AzukiDAO Bean.sol` | `access_control` L1939 (header) | Ghi `signatureClaimed[_signature] = true` tại **`L1981`** nhưng quên kiểm tra `!signatureClaimed` ở **`L1963`** -> replay 200 lần. |
| `B03 #86 ether.fi AtomicQueue.sol` | `access_control` L261, 617, 650 | `solve()` cho phép truyền `solver` bất kỳ (`L679`) và rút `want` từ `solver` tại **`L690`**, rút cạn allowance của 9 nạn nhân thực. |
| `B03 #108 SMOOFSStaking MOOVEStaking.sol` | `reentrancy` L2269 (header `_removeStake`) | Thực tế CEI bị phá ở `Withdraw()`: `safeTransferFrom` (**`L2149`**) + `rewardToken.transfer` (**`L2151`**) trước `_removeStake` (**`L2152`**). |
| `B03 #54 BankX Router.sol` | `reentrancy` L1237, 2744 | Root nằm trong `swapXSDForETH`: `safeTransferETH` (**`L4486`**) trước `XSD.burnpoolXSD` (**`L4490`**). |

### 3.5. Khử Trùng Lặp & Loại Các Mẫu Không Hợp Lệ
- **Trùng lặp SHA-256 đã khử:** 8 bản sao `OceanBPoolSideStaking` (`a4990407dd75`), `Bebop`/`BaseBebop` (`0d79fcf4ef51`), `LEVUSDC`/`DEPUSDT` (`72da5505ffd5`), `RewardsChain` proxy+impl (`fb645b3c776a`), `ArcadiaFi` proxy+impl (`78d0c6edf4b2`), và **`TokenVault.sol` (`98ed0ac30ab6`) trùng xuyên Bundle 02 (`#23`) và Bundle 03 (`#49`)**.
- **Loại `reject_wrong_target` (8 mẫu B03):** `Morpho.sol` (chỉ là flash-loan lender của vụ `sBOLD`), `Amp.sol` (token ERC1820 của vụ `Cream`), `PermittableToken.sol` (token ERC677 của vụ `Hundred Finance`), `GPv2Settlement.sol` (nạn nhân của `SwapGuard`), `SubQuery Staking.sol` (lỗi ở `Settings.sol`), `YSDAO.sol` (lỗi `sync()` ở `Staking`), `Delta Prime SmartLoanDiamondBeacon.sol`, `Aztec V1 RollupProcessor.sol` (lỗi ZK ở `TurboVerifier`).
- **Loại `reject_proxy_stub` (2 mẫu B03):** `Sperax TransparentUpgradeableProxy.sol`, `Onyx OErc20Delegator.sol`.
- **Loại `reject_offchain_key_compromise` (2 mẫu B03):** `SQTokenStaking Staking.sol` (mọi hàm đều có `onlyOwner`, PoC dùng EIP-7702 delegation của ví đặc quyền), `DxSale DxLock_LP.sol` (backdoor unverified/key compromise).

---

## 4. Danh Mục Tệp Đã Tạo Trên Nhánh `review/expansion-audit-2026-12-06`

Tất cả đặt trong `report/expansion_2026-12-06/`:
1. `EXPANSION_REVIEW_2026-12-06.md` — báo cáo tổng hợp này.
2. `historical_bindings_01_verified.json` — 6 bằng chứng archive RPC cho `01_verified` (`Nomad`, `SNOOD`, `Omni NFT`, `Orion`, `HPAY`, `XBridge`).
3. `historical_bindings_expansion.json` — 26 bằng chứng archive RPC cho Bundles 02 & 03 (gồm cả 4 bản ghi chứng minh nguồn bị patch hậu sự cố).
4. `bundle02_audit.json` — bảng đối chiếu đầy đủ `101/101` mẫu Bundle 02 (`0` lỗi dòng).
5. `bundle03_audit.json` — bảng đối chiếu đầy đủ `109/109` mẫu Bundle 03 (`0` lỗi dòng).
6. `proposed_expansion_gt_compile_passed.json` — **82** mẫu mở rộng Tier-1 (`prior_compile == passed`, SmartBugs 5-field schema, `145` dòng body).
7. `proposed_expansion_gt.json` — **110** mẫu mở rộng đầy đủ (`197` dòng body, gồm thêm 28 mẫu `missing_compiler`).

---

## 5. Đề Xuất Bước Tiếp Theo (Chờ Người Dùng Duyệt)
1. **Duyệt & merge PR #2 (`review/semantic-proposal-2026-12-06`)**: có thể bổ sung 3 mẫu ETH (`Nomad`, `Omni NFT`, `Orion`) từ `historical_bindings_01_verified.json` để nâng tập đề xuất `01_verified` từ `36 -> 39`, và tinh chỉnh `SwaposV2Pair.sol` (`[468, 469, 470]` đồng bộ với `Uranium`/`Nimbus`).
2. **Chốt chính sách taxonomy cho nhóm `hold_taxonomy` (45 mẫu B02+B03):** đặc biệt 3 cụm lớn lặp lại nhiều nhất là (i) *public pair-burn + sync* (`SpaceGodzilla`, `MBC`, `HEALTH`, `ARK`, `TIPMine`, `BYToken`, `UpSwing`), (ii) *zero-slippage/MEV/sandwich* (`Burner`, `NeverFall`, `FortuneWheel`, `trading`, `BabyDoge`, `Squid`, `GROK`, `Binemon`), và (iii) *spot-price oracle manipulation / reward accounting*.
3. **Nạp dần tập mở rộng Tier-1 (`82` mẫu `prior_compile == passed`)** qua quy trình review chính thức (sau đó cài thêm `solc 0.5.7 / 0.5.12 / 0.7.3 / 0.8.21–0.8.30` nếu muốn nâng thêm `28` mẫu còn lại lên đủ `110` mẫu mở rộng).
