# Nhãn — tách theo mức xác minh

Số đầu tên file là mã bộ nhãn. Các bộ có thể giao nhau và phục vụ mục đích khác nhau.

| File | Mẫu | Mức | Dùng được không |
|---|---:|---|---|
| `00_confirmed_formal.json` | **0** | Đã xác nhận chính thức | — rỗng đúng thiết kế |
| `01_verified_static.json` | **114** | Nhãn đã đối chiếu source | **Có**, ghi rõ là đề xuất |
| `02_locked_baseline.json` | 33 | Rà tay + khóa hash | Đối chiếu lịch sử |
| `03_unverified.json` | 101 | Nhãn chưa kiểm chứng | **Không** dùng làm ground truth |
| `04_insufficient_evidence.json` | 151 | Chưa đủ bằng chứng | **Không** |
| `05_eval_statement_smartbugs.json` | **110 / 215 dòng** | như 01, cấp câu lệnh | So sánh thử nghiệm |

Các bộ **giao nhau**, không cộng lại được. `01` và `02` giao **28 mẫu** và có **27 mẫu** trong cả ba bộ `01`, `02`, `05`.
Giữ nguyên cả 33 ID baseline, trong đó có 5 ID multi-contract.

## Vì sao `00_confirmed_formal.json` rỗng

Theo `dataset_v2/policy.json`, một nhãn chỉ được coi là đã xác nhận khi đạt **đủ
7 điều kiện**:

```
source_verified                      preconditions_verified
historical_target_binding_verified   category_verified
location_verified                    independent_review_completed
root_cause_supported
```

Hiện còn thiếu 3 điều kiện trên toàn bộ dữ liệu: `independent_review_completed`
(cần một người review khác), `preconditions_verified` (điều kiện còn ở dạng có
điều kiện), và `historical_target_binding_verified` (96/114 mẫu chỉ có binding
dạng literal, yếu hơn so khớp runtime).

Chuẩn này **không** đòi replay exploit (`require_exploit_replay: false`).

## 114 mẫu ở mức 1 đã qua những gì

Sáu điều kiện của profile `manual-static-evidence-v1-round2`:
có Notion chỉ rõ hàm/câu lệnh · PoC giải được · source hash + compile pass ·
đối chiếu quan hệ source/PoC · cơ chế, guard, loại lỗi, vị trí và điều kiện đều
được source hỗ trợ · root cục bộ hoặc đã đóng gói component.

Hai lượt rà ở hai thời điểm đều ra **cùng 114 mẫu**, 0 thay đổi phán quyết.
Nhưng **cùng một người rà cả hai lượt**, nên đây không phải xác nhận độc lập.

## Các trường tùy theo bộ nhãn

`sample_id` · `path` (trỏ file trong `labeled/`) · `project` · `chain` ·
`address` · `incident_date` · `category` · `logic_scope` · `source_sha256` ·
`compiler` · `vulnerabilities[{lines, category}]` (cấp câu lệnh) ·
`function_locations` (cấp hàm) · `blocker` (ở bộ 04, ghi còn thiếu gì)

Số dòng là **1-based theo file trong `labeled/`**, không phải file trong `source/`.

## Đối chiếu bộ 05

Dùng [bảng nguồn từng vị trí](../metadata/provenance.csv) theo `sample_id` và
`ordinal`. Có 44 vị trí được ghi nhận là mapping code Notion, 171 do reviewer
đề xuất. Tám vị trí chỉ ghi ngữ cảnh. Chín ID cần phân xử category.
Dùng `path` cấp bản ghi của catalog khi đường dẫn lồng trong nhãn thuộc repo gốc.
Đọc thêm [quy trình duyệt](../metadata/README.md).

## Các mẫu cần lưu ý khi chấm

- **Poolz** — nhãn ở dòng 1158 là call site, root thật ở 1194. Lệch 36 dòng.
- **Burner 1347** và **Sonne Finance 1247** — nhãn nằm trên dòng tiếp của câu
  lệnh nhiều dòng (dòng bắt đầu là 1346 và 1246).
- **LegendaryMoneyMonNft** chỉ đúng khi admin = 0; **LuckeyTiger** và **Burner**
  dùng fixture tổng hợp, không phải flashloan thật.
