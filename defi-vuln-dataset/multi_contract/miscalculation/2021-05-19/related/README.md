# Contract lien quan — CHUA CO trong dataset

Vu nay can them contract khac moi chung minh duoc lo hong, nhung source cua chung
chua duoc thu thap. Thu muc nay co chu dinh de trong.

- Vu: `case_eefaf51269f044f8b3775dd1`
- Ngay: 2021-05-19
- Contract target da co: 2 (0x81ef2bc1e02fee5414e46accc6ae14d833eebba0, 0xed1443def66e4e8901377467d449499eaba1559a)

## Can bo sung

- `bsc_0x81ef2bc1e02fee5414e46accc6ae14d833eebba0.sol`
  - Vault/Minter dùng PriceCalculator và reserve LP; cần ngữ cảnh định giá nhiều component.
  - trang thai: requires_component_and_call_edge_review
- `bsc_0xed1443def66e4e8901377467d449499eaba1559a.sol`
  - Vault/Minter dùng PriceCalculator và reserve LP; cần ngữ cảnh định giá nhiều component.
  - trang thai: requires_component_and_call_edge_review

> Thu muc con dat ten theo **dia chi contract**, khong theo ten du an,
> de path khong tiet lo dau hieu nhan dang.
