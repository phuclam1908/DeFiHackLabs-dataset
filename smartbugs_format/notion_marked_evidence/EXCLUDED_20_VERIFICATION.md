# Hồ sơ kiểm chứng 20 contract bị tách khỏi tập Notion marked

Tài liệu này tổng hợp đầy đủ bằng chứng cho **20 mẫu bị tách** từ tập 72 mẫu gốc khi xây dựng ground truth sạch [vulnerabilities_notion_marked.json](../vulnerabilities_notion_marked.json) (còn **52 contract / 68 vị trí annotation / 54 nhóm category**).

> [!NOTE]
> - **Không xóa dữ liệu gốc**: Toàn bộ 72 mẫu đầu vào được giữ nguyên vẹn tại [original.json](original.json). Bản sạch chỉ loại 20 mẫu này khỏi tập đã xác minh để tránh nhãn sai dòng, sai contract hoặc nhãn không có bằng chứng.
> - **Các tập khác giữ nguyên**: [vulnerabilities.json](../vulnerabilities.json) vẫn giữ đủ **266** contract và [vulnerabilities_high_confidence.json](../vulnerabilities_high_confidence.json) vẫn giữ **148** contract.
> - **Không phải nhãn negative**: Việc tách một mẫu ở đây **không** khẳng định contract an toàn; chỉ có nghĩa là với snapshot hiện tại và quy tắc đối chiếu nghiêm ngặt, chưa đủ bằng chứng để gắn nhãn dòng lỗi.

## 1. Tiêu chí lọc đã áp dụng

Một mẫu trong 72 mẫu gốc chỉ được đưa vào `vulnerabilities_notion_marked.json` khi thỏa mãn đồng thời 4 điều kiện:
1. **Đúng contract/implementation đích**: Đoạn code đánh dấu phải nằm trong chính contract đã deploy (hoặc base contract kế thừa của nó). Nếu là proxy, implementation lưu trên đĩa phải có ràng buộc tới link nguồn của Notion.
2. **Có annotation thực sự do Notion thêm vào**: Dấu chỉ lỗi (`// vulnerable point`, `// @audit`, `<--`, v.v.) phải là chú thích được thêm trên Notion, không phải comment gốc có sẵn trong source trên explorer, không phải mũi tên mô tả luồng tấn công hay pseudocode/interface.
3. **Khớp token chính xác và duy nhất (zero-guesswork)**: Pipeline bỏ qua whitespace và comment khi so khớp, nhưng **không** tự sửa lỗi chính tả, không tự đổi tên biến/string literal/signature, và từ chối nếu câu lệnh trùng khớp nhiều chỗ trong cùng hàm.
4. **Không phải bản đã vá lỗi**: Địa chỉ được Notion đánh dấu là *Bug fixed* bị loại khỏi tập vulnerable.

## 2. Phân nhóm nguyên nhân (20 mẫu)

| Nhóm nguyên nhân | Số lượng | Các mẫu |
|---|---:|---|
| **Nhóm 1 — Sai contract hoặc sai phiên bản code** (1 bản đã fix, 5 sai contract đích/library, 2 lệch Proxy implementation) | **8** | `#2 GYMNetwork (0xb131…)`, `#5 SafeMoon`, `#8 Uranium`, `#9 PancakeBunny`, `#10 RL Token`, `#15 Rari Capital`, `#16 GoodDollar`, `#17 PredyFinance` |
| **Nhóm 2 — Lỗi chép / lệch cú pháp trong snippet Notion** (3 typo nhỏ, 5 lệch biến/cú pháp/string) | **8** | `#1 GYMNetwork (0x0288…)`, `#3 Templedao`, `#4 MBC`, `#6 LegendaryMoneyMonNft`, `#11 DYNA`, `#12 HundredFinance`, `#13 Swapos V2`, `#18 Dexible` |
| **Nhóm 3 — Không có annotation dòng lỗi thực sự trên Notion** | **2** | `#7 BYToken`, `#14 BabyDogeCoin02` |
| **Nhóm 4 — Chưa chứng minh được ràng buộc Diamond/Facet trong snapshot** | **1** | `#19 Rico` |
| **Nhóm 5 — Marker mơ hồ khớp nhiều dòng trong cùng hàm** | **1** | `#20 MixedSwapRouter` |
| **Tổng cộng** | **20** | |

## 3. Bảng tổng hợp 20 contract bị tách

| # | Project | Chain | Địa chỉ | Category gốc | Contract đích (Etherscan) | Nhóm | Lý do tách ngắn gọn | Khả năng khôi phục |
|---:|---|---|---|---|---|---|---|---|
| 1 | [GYMNetwork](#1-gymnetwork-0x0288fba0) | `bsc` | `0x0288fba0bf19072d30490a0f3c81cd9b0634258a` | `access_control` | `GymSinglePool` | Nhóm 2 — Lỗi chép / lệch cú pháp (typo nhỏ) | Snippet viết `) external external {`, source thật là `) external {`. | Có thể (nếu dùng override typo có review) |
| 2 | [GYMNetwork](#2-gymnetwork-0xb131c1cc) | `bsc` | `0xb131c1cc89d209fb5c7250f68d31eff0fb5640d3` | `access_control` | `GymSinglePool` | Nhóm 1 — Sai contract / phiên bản (bản đã vá lỗi) | Notion ghi đây là địa chỉ 'Bug fixed'; source đã có modifier `onlyBank`. | Không (đây là bản đã vá lỗi) |
| 3 | [Templedao](#3-templedao-0xd2869042) | `eth` | `0xd2869042e12a3506100af1d192b5b04d65137941` | `access_control` | `StaxLPStaking` | Nhóm 2 — Lỗi chép / lệch cú pháp (typo nhỏ) | Snippet thừa dấu chấm: `external {.`, source là `external {`. | Có thể (nếu dùng override typo có review) |
| 4 | [MBC](#4-mbc-0x4e87880a) | `bsc` | `0x4e87880a72f6896e7e0a635a5838ffc89b13bd17` | `access_control` | `MBC` | Nhóm 2 — Lỗi chép / lệch cú pháp (typo nhỏ) | Snippet thừa dấu chấm: `public {.`, source là `public {`. | Có thể (nếu dùng override typo có review) |
| 5 | [SafeMoon](#5-safemoon-0x42981d0b) | `bsc` | `0x42981d0bfbAf196529376EE702F2a9Eb9092fcB5` | `access_control` | `TransparentUpgradeableProxy` (src: `Safemoon`) | Nhóm 1 — Sai contract / phiên bản (lệch Proxy implementation) | Notion dẫn implementation `0xeb11a0…` (`burn(address,uint256)`); source lưu là `0xa35aae…` (`burn(uint256)` đã có guard). | Chỉ khi thay bằng source implementation lịch sử đúng (`0xeb11a0…`) |
| 6 | [LegendaryMoneyMonNft](#6-legendarymoneymonnft-0x92d60629) | `bsc` | `0x92D60629FF5d53a0098B51E9b1D59546D1D8e5B6` | `access_control` | `LegendaryMoneyMonNft` | Nhóm 2 — Lỗi chép / lệch cú pháp (lệch biến/signature) | Snippet dùng `ecrecover(hash, v, r, s)`; source dùng `ecrecover(_ethSignedMessageHash, v, r, s)` và signature khác. | Chỉ khi review thủ công / override có kiểm chứng |
| 7 | [BYToken](#7-bytoken-0x6f50cffe) | `bsc` | `0x6f50cffEcd4e00EcF7E442774C08c089450B62Ca` | `access_control` | `BYToken` | Nhóm 3 — Không có annotation dòng lỗi thực sự trên Notion | Notion chỉ ghi khai báo interface và kịch bản gọi hàm với mũi tên giải thích giá, không đánh dấu dòng lỗi trong thân hàm. | Không (trừ khi bổ sung annotation nguồn mới) |
| 8 | [Uranium](#8-uranium-0xa943ea14) | `bsc` | `0xA943eA143cd7E79806d670f4a7cf08F8922a454F` | `arithmetic` | `UraniumFactory` | Nhóm 1 — Sai contract / phiên bản (sai contract đích) | Target Etherscan là `UraniumFactory`; 3 dòng được đánh dấu nằm trong `UraniumPair` (contract khác). | Chỉ khi đổi sang đúng contract `UraniumPair` |
| 9 | [PancakeBunny](#9-pancakebunny-0x819eea71) | `bsc` | `0x819eea71d3f93bb604816f1797d4828c90219b5d` | `arithmetic` | `BunnyMinterV2` | Nhóm 1 — Sai contract / phiên bản (sai contract đích) | Target là `BunnyMinterV2`; dòng được đánh dấu nằm trong `PriceCalculatorBSC` (contract khác). | Chỉ khi đổi sang đúng contract `PriceCalculatorBSC` |
| 10 | [RL Token](#10-rl-token-0x4bbfae57) | `bsc` | `0x4bbfae575dd47bcfd5770ab4bc54eb83db088888` | `arithmetic` | `RLToken` | Nhóm 1 — Sai contract / phiên bản (sai contract đích) | Target là `RLToken`; 2 hàm được đánh dấu nằm trong `LpIncentive` (địa chỉ riêng `0x335ddc…`). | Chỉ khi đổi sang đúng contract `LpIncentive` (`0x335ddc…`) |
| 11 | [DYNA](#11-dyna-0xa7b5eabc) | `bsc` | `0xa7b5eabc3ee82c585f5f4ccc26b81c3bd62ff3a9` | `arithmetic` | `StakingDYNA` | Nhóm 2 — Lỗi chép / lệch cú pháp (lệch biến + 2 nhánh) | Snippet viết `StakeDetail.principal` (chữ hoa `S`); source là `stakeDetail.principal` và xuất hiện ở 2 nhánh trong `deposit`. | Cần review thủ công chọn nhánh (nhánh `else` không cập nhật `lastProcessAt`) |
| 12 | [HundredFinance](#12-hundredfinance-0x7100cbca) | `opt` | `0x7100cbca885905f922a19006cf7fd5d0e1bbb26c` | `arithmetic` | `CErc20Delegate` | Nhóm 2 — Lỗi chép / lệch cú pháp (lệch struct arg) | Snippet viết `Exp(vars.exchangeRateMantissa)`; source là `Exp({mantissa: vars.exchangeRateMantissa})`. | Có thể (nếu dùng override cú pháp có review) |
| 13 | [Swapos V2](#13-swapos-v2-0x8ce2f928) | `eth` | `0x8ce2F9286F50FbE2464BFd881FAb8eFFc8Dc584f` | `arithmetic` | `SwaposV2Pair` | Nhóm 2 — Lỗi chép / lệch cú pháp (lệch revert string) | Snippet viết `'UniswapV2: K'`; source thật là `'SwaposV2: K'`. | Có thể (nếu dùng override string literal có review) |
| 14 | [BabyDogeCoin02](#14-babydogecoin02-0xc7486730) | `bsc` | `0xc748673057861a797275CD8A068AbB95A902e8de` | `front_running` | `CoinToken` | Nhóm 3 — Không có annotation dòng lỗi thực sự trên Notion | Comment `// <- this breaks the ETH -> HATE swap...` là comment gốc có sẵn tại `CoinToken.sol:1060` (flatten: 1061), không phải dấu Notion thêm. | Không (không có annotation mới từ Notion) |
| 15 | [Rari Capital](#15-rari-capital-0xe16db319) | `eth` | `0xe16db319d9da7ce40b666dd2e365a4b8b3c18217` | `reentrancy` | `Comptroller` | Nhóm 1 — Sai contract / phiên bản (sai contract đích) | Target là `Comptroller`; dòng `doTransferOut(borrower, borrowAmount);` nằm trong `CToken.borrowFresh` (contract khác). | Chỉ khi đổi sang đúng contract `CToken` |
| 16 | [GoodDollar](#16-gooddollar-0x0c6c80d2) | `eth` | `0x0c6c80d2061afa35e160f3799411d83bdeea0a5a` | `reentrancy` | `ERC1967Proxy` (src: `GoodFundManager`) | Nhóm 1 — Sai contract / phiên bản (lệch Proxy implementation) | Notion chỉ trỏ proxy `0x0c6c…` và snippet có `) external {`; implementation đang lưu (`0xaacbaa…`) đã thêm `nonReentrant` và không có link ràng buộc. | Chỉ khi xác minh & lưu đúng implementation lịch sử bị hack |
| 17 | [PredyFinance](#17-predyfinance-0x7b8b944a) | `arb` | `0x7b8b944ab2f24c829504a7a6d70fce5298f2147c` | `reentrancy` | `PredyPool` | Nhóm 1 — Sai contract / phiên bản (external library) | Target là `PredyPool`; 3 marker thuộc external library `Trade`/`TradeLogic` (chưa chứng minh bằng chứng bytecode/linking trong snapshot). | Chỉ khi xác minh liên kết library của `PredyPool` hoặc đối chiếu library đích |
| 18 | [Dexible](#18-dexible-0x33e690ae) | `eth` | `0x33e690aea97e4ef25f0d140f1bf044d663091daf` | `unchecked_low_level_calls` | `Dexible` | Nhóm 2 — Lỗi chép / lệch cú pháp (sai cú pháp + khác địa chỉ PoC) | Snippet viết `rr.router.call.(routerData)` (thừa dấu `.` và thiếu `rr.`); PoC còn gọi địa chỉ `0xDE62…` khác target. | Cần kiểm chứng lại địa chỉ & override sau khi đối chiếu PoC |
| 19 | [Rico](#19-rico-0x598c6c1c) | `arb` | `0x598c6c1cd9459f882530fc9d7da438cb74c6cb3b` | `unchecked_low_level_calls` | `BankDiamond` (src: `Vat`) | Nhóm 4 — Chưa chứng minh được ràng buộc Diamond/Facet | Dòng `code.call(data)` khớp chính xác facet `Vat` (`0xc6d7…`), nhưng link Notion chỉ trỏ Diamond `0x598c…`. | Có thể (nếu bổ sung bằng chứng on-chain nối Diamond `0x598c…` với facet `0xc6d7…`) |
| 20 | [MixedSwapRouter](#20-mixedswaprouter-0x58637aaa) | `arb` | `0x58637aaac44e2a2f190d9e1976e236d86d691542` | `unchecked_low_level_calls` | `MixedSwapRouter` | Nhóm 5 — Marker mơ hồ trong cùng hàm | 2/3 marker khớp chính xác, nhưng marker 2 (`data.`) khớp 8 vị trí trong `_processV3Callback`. | Có thể (nếu làm rõ/tách hoặc giữ 2 marker duy nhất theo review thủ công) |

## 4. Hồ sơ kiểm chứng chi tiết từng contract

### #1. GYMNetwork (`0x0288fba0`)

- **Định danh**: `bsc_0x0288fba0bf19072d30490a0f3c81cd9b0634258a.sol` | Chain: `bsc` | Địa chỉ: `0x0288fba0bf19072d30490a0f3c81cd9b0634258a` | Ngày: `20220608` | Category gốc: `access_control`
- **GT cũ (trước khi clean)**: `[{'lines': [1861], 'category': 'access_control', 'function_range': [1861, 1869]}]`
- **File flatten**: [`smartbugs_format/dataset/access_control/bsc_0x0288fba0bf19072d30490a0f3c81cd9b0634258a.sol`](../dataset/access_control/bsc_0x0288fba0bf19072d30490a0f3c81cd9b0634258a.sol)
- **Config cache**: `access_control/bsc@0x0288fba0bf19072d30490a0f3c81cd9b0634258a/config.json`
- **Contract metadata**: deployed=`GymSinglePool` | source_contract=`GymSinglePool` | source_address=`0x0288fba0bf19072d30490a0f3c81cd9b0634258a` | uses_implementation=`False`
- **Notion**: https://web3sec.notion.site/a1adc840b441461a8fabe4c6ecd53cd8
- **Link explorer trên Notion**: https://bscscan.com/address/0x0288fba0bf19072d30490a0f3c81cd9b0634258a#code#F1#L291, https://bscscan.com/address/0xb131c1cc89d209fb5c7250f68d31eff0fb5640d3#code#F1#L299
- **PoC**: https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2022-06/Gym_2_exp.sol (`address_literal_in_poc=False`)
- **Nhóm phân loại**: Nhóm 2 — Lỗi chép / lệch cú pháp (typo nhỏ)
- **Mã lỗi pipeline (`issues`)**: `no_unique_marked_statement_in_deployed_contract_or_bases`, `unresolved_or_foreign_annotations`
- **Ghi chú provenance (`notes`)**: PoC is an incident reference; this address is not a literal in its saved text. No replay or historical proxy binding is claimed.
- **Khả năng khôi phục**: Có thể (nếu dùng override typo có review)

**Bằng chứng phía Notion:**

- **Marker 1** (`marker_kind=inline`, `match_status=marked_code_not_found_in_target`, `function=depositFromOtherContract`, `snippet_line=10`):
```solidity
    ) external external {  //vulnerable point
```
  - `snippet_code` rút trích: `) external external {`

**Source thực tế trong file flatten — Hàm `depositFromOtherContract` trong `GymSinglePool` (dòng 1861–1869):**

```solidity
1861:     function depositFromOtherContract(
1862:         uint256 _depositAmount,
1863:         uint8 _periodId,
1864:         bool isUnlocked,
1865:         address _from
1866:     ) external  {
1867:         require(isPoolActive,'Contract is not running yet');
1868:         _autoDeposit(_depositAmount,_periodId,isUnlocked,_from);
1869:     }
```

**Phân tích đối chiếu:** Notion chép dư từ khóa `external`: `) external external {`, trong khi source thật tại dòng 1866 chỉ là `) external  {`. Pipeline strict không tự sửa typo để ép khớp token.

**Điểm cần kiểm chứng lại:** Xác nhận với Notion/source xem có chấp nhận override typo `external external` -> `external` tại dòng 1866 (hoặc giữ nguyên tắc zero-guesswork).

### #2. GYMNetwork (`0xb131c1cc`)

- **Định danh**: `bsc_0xb131c1cc89d209fb5c7250f68d31eff0fb5640d3.sol` | Chain: `bsc` | Địa chỉ: `0xb131c1cc89d209fb5c7250f68d31eff0fb5640d3` | Ngày: `20220608` | Category gốc: `access_control`
- **GT cũ (trước khi clean)**: `[{'lines': [1920], 'category': 'access_control', 'function_range': [1920, 1930]}]`
- **File flatten**: [`smartbugs_format/dataset/access_control/bsc_0xb131c1cc89d209fb5c7250f68d31eff0fb5640d3.sol`](../dataset/access_control/bsc_0xb131c1cc89d209fb5c7250f68d31eff0fb5640d3.sol)
- **Config cache**: `access_control/bsc@0xb131c1cc89d209fb5c7250f68d31eff0fb5640d3/config.json`
- **Contract metadata**: deployed=`GymSinglePool` | source_contract=`GymSinglePool` | source_address=`0xb131c1cc89d209fb5c7250f68d31eff0fb5640d3` | uses_implementation=`False`
- **Notion**: https://web3sec.notion.site/a1adc840b441461a8fabe4c6ecd53cd8
- **Link explorer trên Notion**: https://bscscan.com/address/0x0288fba0bf19072d30490a0f3c81cd9b0634258a#code#F1#L291, https://bscscan.com/address/0xb131c1cc89d209fb5c7250f68d31eff0fb5640d3#code#F1#L299
- **PoC**: https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2022-06/Gym_2_exp.sol (`address_literal_in_poc=False`)
- **Nhóm phân loại**: Nhóm 1 — Sai contract / phiên bản (bản đã vá lỗi)
- **Mã lỗi pipeline (`issues`)**: `notion_identifies_this_address_as_bug_fixed`, `no_unique_marked_statement_in_deployed_contract_or_bases`, `unresolved_or_foreign_annotations`
- **Ghi chú provenance (`notes`)**: PoC is an incident reference; this address is not a literal in its saved text. No replay or historical proxy binding is claimed.
- **Khả năng khôi phục**: Không (đây là bản đã vá lỗi)

**Bằng chứng phía Notion:**

- **Marker 1** (`marker_kind=inline`, `match_status=marked_code_not_found_in_target`, `function=depositFromOtherContract`, `snippet_line=10`):
```solidity
    ) external external {  //vulnerable point
```
  - `snippet_code` rút trích: `) external external {`

**Source thực tế trong file flatten — Hàm `depositFromOtherContract` trong `GymSinglePool` (dòng 1920–1930):**

```solidity
1920:     function depositFromOtherContract(
1921:         uint256 _depositAmount,
1922:         uint8 _periodId,
1923:         bool isUnlocked,
1924:         address _from
1925:     ) external onlyBank {
1926:         require(isPoolActive,'Contract is not running yet');
1927:         _autoDeposit(_depositAmount,_periodId,isUnlocked,_from);
1928: 
1929:         _updateLevelPoolQualification(_from);
1930:     }
```

**Phân tích đối chiếu:** Ngoài lỗi chép `external external` giống mẫu #1, trang Notion đặt địa chỉ `0xb131…` dưới mục **"Bug fixed"** và source thực tế tại dòng 1925 đã có modifier `onlyBank` (`) external onlyBank {`). Đây là contract đã vá lỗi, không phải mẫu vulnerable.

**Điểm cần kiểm chứng lại:** Kiểm tra lại trang Notion gốc (`0xb131…` được ghi là *Bug fixed*) và đối chiếu dòng 1925 có `onlyBank` — nên giữ quyết định loại vĩnh viễn khỏi tập vulnerable.

### #3. Templedao (`0xd2869042`)

- **Định danh**: `eth_0xd2869042e12a3506100af1d192b5b04d65137941.sol` | Chain: `eth` | Địa chỉ: `0xd2869042e12a3506100af1d192b5b04d65137941` | Ngày: `20221011` | Category gốc: `access_control`
- **GT cũ (trước khi clean)**: `[{'lines': [1170], 'category': 'access_control', 'function_range': [1170, 1173]}]`
- **File flatten**: [`smartbugs_format/dataset/access_control/eth_0xd2869042e12a3506100af1d192b5b04d65137941.sol`](../dataset/access_control/eth_0xd2869042e12a3506100af1d192b5b04d65137941.sol)
- **Config cache**: `access_control/eth@0xd2869042e12a3506100af1d192b5b04d65137941/config.json`
- **Contract metadata**: deployed=`StaxLPStaking` | source_contract=`StaxLPStaking` | source_address=`0xd2869042e12a3506100af1d192b5b04d65137941` | uses_implementation=`False`
- **Notion**: https://web3sec.notion.site/f5e0efb872754102b82731745b102ba3
- **Link explorer trên Notion**: https://etherscan.io/address/0xd2869042e12a3506100af1d192b5b04d65137941#code#F1#L241
- **PoC**: https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2022-10/Templedao_exp.sol (`address_literal_in_poc=True`)
- **Nhóm phân loại**: Nhóm 2 — Lỗi chép / lệch cú pháp (typo nhỏ)
- **Mã lỗi pipeline (`issues`)**: `no_unique_marked_statement_in_deployed_contract_or_bases`, `unresolved_or_foreign_annotations`
- **Khả năng khôi phục**: Có thể (nếu dùng override typo có review)

**Bằng chứng phía Notion:**

- **Marker 1** (`marker_kind=inline`, `match_status=marked_code_not_found_in_target`, `function=migrateStake`, `snippet_line=10`):
```solidity
    function migrateStake(address oldStaking, uint256 amount) external {. //vulnerable point
```
  - `snippet_code` rút trích: `function migrateStake(address oldStaking, uint256 amount) external {.`

**Source thực tế trong file flatten — Hàm `migrateStake` trong `StaxLPStaking` (dòng 1170–1173):**

```solidity
1170:     function migrateStake(address oldStaking, uint256 amount) external {
1171:         StaxLPStaking(oldStaking).migrateWithdraw(msg.sender, amount);
1172:         _applyStake(msg.sender, amount);
1173:     }
```

**Phân tích đối chiếu:** Snippet trên Notion thừa một dấu chấm ở cuối signature: `external {.` thay vì `external {` tại dòng 1170 của file flatten.

**Điểm cần kiểm chứng lại:** Nếu chấp nhận sửa typo dấu chấm `.` theo review thủ công, có thể map chính xác về `migrateStake` dòng 1170.

### #4. MBC (`0x4e87880a`)

- **Định danh**: `bsc_0x4e87880a72f6896e7e0a635a5838ffc89b13bd17.sol` | Chain: `bsc` | Địa chỉ: `0x4e87880a72f6896e7e0a635a5838ffc89b13bd17` | Ngày: `20221129` | Category gốc: `access_control`
- **GT cũ (trước khi clean)**: `[{'lines': [1260], 'category': 'access_control', 'function_range': [1260, 1264]}]`
- **File flatten**: [`smartbugs_format/dataset/access_control/bsc_0x4e87880a72f6896e7e0a635a5838ffc89b13bd17.sol`](../dataset/access_control/bsc_0x4e87880a72f6896e7e0a635a5838ffc89b13bd17.sol)
- **Config cache**: `access_control/bsc@0x4e87880a72f6896e7e0a635a5838ffc89b13bd17/config.json`
- **Contract metadata**: deployed=`MBC` | source_contract=`MBC` | source_address=`0x4e87880a72f6896e7e0a635a5838ffc89b13bd17` | uses_implementation=`False`
- **Notion**: https://web3sec.notion.site/f6db9bb68bb94381bc1063e9a9c3f88c
- **Link explorer trên Notion**: https://bscscan.com/address/0x4e87880a72f6896e7e0a635a5838ffc89b13bd17#code#L1263
- **PoC**: https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2022-11/MBC_ZZSH_exp.sol (`address_literal_in_poc=True`)
- **Nhóm phân loại**: Nhóm 2 — Lỗi chép / lệch cú pháp (typo nhỏ)
- **Mã lỗi pipeline (`issues`)**: `no_unique_marked_statement_in_deployed_contract_or_bases`, `unresolved_or_foreign_annotations`
- **Khả năng khôi phục**: Có thể (nếu dùng override typo có review)

**Bằng chứng phía Notion:**

- **Marker 1** (`marker_kind=inline`, `match_status=marked_code_not_found_in_target`, `function=swapAndLiquifyStepv1`, `snippet_line=1`):
```solidity
function swapAndLiquifyStepv1() public {. //vulnerable point
```
  - `snippet_code` rút trích: `function swapAndLiquifyStepv1() public {.`

**Source thực tế trong file flatten — Hàm `swapAndLiquifyStepv1` trong `MBC` (dòng 1260–1264):**

```solidity
1260:     function swapAndLiquifyStepv1() public {
1261:         uint256 ethBalance = ETH.balanceOf(address(this));
1262:         uint256 tokenBalance = balanceOf(address(this));
1263:         addLiquidityUsdt(tokenBalance, ethBalance);
1264:     }
```

**Phân tích đối chiếu:** Tương tự Templedao, snippet trên Notion thừa dấu chấm: `public {.` thay vì `public {` tại dòng 1260 của file flatten.

**Điểm cần kiểm chứng lại:** Nếu chấp nhận sửa typo dấu chấm `.` theo review thủ công, có thể map chính xác về `swapAndLiquifyStepv1` dòng 1260.

### #5. SafeMoon (`0x42981d0b`)

- **Định danh**: `bsc_0x42981d0bfbaf196529376ee702f2a9eb9092fcb5.sol` | Chain: `bsc` | Địa chỉ: `0x42981d0bfbAf196529376EE702F2a9Eb9092fcB5` | Ngày: `20230328` | Category gốc: `access_control`
- **GT cũ (trước khi clean)**: `[{'lines': [1763], 'category': 'access_control', 'function_range': [1763, 1768]}]`
- **File flatten**: [`smartbugs_format/dataset/access_control/bsc_0x42981d0bfbaf196529376ee702f2a9eb9092fcb5.sol`](../dataset/access_control/bsc_0x42981d0bfbaf196529376ee702f2a9eb9092fcb5.sol)
- **Config cache**: `access_control/bsc@0x42981d0bfbAf196529376EE702F2a9Eb9092fcB5/implementation/config.json`
- **Contract metadata**: deployed=`TransparentUpgradeableProxy` | source_contract=`Safemoon` | source_address=`0xa35aae8d40da30bd4b524ae105c27430340b3618` | uses_implementation=`True`
- **Notion**: https://web3sec.notion.site/fa3c3cffd3254c0181ae3f9cd640890b
- **Link explorer trên Notion**: https://bscscan.com/address/0xeb11a0a0bef1ac028b8c2d4cd64138dd5938ca7a#code%23L1737
- **PoC**: https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2023-03/safeMoon_exp.sol (`address_literal_in_poc=True`)
- **Nhóm phân loại**: Nhóm 1 — Sai contract / phiên bản (lệch Proxy implementation)
- **Mã lỗi pipeline (`issues`)**: `implementation_not_bound_to_notion_source_link`, `no_unique_marked_statement_in_deployed_contract_or_bases`, `unresolved_or_foreign_annotations`
- **Khả năng khôi phục**: Chỉ khi thay bằng source implementation lịch sử đúng (`0xeb11a0…`)

**Bằng chứng phía Notion:**

- **Marker 1** (`marker_kind=inline`, `match_status=marked_code_not_found_in_target`, `function=burn`, `snippet_line=1`):
```solidity
function burn(address from, uint256 amount) public {   // Vulnerable Point: Public Burn function Without proper Access Control
```
  - `snippet_code` rút trích: `function burn(address from, uint256 amount) public {`

**Source thực tế trong file flatten — Hàm `burn` trong `Safemoon` implementation `0xa35aae…` (dòng 1763–1768):**

```solidity
1763:     function burn(uint256 amount) public whenNotPaused onlyWhitelistMint {
1764:         if (msg.sender != owner()) {
1765:             require(amount <= _maxTxAmount, "Transfer amount exceeds the maxTxAmount.");
1766:         }
1767:         _tokenTransfer(msg.sender, bridgeBurnAddress, amount, 0, false);
1768:     }
```

**Phân tích đối chiếu:** Địa chỉ chính là `TransparentUpgradeableProxy`. Link nguồn Notion trỏ thẳng vào implementation `0xeb11a0a0bef1ac028b8c2d4cd64138dd5938ca7a` với hàm `burn(address from, uint256 amount) public {`, nhưng file source đang lưu trong repo lấy từ implementation `0xa35aae8d40da30bd4b524ae105c27430340b3618` (hàm tại dòng 1763 là `burn(uint256 amount) public whenNotPaused onlyWhitelistMint` đã có guard).

**Điểm cần kiểm chứng lại:** Kiểm tra BscScan cho `0xeb11a0…` (bản bị hack) so với `0xa35aae…` (bản trong repo); muốn khôi phục cần lấy source của `0xeb11a0…`.

### #6. LegendaryMoneyMonNft (`0x92D60629`)

- **Định danh**: `bsc_0x92d60629ff5d53a0098b51e9b1d59546d1d8e5b6.sol` | Chain: `bsc` | Địa chỉ: `0x92D60629FF5d53a0098B51E9b1D59546D1D8e5B6` | Ngày: `20260528` | Category gốc: `access_control`
- **GT cũ (trước khi clean)**: `[{'lines': [936], 'category': 'access_control', 'function_range': [936, 944]}]`
- **File flatten**: [`smartbugs_format/dataset/access_control/bsc_0x92d60629ff5d53a0098b51e9b1d59546d1d8e5b6.sol`](../dataset/access_control/bsc_0x92d60629ff5d53a0098b51e9b1d59546d1d8e5b6.sol)
- **Config cache**: `access_control/bsc@0x92D60629FF5d53a0098B51E9b1D59546D1D8e5B6/config.json`
- **Contract metadata**: deployed=`LegendaryMoneyMonNft` | source_contract=`LegendaryMoneyMonNft` | source_address=`0x92d60629ff5d53a0098b51e9b1d59546d1d8e5b6` | uses_implementation=`False`
- **Notion**: https://web3sec.notion.site/38372927411381e6bcfee7788b2ee464
- **Link explorer trên Notion**: _(không có trong snapshot)_
- **PoC**: https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2026-05/LegendaryMoneyMonNft_exp.sol (`address_literal_in_poc=True`)
- **Nhóm phân loại**: Nhóm 2 — Lỗi chép / lệch cú pháp (lệch biến/signature)
- **Mã lỗi pipeline (`issues`)**: `no_unique_marked_statement_in_deployed_contract_or_bases`, `unresolved_or_foreign_annotations`
- **Khả năng khôi phục**: Chỉ khi review thủ công / override có kiểm chứng

**Bằng chứng phía Notion:**

- **Marker 1** (`marker_kind=inline`, `match_status=marked_code_not_found_in_target`, `function=recoverSigner`, `snippet_line=3`):
```solidity
    return ecrecover(hash, v, r, s);   // <-- never checks for the address(0) return
```
  - `snippet_code` rút trích: `return ecrecover(hash, v, r, s);`

**Source thực tế trong file flatten — Hàm `recoverSigner` trong `LegendaryMoneyMonNft` (dòng 936–944):**

```solidity
 936:     function recoverSigner(bytes32 _ethSignedMessageHash, bytes memory _signature)
 937:         private
 938:         pure
 939:         returns (address)
 940:     {
 941:         (bytes32 r, bytes32 s, uint8 v) = splitSignature(_signature);
 942: 
 943:         return ecrecover(_ethSignedMessageHash, v, r, s);
 944:     }
```

**Phân tích đối chiếu:** Snippet Notion viết `return ecrecover(hash, v, r, s);`, còn file flatten (dòng 936–944) có tham số `_ethSignedMessageHash` và dòng 943 là `return ecrecover(_ethSignedMessageHash, v, r, s);`. Notion page cũng không kèm link BscScan.

**Điểm cần kiểm chứng lại:** Đối chiếu trực tiếp hàm `recoverSigner` (dòng 936–944) xem snippet Notion là viết rút gọn hay chép từ phiên bản khác.

### #7. BYToken (`0x6f50cffE`)

- **Định danh**: `bsc_0x6f50cffecd4e00ecf7e442774c08c089450b62ca.sol` | Chain: `bsc` | Địa chỉ: `0x6f50cffEcd4e00EcF7E442774C08c089450B62Ca` | Ngày: `20260604` | Category gốc: `access_control`
- **GT cũ (trước khi clean)**: `[{'lines': [3656], 'category': 'access_control', 'function_range': [3656, 3658]}]`
- **File flatten**: [`smartbugs_format/dataset/access_control/bsc_0x6f50cffecd4e00ecf7e442774c08c089450b62ca.sol`](../dataset/access_control/bsc_0x6f50cffecd4e00ecf7e442774c08c089450b62ca.sol)
- **Config cache**: `access_control/bsc@0x6f50cffEcd4e00EcF7E442774C08c089450B62Ca/config.json`
- **Contract metadata**: deployed=`BYToken` | source_contract=`BYToken` | source_address=`0x6f50cffecd4e00ecf7e442774c08c089450b62ca` | uses_implementation=`False`
- **Notion**: https://web3sec.notion.site/383729274113811aa030dabc9e67907f
- **Link explorer trên Notion**: _(không có trong snapshot)_
- **PoC**: https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2026-06/BYToken_exp.sol (`address_literal_in_poc=True`)
- **Nhóm phân loại**: Nhóm 3 — Không có annotation dòng lỗi thực sự trên Notion
- **Mã lỗi pipeline (`issues`)**: `no_explicit_source_annotation`, `no_unique_marked_statement_in_deployed_contract_or_bases`
- **Khả năng khôi phục**: Không (trừ khi bổ sung annotation nguồn mới)

**Bằng chứng phía Notion:**

- _(Pipeline không tìm thấy marker annotation hợp lệ mới nào trong trang Notion — xem nguyên văn code block Notion bên dưới)_:
```solidity
function triggerAutoBurn() external; // permissionless; burns BY inside the pair
PAIR.sync();              // after donating WBNB to hit trading threshold
BY.triggerAutoBurn();     // crashes BY reserve -> BY overvalued vs WBNB
```

**Source thực tế trong file flatten — Hàm `triggerAutoBurn` trong `BYToken` (dòng 3656–3658):**

```solidity
3656:     function triggerAutoBurn() external {
3657:         _autoBurn(true);
3658:     }
```

**Phân tích đối chiếu:** Code block trên Notion chỉ là 3 dòng tóm tắt flow tấn công: khai báo interface `function triggerAutoBurn() external;` và hai lời gọi `PAIR.sync();` / `BY.triggerAutoBurn();` kèm comment mô tả cơ chế giá, không phải đoạn code lấy từ thân hàm `triggerAutoBurn` (dòng 3656–3658).

**Điểm cần kiểm chứng lại:** Xem lại block code trên Notion (`inputs.json`) — đây là pseudocode/tóm tắt luồng khai thác, không có dấu đánh dấu dòng lỗi trong source gốc.

### #8. Uranium (`0xA943eA14`)

- **Định danh**: `bsc_0xa943ea143cd7e79806d670f4a7cf08f8922a454f.sol` | Chain: `bsc` | Địa chỉ: `0xA943eA143cd7E79806d670f4a7cf08F8922a454F` | Ngày: `20210428` | Category gốc: `arithmetic`
- **GT cũ (trước khi clean)**: `[{'lines': [450], 'category': 'arithmetic', 'function_range': [450, 478]}]`
- **File flatten**: [`smartbugs_format/dataset/arithmetic/bsc_0xa943ea143cd7e79806d670f4a7cf08f8922a454f.sol`](../dataset/arithmetic/bsc_0xa943ea143cd7e79806d670f4a7cf08f8922a454f.sol)
- **Config cache**: `arithmetic/bsc@0xA943eA143cd7E79806d670f4a7cf08F8922a454F/config.json`
- **Contract metadata**: deployed=`UraniumFactory` | source_contract=`UraniumFactory` | source_address=`0xa943ea143cd7e79806d670f4a7cf08f8922a454f` | uses_implementation=`False`
- **Notion**: https://web3sec.notion.site/5382319195184d1d85ab70b193b7d444
- **Link explorer trên Notion**: https://bscscan.com/address/0xA943eA143cd7E79806d670f4a7cf08F8922a454F#code#F3#L180
- **PoC**: https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2021-04/Uranium_exp.sol (`address_literal_in_poc=True`)
- **Nhóm phân loại**: Nhóm 1 — Sai contract / phiên bản (sai contract đích)
- **Mã lỗi pipeline (`issues`)**: `no_unique_marked_statement_in_deployed_contract_or_bases`, `unresolved_or_foreign_annotations`
- **Khả năng khôi phục**: Chỉ khi đổi sang đúng contract `UraniumPair`

**Bằng chứng phía Notion:**

- **Marker 1** (`marker_kind=inline`, `match_status=marked_code_not_found_in_target`, `function=swap`, `snippet_line=22`):
```solidity
        uint balance0Adjusted = balance0.mul(10000).sub(amount0In.mul(16)); //vulnerable point
```
  - `snippet_code` rút trích: `uint balance0Adjusted = balance0.mul(10000).sub(amount0In.mul(16));`
  - Khớp ngoài target contract (1): `[{'source_file': 'home/camille/Project/swap/uranium/swap-core/contracts/UraniumPair.sol', 'source_line': 180, 'source_end_line': 180, 'function': 'swap', 'function_line': 159, 'owner': 'UraniumPair', 'owner_kind': 'contract'}]`
- **Marker 2** (`marker_kind=inline`, `match_status=marked_code_not_found_in_target`, `function=swap`, `snippet_line=23`):
```solidity
        uint balance1Adjusted = balance1.mul(10000).sub(amount1In.mul(16)); //vulnerable point
```
  - `snippet_code` rút trích: `uint balance1Adjusted = balance1.mul(10000).sub(amount1In.mul(16));`
  - Khớp ngoài target contract (1): `[{'source_file': 'home/camille/Project/swap/uranium/swap-core/contracts/UraniumPair.sol', 'source_line': 181, 'source_end_line': 181, 'function': 'swap', 'function_line': 159, 'owner': 'UraniumPair', 'owner_kind': 'contract'}]`
- **Marker 3** (`marker_kind=inline`, `match_status=marked_code_not_found_in_target`, `function=swap`, `snippet_line=24`):
```solidity
        require(balance0Adjusted.mul(balance1Adjusted) >= uint(_reserve0).mul(_reserve1).mul(1000**2), 'UraniumSwap: K'); //vulnerable
```
  - `snippet_code` rút trích: `require(balance0Adjusted.mul(balance1Adjusted) >= uint(_reserve0).mul(_reserve1).mul(1000**2), 'UraniumSwap: K');`
  - Khớp ngoài target contract (1): `[{'source_file': 'home/camille/Project/swap/uranium/swap-core/contracts/UraniumPair.sol', 'source_line': 182, 'source_end_line': 182, 'function': 'swap', 'function_line': 159, 'owner': 'UraniumPair', 'owner_kind': 'contract'}]`

**Source thực tế trong file flatten — Hàm `swap` trong `UraniumPair` (dòng 450–453 & 470–478; contract đích Etherscan là `UraniumFactory`):**

```solidity
 450:     function swap(uint amount0Out, uint amount1Out, address to, bytes calldata data) external lock {
 451:         require(amount0Out > 0 || amount1Out > 0, 'UraniumSwap: INSUFFICIENT_OUTPUT_AMOUNT');
 452:         (uint112 _reserve0, uint112 _reserve1,) = getReserves(); // gas savings
 453:         require(amount0Out < _reserve0 && amount1Out < _reserve1, 'UraniumSwap: INSUFFICIENT_LIQUIDITY');
  ...
 470:         { // scope for reserve{0,1}Adjusted, avoids stack too deep errors
 471:         uint balance0Adjusted = balance0.mul(10000).sub(amount0In.mul(16));
 472:         uint balance1Adjusted = balance1.mul(10000).sub(amount1In.mul(16));
 473:         require(balance0Adjusted.mul(balance1Adjusted) >= uint(_reserve0).mul(_reserve1).mul(1000**2), 'UraniumSwap: K');
 474:         }
 475: 
 476:         _update(balance0, balance1, _reserve0, _reserve1);
 477:         emit Swap(msg.sender, amount0In, amount1In, amount0Out, amount1Out, to);
 478:     }
```

**Phân tích đối chiếu:** Địa chỉ trong dataset là `0xA943…`, trên Etherscan/BscScan là contract `UraniumFactory`. Tuy nhiên cả 3 dòng được Notion đánh dấu (`balance0Adjusted`, `balance1Adjusted`, `require(..., 'UraniumSwap: K')`) lại nằm trong `UraniumPair.swap` (dòng 471–473 của file flatten; file gốc `UraniumPair.sol:180–182`).

**Điểm cần kiểm chứng lại:** Kiểm tra PoC `Uranium_exp.sol` và quyết định xem có giữ địa chỉ `UraniumFactory` hay thay bằng địa chỉ Pair bị khai thác thực tế.

### #9. PancakeBunny (`0x819eea71`)

- **Định danh**: `bsc_0x819eea71d3f93bb604816f1797d4828c90219b5d.sol` | Chain: `bsc` | Địa chỉ: `0x819eea71d3f93bb604816f1797d4828c90219b5d` | Ngày: `20210519` | Category gốc: `arithmetic`
- **GT cũ (trước khi clean)**: `[{'lines': [1605], 'category': 'arithmetic', 'function_range': [1605, 1636]}]`
- **File flatten**: [`smartbugs_format/dataset/arithmetic/bsc_0x819eea71d3f93bb604816f1797d4828c90219b5d.sol`](../dataset/arithmetic/bsc_0x819eea71d3f93bb604816f1797d4828c90219b5d.sol)
- **Config cache**: `arithmetic/bsc@0x819eea71d3f93bb604816f1797d4828c90219b5d/config.json`
- **Contract metadata**: deployed=`BunnyMinterV2` | source_contract=`BunnyMinterV2` | source_address=`0x819eea71d3f93bb604816f1797d4828c90219b5d` | uses_implementation=`False`
- **Notion**: https://web3sec.notion.site/b83b7861e5e0468298b5e3396c70547f
- **Link explorer trên Notion**: https://bscscan.com/address/0x819eea71d3f93bb604816f1797d4828c90219b5d#code#F1#L204, https://www.bscscan.com/address/0xed1443def66e4e8901377467d449499eaba1559a#code#F1#L235
- **PoC**: https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2021-05/PancakeBunny_exp.sol (`address_literal_in_poc=False`)
- **Nhóm phân loại**: Nhóm 1 — Sai contract / phiên bản (sai contract đích)
- **Mã lỗi pipeline (`issues`)**: `no_unique_marked_statement_in_deployed_contract_or_bases`, `unresolved_or_foreign_annotations`
- **Ghi chú provenance (`notes`)**: PoC is an incident reference; this address is not a literal in its saved text. No replay or historical proxy binding is claimed.
- **Khả năng khôi phục**: Chỉ khi đổi sang đúng contract `PriceCalculatorBSC`

**Bằng chứng phía Notion:**

- **Marker 1** (`marker_kind=inline`, `match_status=marked_code_not_found_in_target`, `function=valueOfAsset`, `snippet_line=28`):
```solidity
                valueInBNB = amount.mul(IBEP20(WBNB).balanceOf(address(asset))).mul(2).div(IPancakePair(asset).totalSupply()); //vulnerable point, incorrect calculation
```
  - `snippet_code` rút trích: `valueInBNB = amount.mul(IBEP20(WBNB).balanceOf(address(asset))).mul(2).div(IPancakePair(asset).totalSupply());`
  - Khớp ngoài target contract (1): `[{'source_file': 'contracts/dashboard/calculator/PriceCalculatorBSC.sol', 'source_line': 110, 'source_end_line': 110, 'function': 'valueOfAsset', 'function_line': 101, 'owner': 'PriceCalculatorBSC', 'owner_kind': 'contract'}]`

**Source thực tế trong file flatten — Hàm `valueOfAsset` trong `PriceCalculatorBSC` (dòng 1625–1637; contract đích Etherscan là `BunnyMinterV2`):**

```solidity
1625:             address pairToken = pairTokens[asset] == address(0) ? WBNB : pairTokens[asset];
1626:             address pair = factory.getPair(asset, pairToken);
1627:             if (IBEP20(asset).balanceOf(pair) == 0) return (0, 0);
1628: 
1629:             valueInBNB = IBEP20(pairToken).balanceOf(pair).mul(amount).div(IBEP20(asset).balanceOf(pair));
1630:             if (pairToken != WBNB) {
1631:                 (uint pairValueInBNB,) = valueOfAsset(pairToken, 1e18);
1632:                 valueInBNB = valueInBNB.mul(pairValueInBNB).div(1e18);
1633:             }
1634:             valueInUSD = valueInBNB.mul(priceOfBNB()).div(1e18);
1635:         }
1636:     }
1637: }
```

**Phân tích đối chiếu:** Địa chỉ trong dataset là `0x819e…` (`BunnyMinterV2`). Dòng được Notion đánh dấu (`valueInBNB = amount.mul(...)`) nằm trong `PriceCalculatorBSC.valueOfAsset` (file gốc `PriceCalculatorBSC.sol:110`, dòng 1632/vùng `valueOfAsset` trong flatten là ở phần `PriceCalculatorBSC`, không thuộc `BunnyMinterV2` hay base của nó).

**Điểm cần kiểm chứng lại:** Kiểm tra link thứ 2 trên Notion (`0xed1443…` — `PriceCalculatorBSC`) và PoC `PancakeBunny_exp.sol` để xác định contract đích đúng.

### #10. RL Token (`0x4bbfae57`)

- **Định danh**: `bsc_0x4bbfae575dd47bcfd5770ab4bc54eb83db088888.sol` | Chain: `bsc` | Địa chỉ: `0x4bbfae575dd47bcfd5770ab4bc54eb83db088888` | Ngày: `20221001` | Category gốc: `arithmetic`
- **GT cũ (trước khi clean)**: `[{'lines': [1107], 'category': 'arithmetic', 'function_range': [1107, 1121]}, {'lines': [1123], 'category': 'arithmetic', 'function_range': [1123, 1134]}]`
- **File flatten**: [`smartbugs_format/dataset/arithmetic/bsc_0x4bbfae575dd47bcfd5770ab4bc54eb83db088888.sol`](../dataset/arithmetic/bsc_0x4bbfae575dd47bcfd5770ab4bc54eb83db088888.sol)
- **Config cache**: `arithmetic/bsc@0x4bbfae575dd47bcfd5770ab4bc54eb83db088888/config.json`
- **Contract metadata**: deployed=`RLToken` | source_contract=`RLToken` | source_address=`0x4bbfae575dd47bcfd5770ab4bc54eb83db088888` | uses_implementation=`False`
- **Notion**: https://web3sec.notion.site/123fea6439714bc48bbc42c585f2cb2b
- **Link explorer trên Notion**: https://bscscan.com/address/0x335ddcE3f07b0bdaFc03F56c1b30D3b269366666#code#F1#L49, https://bscscan.com/address/0x4bbfae575dd47bcfd5770ab4bc54eb83db088888#code#F1#L129
- **PoC**: https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2022-10/RL_exp.sol (`address_literal_in_poc=True`)
- **Nhóm phân loại**: Nhóm 1 — Sai contract / phiên bản (sai contract đích)
- **Mã lỗi pipeline (`issues`)**: `no_unique_marked_statement_in_deployed_contract_or_bases`, `unresolved_or_foreign_annotations`
- **Khả năng khôi phục**: Chỉ khi đổi sang đúng contract `LpIncentive` (`0x335ddc…`)

**Bằng chứng phía Notion:**

- **Marker 1** (`marker_kind=inline`, `match_status=marked_code_not_found_in_target`, `function=distributeAirdrop`, `snippet_line=6`):
```solidity
        uint256 rewards = getUserUnclaimedRewards(user); //vulnerable point
```
  - `snippet_code` rút trích: `uint256 rewards = getUserUnclaimedRewards(user);`
  - Khớp ngoài target contract (1): `[{'source_file': 'contracts/demo/LpIncentive.sol', 'source_line': 55, 'source_end_line': 55, 'function': 'distributeAirdrop', 'function_line': 50, 'owner': 'LpIncentive', 'owner_kind': 'contract'}]`
- **Marker 2** (`marker_kind=following_statement`, `match_status=marked_code_not_found_in_target`, `function=getUserUnclaimedRewards`, `snippet_line=26`):
```solidity
				//vulnerable point, Incorrect Reward calculation. only check balanceof of user without any requirement.
```
  - `snippet_code` rút trích: `return userUnclaimedRewards[user] + (newIndex - userIndex) * lpToken.balanceOf(user) / PRECISION;`
  - Khớp ngoài target contract (1): `[{'source_file': 'contracts/demo/LpIncentive.sol', 'source_line': 75, 'source_end_line': 75, 'function': 'getUserUnclaimedRewards', 'function_line': 66, 'owner': 'LpIncentive', 'owner_kind': 'contract'}]`

**Source thực tế trong file flatten — Các hàm trong `LpIncentive` (dòng 1107–1134; contract đích Etherscan là `RLToken`):**

```solidity
1107:     function distributeAirdrop(address user) public override {
1108:         if (block.timestamp < airdropStartTime) {
1109:             return;
1110:         }
1111:         updateIndex();
1112:         uint256 rewards = getUserUnclaimedRewards(user);
1113:         usersIndex[user] = globalAirdropInfo.index;
1114:         if (rewards > 0) {
1115:             uint256 bal = rewardToken.balanceOf(address(this));
1116:             if (bal >= rewards) {
1117:                 rewardToken.transfer(user, rewards);
1118:                 userUnclaimedRewards[user] = 0;
1119:             }
1120:         }
1121:     }
1122: 
1123:     function getUserUnclaimedRewards(address user) public view returns (uint256) {
1124:         if (block.timestamp < airdropStartTime) {
1125:             return 0;
1126:         }
1127:         (uint256 newIndex,) = getNewIndex();
1128:         uint256 userIndex = usersIndex[user];
1129:         if (userIndex >= newIndex || userIndex == 0) {
1130:             return userUnclaimedRewards[user];
1131:         } else {
1132:             return userUnclaimedRewards[user] + (newIndex - userIndex) * lpToken.balanceOf(user) / PRECISION;
1133:         }
1134:     }
```

**Phân tích đối chiếu:** Địa chỉ trong dataset là `0x4bbf…` (`RLToken`), nhưng cả 2 marker trên Notion (`distributeAirdrop` và `getUserUnclaimedRewards`) đều thuộc contract `LpIncentive` (file gốc `LpIncentive.sol:55, 75`; trong flatten là dòng 1112 và 1132). Trang Notion có gắn link địa chỉ riêng của `LpIncentive` là `0x335ddcE3f07b0bdaFc03F56c1b30D3b269366666`.

**Điểm cần kiểm chứng lại:** Xác nhận địa chỉ `0x335ddc…` trên BscScan và PoC `RL_exp.sol` để tách hoặc chuyển target sang `LpIncentive`.

### #11. DYNA (`0xa7b5eabc`)

- **Định danh**: `bsc_0xa7b5eabc3ee82c585f5f4ccc26b81c3bd62ff3a9.sol` | Chain: `bsc` | Địa chỉ: `0xa7b5eabc3ee82c585f5f4ccc26b81c3bd62ff3a9` | Ngày: `20230222` | Category gốc: `arithmetic`
- **GT cũ (trước khi clean)**: `[{'lines': [504], 'category': 'arithmetic', 'function_range': [504, 523]}]`
- **File flatten**: [`smartbugs_format/dataset/arithmetic/bsc_0xa7b5eabc3ee82c585f5f4ccc26b81c3bd62ff3a9.sol`](../dataset/arithmetic/bsc_0xa7b5eabc3ee82c585f5f4ccc26b81c3bd62ff3a9.sol)
- **Config cache**: `arithmetic/bsc@0xa7b5eabc3ee82c585f5f4ccc26b81c3bd62ff3a9/config.json`
- **Contract metadata**: deployed=`StakingDYNA` | source_contract=`StakingDYNA` | source_address=`0xa7b5eabc3ee82c585f5f4ccc26b81c3bd62ff3a9` | uses_implementation=`False`
- **Notion**: https://web3sec.notion.site/4d62b532b92b44c5a2903152424e6581
- **Link explorer trên Notion**: https://bscscan.com/address/0xa7b5eabc3ee82c585f5f4ccc26b81c3bd62ff3a9#code#F1#L79
- **PoC**: https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2023-02/DYNA_exp.sol (`address_literal_in_poc=True`)
- **Nhóm phân loại**: Nhóm 2 — Lỗi chép / lệch cú pháp (lệch biến + 2 nhánh)
- **Mã lỗi pipeline (`issues`)**: `no_unique_marked_statement_in_deployed_contract_or_bases`, `unresolved_or_foreign_annotations`
- **Khả năng khôi phục**: Cần review thủ công chọn nhánh (nhánh `else` không cập nhật `lastProcessAt`)

**Bằng chứng phía Notion:**

- **Marker 1** (`marker_kind=inline`, `match_status=marked_code_not_found_in_target`, `function=deposit`, `snippet_line=16`):
```solidity
		StakeDetail.principal = stakeDetail.principal.add(_stakeAmount); // Vulnerable Point: Does not update lastProcessAt.
```
  - `snippet_code` rút trích: `StakeDetail.principal = stakeDetail.principal.add(_stakeAmount);`

**Source thực tế trong file flatten — Hàm `deposit` trong `StakingDYNA` (dòng 504–523):**

```solidity
 504:     function deposit(uint256 _stakeAmount) external {
 505:         require(enabled, "Staking is not enabled");
 506:         require(
 507:             _stakeAmount > 0,
 508:             "StakingDYNA: stake amount must be greater than 0"
 509:         );
 510:         token.transferFrom(msg.sender, address(this), _stakeAmount);
 511:         StakeDetail storage stakeDetail = stakers[msg.sender];
 512:         if (stakeDetail.firstStakeAt == 0) {
 513:             stakeDetail.principal = stakeDetail.principal.add(_stakeAmount);
 514:             stakeDetail.firstStakeAt = stakeDetail.firstStakeAt == 0
 515:                 ? block.timestamp
 516:                 : stakeDetail.firstStakeAt;
 517:             stakeDetail.lastProcessAt = block.timestamp;
 518:         } else {
 519:             stakeDetail.principal = stakeDetail.principal.add(_stakeAmount);
 520:         }
 521: 
 522:         emit Deposit(msg.sender, _stakeAmount);
 523:     }
```

**Phân tích đối chiếu:** Snippet Notion viết `StakeDetail.principal = stakeDetail.principal.add(_stakeAmount);` (chữ `S` hoa ở vế trái), trong khi source thật viết chữ thường `stakeDetail.principal`. Quan trọng hơn, biểu thức này xuất hiện **2 lần** trong hàm `deposit` (dòng 513 ở nhánh `if (stakeDetail.firstStakeAt == 0)` và dòng 519 ở nhánh `else` không cập nhật `lastProcessAt`). Pipeline không tự đoán để chọn một nhánh.

**Điểm cần kiểm chứng lại:** Đối chiếu comment `// Vulnerable Point: Does not update lastProcessAt.` với dòng 517 vs 519: nhánh `else` (dòng 519) thiếu `stakeDetail.lastProcessAt = block.timestamp;`.

### #12. HundredFinance (`0x7100cbca`)

- **Định danh**: `opt_0x7100cbca885905f922a19006cf7fd5d0e1bbb26c.sol` | Chain: `opt` | Địa chỉ: `0x7100cbca885905f922a19006cf7fd5d0e1bbb26c` | Ngày: `20230415` | Category gốc: `arithmetic`
- **GT cũ (trước khi clean)**: `[{'lines': [1838], 'category': 'arithmetic', 'function_range': [1838, 1929]}]`
- **File flatten**: [`smartbugs_format/dataset/arithmetic/opt_0x7100cbca885905f922a19006cf7fd5d0e1bbb26c.sol`](../dataset/arithmetic/opt_0x7100cbca885905f922a19006cf7fd5d0e1bbb26c.sol)
- **Config cache**: `arithmetic/opt@0x7100cbca885905f922a19006cf7fd5d0e1bbb26c/config.json`
- **Contract metadata**: deployed=`CErc20Delegate` | source_contract=`CErc20Delegate` | source_address=`0x7100cbca885905f922a19006cf7fd5d0e1bbb26c` | uses_implementation=`False`
- **Notion**: https://web3sec.notion.site/e7c51d4fa49f45d59222e8822d2d4f13
- **Link explorer trên Notion**: https://optimistic.etherscan.io/address/0x7100cbca885905f922a19006cf7fd5d0e1bbb26c#code#F8#L123
- **PoC**: https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2023-04/HundredFinance_2_exp.sol (`address_literal_in_poc=False`)
- **Nhóm phân loại**: Nhóm 2 — Lỗi chép / lệch cú pháp (lệch struct arg)
- **Mã lỗi pipeline (`issues`)**: `no_unique_marked_statement_in_deployed_contract_or_bases`, `unresolved_or_foreign_annotations`
- **Ghi chú provenance (`notes`)**: PoC is an incident reference; this address is not a literal in its saved text. No replay or historical proxy binding is claimed.
- **Khả năng khôi phục**: Có thể (nếu dùng override cú pháp có review)

**Bằng chứng phía Notion:**

- **Marker 1** (`marker_kind=inline`, `match_status=marked_code_not_found_in_target`, `function=redeemFresh`, `snippet_line=4`):
```solidity
		(vars.mathErr, vars.redeemTokens) = divScalarByExpTruncate(redeemAmountIn, Exp(vars.exchangeRateMantissa));  // rounded down from 1.9999 -> 1 (should be rounded up to 2)
```
  - `snippet_code` rút trích: `(vars.mathErr, vars.redeemTokens) = divScalarByExpTruncate(redeemAmountIn, Exp(vars.exchangeRateMantissa));`

**Source thực tế trong file flatten — Đoạn gọi `divScalarByExpTruncate` trong `CErc20Delegate.redeemFresh` (dòng 1838–1842 & 1867–1872):**

```solidity
1838:     function redeemFresh(address payable redeemer, uint redeemTokensIn, uint redeemAmountIn) internal returns (uint) {
1839:         require(redeemTokensIn == 0 || redeemAmountIn == 0, "one of redeemTokensIn or redeemAmountIn must be zero");
1840: 
1841:         RedeemLocalVars memory vars;
1842: 
  ...
1867:              */
1868: 
1869:             (vars.mathErr, vars.redeemTokens) = divScalarByExpTruncate(redeemAmountIn, Exp({mantissa: vars.exchangeRateMantissa}));
1870:             if (vars.mathErr != MathError.NO_ERROR) {
1871:                 return failOpaque(Error.MATH_ERROR, FailureInfo.REDEEM_EXCHANGE_AMOUNT_CALCULATION_FAILED, uint(vars.mathErr));
1872:             }
```

**Phân tích đối chiếu:** Snippet Notion viết `Exp(vars.exchangeRateMantissa)`, còn source thật tại dòng 1869 dùng named struct literal `Exp({mantissa: vars.exchangeRateMantissa})`. Link `#F8#L123` không đủ để tự sửa biểu thức Solidity nếu giữ chuẩn khớp token chính xác.

**Điểm cần kiểm chứng lại:** Kiểm tra dòng 1869 của file flatten (chỉ có 1 lần gọi `divScalarByExpTruncate(redeemAmountIn, ...)` trong `redeemFresh`); rất rõ ràng nếu muốn bổ sung vào danh sách override.

### #13. Swapos V2 (`0x8ce2F928`)

- **Định danh**: `eth_0x8ce2f9286f50fbe2464bfd881fab8effc8dc584f.sol` | Chain: `eth` | Địa chỉ: `0x8ce2F9286F50FbE2464BFd881FAb8eFFc8Dc584f` | Ngày: `20230416` | Category gốc: `arithmetic`
- **GT cũ (trước khi clean)**: `[{'lines': [447], 'category': 'arithmetic', 'function_range': [447, 475]}]`
- **File flatten**: [`smartbugs_format/dataset/arithmetic/eth_0x8ce2f9286f50fbe2464bfd881fab8effc8dc584f.sol`](../dataset/arithmetic/eth_0x8ce2f9286f50fbe2464bfd881fab8effc8dc584f.sol)
- **Config cache**: `arithmetic/eth@0x8ce2F9286F50FbE2464BFd881FAb8eFFc8Dc584f/config.json`
- **Contract metadata**: deployed=`SwaposV2Pair` | source_contract=`SwaposV2Pair` | source_address=`0x8ce2f9286f50fbe2464bfd881fab8effc8dc584f` | uses_implementation=`False`
- **Notion**: https://web3sec.notion.site/84008aa2e24840be92b1ecf156c24d0a
- **Link explorer trên Notion**: https://etherscan.io/address/0x2df07c054138bf29348f35a12a22550230bd1405
- **PoC**: https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2023-04/Swapos_exp.sol (`address_literal_in_poc=True`)
- **Nhóm phân loại**: Nhóm 2 — Lỗi chép / lệch cú pháp (lệch revert string)
- **Mã lỗi pipeline (`issues`)**: `no_unique_marked_statement_in_deployed_contract_or_bases`, `unresolved_or_foreign_annotations`
- **Khả năng khôi phục**: Có thể (nếu dùng override string literal có review)

**Bằng chứng phía Notion:**

- **Marker 1** (`marker_kind=inline`, `match_status=marked_code_not_found_in_target`, `function=swap`, `snippet_line=24`):
```solidity
        require(balance0Adjusted.mul(balance1Adjusted) >= uint(_reserve0).mul(_reserve1).mul(1000**2), 'UniswapV2: K');  // @audit: should be 10_000 as above
```
  - `snippet_code` rút trích: `require(balance0Adjusted.mul(balance1Adjusted) >= uint(_reserve0).mul(_reserve1).mul(1000**2), 'UniswapV2: K');`

**Source thực tế trong file flatten — Hàm `swap` trong `SwaposV2Pair` (dòng 447–450 & 468–475):**

```solidity
 447:     function swap(uint amount0Out, uint amount1Out, address to, bytes calldata data) external lock {
 448:         require(amount0Out > 0 || amount1Out > 0, 'SwaposV2: INSUFFICIENT_OUTPUT_AMOUNT');
 449:         (uint112 _reserve0, uint112 _reserve1,) = getReserves(); // gas savings
 450:         require(amount0Out < _reserve0 && amount1Out < _reserve1, 'SwaposV2: INSUFFICIENT_LIQUIDITY');
  ...
 468:         uint balance0Adjusted = balance0.mul(10000).sub(amount0In.mul(10));
 469:         uint balance1Adjusted = balance1.mul(10000).sub(amount1In.mul(10));
 470:         require(balance0Adjusted.mul(balance1Adjusted) >= uint(_reserve0).mul(_reserve1).mul(1000**2), 'SwaposV2: K');
 471:         }
 472: 
 473:         _update(balance0, balance1, _reserve0, _reserve1);
 474:         emit Swap(msg.sender, amount0In, amount1In, amount0Out, amount1Out, to);
 475:     }
```

**Phân tích đối chiếu:** Snippet Notion giữ nguyên revert string gốc của Uniswap (`'UniswapV2: K'`), trong khi source thật của Swapos V2 tại dòng 470 là `'SwaposV2: K'`. Pipeline không tự thay đổi string literal để tránh ép khớp sai contract.

**Điểm cần kiểm chứng lại:** Kiểm tra dòng 470 trong `eth_0x8ce2f9286f50fbe2464bfd881fab8effc8dc584f.sol` và link Etherscan trên Notion (`0x2df07c…`) để quyết định override.

### #14. BabyDogeCoin02 (`0xc7486730`)

- **Định danh**: `bsc_0xc748673057861a797275cd8a068abb95a902e8de.sol` | Chain: `bsc` | Địa chỉ: `0xc748673057861a797275CD8A068AbB95A902e8de` | Ngày: `20230621` | Category gốc: `front_running`
- **GT cũ (trước khi clean)**: `[{'lines': [1049], 'category': 'front_running', 'function_range': [1049, 1070]}]`
- **File flatten**: [`smartbugs_format/dataset/front_running/bsc_0xc748673057861a797275cd8a068abb95a902e8de.sol`](../dataset/front_running/bsc_0xc748673057861a797275cd8a068abb95a902e8de.sol)
- **Config cache**: `front_running/bsc@0xc748673057861a797275CD8A068AbB95A902e8de/config.json`
- **Contract metadata**: deployed=`CoinToken` | source_contract=`CoinToken` | source_address=`0xc748673057861a797275cd8a068abb95a902e8de` | uses_implementation=`False`
- **Notion**: https://web3sec.notion.site/cd3a13edb39646d4b449cd7a59cd4315
- **Link explorer trên Notion**: _(không có trong snapshot)_
- **PoC**: https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2023-06/BabyDogeCoin02_exp.sol (`address_literal_in_poc=True`)
- **Nhóm phân loại**: Nhóm 3 — Không có annotation dòng lỗi thực sự trên Notion
- **Mã lỗi pipeline (`issues`)**: `no_explicit_source_annotation`, `no_unique_marked_statement_in_deployed_contract_or_bases`
- **Khả năng khôi phục**: Không (không có annotation mới từ Notion)

**Bằng chứng phía Notion:**

- _(Pipeline không tìm thấy marker annotation hợp lệ mới nào trong trang Notion — xem nguyên văn code block Notion bên dưới)_:
```solidity
function swapAndLiquify(uint256 contractTokenBalance) private lockTheSwap {
        // split the contract balance into halves
        uint256 half = contractTokenBalance.div(2);
        uint256 otherHalf = contractTokenBalance.sub(half);

        // capture the contract's current ETH balance.
        // this is so that we can capture exactly the amount of ETH that the
        // swap creates, and not make the liquidity event include any ETH that
        // has been manually sent to the contract
        uint256 initialBalance = address(this).balance;

        // swap tokens for ETH
        swapTokensForEth(half); // <- this breaks the ETH -> HATE swap when swap+liquify is triggered

        // how much ETH did we just swap into?
        uint256 newBalance = address(this).balance.sub(initialBalance);

        // add liquidity to uniswap
        addLiquidity(otherHalf, newBalance);
        
        emit SwapAndLiquify(half, newBalance, otherHalf);
    }
```

**Source thực tế trong file flatten — Hàm `swapAndLiquify` trong `CoinToken` (dòng 1049–1068; dòng 1061 mang sẵn comment gốc):**

```solidity
1049:     function swapAndLiquify(uint256 contractTokenBalance) private lockTheSwap {
1050:         // split the contract balance into halves
1051:         uint256 half = contractTokenBalance.div(2);
1052:         uint256 otherHalf = contractTokenBalance.sub(half);
1053: 
1054:         // capture the contract's current ETH balance.
1055:         // this is so that we can capture exactly the amount of ETH that the
1056:         // swap creates, and not make the liquidity event include any ETH that
1057:         // has been manually sent to the contract
1058:         uint256 initialBalance = address(this).balance;
1059: 
1060:         // swap tokens for ETH
1061:         swapTokensForEth(half); // <- this breaks the ETH -> HATE swap when swap+liquify is triggered
1062: 
1063:         // how much ETH did we just swap into?
1064:         uint256 newBalance = address(this).balance.sub(initialBalance);
1065: 
1066:         // add liquidity to uniswap
1067:         addLiquidity(otherHalf, newBalance);
1068:         
```

**Phân tích đối chiếu:** Dòng `swapTokensForEth(half); // <- this breaks the ETH -> HATE swap when swap+liquify is triggered` có sẵn nguyên văn trong source gốc đã verify trên BscScan (`CoinToken.sol:1060`, dòng 1061 của file flatten). Trang Notion chỉ chép lại cả hàm `swapAndLiquify` mà không thêm bất kỳ comment annotation nào mới. (Lưu ý: ở vòng review đầu tiên mẫu này suýt lọt vào tập sạch do regex `this breaks`; đã được sửa và có regression test riêng.)

**Điểm cần kiểm chứng lại:** Kiểm tra `CoinToken.sol:1060` (hoặc dòng 1061 trong flatten) so với block code trên Notion: hai đoạn trùng khớp, không có dấu đánh dấu riêng của Notion.

### #15. Rari Capital (`0xe16db319`)

- **Định danh**: `eth_0xe16db319d9da7ce40b666dd2e365a4b8b3c18217.sol` | Chain: `eth` | Địa chỉ: `0xe16db319d9da7ce40b666dd2e365a4b8b3c18217` | Ngày: `20220430` | Category gốc: `reentrancy`
- **GT cũ (trước khi clean)**: `[{'lines': [2278], 'category': 'reentrancy', 'function_range': [2278, 2350]}]`
- **File flatten**: [`smartbugs_format/dataset/reentrancy/eth_0xe16db319d9da7ce40b666dd2e365a4b8b3c18217.sol`](../dataset/reentrancy/eth_0xe16db319d9da7ce40b666dd2e365a4b8b3c18217.sol)
- **Config cache**: `reentrancy/eth@0xe16db319d9da7ce40b666dd2e365a4b8b3c18217/config.json`
- **Contract metadata**: deployed=`Comptroller` | source_contract=`Comptroller` | source_address=`0xe16db319d9da7ce40b666dd2e365a4b8b3c18217` | uses_implementation=`False`
- **Notion**: https://web3sec.notion.site/9f8f506388c54105abec2af9e6018628
- **Link explorer trên Notion**: https://etherscan.io/address/0xe16db319d9da7ce40b666dd2e365a4b8b3c18217#code#F13#L812, https://etherscan.io/address/0xe16db319d9da7ce40b666dd2e365a4b8b3c18217#code#F6#L136
- **PoC**: https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2022-04/Rari_exp.sol (`address_literal_in_poc=False`)
- **Nhóm phân loại**: Nhóm 1 — Sai contract / phiên bản (sai contract đích)
- **Mã lỗi pipeline (`issues`)**: `no_unique_marked_statement_in_deployed_contract_or_bases`, `unresolved_or_foreign_annotations`
- **Ghi chú provenance (`notes`)**: PoC is an incident reference; this address is not a literal in its saved text. No replay or historical proxy binding is claimed.
- **Khả năng khôi phục**: Chỉ khi đổi sang đúng contract `CToken`

**Bằng chứng phía Notion:**

- **Marker 1** (`marker_kind=inline`, `match_status=marked_code_not_found_in_target`, `function=borrowFresh`, `snippet_line=13`):
```solidity
        doTransferOut(borrower, borrowAmount);  //vulnerable point
```
  - `snippet_code` rút trích: `doTransferOut(borrower, borrowAmount);`
  - Khớp ngoài target contract (1): `[{'source_file': 'CToken.sol', 'source_line': 812, 'source_end_line': 812, 'function': 'borrowFresh', 'function_line': 755, 'owner': 'CToken', 'owner_kind': 'contract'}]`

**Source thực tế trong file flatten — Hàm `borrowFresh` trong `CToken` (dòng 2331–2338; contract đích Etherscan là `Comptroller`):**

```solidity
2331:          *  Note: The cToken must handle variations between ERC-20 and ETH underlying.
2332:          *  On success, the cToken borrowAmount less of cash.
2333:          *  doTransferOut reverts if anything goes wrong, since we can't be sure if side effects occurred.
2334:          */
2335:         doTransferOut(borrower, borrowAmount);
2336: 
2337:         /* We write the previously calculated values into storage */
2338:         accountBorrows[borrower].principal = vars.accountBorrowsNew;
```

**Phân tích đối chiếu:** Địa chỉ lưu trong dataset (`0xe16d…`) là `Comptroller`, nhưng hàm `borrowFresh` và dòng `doTransferOut(borrower, borrowAmount);` thuộc contract `CToken` (`CToken.sol:812`, dòng 2335 trong file flatten — là file đính kèm cùng bundle chứ không nằm trong `Comptroller` hay base của nó).

**Điểm cần kiểm chứng lại:** Kiểm tra PoC `Rari_exp.sol` và cấu trúc bundle `0xe16d…` trên Etherscan để xác định đúng contract bị khai thác (`CToken` cụ thể).

### #16. GoodDollar (`0x0c6c80d2`)

- **Định danh**: `eth_0x0c6c80d2061afa35e160f3799411d83bdeea0a5a.sol` | Chain: `eth` | Địa chỉ: `0x0c6c80d2061afa35e160f3799411d83bdeea0a5a` | Ngày: `20231216` | Category gốc: `reentrancy`
- **GT cũ (trước khi clean)**: `[{'lines': [8753], 'category': 'reentrancy', 'function_range': [8753, 8840]}]`
- **File flatten**: [`smartbugs_format/dataset/reentrancy/eth_0x0c6c80d2061afa35e160f3799411d83bdeea0a5a.sol`](../dataset/reentrancy/eth_0x0c6c80d2061afa35e160f3799411d83bdeea0a5a.sol)
- **Config cache**: `reentrancy/eth@0x0c6c80d2061afa35e160f3799411d83bdeea0a5a/implementation/config.json`
- **Contract metadata**: deployed=`ERC1967Proxy` | source_contract=`GoodFundManager` | source_address=`0xaacbaab8571cbeceb46ba85b5981efdb8928545e` | uses_implementation=`True`
- **Notion**: https://web3sec.notion.site/e6a56f740c554977af4f9b3a67ba8619
- **Link explorer trên Notion**: https://www.oklink.com/es-la/eth/address/0x0c6c80d2061afa35e160f3799411d83bdeea0a5a/contract
- **PoC**: https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2023-12/GoodDollar_exp.sol (`address_literal_in_poc=True`)
- **Nhóm phân loại**: Nhóm 1 — Sai contract / phiên bản (lệch Proxy implementation)
- **Mã lỗi pipeline (`issues`)**: `implementation_not_bound_to_notion_source_link`, `no_unique_marked_statement_in_deployed_contract_or_bases`, `unresolved_or_foreign_annotations`
- **Khả năng khôi phục**: Chỉ khi xác minh & lưu đúng implementation lịch sử bị hack

**Bằng chứng phía Notion:**

- **Marker 1** (`marker_kind=inline`, `match_status=marked_code_not_found_in_target`, `function=collectInterest`, `snippet_line=11`):
```solidity
		address[] calldata _stakingContracts, <-- vulnerable point: untrusted input
```
  - `snippet_code` rút trích: `address[] calldata _stakingContracts,`

**Source thực tế trong file flatten — Hàm `collectInterest` trong `GoodFundManager` implementation `0xaacbaa…` (dòng 8753–8759):**

```solidity
8753: 	function collectInterest(
8754: 		address[] calldata _stakingContracts,
8755: 		bool _forceAndWaiverRewards
8756: 	) external nonReentrant {
8757: 		uint256 initialGas = gasleft();
8758: 		uint256 gdUBI;
8759: 		uint256 interestInCdai;
```

**Phân tích đối chiếu:** Địa chỉ chính là `ERC1967Proxy`; source lưu trong repo lấy từ implementation `0xaacbaab8571cbeceb46ba85b5981efdb8928545e` (`GoodFundManager`). Ngoài việc link Notion chỉ trỏ OKLink của proxy (không có link ràng buộc `0xaacbaa…`), chữ ký hàm còn lệch: snippet Notion là `) external {`, trong khi dòng 8756 của file flatten là `) external nonReentrant {`.

**Điểm cần kiểm chứng lại:** Kiểm tra lịch sử nâng cấp proxy `0x0c6c…`: implementation `0xaacbaa…` nhiều khả năng là bản đã nâng cấp sau sự cố (có `nonReentrant`).

### #17. PredyFinance (`0x7b8b944a`)

- **Định danh**: `arb_0x7b8b944ab2f24c829504a7a6d70fce5298f2147c.sol` | Chain: `arb` | Địa chỉ: `0x7b8b944ab2f24c829504a7a6d70fce5298f2147c` | Ngày: `20240514` | Category gốc: `reentrancy`
- **GT cũ (trước khi clean)**: `[{'lines': [7210], 'category': 'reentrancy', 'function_range': [7210, 7228]}, {'lines': [7555], 'category': 'reentrancy', 'function_range': [7555, 7568]}]`
- **File flatten**: [`smartbugs_format/dataset/reentrancy/arb_0x7b8b944ab2f24c829504a7a6d70fce5298f2147c.sol`](../dataset/reentrancy/arb_0x7b8b944ab2f24c829504a7a6d70fce5298f2147c.sol)
- **Config cache**: `reentrancy/arb@0x7b8b944ab2f24c829504a7a6d70fce5298f2147c/config.json`
- **Contract metadata**: deployed=`PredyPool` | source_contract=`PredyPool` | source_address=`0x7b8b944ab2f24c829504a7a6d70fce5298f2147c` | uses_implementation=`False`
- **Notion**: https://web3sec.notion.site/3ce17881b4e645e7a750d24ea58afb89
- **Link explorer trên Notion**: https://arbiscan.io/address/0x7b8b944ab2f24c829504a7a6d70fce5298f2147c#code
- **PoC**: https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2024-05/PredyFinance_exp.sol (`address_literal_in_poc=True`)
- **Nhóm phân loại**: Nhóm 1 — Sai contract / phiên bản (external library)
- **Mã lỗi pipeline (`issues`)**: `no_unique_marked_statement_in_deployed_contract_or_bases`, `unresolved_or_foreign_annotations`
- **Khả năng khôi phục**: Chỉ khi xác minh liên kết library của `PredyPool` hoặc đối chiếu library đích

**Bằng chứng phía Notion:**

- **Marker 1** (`marker_kind=inline`, `match_status=marked_code_not_found_in_target`, `function=trade`, `snippet_line=5`):
```solidity
    ) external returns (IPredyPool.TradeResult memory tradeResult) { <-- no reentrancy guard
```
  - `snippet_code` rút trích: `) external returns (IPredyPool.TradeResult memory tradeResult) {`
  - Khớp ngoài target contract (2): `[{'source_file': 'src/libraries/Trade.sol', 'source_line': 36, 'source_end_line': 36, 'function': 'trade', 'function_line': 32, 'owner': 'Trade', 'owner_kind': 'library'}, {'source_file': 'src/libraries/logic/TradeLogic.sol', 'source_line': 33, 'source_end_line': 33, 'function': 'trade', 'function_line': 29, 'owner': 'TradeLogic', 'owner_kind': 'library'}]`
- **Marker 2** (`marker_kind=inline`, `match_status=marked_code_not_found_in_target`, `function=trade`, `snippet_line=24`):
```solidity
        callTradeAfterCallback(globalData, tradeParams, tradeResult); <-- vulnerable point
```
  - `snippet_code` rút trích: `callTradeAfterCallback(globalData, tradeParams, tradeResult);`
  - Khớp ngoài target contract (1): `[{'source_file': 'src/libraries/logic/TradeLogic.sol', 'source_line': 52, 'source_end_line': 52, 'function': 'trade', 'function_line': 29, 'owner': 'TradeLogic', 'owner_kind': 'library'}]`
- **Marker 3** (`marker_kind=inline`, `match_status=marked_code_not_found_in_target`, `function=callTradeAfterCallback`, `snippet_line=46`):
```solidity
        IHooks(msg.sender).predyTradeAfterCallback(tradeParams, tradeResult); <-- vulnerable callback point
```
  - `snippet_code` rút trích: `IHooks(msg.sender).predyTradeAfterCallback(tradeParams, tradeResult);`
  - Khớp ngoài target contract (1): `[{'source_file': 'src/libraries/logic/TradeLogic.sol', 'source_line': 75, 'source_end_line': 75, 'function': 'callTradeAfterCallback', 'function_line': 68, 'owner': 'TradeLogic', 'owner_kind': 'library'}]`

**Source thực tế trong file flatten — Library `Trade` (6587–6592), `TradeLogic` (7171–7176, 7193–7195, 7210–7218) và `PredyPool.trade` (7555–7568):**

```solidity
6587:     function trade(
6588:         GlobalDataLibrary.GlobalData storage globalData,
6589:         IPredyPool.TradeParams memory tradeParams,
6590:         bytes memory settlementData
6591:     ) external returns (IPredyPool.TradeResult memory tradeResult) {
6592:         DataType.PairStatus storage pairStatus = globalData.pairs[tradeParams.pairId];
  ...
7171:     function trade(
7172:         GlobalDataLibrary.GlobalData storage globalData,
7173:         IPredyPool.TradeParams memory tradeParams,
7174:         bytes memory settlementData
7175:     ) external returns (IPredyPool.TradeResult memory tradeResult) {
7176:         DataType.PairStatus storage pairStatus = globalData.pairs[tradeParams.pairId];
  ...
7193:         // The caller deposits or withdraws margin from the callback that is called below.
7194:         callTradeAfterCallback(globalData, tradeParams, tradeResult);
7195: 
  ...
7210:     function callTradeAfterCallback(
7211:         GlobalDataLibrary.GlobalData storage globalData,
7212:         IPredyPool.TradeParams memory tradeParams,
7213:         IPredyPool.TradeResult memory tradeResult
7214:     ) internal {
7215:         globalData.initializeLock(tradeParams.pairId);
7216: 
7217:         IHooks(msg.sender).predyTradeAfterCallback(tradeParams, tradeResult);
7218: 
  ...
7555:     function trade(TradeParams memory tradeParams, bytes memory settlementData)
7556:         external
7557:         returns (TradeResult memory tradeResult)
7558:     {
7559:         globalData.validate(tradeParams.pairId);
7560: 
7561:         if (globalData.pairs[tradeParams.pairId].whitelistEnabled && !allowedTraders[msg.sender][tradeParams.pairId]) {
7562:             revert TraderNotAllowed();
7563:         }
7564: 
7565:         tradeParams.vaultId = globalData.createOrGetVault(tradeParams.vaultId, tradeParams.pairId);
7566: 
7567:         return TradeLogic.trade(globalData, tradeParams, settlementData);
7568:     }
```

**Phân tích đối chiếu:** Target là `PredyPool`, nhưng 3 marker trên Notion khớp với external library `Trade` (dòng 6591) và `TradeLogic` (dòng 7175, 7194, 7217). Do external library biên dịch/deploy riêng theo địa chỉ link trên chain và link Notion chỉ trỏ `PredyPool`, pipeline không tự gán nhãn library vào `PredyPool`.

**Điểm cần kiểm chứng lại:** Xác minh địa chỉ library `TradeLogic` được `PredyPool` link tại block bị hack hoặc quyết định phạm vi gán nhãn cho library trong file flatten.

### #18. Dexible (`0x33e690ae`)

- **Định danh**: `eth_0x33e690aea97e4ef25f0d140f1bf044d663091daf.sol` | Chain: `eth` | Địa chỉ: `0x33e690aea97e4ef25f0d140f1bf044d663091daf` | Ngày: `20230217` | Category gốc: `unchecked_low_level_calls`
- **GT cũ (trước khi clean)**: `[{'lines': [3798], 'category': 'unchecked_low_level_calls', 'function_range': [3798, 3823]}]`
- **File flatten**: [`smartbugs_format/dataset/unchecked_low_level_calls/eth_0x33e690aea97e4ef25f0d140f1bf044d663091daf.sol`](../dataset/unchecked_low_level_calls/eth_0x33e690aea97e4ef25f0d140f1bf044d663091daf.sol)
- **Config cache**: `unchecked_low_level_calls/eth@0x33e690aea97e4ef25f0d140f1bf044d663091daf/config.json`
- **Contract metadata**: deployed=`Dexible` | source_contract=`Dexible` | source_address=`0x33e690aea97e4ef25f0d140f1bf044d663091daf` | uses_implementation=`False`
- **Notion**: https://web3sec.notion.site/0e3c798c78114198839e5094ecbc84b5
- **Link explorer trên Notion**: https://etherscan.io/address/0x33e690aea97e4ef25f0d140f1bf044d663091daf#code#F19#L38
- **PoC**: https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2023-02/Dexible_exp.sol (`address_literal_in_poc=False`)
- **Nhóm phân loại**: Nhóm 2 — Lỗi chép / lệch cú pháp (sai cú pháp + khác địa chỉ PoC)
- **Mã lỗi pipeline (`issues`)**: `no_unique_marked_statement_in_deployed_contract_or_bases`, `unresolved_or_foreign_annotations`
- **Ghi chú provenance (`notes`)**: PoC is an incident reference; this address is not a literal in its saved text. No replay or historical proxy binding is claimed.
- **Khả năng khôi phục**: Cần kiểm chứng lại địa chỉ & override sau khi đối chiếu PoC

**Bằng chứng phía Notion:**

- **Marker 1** (`marker_kind=inline`, `match_status=marked_code_not_found_in_target`, `function=fill`, `snippet_line=9`):
```solidity
		(bool s, ) = rr.router.call.(routerData); //Vulnerable Point: The attacker can make an arbitrary external call from the contract.
```
  - `snippet_code` rút trích: `(bool s, ) = rr.router.call.(routerData);`

**Source thực tế trong file flatten — Hàm `fill` trong `Dexible` (dòng 3798–3811):**

```solidity
3798:     function fill(SwapTypes.SwapRequest calldata request, SwapMeta memory meta) external onlySelf returns (SwapMeta memory)  {
3799: 
3800:         preCheck(request, meta);
3801:         meta.outAmount = request.tokenOut.token.balanceOf(address(this));
3802:         
3803:         for(uint i=0;i<request.routes.length;++i) {
3804:             SwapTypes.RouterRequest calldata rr = request.routes[i];
3805:             IERC20(rr.routeAmount.token).safeApprove(rr.spender, rr.routeAmount.amount);
3806:             (bool s, ) = rr.router.call(rr.routerData);
3807: 
3808:             if(!s) {
3809:                 revert("Failed to swap");
3810:             }
3811:         }
```

**Phân tích đối chiếu:** Snippet Notion viết `(bool s, ) = rr.router.call.(routerData);` — vừa dư dấu `.` sau `call`, vừa thiếu `rr.` trước `routerData` so với dòng 3806 trong flatten (`(bool s, ) = rr.router.call(rr.routerData);`). Ngoài ra, ghi chú cho thấy địa chỉ `0x33e6…` không xuất hiện trực tiếp trong text của PoC `Dexible_exp.sol` (PoC dùng `0xDE62…`).

**Điểm cần kiểm chứng lại:** Đối chiếu địa chỉ trong `Dexible_exp.sol` và dòng 3806 của `eth_0x33e690aea97e4ef25f0d140f1bf044d663091daf.sol` trước khi xem xét override.

### #19. Rico (`0x598c6c1c`)

- **Định danh**: `arb_0x598c6c1cd9459f882530fc9d7da438cb74c6cb3b.sol` | Chain: `arb` | Địa chỉ: `0x598c6c1cd9459f882530fc9d7da438cb74c6cb3b` | Ngày: `20240420` | Category gốc: `unchecked_low_level_calls`
- **GT cũ (trước khi clean)**: `[{'lines': [1029], 'category': 'unchecked_low_level_calls', 'function_range': [1029, 1043]}]`
- **File flatten**: [`smartbugs_format/dataset/unchecked_low_level_calls/arb_0x598c6c1cd9459f882530fc9d7da438cb74c6cb3b.sol`](../dataset/unchecked_low_level_calls/arb_0x598c6c1cd9459f882530fc9d7da438cb74c6cb3b.sol)
- **Config cache**: `unchecked_low_level_calls/arb@0x598c6c1cd9459f882530fc9d7da438cb74c6cb3b/implementation/config.json`
- **Contract metadata**: deployed=`BankDiamond` | source_contract=`Vat` | source_address=`0xc6d7b37fe18a3dd007f9b1c3b339b8c6043b3ccf` | uses_implementation=`True`
- **Notion**: https://web3sec.notion.site/043c427811c34620941df00ecf92449d
- **Link explorer trên Notion**: https://arbiscan.io/address/0x598c6c1cd9459f882530fc9d7da438cb74c6cb3b
- **PoC**: https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2024-04/Rico_exp.sol (`address_literal_in_poc=True`)
- **Nhóm phân loại**: Nhóm 4 — Chưa chứng minh được ràng buộc Diamond/Facet
- **Mã lỗi pipeline (`issues`)**: `implementation_not_bound_to_notion_source_link`
- **Khả năng khôi phục**: Có thể (nếu bổ sung bằng chứng on-chain nối Diamond `0x598c…` với facet `0xc6d7…`)

**Bằng chứng phía Notion:**

- **Marker 1** (`marker_kind=inline`, `match_status=exact_tokens`, `function=flash`, `snippet_line=11`):
```solidity
        (ok, result) = code.call(data); <-- vulnerable point
```
  - `snippet_code` rút trích: `(ok, result) = code.call(data);`
  - Khớp trong target/base (1): `[{'source_file': 'src/vat.sol', 'source_line': 295, 'source_end_line': 295, 'function': 'flash', 'function_line': 286, 'owner': 'Vat', 'owner_kind': 'contract'}]`

**Source thực tế trong file flatten — Hàm `flash` trong `Vat` facet `0xc6d7…` (dòng 1029–1043):**

```solidity
1029:     function flash(address code, bytes calldata data)
1030:       external payable returns (bytes memory result) {
1031:         // lock->mint->call->burn->unlock
1032:         VatStorage storage vs = getVatStorage();
1033:         if (vs.flock == LOCKED) revert ErrLock();
1034:         vs.flock = LOCKED;
1035: 
1036:         getBankStorage().rico.mint(code, _MINT);
1037:         bool ok;
1038:         (ok, result) = code.call(data);
1039:         if (!ok) bubble(result);
1040:         getBankStorage().rico.burn(code, _MINT);
1041: 
1042:         vs.flock = UNLOCKED;
1043:     }
```

**Phân tích đối chiếu:** Marker `(ok, result) = code.call(data);` khớp chính xác 100% với `Vat.flash` (`src/vat.sol:295`, dòng 1038 trong flatten), nhưng do `0x598c…` là `BankDiamond` (Diamond proxy EIP-2535) và link Notion chỉ dẫn địa chỉ Diamond chứ không dẫn địa chỉ facet `Vat` (`0xc6d7…`), chỉ riêng các snapshot lưu sẵn trên đĩa chưa đủ chứng minh facet `0xc6d7…` là target của sự cố mà không có truy vấn on-chain.

**Điểm cần kiểm chứng lại:** Nếu kiểm chứng thêm `loupe`/PoC `Rico_exp.sol` xác nhận Diamond `0x598c…` trỏ tới facet `0xc6d7…` tại thời điểm hack, mẫu này có thể khôi phục nguyên vẹn.

### #20. MixedSwapRouter (`0x58637aaa`)

- **Định danh**: `arb_0x58637aaac44e2a2f190d9e1976e236d86d691542.sol` | Chain: `arb` | Địa chỉ: `0x58637aaac44e2a2f190d9e1976e236d86d691542` | Ngày: `20240531` | Category gốc: `unchecked_low_level_calls`
- **GT cũ (trước khi clean)**: `[{'lines': [2471], 'category': 'unchecked_low_level_calls', 'function_range': [2471, 2477]}, {'lines': [2479], 'category': 'unchecked_low_level_calls', 'function_range': [2479, 2516]}, {'lines': [2602], 'category': 'unchecked_low_level_calls', 'function_range': [2602, 2637]}]`
- **File flatten**: [`smartbugs_format/dataset/unchecked_low_level_calls/arb_0x58637aaac44e2a2f190d9e1976e236d86d691542.sol`](../dataset/unchecked_low_level_calls/arb_0x58637aaac44e2a2f190d9e1976e236d86d691542.sol)
- **Config cache**: `unchecked_low_level_calls/arb@0x58637aaac44e2a2f190d9e1976e236d86d691542/config.json`
- **Contract metadata**: deployed=`MixedSwapRouter` | source_contract=`MixedSwapRouter` | source_address=`0x58637aaac44e2a2f190d9e1976e236d86d691542` | uses_implementation=`False`
- **Notion**: https://web3sec.notion.site/0e96c96233264517b07ef06aedf312f4
- **Link explorer trên Notion**: https://arbiscan.io/address/0x58637aaac44e2a2f190d9e1976e236d86d691542
- **PoC**: https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2024-05/MixedSwapRouter_exp.sol (`address_literal_in_poc=True`)
- **Nhóm phân loại**: Nhóm 5 — Marker mơ hồ trong cùng hàm
- **Mã lỗi pipeline (`issues`)**: `unresolved_or_foreign_annotations`
- **Khả năng khôi phục**: Có thể (nếu làm rõ/tách hoặc giữ 2 marker duy nhất theo review thủ công)

**Bằng chứng phía Notion:**

- **Marker 1** (`marker_kind=inline`, `match_status=exact_tokens`, `function=algebraSwapCallback`, `snippet_line=5`):
```solidity
        bytes calldata data <-- vulnerable point
```
  - `snippet_code` rút trích: `bytes calldata data`
  - Khớp trong target/base (1): `[{'source_file': 'contracts/swap/MixedSwapRouter.sol', 'source_line': 181, 'source_end_line': 181, 'function': 'algebraSwapCallback', 'function_line': 178, 'owner': 'MixedSwapRouter', 'owner_kind': 'contract'}]`
- **Marker 2** (`marker_kind=inline`, `match_status=ambiguous_marked_statement`, `function=_processV3Callback`, `snippet_line=40`):
```solidity
                    data. <-- vulnerable point
```
  - `snippet_code` rút trích: `data.`
  - Khớp trong target/base (8): `[{'source_file': 'contracts/swap/MixedSwapRouter.sol', 'source_line': 194, 'source_end_line': 194, 'function': '_processV3Callback', 'function_line': 186, 'owner': 'MixedSwapRouter', 'owner_kind': 'contract'}, {'source_file': 'contracts/swap/MixedSwapRouter.sol', 'source_line': 195, 'source_end_line': 195, 'function': '_processV3Callback', 'function_line': 186, 'owner': 'MixedSwapRouter', 'owner_kind': 'contract'}, {'source_file': 'contracts/swap/MixedSwapRouter.sol', 'source_line': 199, 'source_end_line': 199, 'function': '_processV3Callback', 'function_line': 186, 'owner': 'MixedSwapRouter', 'owner_kind': 'contract'}, {'source_file': 'contracts/swap/MixedSwapRouter.sol', 'source_line': 207, 'source_end_line': 207, 'function': '_processV3Callback', 'function_line': 186, 'owner': 'MixedSwapRouter', 'owner_kind': 'contract'}, {'source_file': 'contracts/swap/MixedSwapRouter.sol', 'source_line': 210, 'source_end_line': 210, 'function': '_processV3Callback', 'function_line': 186, 'owner': 'MixedSwapRouter', 'owner_kind': 'contract'}, {'source_file': 'contracts/swap/MixedSwapRouter.sol', 'source_line': 211, 'source_end_line': 211, 'function': '_processV3Callback', 'function_line': 186, 'owner': 'MixedSwapRouter', 'owner_kind': 'contract'}, {'source_file': 'contracts/swap/MixedSwapRouter.sol', 'source_line': 211, 'source_end_line': 211, 'function': '_processV3Callback', 'function_line': 186, 'owner': 'MixedSwapRouter', 'owner_kind': 'contract'}, {'source_file': 'contracts/swap/MixedSwapRouter.sol', 'source_line': 220, 'source_end_line': 220, 'function': '_processV3Callback', 'function_line': 186, 'owner': 'MixedSwapRouter', 'owner_kind': 'contract'}]`
- **Marker 3** (`marker_kind=inline`, `match_status=exact_tokens`, `function=_exactOutputInternalV3`, `snippet_line=68`):
```solidity
        (int256 amount0Delta, int256 amount1Delta) = IUniswap(data.pool).swap(    <-- data.pool vulnerable point
```
  - `snippet_code` rút trích: `(int256 amount0Delta, int256 amount1Delta) = IUniswap(data.pool).swap(`
  - Khớp trong target/base (1): `[{'source_file': 'contracts/swap/MixedSwapRouter.sol', 'source_line': 327, 'source_end_line': 327, 'function': '_exactOutputInternalV3', 'function_line': 309, 'owner': 'MixedSwapRouter', 'owner_kind': 'contract'}]`

**Source thực tế trong file flatten — 3 vùng tương ứng trong `MixedSwapRouter` (dòng 2471–2516 & 2618–2624):**

```solidity
2471:     function algebraSwapCallback(
2472:         int256 amount0,
2473:         int256 amount1,
2474:         bytes calldata data
2475:     ) public {
2476:         _processV3Callback(amount0, amount1, data);
2477:     }
2478: 
2479:     function _processV3Callback(
2480:         int256 amount0Delta,
2481:         int256 amount1Delta,
2482:         bytes calldata _data
2483:     ) internal {
2484:         require(_reentrancyGuardEntered(), "FBD");
2485:         require(amount0Delta > 0 || amount1Delta > 0, "Invalid amount"); // swaps entirely within 0-liquidity regions are not supported
2486:         SwapCallbackData memory data = abi.decode(_data, (SwapCallbackData));
2487:         require(msg.sender == data.pool, "Invalid caller");
2488:         (address tokenIn, address tokenOut, ) = data.path.decodeFirstPool();
2489:         _validatePoolTokens(
2490:             tokenIn,
2491:             tokenOut,
2492:             data.pool
2493:         );
2494: 
2495:         (bool isExactInput, uint256 amountToPay) =
2496:             amount0Delta > 0
2497:                 ? (tokenIn < tokenOut, uint256(amount0Delta))
2498:                 : (tokenOut < tokenIn, uint256(amount1Delta));
2499:         if (isExactInput) {
2500:             pay(tokenIn, data.payer, msg.sender, amountToPay);
2501:         } else {
2502:             // either initiate the next swap or pay
2503:             if (data.path.hasMultiplePools()) {
2504:                 data.path = data.path.skipToken();
2505:                 _exactOutputInternalV3(
2506:                     amountToPay,
2507:                     msg.sender,
2508:                     0,
2509:                     data
2510:                 );
2511:             } else {
2512:                 tokenIn = tokenOut; // swap in/out because exact output swaps are reversed
2513:                 pay(tokenIn, data.payer, msg.sender, amountToPay);
2514:             }
2515:         }
2516:     }
  ...
2618:         bool zeroForOne = tokenA < tokenB;
2619: 
2620:         (int256 amount0Delta, int256 amount1Delta) = IUniswap(data.pool).swap(
2621:                 recipient,
2622:                 zeroForOne,
2623:                 -amountOut.toInt256(),
2624:                 sqrtPriceLimitX96 == 0
```

**Phân tích đối chiếu:** Mẫu có 3 marker: marker 1 (`bytes calldata data` ở `algebraSwapCallback`, dòng 2474) và marker 3 (`IUniswap(data.pool).swap(` ở `_exactOutputInternalV3`, dòng 2620) khớp chính xác duy nhất. Tuy nhiên marker 2 chỉ đánh dấu chuỗi quá ngắn `data.` ở `_processV3Callback`, trùng tới **8 lần** trong hàm đó (dòng 2487, 2488, 2492, 2500, 2503, 2504...). Pipeline từ chối chấp nhận một phần marker khi chưa giải quyết hết toàn bộ annotation của mẫu.

**Điểm cần kiểm chứng lại:** Xem lại marker `data.` trong block code Notion (`_processV3Callback`): thực chất muốn chỉ `data.pool` (dòng 2487/2492) hay `data.path` (dòng 2488/2503) hay bỏ marker mơ hồ này.

## 5. Lệnh tái lập để kiểm chứng độc lập

Chạy tại thư mục gốc repository để xác nhận toàn bộ thống kê, hash và phân loại 52/20 hoàn toàn tái lập từ dữ liệu nguồn:

```sh
python3 _tools/clean_notion_marked.py --check
python3 -m unittest discover -s tests -v
python3 -c "import json; ex=json.load(open('smartbugs_format/notion_marked_evidence/excluded.json')); print('excluded:', len(ex)); print([e['project'] for e in ex])"
```
