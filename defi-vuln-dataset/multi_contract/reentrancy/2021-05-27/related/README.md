# Contract lien quan — CHUA CO trong dataset

Vu nay can them contract khac moi chung minh duoc lo hong, nhung source cua chung
chua duoc thu thap. Thu muc nay co chu dinh de trong.

- Vu: `case_2f7664b38042cf217162d505`
- Ngay: 2021-05-27
- Contract target da co: 2 (0x7ac55ac530f2c29659573bde0700c6758d69e677, 0xbf6527834dbb89cdc97a79fcd62e6c08b19f8ec0)

## Can bo sung

- `bsc_0x7ac55ac530f2c29659573bde0700c6758d69e677.sol`
  - Platform callback cho phép đổi reserve của pool trước khi outer swap dùng amounts đã tính.
  - trang thai: requires_component_and_call_edge_review
- `bsc_0xbf6527834dbb89cdc97a79fcd62e6c08b19f8ec0.sol`
  - Platform callback cho phép đổi reserve của pool trước khi outer swap dùng amounts đã tính.
  - trang thai: requires_component_and_call_edge_review

> Thu muc con dat ten theo **dia chi contract**, khong theo ten du an,
> de path khong tiet lo dau hieu nhan dang.
