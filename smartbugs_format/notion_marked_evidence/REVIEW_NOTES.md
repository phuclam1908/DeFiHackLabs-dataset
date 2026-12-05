# Ghi chú kiểm tra 20 mẫu chưa chấp nhận

Đây là ghi chú đối chiếu, không phải nhãn vulnerability mới. `excluded.json` giữ toàn bộ annotation, link và kết quả match. Các trường hợp snippet có lỗi chép vẫn bị tách; không tự sửa câu chữ để ép match. Tên, ngày và category gốc được giữ để truy nguyên; ngày trong CSV đã đối chiếu với collection Notion, không xác minh độc lập ngày sự kiện.

| Mẫu | Bằng chứng/điểm chưa khớp |
|---|---|
| GYM `0x0288…` | Notion chép `external external`; source thật là `external`. Đây có thể là lỗi chép, nhưng chưa dùng nó để gán dòng. |
| GYM `0xb131…` | Notion đặt link dưới “Bug fixed”; source có modifier `onlyBank`. Không giữ làm mẫu vulnerable. |
| Templedao | Snippet có `external {.`; source là `external {`. Không tự bỏ dấu chấm rồi coi là match chính xác. |
| MBC | Snippet có `public {.`; source là `public {`. Cùng giới hạn lỗi chép như Templedao. |
| SafeMoon | Notion dẫn implementation `0xeb11a0…`; source được lưu là `0xa35aae…`. Hàm `burn(address,uint256)` trong snippet khác hàm `burn(uint256)` có guard trong source đã lưu. |
| LegendaryMoneyMonNft | Snippet dùng `ecrecover(hash,…)`; source dùng `_ethSignedMessageHash` và có signature khác. Không tự đổi tên biến để map. |
| BYToken | Code trên Notion là khai báo interface và chuỗi gọi `PAIR.sync()`/`BY.triggerAutoBurn()`. Mũi tên mô tả giá không phải dấu chỉ dòng lỗi trong thân source. |
| BabyDogeCoin02 | Notion chép nguyên comment `// <- this breaks the ETH -> HATE swap when swap+liquify is triggered` có sẵn tại `front_running/bsc@0xc748673057861a797275CD8A068AbB95A902e8de/CoinToken.sol:1060` (flatten 1061). Trang đã lưu không có annotation thật; comment gốc không chứng minh dòng này được Notion đánh dấu. Bỏ nhánh regex `this breaks`; bản source và snapshot gốc được giữ nguyên. |
| Uranium | Target trong Etherscan là `UraniumFactory`; các phép tính được đánh dấu thuộc `UraniumPair`, là contract khác trong cùng bundle. |
| PancakeBunny | Target là `BunnyMinterV2`; dòng được đánh dấu nằm trong `PriceCalculatorBSC`, không thuộc target hay base contract của nó. |
| RL Token | Target là `RLToken`; các hàm đánh dấu thuộc `LpIncentive`. Notion có link địa chỉ incentive riêng `0x335ddc…`. |
| DYNA | Snippet viết `StakeDetail.principal`, source viết `stakeDetail.principal`. Trong source còn có hai phép gán tương tự ở nhánh khác nhau; không tự đổi case/chọn một nhánh. |
| HundredFinance (Optimism) | Snippet dùng `Exp(vars.exchangeRateMantissa)`; source dùng `Exp({mantissa: vars.exchangeRateMantissa})`. Link Notion `#F8#L123` không được coi là bằng chứng để chọn dòng khác trong source. |
| Swapos V2 | Thông báo revert trong snippet là `UniswapV2: K`; source là `SwaposV2: K`. Không tự thay string literal. |
| Rari Capital | Target là `Comptroller`; hàm `borrowFresh` có dòng được đánh dấu thuộc `CToken`, không nằm trong target/base của nó. |
| GoodDollar | Code được lưu lấy từ implementation `0xaacbaa…`; chưa có link source Notion ràng buộc implementation này, signature trong snippet cũng chưa khớp. |
| PredyFinance | Các dòng được đánh dấu khớp code trong library `Trade`/`TradeLogic`; chưa có bằng chứng đặt các nhãn đó lên binary của địa chỉ `PredyPool`. Không chọn một library hay bỏ marker khác để giữ mẫu. |
| Dexible | Notion chép `rr.router.call.(routerData)`; source là `rr.router.call(rr.routerData)`. Không tự sửa cú pháp/tên biến; PoC còn sử dụng địa chỉ `0xDE62…`, khác target source đang lưu. |
| Rico | Dòng `code.call(data)` khớp source facet đã lưu, nhưng link Notion trỏ diamond `0x598c…`; chưa ràng buộc được facet `0xc6d7…` với source của vụ hack bằng các snapshot hiện có. |
| MixedSwapRouter | Dấu chỉ vào `data.` là mơ hồ vì có nhiều occurrence trong cùng hàm; hai marker khác map được nhưng toàn bộ annotation của mẫu chưa được giải quyết. |

Muốn đưa lại mẫu vào tập chính cần thêm bằng chứng nguồn hoặc xác nhận mapping có thể review. Không đổi địa chỉ target, category, source `.sol` hoặc diễn giải marker trong lần clean này. Các mẫu không có dòng chính xác không bị thay bằng dòng khai báo hàm.
