# Bản sửa toàn bộ 20 mẫu đã xác minh

Theo chỉ đạo founder ngày 2026-12-04: khôi phục/sửa toàn bộ trường hợp có bằng chứng, giữ riêng nguồn nhãn.

- Bộ Notion: **69 contract / 91 vị trí / 71 nhóm category** (52 mẫu strict giữ nguyên, 11 sửa mapping, 6 thay target/source lịch sử).
- Bộ PoC bổ sung: **2 contract / 2 vị trí / 2 nhóm category**; không có inline marker Notion.
- Bộ gộp: **71 contract / 93 vị trí / 73 nhóm category**. GYM `0xb131…` đã vá bị loại khỏi ba bộ xuất mới nêu trên; hai bộ legacy được giữ nguyên để đối chiếu.
- Chưa chạy replay exploit PoC. Category kế thừa từ đầu vào, không phân loại lại.

## 17 bản sửa trong bộ Notion

| Project | Địa chỉ ban đầu | Địa chỉ source đúng | Compiler | Block bằng chứng | Dòng flatten mới |
|---|---|---|---|---:|---|
| GYMNetwork | `0x0288fba0bf19072d30490a0f3c81cd9b0634258a` | [0x0288fba0bf19072d30490a0f3c81cd9b0634258a](https://bscscan.com/address/0x0288fba0bf19072d30490a0f3c81cd9b0634258a#code) | `0.8.12` | 18501049 | 1866 |
| Templedao | `0xd2869042e12a3506100af1d192b5b04d65137941` | [0xd2869042e12a3506100af1d192b5b04d65137941](https://etherscan.io/address/0xd2869042e12a3506100af1d192b5b04d65137941#code) | `0.8.4` | 15725066 | 1170 |
| MBC | `0x4e87880a72f6896e7e0a635a5838ffc89b13bd17` | [0x4e87880a72f6896e7e0a635a5838ffc89b13bd17](https://bscscan.com/address/0x4e87880a72f6896e7e0a635a5838ffc89b13bd17#code) | `0.8.15` | 23474460 | 1260 |
| SafeMoon | `0x42981d0bfbAf196529376EE702F2a9Eb9092fcB5` | [0xeb11a0a0bef1ac028b8c2d4cd64138dd5938ca7a](https://bscscan.com/address/0xeb11a0a0bef1ac028b8c2d4cd64138dd5938ca7a#code) | `0.6.12` | 26864889 | 1734 |
| LegendaryMoneyMonNft | `0x92D60629FF5d53a0098B51E9b1D59546D1D8e5B6` | [0x92d60629ff5d53a0098b51e9b1d59546d1d8e5b6](https://bscscan.com/address/0x92d60629ff5d53a0098b51e9b1d59546d1d8e5b6#code) | `0.8.14` | 100937038 | 943 |
| Uranium | `0xA943eA143cd7E79806d670f4a7cf08F8922a454F` | [0x9b9bad4c6513e0ff3fb77c739359d59601c7caff](https://bscscan.com/address/0x9b9bad4c6513e0ff3fb77c739359d59601c7caff#code) | `0.5.16` | 6920000 | 471, 472, 473 |
| PancakeBunny | `0x819eea71d3f93bb604816f1797d4828c90219b5d` | [0x81ef2bc1e02fee5414e46accc6ae14d833eebba0](https://bscscan.com/address/0x81ef2bc1e02fee5414e46accc6ae14d833eebba0#code) | `0.6.12` | 7556330 | 888 |
| RL Token | `0x4bbfae575dd47bcfd5770ab4bc54eb83db088888` | [0x335ddce3f07b0bdafc03f56c1b30d3b269366666](https://bscscan.com/address/0x335ddce3f07b0bdafc03f56c1b30d3b269366666#code) | `0.8.4` | 21794289 | 243, 263 |
| DYNA | `0xa7b5eabc3ee82c585f5f4ccc26b81c3bd62ff3a9` | [0xa7b5eabc3ee82c585f5f4ccc26b81c3bd62ff3a9](https://bscscan.com/address/0xa7b5eabc3ee82c585f5f4ccc26b81c3bd62ff3a9#code) | `0.8.13` | 25879486 | 519 |
| HundredFinance | `0x7100cbca885905f922a19006cf7fd5d0e1bbb26c` | [0x7100cbca885905f922a19006cf7fd5d0e1bbb26c](https://optimistic.etherscan.io/address/0x7100cbca885905f922a19006cf7fd5d0e1bbb26c#code) | `0.5.16` | 90760765 | 1869 |
| Swapos V2 | `0x8ce2F9286F50FbE2464BFd881FAb8eFFc8Dc584f` | [0x8ce2f9286f50fbe2464bfd881fab8effc8dc584f](https://etherscan.io/address/0x8ce2f9286f50fbe2464bfd881fab8effc8dc584f#code) | `0.5.16` | 17057419 | 470 |
| Rari Capital | `0xe16db319d9da7ce40b666dd2e365a4b8b3c18217` | [0xd77e28a1b9a9cfe1fc2eee70e391c05d25853cbf](https://etherscan.io/address/0xd77e28a1b9a9cfe1fc2eee70e391c05d25853cbf#code) | `0.5.17` | 14684813 | 2335 |
| GoodDollar | `0x0c6c80d2061afa35e160f3799411d83bdeea0a5a` | [0x4a37a8d7cdb43d89b4dbd7ecfaeaf9bd39e24929](https://etherscan.io/address/0x4a37a8d7cdb43d89b4dbd7ecfaeaf9bd39e24929#code) | `0.8.16` | 18802014 | 8556 |
| PredyFinance | `0x7b8b944ab2f24c829504a7a6d70fce5298f2147c` | [0x7b8b944ab2f24c829504a7a6d70fce5298f2147c](https://arbiscan.io/address/0x7b8b944ab2f24c829504a7a6d70fce5298f2147c#code) | `0.8.19` | 211107441 | 7175, 7194, 7217 |
| Dexible | `0x33e690aea97e4ef25f0d140f1bf044d663091daf` | [0x33e690aea97e4ef25f0d140f1bf044d663091daf](https://etherscan.io/address/0x33e690aea97e4ef25f0d140f1bf044d663091daf#code) | `0.8.17` | 16646022 | 3806 |
| Rico | `0x598c6c1cd9459f882530fc9d7da438cb74c6cb3b` | [0xc6d7b37fe18a3dd007f9b1c3b339b8c6043b3ccf](https://arbiscan.io/address/0xc6d7b37fe18a3dd007f9b1c3b339b8c6043b3ccf#code) | `0.8.19` | 202973712 | 1038 |
| MixedSwapRouter | `0x58637aaac44e2a2f190d9e1976e236d86d691542` | [0x58637aaac44e2a2f190d9e1976e236d86d691542](https://arbiscan.io/address/0x58637aaac44e2a2f190d9e1976e236d86d691542#code) | `0.8.12` | 216881055 | 2474, 2620 |

Chi tiết annotation gốc, câu lệnh được chọn, lý do sửa, file nguồn và hash ở `provenance.json`; chỉ mục sửa ở `restoration.json`.

PancakeBunny là mapping ngữ nghĩa được review: Notion đánh dấu công thức `balanceOf` của bundle cũ; source lịch sử `PriceCalculatorBSCV1.valueOfAsset` dùng công thức `reserve0`. Không trình bày mapping này như so khớp token nguyên văn.

MixedSwapRouter chỉ giữ hai marker duy nhất (2474, 2620); fragment `data.` khớp 8 chỗ được giữ ở `unexported_markers`, không tự chọn một dòng.

## Bằng chứng và khả năng tái lập

58 cặp request/response gốc và `external_verification_20.json` được giữ nguyên; verifier replay trên `excluded_initial_20.json`. `excluded.json` hiện chỉ chứa 3 mẫu ngoài bộ Notion.

Source/compiler SafeMoon, PancakeBunny và RL Token bổ sung từ ba truy vấn Sourcify `fields=all`, lưu trong `restoration_sources.json.gz` và khóa hash. Nội dung source phải trùng cache `fields=sources` đã review trước đó. Rari Capital và GoodDollar lấy source/compiler từ phản hồi Blockscout gốc.

UraniumPair lấy đúng dependency closure từ bundle factory gốc. Lệnh compile đồng thời build lại standard JSON bằng solc 0.5.16 và yêu cầu runtime bytecode khớp toàn bộ với Pair `0x9b9bad4c6513e0ff3fb77c739359d59601c7caff` tại block 6920000; kết quả ở `uranium_pair_binding.json`.

Source cũ, config cũ, hai bộ legacy và `original.json` được giữ nguyên. Sáu target sửa có file flatten mới, tên file chứa đúng địa chỉ source; raw source thêm trong `restored_sources/`.

```sh
python3 _tools/clean_notion_marked.py --check
python3 _tools/verify_excluded_external.py --check
python3 -m unittest discover -s tests -v
python3 _tools/check_notion_compile.py -j 3
```
