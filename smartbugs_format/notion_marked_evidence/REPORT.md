# Kết quả clean Notion marked

Đầu vào: 72 contract. Bộ Notion: 69 contract, 91 vị trí, 71 nhóm category. Ngoài bộ Notion: 3 mẫu (2 mẫu PoC riêng, 1 bản đã vá). Bộ gộp: 71 mẫu.

52 mẫu giữ nguyên từ pipeline strict; 11 mẫu có sửa mapping riêng sau xác minh ngoài; 6 mẫu thay đúng target/source lịch sử. Tất cả 17 bản sửa được ràng buộc với hồ sơ truy vấn lịch sử và cache source. Không replay PoC hoặc phân loại lại category.

Matcher strict vẫn chỉ bỏ qua whitespace/comment. Ngoại lệ typo, library/facet và source lịch sử được ghi riêng ở `restoration.json` và `mapping_reason`; không sửa source/snippet để ép khớp. MixedSwapRouter chỉ xuất hai marker duy nhất, giữ fragment `data.` mơ hồ trong `unexported_markers`.

Mũi tên `this breaks` không được coi là annotation. Nội dung annotation trùng comment có sẵn trong source gốc cũng bị từ chối (kể cả comment đứng riêng hoặc nhiều dòng); comment gốc không phải bằng chứng đánh dấu thêm từ Notion.

`source` là explorer của địa chỉ source. `path` tính từ thư mục chứa JSON; `lines` là dòng 1-based trong chính file đó. `pragma` là phiên bản compiler cụ thể trong metadata Etherscan, không phải suy ra từ pragma trong snippet. PoC/Notion và dòng source gốc nằm trong `provenance.json`.

## Mẫu giữ lại

| Project (Notion) | Dòng GT cũ | Dòng flatten mới | File gốc và dòng được đánh dấu |
|---|---|---|---|
| [Parity](https://web3sec.notion.site/92c833cc1c87420c86172374e99da428) | 220 | 220 | `WalletLibrary.sol:219` |
| [Bancor Protocol](https://web3sec.notion.site/924d19d0a5c643cbb777f0c4cf100a2e) | 548 | 548 | `BancorNetwork.sol:547` |
| [DODO](https://web3sec.notion.site/41a4545d548f4b7a8e75471c1295afee) | 1416 | 1425 | `DVM.sol:1424` |
| [88mph](https://web3sec.notion.site/36e81a49ab014865a7e4455d0e422a05) | 1092 | 1092 | `contracts/NFT.sol:39` |
| [Sandbox LAND](https://web3sec.notion.site/9dfaffe3934f449ab0c2eec8a6c785d1) | 545 | 545 | `src/Land/erc721/ERC721BaseToken.sol:355` |
| [Rikkei Finance](https://web3sec.notion.site/a46226e2ada841299d2c661cef49f496) | 2916 | 2916 | `contracts/SimplePriceOracle.sol:29` |
| [GYMNetwork](https://web3sec.notion.site/a1adc840b441461a8fabe4c6ecd53cd8) | 1861 | 1866 | `contracts/GymSinglePool.sol:291` |
| [SpaceGodzilla](https://web3sec.notion.site/25b8a47d86024ad6819c9a959cdc91bb) | 1230 | 1230 | `SpaceGodzilla.sol:1229` |
| [Nomad Bridge](https://web3sec.notion.site/97de72fb1a80471bb09f0b141883b883) | 2050 | 2056 | `packages/contracts-core/contracts/Replica.sol:185` |
| [Carrot](https://web3sec.notion.site/cffabab99a4a475e9671301ab2da94bb) | 1403 | 1404 | `token.sol:1403` |
| [Templedao](https://web3sec.notion.site/f5e0efb872754102b82731745b102ba3) | 1170 | 1170 | `contracts/StaxLPStaking.sol:241` |
| [Uerii](https://web3sec.notion.site/b96a3407da09492f92033c7e5b1286eb) | 490 | 490 | `Token.sol:489` |
| [HPAY](https://web3sec.notion.site/f821d5a061f34404bb2e262a87cda4d9) | 3749 | 3749 | `contracts/presets/MintableAutoCompundRelockBonus.sol:174` |
| [AurumNodePool (AUR)](https://web3sec.notion.site/d11884eb7b164178b6bd70801fd639f9) | 575 | 575 | `AurumNodePool.sol:574` |
| [MBC](https://web3sec.notion.site/f6db9bb68bb94381bc1063e9a9c3f88c) | 1260 | 1260 | `MBC.sol:1259` |
| [BIGFI](https://web3sec.notion.site/f91fe4168c59469fb5f5deefc9e00af0) | 830 | 830 | `DxBurnToken.sol:829` |
| [SafeMoon](https://web3sec.notion.site/fa3c3cffd3254c0181ae3f9cd640890b) | 1763 | 1734 | `Safemoon.sol:1733` |
| [SushiSwap](https://web3sec.notion.site/f2829a332a7c420eb625c70022ac5613) | 947 | 953 | `contracts/RouteProcessor2.sol:59` |
| [SellToken01](https://web3sec.notion.site/c30d3fce9e13476ea116137aefcf3a10) | 547 | 547, 562 | `StakingRewards.sol:546`; `StakingRewards.sol:561` |
| [SATX](https://web3sec.notion.site/24a3bf61b0ef4eeaa72d72e3d3c98e94) | 449, 968 | 986 | `SATX.sol:985` |
| [XBridge](https://web3sec.notion.site/85c42ed99ac64a75acd64c13def54b84) | 1298 | 1298 | `contracts/XBridge4.sol:413` |
| [NGFS](https://web3sec.notion.site/747796b0721e42a1be35729deeeadae9) | 1165 | 1165 | `NGFSToken.sol:521` |
| [TSURU](https://web3sec.notion.site/c62ed2fc87ed44ff8d564655f328dc00) | 1845 | 1845 | `TSURUWrapper.sol:1844` |
| [MetaDragon](https://web3sec.notion.site/f2fa869fa2ad454a8bbe3efca8fa8f8a) | 968 | 978 | `token.sol:129` |
| [LegendaryMoneyMonNft](https://web3sec.notion.site/38372927411381e6bcfee7788b2ee464) | 936 | 943 | `LegendaryMoneyMonNft.sol:942` |
| [Beauty Chain](https://web3sec.notion.site/a56a0e841e48483e9a008491af17f150) | 256 | 258 | `BecToken.sol:257` |
| [Cover Protocol](https://web3sec.notion.site/2baf16c4a2cf43139c32e52bee714ce6) | 693, 713 | 696, 703, 704, 716, 728, 729 | `contracts/Blacksmith.sol:118`; `contracts/Blacksmith.sol:130`; `contracts/Blacksmith.sol:131`; `contracts/Blacksmith.sol:98`; `contracts/Blacksmith.sol:105`; `contracts/Blacksmith.sol:106` |
| [Uranium](https://web3sec.notion.site/5382319195184d1d85ab70b193b7d444) | 450 | 471, 472, 473 | `home/camille/Project/swap/uranium/swap-core/contracts/UraniumPair.sol:180`; `home/camille/Project/swap/uranium/swap-core/contracts/UraniumPair.sol:181`; `home/camille/Project/swap/uranium/swap-core/contracts/UraniumPair.sol:182` |
| [PancakeBunny](https://web3sec.notion.site/b83b7861e5e0468298b5e3396c70547f) | 1605 | 888 | `contracts/dashboard/calculator/PriceCalculatorBSCV1.sol:111` |
| [PancakeHunny](https://web3sec.notion.site/13bc12c60a24491086b5334242eb47dd) | 2966 | 2970 | `HunnyMinter.sol:2969` |
| [SafeDollar](https://web3sec.notion.site/98eef9de488640e29eed6e77d6eee240) | 1567, 1910 | 1958 | `MTokenERC777.sol:1957` |
| [Nimbus Platform](https://web3sec.notion.site/103a1804eea8429d8507eeb5c7d30892) | 366 | 406, 407, 408 | `NimbusPair.sol:405`; `NimbusPair.sol:406`; `NimbusPair.sol:407` |
| [Umbrella Network](https://web3sec.notion.site/162bf49e15db4bc4abedd10af9aace47) | 1536 | 1541 | `contracts/staking/StakingRewards.sol:263` |
| [Zeed Finance](https://web3sec.notion.site/e5a71b06cbb24ca38a6adf24a015483d) | 854 | 863, 866, 869 | `YEED.sol:862`; `YEED.sol:865`; `YEED.sol:868` |
| [SNOOD](https://web3sec.notion.site/a5ba632d10da4b41abcabd22354772df) | 2182 | 2183 | `contracts/imports/SchnoodleV9Base.sol:58` |
| [DPC](https://web3sec.notion.site/5720b84241194f93acc075beba4db647) | 1229, 1247 | 1235, 1276 | `DPC.sol:1234`; `DPC.sol:1275` |
| [RL Token](https://web3sec.notion.site/123fea6439714bc48bbc42c585f2cb2b) | 1107, 1123 | 243, 263 | `contracts/demo/RLLpIncentive.sol:54`; `contracts/demo/RLLpIncentive.sol:74` |
| [HEALTH](https://web3sec.notion.site/707caeef323b4e7091b58ba5b7e69e29) | 777 | 796, 797, 798 | `token.sol:795`; `token.sol:796`; `token.sol:797` |
| [Platypusdefi](https://web3sec.notion.site/74fc1a377a6e49b1b9ef4236c6e09594) | 2092 | 2097 | `contracts/MasterPlatypusV4.sol:583` |
| [DYNA](https://web3sec.notion.site/4d62b532b92b44c5a2903152424e6581) | 504 | 519 | `contracts/staking/StakingDYNA.sol:94` |
| [Poolz](https://web3sec.notion.site/748f37f2cab04769a883235b8c123d23) | 1150 | 1158 | `LockedDeal.sol:1157` |
| [HundredFinance](https://web3sec.notion.site/e7c51d4fa49f45d59222e8822d2d4f13) | 1838 | 1869 | `contracts/protocol/token/CToken.sol:655` |
| [Swapos V2](https://web3sec.notion.site/84008aa2e24840be92b1ecf156c24d0a) | 447 | 470 | `contracts/SwaposV2Pair.sol:182` |
| [CS Token](https://web3sec.notion.site/367e398d4fb144fb9c89228216eb3176) | 662, 736 | 708, 740 | `CS.sol:707`; `CS.sol:739` |
| [Sonne Finance](https://web3sec.notion.site/0e2e6e70f2c3433d9c8674bb8667c0a9) | 1224 | 1247 | `contracts/CToken.sol:405` |
| [RedKeysCoin](https://web3sec.notion.site/96c38c420cce46b4a64bea8f98eae797) | 211 | 211 | `RedKeysGame.sol:210` |
| [LuckeyTiger](https://web3sec.notion.site/065b877af6224f8297104480318c72c6) | 1437 | 1438 | `luckytiger.sol:1437` |
| [RFB](https://web3sec.notion.site/b85eef0524454becb2a807b71afed2e0) | 414 | 416 | `RFB.sol:415` |
| [Akutar NFT](https://web3sec.notion.site/eb82257d44d94a7aac1e67af45aae88f) | 615 | 617 | `AkuAuction.sol:616` |
| [UPS](https://web3sec.notion.site/0dc0e611e6874f4ca54c219a7c70a3b8) | 588 | 597 | `UpSwing.sol:133` |
| [NeverFall](https://web3sec.notion.site/db4319144ade4696a03e2402eb6bddce) | 1139 | 1144 | `NeverFallToken.sol:1143` |
| [Burner](https://web3sec.notion.site/31d05ff69a4c4b6ebeac403ca099bd5e) | 1341 | 1347 | `Burner.sol:1346` |
| [XSURGE](https://web3sec.notion.site/ccb19a3d51fa48e29525ae74e4105abc) | 578 | 592, 597 | `SurgeToken.sol:591`; `SurgeToken.sol:596` |
| [Cream Finance](https://web3sec.notion.site/ec6ef483727a4b90b7935f8e81fee64d) | 1635 | 1668 | `Amp.sol:1667` |
| [Visor Finance](https://web3sec.notion.site/78b71faa9b69449db3e64b1e26c9611d) | 1704 | 1720 | `contracts/RewardsHypervisor.sol:57` |
| [Hundred Finance](https://web3sec.notion.site/3428cd9941fc49b4988bcb0c1fbcfb37) | 105, 210, 722, 728, 831 | 724, 730 | `PermittableToken.sol:723`; `PermittableToken.sol:729` |
| [Rari Capital](https://web3sec.notion.site/9f8f506388c54105abec2af9e6018628) | 2278 | 2335 | `CToken.sol:812` |
| [Omni NFT](https://web3sec.notion.site/95af0f471c024dbd9700775d9a5598ee) | 5019 | 5029 | `contracts/protocol/tokenization/NToken.sol:116` |
| [Thunder Brawl](https://web3sec.notion.site/2e3de6dc99254ec4a52bbcdf9abc27cf) | 249 | 265 | `House_Wallet.sol:264` |
| [MidasCapital](https://web3sec.notion.site/8fb249fd24d74980aa71f6cff8525d6a) | 2507 | 2551 | `contracts/compound/CToken.sol:379` |
| [Orion Protocol](https://web3sec.notion.site/0102b3104d52439a93de79ea722d55c0) | 1323 | 1351 | `contracts/libs/PoolFunctionality.sol:106` |
| [CAROLProtocol](https://web3sec.notion.site/3f513ef8d6394b7287c42d8d1997c61b) | 956 | 973 | `CAROLProtocol.sol:972` |
| [GoodDollar](https://web3sec.notion.site/e6a56f740c554977af4f9b3a67ba8619) | 8753 | 8556 | `project:/contracts/staking/GoodFundManager.sol:222` |
| [PredyFinance](https://web3sec.notion.site/3ce17881b4e645e7a750d24ea58afb89) | 7210, 7555 | 7175, 7194, 7217 | `src/libraries/logic/TradeLogic.sol:33`; `src/libraries/logic/TradeLogic.sol:52`; `src/libraries/logic/TradeLogic.sol:75` |
| [Auctus](https://web3sec.notion.site/dd0d5ab3221340b39d22fa833b634d7e) | 267 | 270 | `ACOWriter.sol:135` |
| [Dexible](https://web3sec.notion.site/0e3c798c78114198839e5094ecbc84b5) | 3798 | 3806 | `contracts/dexible/baseContracts/SwapHandler.sol:46` |
| [Rico](https://web3sec.notion.site/043c427811c34620941df00ecf92449d) | 1029 | 1038 | `src/vat.sol:295` |
| [MixedSwapRouter](https://web3sec.notion.site/0e96c96233264517b07ef06aedf312f4) | 2471, 2479, 2602 | 2474, 2620 | `contracts/swap/MixedSwapRouter.sol:181`; `contracts/swap/MixedSwapRouter.sol:327` |
| [Dough Finance](https://web3sec.notion.site/0f1cedf9840a4975a466499fd76af94e) | 2821 | 2830 | `contracts/connectors/ConnectorDeleverageParaswap.sol:340` |

## Mẫu ngoài bộ Notion

BYToken và BabyDogeCoin02 thiếu marker Notion: xuất riêng tại `vulnerabilities_poc_supported.json`, không dùng comment gốc làm annotation. Bộ gộp `vulnerabilities_verified_combined.json` gồm 71 mẫu và có nguồn bằng chứng trong provenance. GYM 0xb131… là bản đã vá, bị loại khỏi mọi tập vulnerable. Bản gốc vẫn còn nguyên trong `original.json`.

| Project | Địa chỉ | Lý do chưa chấp nhận |
|---|---|---|
| [GYMNetwork](https://web3sec.notion.site/a1adc840b441461a8fabe4c6ecd53cd8) | `0xb131c1cc89d209fb5c7250f68d31eff0fb5640d3` | notion_identifies_this_address_as_bug_fixed; no_unique_marked_statement_in_deployed_contract_or_bases; unresolved_or_foreign_annotations |
| [BYToken](https://web3sec.notion.site/383729274113811aa030dabc9e67907f) | `0x6f50cffEcd4e00EcF7E442774C08c089450B62Ca` | no_explicit_source_annotation; no_unique_marked_statement_in_deployed_contract_or_bases |
| [BabyDogeCoin02](https://web3sec.notion.site/cd3a13edb39646d4b449cd7a59cd4315) | `0xc748673057861a797275CD8A068AbB95A902e8de` | no_explicit_source_annotation; no_unique_marked_statement_in_deployed_contract_or_bases |

## Kiểm tra tái lập

```sh
python3 _tools/clean_notion_marked.py --check
python3 -m unittest discover -s tests -v
python3 _tools/check_notion_compile.py
```

Compile cần các phiên bản solc được liệt kê trong provenance. File `compile_report.csv` và `compile_run.json` ghi kết quả chạy thực tế và hash; report compile cũ không tự được coi là kết quả của lần clean này.
