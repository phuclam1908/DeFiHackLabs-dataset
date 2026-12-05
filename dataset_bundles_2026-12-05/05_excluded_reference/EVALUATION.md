# Chấm điểm theo chain/address

`name` và file `.sol` giữ tên gốc. Nhiều contract có cùng `token.sol`,
`BPool.sol`, `Vault.sol`... Một evaluator gán `gt[stem(name)]` sẽ mất mẫu.
Không chạy trực tiếp evaluator dùng name/stem với các GT này.

Các lệnh dưới đây chạy từ repository root. Khi đang ở trong một bundle độc lập,
bỏ tiền tố `_tools/` ở tên script và dùng tên GT của bundle, ví dụ `--gt final.json`.

Chấm Tier 2 theo function range bằng loader đã sửa:

```sh
python3 _tools/evaluate_function.py \
  --evaluate-py /path/to/smartbugs-curated/evaluate.py \
  --gt dataset_bundles_2026-12-05/01_verified/final.json \
  --models model:/path/to/results --out-dir results
```

Giữ metric/CLI của evaluator SmartBugs bên ngoài, thay loader bằng adapter:

```sh
python3 _tools/evaluate_identity_safe.py \
  --evaluate-py /path/to/smartbugs-curated/evaluate.py \
  --gt dataset_bundles_2026-12-05/01_verified/final.json \
  --models model:/path/to/results --out-dir results
```

Các cờ ngoài `--evaluate-py` và `--gt` được chuyển nguyên cho CLI gốc. Adapter
yêu cầu evaluator có `main()`, `normalize_stem()` giữ nguyên ID `chain_0xaddress`,
và `load_model_results(directory, run=...)` trả dictionary. `evaluate.py` bên
ngoài không có trong workspace nên regression được kiểm tra với evaluator giả
có đúng giao diện và lỗi ghi đè basename. Khi dùng một phiên bản khác cần kiểm
tra giao diện của nó. Adapter không sửa evaluator bên ngoài.

Mỗi file kết quả chứa một contract. Nhận diện bằng một trong các cách:

- Đường dẫn kết quả như `bsc/0x.../token.json` hoặc `bsc_0x....json`.
- Metadata JSON có `input_path`/`contract_path` trỏ vào source có chain/address,
  hoặc cặp `chain`, `address` (địa chỉ target, không phải implementation).
- File `evaluation_manifest.json` trong thư mục kết quả, ánh xạ file sang GT path:

```json
{
  "results": {
    "run1/first.json": "contracts/reentrancy/bsc/0x1111111111111111111111111111111111111111/token.sol",
    "run1/second.json": "contracts/reentrancy/bsc/0x2222222222222222222222222222222222222222/token.sol"
  }
}
```

Khi có manifest, chỉ các file được liệt kê mới được nạp. Không có manifest,
adapter quét các file JSON. Nó gọi decoder của evaluator trên từng file riêng,
giữ đường dẫn tương đối để bộ lọc run hoạt động. Hai file được chọn cho cùng ID,
basename mơ hồ, metadata mâu thuẫn hoặc file nhiều contract đều gây lỗi rõ ràng.
Nếu chỉ có basename mơ hồ và đã mất thông tin địa chỉ, cần khôi phục mapping hoặc
chạy lại dự đoán; không thể suy ra mapping an toàn.

GT tạm cho evaluator bên ngoài chỉ đổi `name` thành ID duy nhất trong thư mục
tạm; path vẫn trỏ source thật. GT công bố, tên file source và kết quả model
không bị sửa. Khóa của `evaluate_function.py` luôn là chain/address; source hash,
nhãn và metric không thay đổi.
