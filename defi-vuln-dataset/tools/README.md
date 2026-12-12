# Công cụ cho bản nháp 0.1.0

## Dựng và kiểm tra bản xem trước

Chạy tại gốc repo với Python 3.10+ sau khi cài `tools/requirements-release.txt`.

```sh
python3 -B -m unittest discover -s tests
python3 -B tools/package_preview.py --write
python3 -B tools/package_preview.py --check
cd dist
sha256sum -c defi-incident-preview-0.1.0-draft.zip.sha256
unzip -q defi-incident-preview-0.1.0-draft.zip -d unpacked
cd unpacked
sha256sum -c SHA256SUMS
```

Dùng thư mục giải nén trống. Lệnh đóng gói kiểm tra lại catalog, biên nhận,
metadata, split và HTML. Lệnh này không biên dịch lại Solidity. Xem
[hướng dẫn build từ mã nguồn](../metadata/README.md#khôi-phục-và-biên-dịch)
khi cần chạy solc. File ZIP được dựng với thứ tự và timestamp cố định.
Hai lần chạy trên cùng đầu vào phải có cùng SHA-256. Hash phát hiện sai
khác khi so với bản đã tin cậy, không xác thực danh tính người xuất bản.

Gói chỉ nhận năm file đã ghi hash trong [preview-files.sha256](../preview-files.sha256)
và bảng hash nội bộ. Khi thay đổi tài liệu hay số liệu, xem lại từng nội dung
bằng `tools.package_preview.payload()`, kiểm tra phạm vi chia sẻ rồi cập nhật
hash tương ứng trong bảng bằng `checksums(payload())` của cùng module.
Không dùng gói này để phân phối từng mẫu.

[Workflow](../.github/workflows/validate.yml) kiểm tra Python 3.10 và 3.12
trên GitHub khi có remote và workflow được chạy. Không có bước upload hoặc
publish. Thư mục `dist/` được bỏ qua trong Git.

## Công cụ kế thừa

| | Chạy được? | Việc |
|---|---|---|
| `compile_check.py` | **Có** | Compile lại mọi file trong `labeled/` bằng đúng phiên bản solc Etherscan ghi |
| `build/` | Không | 6 script đã dựng ra cây này; giữ lại để ghi nhận cách tạo |

## compile_check.py

```bash
# cần: pip install --user solc-select
solc-select install 0.8.5 0.8.21 ...        # các bản mà dataset dùng
python3 tools/compile_check.py -j 2 --out dist/current.csv
```

Đọc `csv/index_all.csv` và `compiler.json` của từng mẫu, chọn đúng binary trong
`~/.solc-select/artifacts/`, rồi gọi:

```
solc-<ver> [--optimize --optimize-runs N] [--evm-version X] --bin <file>
```

Optimizer, số `runs` và `EVMVersion` lấy từ `compiler.json` (tức từ setting
Etherscan lúc verify), không phải mặc định. Nếu solc quá cũ không hiểu
`--evm-version` được yêu cầu, script bỏ cờ đó rồi thử lại và ghi `dropped_evm=1`.

Kết quả ra `csv/compile_report.csv`, có cột `saved_receipt` để đối chiếu với
receipt cũ trong dataset nguồn.

**Tham số:** `-j` số tiến trình song song (mặc định 2, máy ít RAM nên giữ thấp) ·
`--only <chuỗi>` chỉ chạy mẫu có `sample_id` chứa chuỗi đó · `--out` đổi nơi ghi.

## Lưu ý

Script compile file trong `labeled/` — **bản đã flatten** mà nhãn trỏ tới. Thư mục
`source/` là source gốc nhiều file, cần remapping import nên không compile trực
tiếp bằng script này.
