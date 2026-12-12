# Clean bộ Notion marked

## Trạng thái và việc còn mở — 2026-12-05

Đã rà soát lại snapshot: bộ Notion **69 contract / 91 vị trí**, PoC bổ sung **2 contract / 2 vị trí**, bộ gộp **71 contract / 93 vị trí**. Kiểm tra toàn vẹn/tái lập đạt; **45/45 test, compile 71/71**, replay offline 20/20 hồ sơ và đối chiếu runtime UraniumPair đạt. Kết quả kiểm tra nguồn gồm 71 trang Notion, 71 PoC, 77 config Etherscan. Chưa replay exploit hoặc phân loại lại category.

| Ưu tiên | Việc cần xử lý | Trạng thái hiện tại |
|---|---|---|
| P1 | Review category của cả 6 mẫu `unchecked_low_level_calls` | Auctus, Dexible, Rico, Dough Finance có kiểm tra kết quả call tại vị trí gán nhãn; chưa sửa category |
| P2 | Chốt chính sách đánh giá vị trí lỗi | 24/91 vị trí Notion ở khai báo/tham số hàm, 67/91 trong thân hàm; bộ gộp là 25/93 và 68/93 |
| P2 | Sửa flatten hoặc loại Premia khỏi lượt đánh giá cần compile | Lỗi compile legacy đã tái hiện; ngoài bộ đã clean |
| Kiểm chứng bổ sung | Cài đúng 19 phiên bản compiler còn thiếu để compile 43 mẫu legacy | Lần này 222/223 mẫu đã thử đạt, Premia lỗi; tải compiler bị chặn do lỗi DNS |
| Phạm vi chưa hoàn tất | Replay exploit, review taxonomy đầy đủ và bổ sung độ phủ nếu được giao | Chưa thực hiện; bộ đã clean hiện có 7/9 category, thiếu `time_manipulation` và `short_addresses` |

Bằng chứng: [review](report/reverification_2026-12-05/review.json), [summary](report/reverification_2026-12-05/summary.json), [findings](report/reverification_2026-12-05/findings.csv), [vị trí nhãn](report/reverification_2026-12-05/notion_locations.csv). Report phản ánh snapshot đã kiểm tra trước lần cập nhật tài liệu này. Lần cập nhật trạng thái chỉ sửa tài liệu và đồng bộ hồ sơ; dữ liệu và pipeline giữ nguyên. Các phê duyệt #34/#35 phía dưới là lịch sử bàn giao ngày 2026-12-04.

## Phạm vi clean ban đầu — 2026-12-03

Phạm vi founder giao ngày 2026-12-03: kiểm tra 72 contract hiện có; chỉ sửa thông tin có bằng chứng, không tự gán nhãn hoặc mở rộng tập contract.

1. Tác giả — P0: lưu đầu vào gốc; xây công cụ offline tái lập mapping từ block Notion sang source Etherscan và file flatten; sửa `source`, `path`, `lines`; xuất bằng chứng và danh sách loại/chưa xác minh. Không suy dòng lỗi từ tên hàm, không coi bản đã sửa hoặc source của contract khác là vulnerable target.
2. Tác giả — P0: thêm kiểm thử cho annotation, contract scope, source/path/line integrity, export và khả năng tái lập; kiểm tra compile đúng tập được giữ; cập nhật tài liệu với giới hạn của snapshot và PoC chưa replay.
3. Reviewer B — P0: review độc lập code, toàn bộ báo cáo 72 mẫu, các trường hợp bị loại và các mẫu đổi dòng; chạy test và kiểm tra lại source trước khi approve công việc của tác giả.

Quy ước đầu ra:

- `smartbugs_format/vulnerabilities_notion_marked.json`: schema SmartBugs với đường dẫn tương đối tính từ nơi đặt JSON; chỉ gồm nhãn truy về được annotation thực.
- Metadata/provenance đi riêng: link Notion, PoC, địa chỉ source và proxy nếu có, block/line của snippet, dòng gốc/flatten, hash và lý do chưa xác minh.
- Không thay source `.sol` chỉ để ép khớp snippet; không crawl lại toàn bộ; không thay hai bộ GT khác thành nhãn câu lệnh.
- Đầu vào gốc được giữ, mẫu không đủ bằng chứng không bị xóa mất.

Task #31 được reviewer độc lập approve sau review độc lập vòng 2. Kết quả bàn giao: 52 contract/68 vị trí/54 nhóm category, giữ nguyên 72 mẫu đầu vào và tách 20 mẫu chưa đủ bằng chứng. Đã bỏ false positive BabyDogeCoin02 do comment gốc `this breaks`, thêm chặn annotation trùng comment source và regression test, kể cả khi dùng lại regex cũ.

Reviewer đã đối chiếu kết quả review của reviewer độc lập cho task #32: chạy lại 29/29 test và kiểm tra tái lập ở cả workspace/repository; compile độc lập 52/52 bằng compiler/flags đã lưu; kiểm tra hash compiler/source/GT/report, 77 cặp cache/config Etherscan và đồng bộ 16 file đầu ra/code/tài liệu. Không còn yêu cầu sửa trong phạm vi clean 72 mẫu này. Kết quả chỉ xác minh snapshot đã lưu; PoC chưa replay và category vẫn kế thừa từ đầu vào.


## Khôi phục theo chỉ đạo founder — 2026-12-04

Founder yêu cầu sửa toàn bộ sau khi xác minh 20 mẫu. Chỉ đạo này mở rộng phạm vi clean ban đầu: cho phép thêm source lịch sử và nhãn PoC bổ sung có nguồn riêng.

- **#34 — tác giả / reviewer A / P0 / reviewer A đã approve:** khôi phục 11 mẫu có bằng chứng; sửa đúng target/source/compiler cho SafeMoon, Uranium, PancakeBunny, RL Token, Rari Capital, GoodDollar; xuất bộ Notion 69 mẫu, PoC bổ sung 2 mẫu và bộ gộp 71 mẫu. GYM 0xb131… đã vá bị loại khỏi các bộ xuất mới. 52 mẫu strict và mọi source/legacy cũ giữ nguyên.
- **#35 — tác giả / reviewer B / P0 / reviewer B đã approve:** review độc lập code, 17 mapping sửa, 2 nhãn PoC, bytecode UraniumPair, tests/compile, hash và đồng bộ hai bản; chỉ reviewer A được duyệt #34.

Đầu ra có `restoration.json`, `RESTORATION.md`, source/compiler Sourcify đã khóa hash và raw source lịch sử tại `restored_sources/`. Xác minh cũ dùng `excluded_initial_20.json` để 58 phản hồi gốc vẫn replay được khi `excluded.json` chỉ còn 3 mẫu ngoài Notion. Compiler Rari Capital thay theo source lịch sử (0.5.17), optimizer runs=0 của SafeMoon/GoodDollar được giữ đúng. Chưa replay exploit PoC; category kế thừa từ đầu vào.

Kiểm tra trước bàn giao #34: 45/45 unit test và compile 71/71 ở cả root lẫn DeFiHackLabs-dataset; hai lệnh --check đạt; exact runtime UraniumPair đạt. Hồ sơ review được lưu nội bộ. Sau đó reviewer A đã inspect và approve #34.

Review cuối #35: Reviewer tự chạy lại 45/45 test, hai lệnh --check và compile độc lập 71/71 ở cả hai bản; hash GT/report/source/compiler và exact runtime UraniumPair khớp. Đối chiếu 5289 cặp file đồng bộ và 11054 file source/config/summary/legacy trong snapshot bảo toàn, không có sai lệch. 52 mẫu strict giữ nguyên; hai nhãn PoC tách riêng; bản GYM đã vá không có trong ba bộ xuất mới. Đã làm rõ trong tài liệu rằng hai bộ legacy vẫn giữ bản GYM cũ để đối chiếu. Hồ sơ reviewer duyệt #35 tại hồ sơ review nội bộ. Bàn giao 69 mẫu Notion và 2 mẫu PoC bổ sung; chưa replay exploit, category chưa phân loại lại.
