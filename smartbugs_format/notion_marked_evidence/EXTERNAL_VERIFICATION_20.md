# Kết quả xác minh độc lập 20 contract bị tách (PoC + Archive/Public RPC + Sourcify + Blockscout)

- **Schema version**: `3`
- **Thời điểm chạy xác minh (UTC)**: `2026-12-03T19:36:25Z`
- **Công cụ tái lập**: [`_tools/verify_excluded_external.py`](../../_tools/verify_excluded_external.py)
- **Dữ liệu máy đọc được**: [`external_verification_20.json`](external_verification_20.json)
- **Cache phản hồi gốc (gzip)**: [`external_verification_20_responses.json.gz`](external_verification_20_responses.json.gz) (`f1ce6ffb0c6ddcbdc091dab7941130a733922df1f40a2569f646b77d6c12a6ee`)

## 1. Tóm tắt kết quả xác minh

| Kết luận xác minh | Số lượng | Ý nghĩa |
|---|---:|---|
| **Xác minh đúng lỗi trên file `.sol` đang lưu (có dòng chính xác)** | **11** | Hợp đồng tại block PoC, trace/proxy/diamond/library và dòng code trên `.sol` đều đã xác minh (bị pipeline strict loại vì typo Notion, external library/diamond chưa nối hoặc 1 marker ngắn). |
| **Xác minh lỗi có thật qua PoC, nhưng Notion không gắn marker vào thân hàm** | **2** | `BYToken` & `BabyDogeCoin02`: PoC + bytecode tại block fork chứng minh contract bị hack, nhưng trang Notion không có annotation dòng lỗi mới trong source. |
| **Lỗi có thật nhưng repo lưu sai contract / sai phiên bản implementation** | **6** | `SafeMoon`, `Uranium`, `PancakeBunny`, `RL Token`, `Rari Capital`, `GoodDollar`: đã xác minh địa chỉ/implementation đúng tại block PoC bằng archive RPC / Sourcify / Blockscout. |
| **Xác nhận là bản đã vá lỗi (không vulnerable)** | **1** | `GYMNetwork (0xb131…)`: tại block PoC proxy vẫn trỏ `0x0288…`; Notion ghi 'Bug fixed', dòng 1925 có `onlyBank`. Phải loại vĩnh viễn. |
| **Chưa xác minh được (lỗi API/RPC hoặc bằng chứng không khớp)** | **0** | Bất kỳ lỗi truy vấn hoặc bằng chứng phủ định nào đều bị giữ ở trạng thái unresolved. |
| **Tổng cộng** | **20** | |

## 2. Bảng tổng hợp 20 contract sau khi xác minh

| # | Project | Chain | Địa chỉ trong dataset | Kết luận xác minh | Dòng `.sol` xác minh / Địa chỉ đúng | Bằng chứng xác minh chính |
|---:|---|---|---|---|---|---|
| 1 | [GYMNetwork](#1-gymnetwork-0x0288fba0) | `bsc` | `0x0288fba0bf19072d30490a0f3c81cd9b0634258a` | Xác minh đúng lỗi trên file .sol đang lưu (có số dòng chính xác) | Dòng `1866` | Tại block PoC `18501049`, EIP-1967 slot của proxy `0xA8987285E100A8b557F06A7889F79E0064b359f2` trỏ đúng về `0x0288…` (hiện đã nâng cấp lên bản vá `0xb131…`). File `.sol` dòng 1866 là `) external  {` (Notion chép dư từ `external`). |
| 2 | [GYMNetwork](#2-gymnetwork-0xb131c1cc) | `bsc` | `0xb131c1cc89d209fb5c7250f68d31eff0fb5640d3` | Xác nhận là bản đã vá lỗi (không vulnerable) | Loại (đã vá) | Xác nhận là bản đã vá lỗi: tại block PoC `18501049`, proxy `0xA8987285E100A8b557F06A7889F79E0064b359f2` vẫn trỏ bản lỗi `0x0288…`; sau đó mới nâng cấp lên `0xb131…` (Notion ghi 'Bug fixed', dòng 1925 có `onlyBank`). |
| 3 | [Templedao](#3-templedao-0xd2869042) | `eth` | `0xd2869042e12a3506100af1d192b5b04d65137941` | Xác minh đúng lỗi trên file .sol đang lưu (có số dòng chính xác) | Dòng `1170` | PoC gọi trực tiếp `0xd286…` (đã xác minh bytecode tại block `15725066`); Blockscout và file `.sol` dòng 1170 đều là `function migrateStake(address oldStaking, uint256 amount) external {` (Notion chỉ thừa dấu `.`). |
| 4 | [MBC](#4-mbc-0x4e87880a) | `bsc` | `0x4e87880a72f6896e7e0a635a5838ffc89b13bd17` | Xác minh đúng lỗi trên file .sol đang lưu (có số dòng chính xác) | Dòng `1260` | PoC gọi trực tiếp `IMBC(0x4E87880A…)` (xác minh bytecode tại block `23474460`); file `.sol` dòng 1260 là `function swapAndLiquifyStepv1() public {` (Notion chỉ thừa dấu `.`). |
| 5 | [SafeMoon](#5-safemoon-0x42981d0b) | `bsc` | `0x42981d0bfbAf196529376EE702F2a9Eb9092fcB5` | Lỗi có thật nhưng repo lưu sai contract / sai phiên bản implementation | Đổi target -> `0xeb11a0a0bef1ac028b8c2d4cd64138dd5938ca7a` | Archive RPC chứng minh tại block hack `testBurn` `26864889`, proxy `0x4298…` trỏ implementation `0xeb11a0a0bef1ac028b8c2d4cd64138dd5938ca7a` (Sourcify `Safemoon.sol:1733` có `burn(address,uint256)` công khai); repo lưu nhầm bản vá sau này `0xa35aae…`. |
| 6 | [LegendaryMoneyMonNft](#6-legendarymoneymonnft-0x92d60629) | `bsc` | `0x92D60629FF5d53a0098B51E9b1D59546D1D8e5B6` | Xác minh đúng lỗi trên file .sol đang lưu (có số dòng chính xác) | Dòng `943` | PoC gọi trực tiếp `0x92D60629…` (xác minh bytecode tại block `100937038`); file `.sol` dòng 943 là `return ecrecover(_ethSignedMessageHash, v, r, s);` (Notion viết rút gọn tên biến thành `hash`). |
| 7 | [BYToken](#7-bytoken-0x6f50cffe) | `bsc` | `0x6f50cffEcd4e00EcF7E442774C08c089450B62Ca` | Xác minh lỗi có thật qua PoC, nhưng Notion không gắn marker vào dòng trong thân hàm | Dòng `3656` | PoC và bytecode tại block `102329718` xác nhận `BYToken(0x6f50…).triggerAutoBurn()` (dòng 3656–3658), nhưng block code trên Notion chỉ viết interface + kịch bản gọi hàm chứ không gắn dấu annotation vào thân source. |
| 8 | [Uranium](#8-uranium-0xa943ea14) | `bsc` | `0xA943eA143cd7E79806d670f4a7cf08F8922a454F` | Lỗi có thật nhưng repo lưu sai contract / sai phiên bản implementation | Đổi target -> `0x9b9bad4c6513e0ff3fb77c739359d59601c7caff` (flatten dòng `471, 472, 473`) | Địa chỉ dataset `0xA943…` là `UraniumFactory`, nhưng 3 dòng lỗi thuộc `UraniumPair.swap` (có sẵn trong file flatten tại dòng 471–473). Gọi on-chain `getPair(WBNB,BUSD)` tại block `6920000` ra đúng Pair `0x9b9bad4c6513e0ff3fb77c739359d59601c7caff`. |
| 9 | [PancakeBunny](#9-pancakebunny-0x819eea71) | `bsc` | `0x819eea71d3f93bb604816f1797d4828c90219b5d` | Lỗi có thật nhưng repo lưu sai contract / sai phiên bản implementation | Đổi target -> `0x81ef2bc1e02fee5414e46accc6ae14d833eebba0` | Archive RPC tại block `7556330` xác nhận `0x819e…` là implementation của `BunnyMinterV2` nhưng proxy oracle `0x542c06…` thực tế lúc đó trỏ tới `PriceCalculatorBSCV1` (`0x81ef2bc1e02fee5414e46accc6ae14d833eebba0`, dùng `reserve0`/`reserve1` trên Sourcify), còn dòng 1614 trong file `.sol` đang lưu chỉ là file cũ `PriceCalculatorBSC.sol` được import trong bundle. |
| 10 | [RL Token](#10-rl-token-0x4bbfae57) | `bsc` | `0x4bbfae575dd47bcfd5770ab4bc54eb83db088888` | Lỗi có thật nhưng repo lưu sai contract / sai phiên bản implementation | Đổi target -> `0x335ddce3f07b0bdafc03f56c1b30d3b269366666` (flatten dòng `1112, 1132`) | Địa chỉ dataset `0x4bbf…` là `RLToken`, nhưng tại block `21794289` PoC và Sourcify v2 (`exact_match`) xác nhận 2 dòng lỗi nằm ở `LpIncentive` (`0x335ddc…`, trùng dòng 1112 và 1132 file flatten). |
| 11 | [DYNA](#11-dyna-0xa7b5eabc) | `bsc` | `0xa7b5eabc3ee82c585f5f4ccc26b81c3bd62ff3a9` | Xác minh đúng lỗi trên file .sol đang lưu (có số dòng chính xác) | Dòng `519` | PoC gọi trực tiếp `IStakingDYNA(0xa7B5…)` (xác minh bytecode tại block `25879486`). Trong `deposit`, nhánh `else` dòng 519 (`stakeDetail.principal = ...`) đúng là nhánh bỏ sót `lastProcessAt` (Notion gõ `StakeDetail`). |
| 12 | [HundredFinance](#12-hundredfinance-0x7100cbca) | `opt` | `0x7100cbca885905f922a19006cf7fd5d0e1bbb26c` | Xác minh đúng lỗi trên file .sol đang lưu (có số dòng chính xác) | Dòng `1869` | Tại block PoC `90760765`, on-chain `hWBTC.implementation()` trả về chính xác `0x7100cbca…`; Blockscout và file `.sol` dòng 1869 đều là `Exp({mantissa: vars.exchangeRateMantissa})` (Notion viết tắt `Exp(...)`). |
| 13 | [Swapos V2](#13-swapos-v2-0x8ce2f928) | `eth` | `0x8ce2F9286F50FbE2464BFd881FAb8eFFc8Dc584f` | Xác minh đúng lỗi trên file .sol đang lưu (có số dòng chính xác) | Dòng `470` | PoC gọi trực tiếp `0x8ce2F928…` (xác minh bytecode tại block `17057419`); Blockscout và file `.sol` dòng 470 đều là `'SwaposV2: K'` (Notion để nhầm chuỗi `'UniswapV2: K'`). |
| 14 | [BabyDogeCoin02](#14-babydogecoin02-0xc7486730) | `bsc` | `0xc748673057861a797275CD8A068AbB95A902e8de` | Xác minh lỗi có thật qua PoC, nhưng Notion không gắn marker vào dòng trong thân hàm | Dòng `1061` | PoC và bytecode tại block `29295010` xác nhận `0xc748…` bị khai thác; tuy nhiên comment `// <- this breaks...` tại dòng 1061 là comment gốc của dev trong `CoinToken.sol:1060`, không phải dấu đánh dấu mới do Notion thêm. |
| 15 | [Rari Capital](#15-rari-capital-0xe16db319) | `eth` | `0xe16db319d9da7ce40b666dd2e365a4b8b3c18217` | Lỗi có thật nhưng repo lưu sai contract / sai phiên bản implementation | Đổi target -> `0xd77e28a1b9a9cfe1fc2eee70e391c05d25853cbf` (flatten dòng `2335`) | Địa chỉ dataset `0xe16d…` là `Comptroller`, nhưng archive RPC tại block `14684813` chứng minh PoC tấn công `fETH_127` (impl `CEtherDelegate` `0xd77e28a1b9a9cfe1fc2eee70e391c05d25853cbf`) và `fusdc_127` (`0x67db14e73c2dce786b5bbbfa4d010deab4bbfcf9`). Blockscout xác nhận `CToken.sol:812` của `0xd77e28a1b9a9cfe1fc2eee70e391c05d25853cbf` chứa dòng lỗi `2335`. |
| 16 | [GoodDollar](#16-gooddollar-0x0c6c80d2) | `eth` | `0x0c6c80d2061afa35e160f3799411d83bdeea0a5a` | Lỗi có thật nhưng repo lưu sai contract / sai phiên bản implementation | Đổi target -> `0x4a37a8d7cdb43d89b4dbd7ecfaeaf9bd39e24929` | Archive RPC tại block hack `18802014` và log `Upgraded` chứng minh proxy `0x0c6c…` đang dùng implementation `0x4a37a8d7cdb43d89b4dbd7ecfaeaf9bd39e24929` (không có `nonReentrant`), đến block `22,165,594` mới nâng cấp lên `0xaacbaab8571cbeceb46ba85b5981efdb8928545e` (bản có `nonReentrant` đang lưu). |
| 17 | [PredyFinance](#17-predyfinance-0x7b8b944a) | `arb` | `0x7b8b944ab2f24c829504a7a6d70fce5298f2147c` | Xác minh đúng lỗi trên file .sol đang lưu (có số dòng chính xác) | Dòng `7175, 7194, 7217` | Tại block `211107441`, proxy PoC `0x9215748657319B17fecb2b5D086A3147BFBC8613` trỏ đúng `PredyPool` (`0x7b8b…`) và bytecode on-chain lúc đó link cứng library `TradeLogic` (`0xde12aa19734dacbd34cedde14f8290a70a85537f`, khớp Sourcify `stdJsonInput`). Cả 3 marker khớp dòng 7175, 7194, 7217. |
| 18 | [Dexible](#18-dexible-0x33e690ae) | `eth` | `0x33e690aea97e4ef25f0d140f1bf044d663091daf` | Xác minh đúng lỗi trên file .sol đang lưu (có số dòng chính xác) | Dòng `3806` | Tại block `16646022`, `DexibleProxy.logic()` trả đúng `0x33e690aea97e4ef25f0d140f1bf044d663091daf`, và trace giao dịch hack `0x138daa4cbeaa3db42eefcec26e234fc2c89a4aa17d6b1870fc460b2856fd11a6` (block `16,646,023`) ghi nhận trực tiếp `delegatecall` từ `DexibleProxy` sang `Dexible` tại `[3, 0]`, `[3, 0, 0, 0]`. Dòng 3806 khớp (Notion gõ nhầm `call.(routerData)`). |
| 19 | [Rico](#19-rico-0x598c6c1c) | `arb` | `0x598c6c1cd9459f882530fc9d7da438cb74c6cb3b` | Xác minh đúng lỗi trên file .sol đang lưu (có số dòng chính xác) | Dòng `1038` | Archive RPC tại block PoC `202973712` chứng minh `BankDiamond.facetAddress(0xa0a7930a)` và `facets()` đều định tuyến `flash(address,bytes)` tới đúng `Vat` (`0xc6d7b37fe18a3dd007f9b1c3b339b8c6043b3ccf`), cùng receipt giao dịch hack block `202973713` (`status=0x1`). Dòng lỗi 1038 khớp chính xác. |
| 20 | [MixedSwapRouter](#20-mixedswaprouter-0x58637aaa) | `arb` | `0x58637aaac44e2a2f190d9e1976e236d86d691542` | Xác minh đúng lỗi trên file .sol đang lưu (có số dòng chính xác) | Dòng `2474, 2620` | Tại block PoC `216881055` (và `latest`), proxy `0xE3E98241CB99AF7a452e94B9cf219aAa766e0869` trỏ đúng về `0x5863…`. Hai marker chính (`2474`, `2620`) khớp duy nhất; marker thứ 2 (`data.`) chỉ bị ngắn nên khớp 8 chỗ trong `_processV3Callback`. |

## 3. Phương án cập nhật dataset cho Founder quyết định

1. **Giữ nguyên 52 mẫu (chuẩn zero-guesswork)**: Không sửa dữ liệu sạch hiện có.
2. **Khôi phục thêm 11 mẫu đã xác minh trên chính source hiện tại → 63/72**: Thêm override có kiểm chứng cho nhóm 8 mẫu typo/cú pháp/tên biến (`GYMNetwork 0x0288…`, `Templedao`, `MBC`, `LegendaryMoneyMonNft`, `DYNA`, `HundredFinance`, `Swapos V2`, `Dexible` — kèm bằng chứng `logic()` tại block `16,646,022` & `delegatecall` trace `[3,0]`, `[3,0,0,0]`), `PredyFinance` (external library `TradeLogic` + proxy tại block `211,107,441`), `Rico` (Diamond `facetAddress(flash)` -> `Vat` tại block `202,973,712`) và `MixedSwapRouter` (2 marker duy nhất).
3. **Hoàn thiện luôn 6 mẫu sai contract/implementation (nhưng vẫn loại `#2 GYMNetwork 0xb131…` đã vá) → 69/72 (hoặc 71/72 nếu tính cả `BYToken`, `BabyDogeCoin02` theo PoC)**: Cập nhật đúng target/implementation lịch sử từ Sourcify/Blockscout/archive RPC cho `SafeMoon` (`0xeb11a0…` tại block `26,864,889`), `GoodDollar` (`0x4a37a8…` tại block `18,802,014`), `Uranium` (`UraniumPair`), `PancakeBunny` (`PriceCalculatorBSCV1` `0x81ef2bc1…` tại block `7,556,330`), `RL Token` (`0x335ddc…`), `Rari Capital` (`fETH_127` impl lịch sử `0xd77e28a1…` tại block `14,684,813`).

## 4. Chi tiết bằng chứng từng mẫu (`#1` → `#20`)

### #1. GYMNetwork (`0x0288fba0`)

- **Kết luận**: `verified_on_saved_source_with_line` — Xác minh đúng lỗi trên file .sol đang lưu (có số dòng chính xác)
- **Tóm tắt**: Tại block PoC `18501049`, EIP-1967 slot của proxy `0xA8987285E100A8b557F06A7889F79E0064b359f2` trỏ đúng về `0x0288…` (hiện đã nâng cấp lên bản vá `0xb131…`). File `.sol` dòng 1866 là `) external  {` (Notion chép dư từ `external`).
- **Hành động đề xuất**: Có thể khôi phục về dòng 1866 nếu chấp nhận override typo `external external` -> `external`.
- **Phạm vi bằng chứng (`block 18501049`)**:
  - On-chain tại block: Tại block PoC `18501049`, proxy `0xA8987285E100A8b557F06A7889F79E0064b359f2` trỏ tới `0x0288fba0bf19072d30490a0f3c81cd9b0634258a` và target có `16534` bytes bytecode.
  - Tĩnh / Notion / Explorer: Dòng `1866` trong file `.sol` đang lưu là `) external  {`, khớp snippet Notion (Notion gõ dư từ `external`).
- **Truy vấn ngoài**: `3/3 OK` | **Predicates**: `5/5 PASS`
- **PoC (`inputs.json`)**: `src/test/2022-06/Gym_2_exp.sol` | `target_in_poc=False` | `fork=['createSelectFork("bsc", 18_501_049)']` | `tx=[]`
- **On-chain RPC**: `{"proxy_from_poc": "0xA8987285E100A8b557F06A7889F79E0064b359f2", "fork_block": 18501049, "proxy_impl_at_fork": "0x0288fba0bf19072d30490a0f3c81cd9b0634258a", "proxy_latest_impl": "0xb131c1cc89d209fb5c7250f68d31eff0fb5640d3", "target_code_bytes_at_fork": 16534}`
- **Kiểm tra dòng trong `.sol` đang lưu**:
  - Dòng `1866` [MATCH]: `) external  {`

### #2. GYMNetwork (`0xb131c1cc`)

- **Kết luận**: `confirmed_fixed_not_vulnerable` — Xác nhận là bản đã vá lỗi (không vulnerable)
- **Tóm tắt**: Xác nhận là bản đã vá lỗi: tại block PoC `18501049`, proxy `0xA8987285E100A8b557F06A7889F79E0064b359f2` vẫn trỏ bản lỗi `0x0288…`; sau đó mới nâng cấp lên `0xb131…` (Notion ghi 'Bug fixed', dòng 1925 có `onlyBank`).
- **Hành động đề xuất**: Loại vĩnh viễn khỏi tập vulnerable (không phải mẫu lỗi).
- **Phạm vi bằng chứng (`block 18501049`)**:
  - On-chain tại block: Tại block PoC `18501049`, proxy `0xA8987285E100A8b557F06A7889F79E0064b359f2` đang dùng `0x0288fba0bf19072d30490a0f3c81cd9b0634258a` (KHÔNG phải `0xb131…`); sau vụ hack mới nâng cấp lên `0xb131…`.
  - Tĩnh / Notion / Explorer: Notion gắn nhãn `0xb131…` là 'Bug fixed', và dòng `1925` có modifier `onlyBank`.
- **Truy vấn ngoài**: `3/3 OK` | **Predicates**: `6/6 PASS`
- **PoC (`inputs.json`)**: `src/test/2022-06/Gym_2_exp.sol` | `target_in_poc=False` | `fork=['createSelectFork("bsc", 18_501_049)']` | `tx=[]`
- **On-chain RPC**: `{"proxy_from_poc": "0xA8987285E100A8b557F06A7889F79E0064b359f2", "fork_block": 18501049, "proxy_impl_at_fork": "0x0288fba0bf19072d30490a0f3c81cd9b0634258a", "proxy_latest_impl": "0xb131c1cc89d209fb5c7250f68d31eff0fb5640d3", "target_code_bytes_latest": 18191}`
- **Kiểm tra dòng trong `.sol` đang lưu**:
  - Dòng `1925` [MATCH]: `) external onlyBank {`

### #3. Templedao (`0xd2869042`)

- **Kết luận**: `verified_on_saved_source_with_line` — Xác minh đúng lỗi trên file .sol đang lưu (có số dòng chính xác)
- **Tóm tắt**: PoC gọi trực tiếp `0xd286…` (đã xác minh bytecode tại block `15725066`); Blockscout và file `.sol` dòng 1170 đều là `function migrateStake(address oldStaking, uint256 amount) external {` (Notion chỉ thừa dấu `.`).
- **Hành động đề xuất**: Có thể khôi phục về dòng 1170 nếu chấp nhận override typo dấu chấm `.`.
- **Phạm vi bằng chứng (`block 15725066`)**:
  - On-chain tại block: Tại block PoC `15725066`, contract `0xd2869042e12a3506100af1d192b5b04d65137941` tồn tại trực tiếp on-chain với `10524` bytes bytecode.
  - Tĩnh / Notion / Explorer: Blockscout xác nhận contract `StaxLPStaking` và file `.sol` dòng `1170` chứa chính xác chữ ký hàm (Notion chỉ thừa dấu `.`).
- **Truy vấn ngoài**: `2/2 OK` | **Predicates**: `6/6 PASS`
- **PoC (`inputs.json`)**: `src/test/2022-10/Templedao_exp.sol` | `target_in_poc=True` | `fork=['createSelectFork("mainnet", 15_725_066)']` | `tx=['0x8c3f442fc6d640a6ff3ea0b12be64f1d4609ea94edd2966f42c01cd9bdcf04b5']`
- **On-chain RPC**: `{"fork_block": 15725066, "target_code_bytes_at_fork": 10524}`
- **Sourcify / Blockscout**: `{"blockscout_name": "StaxLPStaking", "blockscout_hits": [{"file": "contracts/StaxLPStaking.sol", "line": 241, "needle": "function migrateStake(address oldStaking, uint256 amount) external {", "text": "function migrateStake(address oldStaking, uint256 amount) external {"}]}`
- **Kiểm tra dòng trong `.sol` đang lưu**:
  - Dòng `1170` [MATCH]: `function migrateStake(address oldStaking, uint256 amount) external {`

### #4. MBC (`0x4e87880a`)

- **Kết luận**: `verified_on_saved_source_with_line` — Xác minh đúng lỗi trên file .sol đang lưu (có số dòng chính xác)
- **Tóm tắt**: PoC gọi trực tiếp `IMBC(0x4E87880A…)` (xác minh bytecode tại block `23474460`); file `.sol` dòng 1260 là `function swapAndLiquifyStepv1() public {` (Notion chỉ thừa dấu `.`).
- **Hành động đề xuất**: Có thể khôi phục về dòng 1260 nếu chấp nhận override typo dấu chấm `.`.
- **Phạm vi bằng chứng (`block 23474460`)**:
  - On-chain tại block: Tại block PoC `23474460`, contract `0x4e87880a72f6896e7e0a635a5838ffc89b13bd17` tồn tại on-chain với `9303` bytes bytecode.
  - Tĩnh / Notion / Explorer: PoC gọi trực tiếp địa chỉ này; file `.sol` dòng `1260` khớp chữ ký hàm (Notion chỉ thừa dấu `.`).
- **Truy vấn ngoài**: `1/1 OK` | **Predicates**: `4/4 PASS`
- **PoC (`inputs.json`)**: `src/test/2022-11/MBC_ZZSH_exp.sol` | `target_in_poc=True` | `fork=['createSelectFork("bsc", 23_474_460)']` | `tx=['0xdc53a6b5bf8e2962cf0e0eada6451f10956f4c0845a3ce134ddb050365f15c86']`
- **On-chain RPC**: `{"fork_block": 23474460, "target_code_bytes_at_fork": 9303}`
- **Kiểm tra dòng trong `.sol` đang lưu**:
  - Dòng `1260` [MATCH]: `function swapAndLiquifyStepv1() public {`

### #5. SafeMoon (`0x42981d0b`)

- **Kết luận**: `wrong_contract_or_impl_saved` — Lỗi có thật nhưng repo lưu sai contract / sai phiên bản implementation
- **Tóm tắt**: Archive RPC chứng minh tại block hack `testBurn` `26864889`, proxy `0x4298…` trỏ implementation `0xeb11a0a0bef1ac028b8c2d4cd64138dd5938ca7a` (Sourcify `Safemoon.sol:1733` có `burn(address,uint256)` công khai); repo lưu nhầm bản vá sau này `0xa35aae…`.
- **Hành động đề xuất**: Thay source của proxy `0x4298…` bằng source implementation lịch sử `0xeb11a0a0bef1ac028b8c2d4cd64138dd5938ca7a`.
- **Phạm vi bằng chứng (`block 26864889`)**:
  - On-chain tại block: Tại `testMint` block `26854757`, proxy trỏ `0x8e7877fe…`; tại `testBurn` block `26864889` (vụ hack public burn), proxy trỏ đúng `0xeb11a0a0bef1ac028b8c2d4cd64138dd5938ca7a`.
  - Tĩnh / Notion / Explorer: Sourcify xác nhận `0xeb11a0…` chứa `function burn(address from, uint256 amount) public {` (`Safemoon.sol:1733`); repo đang lưu bản vá sau này `0xa35aae…` (`onlyWhitelistMint` ở dòng `1763`).
- **Truy vấn ngoài**: `4/4 OK` | **Predicates**: `7/7 PASS`
- **PoC (`inputs.json`)**: `src/test/2023-03/safeMoon_exp.sol` | `target_in_poc=True` | `fork=['createSelectFork("bsc", 26_854_757)']` | `tx=[]`
- **On-chain RPC**: `{"fork_block_mint": 26854757, "fork_block_burn": 26864889, "proxy_impl_at_fork_mint": "0x8e7877fe58bc2a979692862df9e84e1bf7ec94ae", "proxy_impl_at_fork_burn": "0xeb11a0a0bef1ac028b8c2d4cd64138dd5938ca7a", "proxy_latest_impl": "0xa35aae8d40da30bd4b524ae105c27430340b3618", "saved_source_address": "0xa35aae8d40da30bd4b524ae105c27430340b3618", "notion_vulnerable_impl": "0xeb11a0a0bef1ac028b8c2d4cd64138dd5938ca7a"}`
- **Sourcify / Blockscout**: `{"sourcify_match": "match", "sourcify_hits": [{"file": "Safemoon.sol", "line": 1733, "needle": "function burn(address from, uint256 amount) public {", "text": "function burn(address from, uint256 amount) public {"}]}`
- **Kiểm tra dòng trong `.sol` đang lưu**:
  - Dòng `1763` [MATCH]: `function burn(uint256 amount) public whenNotPaused onlyWhitelistMint {`

### #6. LegendaryMoneyMonNft (`0x92D60629`)

- **Kết luận**: `verified_on_saved_source_with_line` — Xác minh đúng lỗi trên file .sol đang lưu (có số dòng chính xác)
- **Tóm tắt**: PoC gọi trực tiếp `0x92D60629…` (xác minh bytecode tại block `100937038`); file `.sol` dòng 943 là `return ecrecover(_ethSignedMessageHash, v, r, s);` (Notion viết rút gọn tên biến thành `hash`).
- **Hành động đề xuất**: Có thể khôi phục về dòng 943 nếu chấp nhận override tên biến `hash` -> `_ethSignedMessageHash`.
- **Phạm vi bằng chứng (`block 100937038`)**:
  - On-chain tại block: Tại block PoC `100937038`, contract `0x92D60629FF5d53a0098B51E9b1D59546D1D8e5B6` tồn tại on-chain với `19739` bytes bytecode.
  - Tĩnh / Notion / Explorer: PoC gọi trực tiếp địa chỉ này; file `.sol` dòng `943` khớp logic `ecrecover`, chỉ khác tên biến `hash` vs `_ethSignedMessageHash`.
- **Truy vấn ngoài**: `1/1 OK` | **Predicates**: `4/4 PASS`
- **PoC (`inputs.json`)**: `src/test/2026-05/LegendaryMoneyMonNft_exp.sol` | `target_in_poc=True` | `fork=['createSelectFork("bsc", ATTACK_BLOCK - 1)']` | `tx=['0x15c835c070672948b3487d35254bce96831bec9f5212f78b04e683fed74bf4a2']`
- **On-chain RPC**: `{"fork_block": 100937038, "target_code_bytes_at_fork": 19739}`
- **Kiểm tra dòng trong `.sol` đang lưu**:
  - Dòng `936` [MATCH]: `function recoverSigner(bytes32 _ethSignedMessageHash, bytes memory _signature)`
  - Dòng `943` [MATCH]: `return ecrecover(_ethSignedMessageHash, v, r, s);`

### #7. BYToken (`0x6f50cffE`)

- **Kết luận**: `verified_vulnerable_no_notion_inline_marker` — Xác minh lỗi có thật qua PoC, nhưng Notion không gắn marker vào dòng trong thân hàm
- **Tóm tắt**: PoC và bytecode tại block `102329718` xác nhận `BYToken(0x6f50…).triggerAutoBurn()` (dòng 3656–3658), nhưng block code trên Notion chỉ viết interface + kịch bản gọi hàm chứ không gắn dấu annotation vào thân source.
- **Hành động đề xuất**: Lỗi có thật trên đúng contract; muốn đưa vào tập Notion-marked cần tự quy ước gán dòng 3656 (hoặc tách làm tập PoC-verified).
- **Phạm vi bằng chứng (`block 102329718`)**:
  - On-chain tại block: Tại block PoC `102329718`, contract `0x6f50cffEcd4e00EcF7E442774C08c089450B62Ca` tồn tại on-chain với `16760` bytes bytecode.
  - Tĩnh / Notion / Explorer: PoC khai thác `triggerAutoBurn()` (dòng `3656–3658`), nhưng snapshot Notion không có annotation trong thân source.
- **Truy vấn ngoài**: `1/1 OK` | **Predicates**: `5/5 PASS`
- **PoC (`inputs.json`)**: `src/test/2026-06/BYToken_exp.sol` | `target_in_poc=True` | `fork=['createSelectFork("bsc", ATTACK_BLOCK - 1)']` | `tx=['0xe31c681eee764fb94b1b6bda3bbb0e4f25acb129c19040b9f58ad30541980979']`
- **On-chain RPC**: `{"fork_block": 102329718, "target_code_bytes_at_fork": 16760}`
- **Kiểm tra dòng trong `.sol` đang lưu**:
  - Dòng `3656` [MATCH]: `function triggerAutoBurn() external {`
  - Dòng `3657` [MATCH]: `_autoBurn(true);`

### #8. Uranium (`0xA943eA14`)

- **Kết luận**: `wrong_contract_or_impl_saved` — Lỗi có thật nhưng repo lưu sai contract / sai phiên bản implementation
- **Tóm tắt**: Địa chỉ dataset `0xA943…` là `UraniumFactory`, nhưng 3 dòng lỗi thuộc `UraniumPair.swap` (có sẵn trong file flatten tại dòng 471–473). Gọi on-chain `getPair(WBNB,BUSD)` tại block `6920000` ra đúng Pair `0x9b9bad4c6513e0ff3fb77c739359d59601c7caff`.
- **Hành động đề xuất**: Đổi target sang `UraniumPair` (`0x9b9bad4c6513e0ff3fb77c739359d59601c7caff`) hoặc tách rõ contract bị khai thác là `UraniumPair` (dòng 471–473).
- **Phạm vi bằng chứng (`block 6920000`)**:
  - On-chain tại block: Tại block PoC `6920000`, `UraniumFactory.getPair(WBNB,BUSD)` trả `0x9b9bad4c6513e0ff3fb77c739359d59601c7caff` với `11454` bytes bytecode.
  - Tĩnh / Notion / Explorer: 3 dòng lỗi Notion đánh dấu thuộc `UraniumPair.swap` (dòng `471–473` trong file flatten của Factory).
- **Truy vấn ngoài**: `2/2 OK` | **Predicates**: `4/4 PASS`
- **PoC (`inputs.json`)**: `src/test/2021-04/Uranium_exp.sol` | `target_in_poc=True` | `fork=['createSelectFork("bsc", 6_920_000)']` | `tx=['0x5a504fe72ef7fc76dfeb4d979e533af4e23fe37e90b5516186d5787893c37991']`
- **On-chain RPC**: `{"fork_block": 6920000, "factory_address": "0xA943eA143cd7E79806d670f4a7cf08F8922a454F", "getPair_WBNB_BUSD_at_fork": "0x9b9bad4c6513e0ff3fb77c739359d59601c7caff", "pair_code_bytes_at_fork": 11454}`
- **Kiểm tra dòng trong `.sol` đang lưu**:
  - Dòng `471` [MATCH]: `uint balance0Adjusted = balance0.mul(10000).sub(amount0In.mul(16));`
  - Dòng `472` [MATCH]: `uint balance1Adjusted = balance1.mul(10000).sub(amount1In.mul(16));`
  - Dòng `473` [MATCH]: `require(balance0Adjusted.mul(balance1Adjusted) >= uint(_reserve0).mul(_reserve1).mul(1000**2), 'UraniumSwap: K');`

### #9. PancakeBunny (`0x819eea71`)

- **Kết luận**: `wrong_contract_or_impl_saved` — Lỗi có thật nhưng repo lưu sai contract / sai phiên bản implementation
- **Tóm tắt**: Archive RPC tại block `7556330` xác nhận `0x819e…` là implementation của `BunnyMinterV2` nhưng proxy oracle `0x542c06…` thực tế lúc đó trỏ tới `PriceCalculatorBSCV1` (`0x81ef2bc1e02fee5414e46accc6ae14d833eebba0`, dùng `reserve0`/`reserve1` trên Sourcify), còn dòng 1614 trong file `.sol` đang lưu chỉ là file cũ `PriceCalculatorBSC.sol` được import trong bundle.
- **Hành động đề xuất**: Tách rõ contract target: lỗi price oracle thuộc `PriceCalculatorBSCV1` (`0x81ef2bc1e02fee5414e46accc6ae14d833eebba0` qua proxy `0x542c06a5…`), không phải `BunnyMinterV2` `0x819e…`.
- **Phạm vi bằng chứng (`block 7556330`)**:
  - On-chain tại block: Tại block `7556330`, `VaultFlipToFlip.minter()` trỏ proxy `0x8cb887…` -> impl `BunnyMinterV2` (`0x819e…`); còn proxy `PriceCalculatorBSC` (`0x542c06…`) đã trỏ impl `0x81ef2bc1e02fee5414e46accc6ae14d833eebba0` (`PriceCalculatorBSCV1`).
  - Tĩnh / Notion / Explorer: Sourcify xác nhận `0x81ef2bc1…` dùng `reserve0`/`reserve1` (`PriceCalculatorBSCV1.sol:111`), trong khi `BunnyMinterV2` bundle chỉ import file cũ `PriceCalculatorBSC.sol` (dòng `1614` dùng `WBNB.balanceOf(asset)`).
- **Truy vấn ngoài**: `5/5 OK` | **Predicates**: `6/6 PASS`
- **PoC (`inputs.json`)**: `src/test/2021-05/PancakeBunny_exp.sol` | `target_in_poc=False` | `fork=['createSelectFork("bsc", 7_556_330)']` | `tx=['0x88fcffc3256faac76cde4bbd0df6ea3603b1438a5a0409b2e2b91e7c2ba3371a', '0x897c2de73dd55d7701e1b69ffb3a17b0f4801ced88b0c75fe1551c5fcce6a979', '0x9c48fd13d65f5f951882282444a45a7b84c4f673891bbdcc48af68ed305950bb']`
- **On-chain RPC**: `{"fork_block": 7556330, "saved_addr_contract": "BunnyMinterV2", "poc_vault": "0x633e538EcF0bee1a18c2EDFE10C4Da0d6E71e77B", "vault_minter_at_fork": "0x8cb88701790f650f273c8bb2cc4c5f439cd65219", "minter_proxy_impl_at_fork": "0x819eea71d3f93bb604816f1797d4828c90219b5d", "price_calc_proxy_from_source": "0x542c06a5dc3f27e0fbDc9FB7BC6748f26d54dDb0", "price_calc_proxy_impl_at_fork": "0x81ef2bc1e02fee5414e46accc6ae14d833eebba0"}`
- **Sourcify / Blockscout**: `{"notion_link_0xed1443_sourcify_match": "exact_match", "notion_link_0xed1443_is_vault": true, "price_calc_hist_impl_sourcify": "match", "price_calc_hist_impl_hits": [{"file": "contracts/dashboard/calculator/PriceCalculatorBSCV1.sol", "line": 101, "needle": "function valueOfAsset(address asset, uint amount)", "text": "function valueOfAsset(address asset, uint amount) public view override returns (uint valueInBNB, uint valueInUSD) {"}, {"file": "contracts/dashboard/calculator/PriceCalculatorBSCV1.sol", "line": 111, "needle": "valueInBNB = amount.mul(reserve0)", "text": "valueInBNB = amount.mul(reserve0).mul(2).div(IPancakePair(asset).totalSupply());"}]}`
- **Kiểm tra dòng trong `.sol` đang lưu**:
  - Dòng `1614` [MATCH]: `valueInBNB = amount.mul(IBEP20(WBNB).balanceOf(address(asset))).mul(2).div(IPancakePair(asset).totalSupply());`
  - Dòng `2172` [MATCH]: `PriceCalculatorBSC public constant priceCalculator = PriceCalculatorBSC(0x542c06a5dc3f27e0fbDc9FB7BC6748f26d54dDb0); // should be V1 address`

### #10. RL Token (`0x4bbfae57`)

- **Kết luận**: `wrong_contract_or_impl_saved` — Lỗi có thật nhưng repo lưu sai contract / sai phiên bản implementation
- **Tóm tắt**: Địa chỉ dataset `0x4bbf…` là `RLToken`, nhưng tại block `21794289` PoC và Sourcify v2 (`exact_match`) xác nhận 2 dòng lỗi nằm ở `LpIncentive` (`0x335ddc…`, trùng dòng 1112 và 1132 file flatten).
- **Hành động đề xuất**: Đổi target sang `LpIncentive` (`0x335ddce3f07b0bdafc03f56c1b30d3b269366666`) và map 2 dòng 1112, 1132.
- **Phạm vi bằng chứng (`block 21794289`)**:
  - On-chain tại block: Tại block PoC `21794289`, `LpIncentive` `0x335ddce3f07b0bdafc03f56c1b30d3b269366666` tồn tại on-chain với `4489` bytes bytecode.
  - Tĩnh / Notion / Explorer: Sourcify `exact_match` xác nhận cả 2 dòng lỗi thuộc `RLLpIncentive.sol` (khớp dòng `1112, 1132` trong bundle của `RLToken` `0x4bbf…`).
- **Truy vấn ngoài**: `2/2 OK` | **Predicates**: `4/4 PASS`
- **PoC (`inputs.json`)**: `src/test/2022-10/RL_exp.sol` | `target_in_poc=True` | `fork=['createSelectFork("bsc", 21_794_289)']` | `tx=['0xe15d261403612571edf8ea8be78458b88989cf1877f0b51af9159a76b74cb466']`
- **On-chain RPC**: `{"fork_block": 21794289, "lpincentive_code_bytes_at_fork": 4489}`
- **Sourcify / Blockscout**: `{"sourcify_lpincentive_addr": "0x335ddce3f07b0bdafc03f56c1b30d3b269366666", "sourcify_match": "exact_match", "sourcify_hits": [{"file": "contracts/demo/RLLpIncentive.sol", "line": 54, "needle": "uint256 rewards = getUserUnclaimedRewards(user);", "text": "uint256 rewards = getUserUnclaimedRewards(user);"}, {"file": "contracts/demo/RLLpIncentive.sol", "line": 74, "needle": "return userUnclaimedRewards[user] + (newIndex - userIndex) * lpToken.balanceOf(user) / PRECISION;", "text": "return userUnclaimedRewards[user] + (newIndex - userIndex) * lpToken.balanceOf(user) / PRECISION;"}]}`
- **Kiểm tra dòng trong `.sol` đang lưu**:
  - Dòng `1112` [MATCH]: `uint256 rewards = getUserUnclaimedRewards(user);`
  - Dòng `1132` [MATCH]: `return userUnclaimedRewards[user] + (newIndex - userIndex) * lpToken.balanceOf(user) / PRECISION;`

### #11. DYNA (`0xa7b5eabc`)

- **Kết luận**: `verified_on_saved_source_with_line` — Xác minh đúng lỗi trên file .sol đang lưu (có số dòng chính xác)
- **Tóm tắt**: PoC gọi trực tiếp `IStakingDYNA(0xa7B5…)` (xác minh bytecode tại block `25879486`). Trong `deposit`, nhánh `else` dòng 519 (`stakeDetail.principal = ...`) đúng là nhánh bỏ sót `lastProcessAt` (Notion gõ `StakeDetail`).
- **Hành động đề xuất**: Có thể khôi phục chính xác về dòng 519 bằng override thủ công.
- **Phạm vi bằng chứng (`block 25879486`)**:
  - On-chain tại block: Tại block PoC `25879486`, `StakingDYNA` `0xa7b5eabc3ee82c585f5f4ccc26b81c3bd62ff3a9` tồn tại trực tiếp với `2844` bytes bytecode.
  - Tĩnh / Notion / Explorer: Dòng `519` trong `deposit` đúng là nhánh `else` không cập nhật `lastProcessAt` (Notion gõ hoa chữ `S` ở `StakeDetail`).
- **Truy vấn ngoài**: `1/1 OK` | **Predicates**: `4/4 PASS`
- **PoC (`inputs.json`)**: `src/test/2023-02/DYNA_exp.sol` | `target_in_poc=True` | `fork=['createSelectFork("bsc", 25_879_486)']` | `tx=['0x06bbe093d9b84783b8ca92abab5eb8590cb2321285660f9b2a529d665d3f18e4', '0xc09678fec49c643a30fc8e4dec36d0507dae7e9123c270e1f073d335deab6cf0']`
- **On-chain RPC**: `{"fork_block": 25879486, "target_code_bytes_at_fork": 2844}`
- **Kiểm tra dòng trong `.sol` đang lưu**:
  - Dòng `513` [MATCH]: `stakeDetail.principal = stakeDetail.principal.add(_stakeAmount);`
  - Dòng `517` [MATCH]: `stakeDetail.lastProcessAt = block.timestamp;`
  - Dòng `519` [MATCH]: `stakeDetail.principal = stakeDetail.principal.add(_stakeAmount);`

### #12. HundredFinance (`0x7100cbca`)

- **Kết luận**: `verified_on_saved_source_with_line` — Xác minh đúng lỗi trên file .sol đang lưu (có số dòng chính xác)
- **Tóm tắt**: Tại block PoC `90760765`, on-chain `hWBTC.implementation()` trả về chính xác `0x7100cbca…`; Blockscout và file `.sol` dòng 1869 đều là `Exp({mantissa: vars.exchangeRateMantissa})` (Notion viết tắt `Exp(...)`).
- **Hành động đề xuất**: Có thể khôi phục chính xác về dòng 1869 bằng override cú pháp.
- **Phạm vi bằng chứng (`block 90760765`)**:
  - On-chain tại block: Tại block PoC `90760765`, `hWBTC(0x35594E4992DFefcB0C20EC487d7af22a30bDec60).implementation()` trả về chính xác `0x7100cbca885905f922a19006cf7fd5d0e1bbb26c`.
  - Tĩnh / Notion / Explorer: Blockscout và file `.sol` dòng `1869` dùng `Exp({mantissa: vars.exchangeRateMantissa})` (Notion viết tắt `Exp(...)`).
- **Truy vấn ngoài**: `2/2 OK` | **Predicates**: `5/5 PASS`
- **PoC (`inputs.json`)**: `src/test/2023-04/HundredFinance_2_exp.sol` | `target_in_poc=False` | `fork=['createSelectFork("optimism", 90_760_765)']` | `tx=['0x6e9ebcdebbabda04fa9f2e3bc21ea8b2e4fb4bf4f4670cb8483e2f0b2604f451']`
- **On-chain RPC**: `{"fork_block": 90760765, "hWBTC_from_poc": "0x35594E4992DFefcB0C20EC487d7af22a30bDec60", "hWBTC_impl_at_fork": "0x7100cbca885905f922a19006cf7fd5d0e1bbb26c"}`
- **Sourcify / Blockscout**: `{"blockscout_name": "CErc20Delegate", "blockscout_hits": [{"file": "contracts/protocol/token/CToken.sol", "line": 655, "needle": "(vars.mathErr, vars.redeemTokens) = divScalarByExpTruncate(redeemAmountIn, Exp({mantissa: vars.exchangeRateMantissa}));", "text": "(vars.mathErr, vars.redeemTokens) = divScalarByExpTruncate(redeemAmountIn, Exp({mantissa: vars.exchangeRateMantissa}));"}]}`
- **Kiểm tra dòng trong `.sol` đang lưu**:
  - Dòng `1869` [MATCH]: `(vars.mathErr, vars.redeemTokens) = divScalarByExpTruncate(redeemAmountIn, Exp({mantissa: vars.exchangeRateMantissa}));`

### #13. Swapos V2 (`0x8ce2F928`)

- **Kết luận**: `verified_on_saved_source_with_line` — Xác minh đúng lỗi trên file .sol đang lưu (có số dòng chính xác)
- **Tóm tắt**: PoC gọi trực tiếp `0x8ce2F928…` (xác minh bytecode tại block `17057419`); Blockscout và file `.sol` dòng 470 đều là `'SwaposV2: K'` (Notion để nhầm chuỗi `'UniswapV2: K'`).
- **Hành động đề xuất**: Có thể khôi phục chính xác về dòng 470 bằng override string literal.
- **Phạm vi bằng chứng (`block 17057419`)**:
  - On-chain tại block: Tại block PoC `17057419`, cả pair `0x8ce2F9286F50FbE2464BFd881FAb8eFFc8Dc584f` và contract link trên Notion `0x2df07c054138bf29348f35a12a22550230bd1405` đều có bytecode on-chain.
  - Tĩnh / Notion / Explorer: Blockscout và file `.sol` dòng `470` đều ghi `'SwaposV2: K'` (Notion gõ nhầm `'UniswapV2: K'`).
- **Truy vấn ngoài**: `3/3 OK` | **Predicates**: `7/7 PASS`
- **PoC (`inputs.json`)**: `src/test/2023-04/Swapos_exp.sol` | `target_in_poc=True` | `fork=['createSelectFork("mainnet", 17_057_419)']` | `tx=[]`
- **On-chain RPC**: `{"fork_block": 17057419, "poc_pair_code_bytes_at_fork": 14946, "notion_link_0x2df0_code_bytes_at_fork": 3856}`
- **Sourcify / Blockscout**: `{"blockscout_name": "SwaposV2Pair", "blockscout_hits": [{"file": "contracts/SwaposV2Pair.sol", "line": 182, "needle": "require(balance0Adjusted.mul(balance1Adjusted) >= uint(_reserve0).mul(_reserve1).mul(1000**2), 'SwaposV2: K');", "text": "require(balance0Adjusted.mul(balance1Adjusted) >= uint(_reserve0).mul(_reserve1).mul(1000**2), 'SwaposV2: K');"}]}`
- **Kiểm tra dòng trong `.sol` đang lưu**:
  - Dòng `470` [MATCH]: `require(balance0Adjusted.mul(balance1Adjusted) >= uint(_reserve0).mul(_reserve1).mul(1000**2), 'SwaposV2: K');`

### #14. BabyDogeCoin02 (`0xc7486730`)

- **Kết luận**: `verified_vulnerable_no_notion_inline_marker` — Xác minh lỗi có thật qua PoC, nhưng Notion không gắn marker vào dòng trong thân hàm
- **Tóm tắt**: PoC và bytecode tại block `29295010` xác nhận `0xc748…` bị khai thác; tuy nhiên comment `// <- this breaks...` tại dòng 1061 là comment gốc của dev trong `CoinToken.sol:1060`, không phải dấu đánh dấu mới do Notion thêm.
- **Hành động đề xuất**: Giữ loại khỏi tập Notion-marked (không có marker mới trên Notion); nếu thu thập nhãn dựa trên PoC thì lỗi tại `swapAndLiquify` (dòng 1049–1070).
- **Phạm vi bằng chứng (`block 29295010`)**:
  - On-chain tại block: Tại block PoC `29295010`, `CoinToken` `0xc748673057861a797275CD8A068AbB95A902e8de` tồn tại on-chain với `11178` bytes bytecode.
  - Tĩnh / Notion / Explorer: Comment `// <- this breaks...` ở dòng `1061` là comment gốc của dev (`CoinToken.sol:1060`), Notion không thêm annotation mới.
- **Truy vấn ngoài**: `1/1 OK` | **Predicates**: `5/5 PASS`
- **PoC (`inputs.json`)**: `src/test/2023-06/BabyDogeCoin02_exp.sol` | `target_in_poc=True` | `fork=['createSelectFork("bsc", 29_295_010)']` | `tx=['0xbaf3e4841614eca5480c63662b41cd058ee5c85dc69198b29e7ab63b84bc866c']`
- **On-chain RPC**: `{"fork_block": 29295010, "target_code_bytes_at_fork": 11178}`
- **Kiểm tra dòng trong `.sol` đang lưu**:
  - Dòng `1061` [MATCH]: `swapTokensForEth(half); // <- this breaks the ETH -> HATE swap when swap+liquify is triggered`

### #15. Rari Capital (`0xe16db319`)

- **Kết luận**: `wrong_contract_or_impl_saved` — Lỗi có thật nhưng repo lưu sai contract / sai phiên bản implementation
- **Tóm tắt**: Địa chỉ dataset `0xe16d…` là `Comptroller`, nhưng archive RPC tại block `14684813` chứng minh PoC tấn công `fETH_127` (impl `CEtherDelegate` `0xd77e28a1b9a9cfe1fc2eee70e391c05d25853cbf`) và `fusdc_127` (`0x67db14e73c2dce786b5bbbfa4d010deab4bbfcf9`). Blockscout xác nhận `CToken.sol:812` của `0xd77e28a1b9a9cfe1fc2eee70e391c05d25853cbf` chứa dòng lỗi `2335`.
- **Hành động đề xuất**: Đổi target sang cToken/implementation lịch sử bị khai thác (`fETH_127` impl `0xd77e28a1b9a9cfe1fc2eee70e391c05d25853cbf` hoặc `fusdc_127` impl `0x67db14e73c2dce786b5bbbfa4d010deab4bbfcf9`).
- **Phạm vi bằng chứng (`block 14684813`)**:
  - On-chain tại block: Tại block `14684813`, `fETH_127` trỏ `CEtherDelegate` `0xd77e28a1b9a9cfe1fc2eee70e391c05d25853cbf` (hiện đã nâng cấp lên `0xbdaddc6a1321ed458b53ab9e51dc0de8dba78d43`), còn `fusdc_127` trỏ `0x67db14e73c2dce786b5bbbfa4d010deab4bbfcf9`.
  - Tĩnh / Notion / Explorer: Blockscout xác nhận `0xe16d…` là `Comptroller`, còn `CToken.sol:812` trong `0xd77e28a1b9a9cfe1fc2eee70e391c05d25853cbf` chứa `doTransferOut(borrower, borrowAmount);` (khớp dòng `2335` bundle).
- **Truy vấn ngoài**: `5/5 OK` | **Predicates**: `6/6 PASS`
- **PoC (`inputs.json`)**: `src/test/2022-04/Rari_exp.sol` | `target_in_poc=False` | `fork=['createSelectFork("mainnet", 14_684_813)']` | `tx=[]`
- **On-chain RPC**: `{"fork_block": 14684813, "saved_addr_contract": "Comptroller", "poc_fETH_127": "0x26267e41CeCa7C8E0f143554Af707336f27Fa051", "poc_fETH_127_impl_at_fork": "0xd77e28a1b9a9cfe1fc2eee70e391c05d25853cbf", "poc_fETH_127_impl_latest": "0xbdaddc6a1321ed458b53ab9e51dc0de8dba78d43", "poc_fusdc_127": "0xEbE0d1cb6A0b8569929e062d67bfbC07608f0A47", "poc_fusdc_127_impl_at_fork": "0x67db14e73c2dce786b5bbbfa4d010deab4bbfcf9"}`
- **Sourcify / Blockscout**: `{"saved_addr_name": "Comptroller", "feth_hist_impl_name": "CEtherDelegate", "feth_hist_impl_hits": [{"file": "CToken.sol", "line": 812, "needle": "doTransferOut(borrower, borrowAmount);", "text": "doTransferOut(borrower, borrowAmount);"}]}`
- **Kiểm tra dòng trong `.sol` đang lưu**:
  - Dòng `2335` [MATCH]: `doTransferOut(borrower, borrowAmount);`

### #16. GoodDollar (`0x0c6c80d2`)

- **Kết luận**: `wrong_contract_or_impl_saved` — Lỗi có thật nhưng repo lưu sai contract / sai phiên bản implementation
- **Tóm tắt**: Archive RPC tại block hack `18802014` và log `Upgraded` chứng minh proxy `0x0c6c…` đang dùng implementation `0x4a37a8d7cdb43d89b4dbd7ecfaeaf9bd39e24929` (không có `nonReentrant`), đến block `22,165,594` mới nâng cấp lên `0xaacbaab8571cbeceb46ba85b5981efdb8928545e` (bản có `nonReentrant` đang lưu).
- **Hành động đề xuất**: Thay source trong repo bằng source implementation lịch sử `0x4a37a8d7cdb43d89b4dbd7ecfaeaf9bd39e24929` từ Blockscout.
- **Phạm vi bằng chứng (`block 18802014`)**:
  - On-chain tại block: Archive RPC tại block `18802014` + log `Upgraded` chứng minh proxy `0x0c6c80d2061afa35e160f3799411d83bdeea0a5a` đang trỏ `0x4a37a8d7cdb43d89b4dbd7ecfaeaf9bd39e24929` (nâng cấp từ block `18,190,480`), đến block `22,165,594` mới lên bản repo đang lưu.
  - Tĩnh / Notion / Explorer: Blockscout của `0x4a37a8d7cdb43d89b4dbd7ecfaeaf9bd39e24929` dòng `221–224` là `) external {` (không có `nonReentrant`), đối lập bản repo dòng `8756` (`) external nonReentrant {`).
- **Truy vấn ngoài**: `6/6 OK` | **Predicates**: `6/6 PASS`
- **PoC (`inputs.json`)**: `src/test/2023-12/GoodDollar_exp.sol` | `target_in_poc=True` | `fork=['createSelectFork("mainnet", 18_802_014)']` | `tx=['0x726459a46839c915ee2fb3d8de7f986e3c7391c605b7a622112161a84c7384d0']`
- **On-chain RPC**: `{"fork_block": 18802014, "proxy_impl_at_fork": "0x4a37a8d7cdb43d89b4dbd7ecfaeaf9bd39e24929", "proxy_latest_impl": "0xaacbaab8571cbeceb46ba85b5981efdb8928545e", "saved_source_address": "0xaacbaab8571cbeceb46ba85b5981efdb8928545e", "upgrade_history": [{"block_number": 22165594, "implementation": "0xaacbaab8571cbeceb46ba85b5981efdb8928545e"}, {"block_number": 18190480, "implementation": "0x4a37a8d7cdb43d89b4dbd7ecfaeaf9bd39e24929"}, {"block_number": 16240765, "implementation": "0x53b3c6b18a03a9a0c3487cf1230eea1eb9a38a0a"}, {"block_number": 14338654, "implementation": "0x4a10354b8e1928c38cc6a738cd2748fa1c818cea"}], "historical_impl_at_block_18802014": "0x4a37a8d7cdb43d89b4dbd7ecfaeaf9bd39e24929"}`
- **Sourcify / Blockscout**: `{"historical_impl_name": "GoodFundManager", "historical_impl_hits": [{"file": "project:/contracts/staking/GoodFundManager.sol", "line": 222, "needle": "address[] calldata _stakingContracts,", "text": "address[] calldata _stakingContracts,"}], "historical_collectInterest_lines_221_224": ["221: \tfunction collectInterest(", "222: \t\taddress[] calldata _stakingContracts,", "223: \t\tbool _forceAndWaiverRewards", "224: \t) external {"]}`
- **Kiểm tra dòng trong `.sol` đang lưu**:
  - Dòng `8754` [MATCH]: `address[] calldata _stakingContracts,`
  - Dòng `8756` [MATCH]: `) external nonReentrant {`

### #17. PredyFinance (`0x7b8b944a`)

- **Kết luận**: `verified_on_saved_source_with_line` — Xác minh đúng lỗi trên file .sol đang lưu (có số dòng chính xác)
- **Tóm tắt**: Tại block `211107441`, proxy PoC `0x9215748657319B17fecb2b5D086A3147BFBC8613` trỏ đúng `PredyPool` (`0x7b8b…`) và bytecode on-chain lúc đó link cứng library `TradeLogic` (`0xde12aa19734dacbd34cedde14f8290a70a85537f`, khớp Sourcify `stdJsonInput`). Cả 3 marker khớp dòng 7175, 7194, 7217.
- **Hành động đề xuất**: Có thể khôi phục bằng chứng liên kết library `TradeLogic` để chấp nhận dòng 7175, 7194, 7217 cho `PredyPool`.
- **Phạm vi bằng chứng (`block 211107441`)**:
  - On-chain tại block: Tại block PoC `211107441`, proxy `0x9215748657319B17fecb2b5D086A3147BFBC8613` trỏ đúng `0x7b8b944ab2f24c829504a7a6d70fce5298f2147c` (sau này mới nâng cấp lên `0x818074b77cd95215df23a8402f5e4fdca0ac4d17`), và bytecode `0x7b8b944ab2f24c829504a7a6d70fce5298f2147c` lúc đó link cứng `TradeLogic` `0xde12aa19734dacbd34cedde14f8290a70a85537f`.
  - Tĩnh / Notion / Explorer: Sourcify `stdJsonInput.settings.libraries` xác nhận địa chỉ `TradeLogic`; 3 dòng Notion khớp `7175, 7194, 7217` trong `TradeLogic.sol`.
- **Truy vấn ngoài**: `4/4 OK` | **Predicates**: `6/6 PASS`
- **PoC (`inputs.json`)**: `src/test/2024-05/PredyFinance_exp.sol` | `target_in_poc=True` | `fork=['createSelectFork("arbitrum", blocknumToForkFrom)']` | `tx=['0xbe163f651d23f0c9e4d4a443c0cc163134a31a1c2761b60188adcfd33178f50f']`
- **On-chain RPC**: `{"fork_block": 211107441, "poc_proxy": "0x9215748657319B17fecb2b5D086A3147BFBC8613", "poc_proxy_impl_at_fork": "0x7b8b944ab2f24c829504a7a6d70fce5298f2147c", "poc_proxy_latest_impl": "0x818074b77cd95215df23a8402f5e4fdca0ac4d17", "target_code_bytes_at_fork": 18586, "tradelogic_linked_in_bytecode_at_fork": true}`
- **Sourcify / Blockscout**: `{"sourcify_match": "match", "linked_libraries": {"src/libraries/logic/TradeLogic.sol": {"TradeLogic": "0xde12aa19734dacbd34cedde14f8290a70a85537f"}, "src/libraries/logic/ReaderLogic.sol": {"ReaderLogic": "0x2140f617e8cedb9e7f1b4f2c3f79cd064c7c088a"}, "src/libraries/logic/SupplyLogic.sol": {"SupplyLogic": "0x5e8d28bd2abe77e9d3e9dd8ccc1727eda616ace0"}, "src/libraries/logic/AddPairLogic.sol": {"AddPairLogic": "0x2d756f7912b5c61f35ca3e5b310c7c133a90977c"}, "src/libraries/logic/LiquidationLogic.sol": {"LiquidationLogic": "0x0493a63109f37f08376fd0c321b012c34f946ca7"}, "src/libraries/logic/ReallocationLogic.sol": {"ReallocationLogic": "0xe64ccc2549ed5e51417f30cc57b0830759a30e25"}}}`
- **Kiểm tra dòng trong `.sol` đang lưu**:
  - Dòng `7175` [MATCH]: `) external returns (IPredyPool.TradeResult memory tradeResult) {`
  - Dòng `7194` [MATCH]: `callTradeAfterCallback(globalData, tradeParams, tradeResult);`
  - Dòng `7217` [MATCH]: `IHooks(msg.sender).predyTradeAfterCallback(tradeParams, tradeResult);`

### #18. Dexible (`0x33e690ae`)

- **Kết luận**: `verified_on_saved_source_with_line` — Xác minh đúng lỗi trên file .sol đang lưu (có số dòng chính xác)
- **Tóm tắt**: Tại block `16646022`, `DexibleProxy.logic()` trả đúng `0x33e690aea97e4ef25f0d140f1bf044d663091daf`, và trace giao dịch hack `0x138daa4cbeaa3db42eefcec26e234fc2c89a4aa17d6b1870fc460b2856fd11a6` (block `16,646,023`) ghi nhận trực tiếp `delegatecall` từ `DexibleProxy` sang `Dexible` tại `[3, 0]`, `[3, 0, 0, 0]`. Dòng 3806 khớp (Notion gõ nhầm `call.(routerData)`).
- **Hành động đề xuất**: Có thể khôi phục chính xác về dòng 3806 nếu chấp nhận override typo `call.(routerData)` -> `call(rr.routerData)`.
- **Phạm vi bằng chứng (`block 16646022`)**:
  - On-chain tại block: Tại block `16646022`, `DexibleProxy.logic()` trả `0x33e690aea97e4ef25f0d140f1bf044d663091daf`; và raw-trace giao dịch hack `0x138daa4cbeaa3db42eefcec26e234fc2c89a4aa17d6b1870fc460b2856fd11a6` (block `16,646,023`, `status=ok`) chứng minh `delegatecall` từ proxy `0xDE62E1b0edAa55aAc5ffBE21984D321706418024` tới `0x33e690aea97e4ef25f0d140f1bf044d663091daf` tại `traceAddress` `[3, 0]` và `[3, 0, 0, 0]`.
  - Tĩnh / Notion / Explorer: Blockscout `Dexible` và file `.sol` dòng `3806` đều là `(bool s, ) = rr.router.call(rr.routerData);` (Notion gõ nhầm `call.(routerData)`).
- **Truy vấn ngoài**: `5/5 OK` | **Predicates**: `6/6 PASS`
- **PoC (`inputs.json`)**: `src/test/2023-02/Dexible_exp.sol` | `target_in_poc=False` | `fork=['createSelectFork("mainnet", 16_646_022)']` | `tx=['0x138daa4cbeaa3db42eefcec26e234fc2c89a4aa17d6b1870fc460b2856fd11a6']`
- **On-chain RPC**: `{"fork_block": 16646022, "poc_calls_proxy": "0xDE62E1b0edAa55aAc5ffBE21984D321706418024", "proxy_logic_at_fork": "0x33e690aea97e4ef25f0d140f1bf044d663091daf", "attack_tx_hash": "0x138daa4cbeaa3db42eefcec26e234fc2c89a4aa17d6b1870fc460b2856fd11a6", "attack_tx_block": 16646023, "attack_tx_status": "ok", "attack_tx_raw_trace_count": 38, "attack_tx_raw_trace_sha256": "6d24e595d5b9a2fbe5a0468f3d74465748f3ddeaaf6001df1b95fd34f9919fb7", "attack_tx_proxy_delegatecall_trace_addresses": [[3, 0], [3, 0, 0, 0]]}`
- **Sourcify / Blockscout**: `{"logic_blockscout_name": "Dexible", "proxy_blockscout_name": "DexibleProxy", "logic_hits": [{"file": "contracts/dexible/baseContracts/SwapHandler.sol", "line": 46, "needle": "(bool s, ) = rr.router.call(rr.routerData);", "text": "(bool s, ) = rr.router.call(rr.routerData);"}]}`
- **Kiểm tra dòng trong `.sol` đang lưu**:
  - Dòng `3806` [MATCH]: `(bool s, ) = rr.router.call(rr.routerData);`

### #19. Rico (`0x598c6c1c`)

- **Kết luận**: `verified_on_saved_source_with_line` — Xác minh đúng lỗi trên file .sol đang lưu (có số dòng chính xác)
- **Tóm tắt**: Archive RPC tại block PoC `202973712` chứng minh `BankDiamond.facetAddress(0xa0a7930a)` và `facets()` đều định tuyến `flash(address,bytes)` tới đúng `Vat` (`0xc6d7b37fe18a3dd007f9b1c3b339b8c6043b3ccf`), cùng receipt giao dịch hack block `202973713` (`status=0x1`). Dòng lỗi 1038 khớp chính xác.
- **Hành động đề xuất**: Có thể khôi phục chính xác về dòng 1038 nhờ bằng chứng định tuyến Diamond <-> Facet tại block vụ hack.
- **Phạm vi bằng chứng (`block 202973712`)**:
  - On-chain tại block: Archive RPC tại block PoC `202973712` chứng minh `BankDiamond.facetAddress(0xa0a7930a)` và `facets()` đều định tuyến trực tiếp `flash` tới `Vat` `0xc6d7b37fe18a3dd007f9b1c3b339b8c6043b3ccf` (sau hack đã gỡ về `0x0`), và receipt tx `0x5d2a94785d95a740ec5f778e79ff014c880bcefec70d1a7c2440e611f84713d6` thành công tại block `202973713`.
  - Tĩnh / Notion / Explorer: File `.sol` của `Vat` dòng `1038` khớp chính xác annotation Notion `(ok, result) = code.call(data);`.
- **Truy vấn ngoài**: `5/5 OK` | **Predicates**: `6/6 PASS`
- **PoC (`inputs.json`)**: `src/test/2024-04/Rico_exp.sol` | `target_in_poc=True` | `fork=['createSelectFork("arbitrum", blocknumToForkFrom)']` | `tx=['0x5d2a94785d95a740ec5f778e79ff014c880bcefec70d1a7c2440e611f84713d6']`
- **On-chain RPC**: `{"fork_block": 202973712, "vat_facet": "0xc6d7b37fe18a3dd007f9b1c3b339b8c6043b3ccf", "facetAddress_for_flash_at_fork": "0xc6d7b37fe18a3dd007f9b1c3b339b8c6043b3ccf", "diamond_facets_count_at_fork": 5, "vat_facet_selector_count_at_fork": 21, "vat_facet_has_flash_at_fork": true, "facetAddress_for_flash_latest": null, "vat_bytecode_at_fork_contains_flash": true, "attack_tx_hash": "0x5d2a94785d95a740ec5f778e79ff014c880bcefec70d1a7c2440e611f84713d6", "attack_tx_receipt_status": "0x1", "attack_tx_receipt_block": 202973713}`
- **Kiểm tra dòng trong `.sol` đang lưu**:
  - Dòng `1038` [MATCH]: `(ok, result) = code.call(data);`

### #20. MixedSwapRouter (`0x58637aaa`)

- **Kết luận**: `verified_on_saved_source_with_line` — Xác minh đúng lỗi trên file .sol đang lưu (có số dòng chính xác)
- **Tóm tắt**: Tại block PoC `216881055` (và `latest`), proxy `0xE3E98241CB99AF7a452e94B9cf219aAa766e0869` trỏ đúng về `0x5863…`. Hai marker chính (`2474`, `2620`) khớp duy nhất; marker thứ 2 (`data.`) chỉ bị ngắn nên khớp 8 chỗ trong `_processV3Callback`.
- **Hành động đề xuất**: Có thể khôi phục dòng 2474 & 2620 (và làm rõ dòng 2487/2492 trong `_processV3Callback`).
- **Phạm vi bằng chứng (`block 216881055`)**:
  - On-chain tại block: Tại block PoC `216881055` (và hiện tại), EIP-1967 slot của proxy `0xE3E98241CB99AF7a452e94B9cf219aAa766e0869` trỏ đúng về `0x58637aaac44e2a2f190d9e1976e236d86d691542`.
  - Tĩnh / Notion / Explorer: 2 marker chính (`2474`, `2620`) khớp duy nhất; marker thứ 2 (`data.`) ngắn nên khớp 8 chỗ trong `_processV3Callback`.
- **Truy vấn ngoài**: `2/2 OK` | **Predicates**: `4/4 PASS`
- **PoC (`inputs.json`)**: `src/test/2024-05/MixedSwapRouter_exp.sol` | `target_in_poc=True` | `fork=['createSelectFork("arbitrum", 216_881_055)']` | `tx=['0xf57f041cb6d8a10e11edab50b84e49b59ff834c7d114d1e049cedd654c36194d']`
- **On-chain RPC**: `{"fork_block": 216881055, "poc_proxy": "0xE3E98241CB99AF7a452e94B9cf219aAa766e0869", "poc_proxy_impl_at_fork": "0x58637aaac44e2a2f190d9e1976e236d86d691542", "poc_proxy_latest_impl": "0x58637aaac44e2a2f190d9e1976e236d86d691542"}`
- **Kiểm tra dòng trong `.sol` đang lưu**:
  - Dòng `2474` [MATCH]: `bytes calldata data`
  - Dòng `2487` [MATCH]: `require(msg.sender == data.pool, "Invalid caller");`
  - Dòng `2620` [MATCH]: `(int256 amount0Delta, int256 amount1Delta) = IUniswap(data.pool).swap(`

## 5. Lệnh tái lập

```sh
python3 _tools/verify_excluded_external.py          # chạy lại live qua PoC + Archive/Public RPC + Sourcify + Blockscout
python3 _tools/verify_excluded_external.py --check  # kiểm tra offline toàn diện tính nhất quán và bằng chứng
```
