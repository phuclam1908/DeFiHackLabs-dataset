# Contract lien quan — CHUA CO trong dataset

Vu nay can them contract khac moi chung minh duoc lo hong, nhung source cua chung
chua duoc thu thap. Thu muc nay co chu dinh de trong.

- Vu: `case_dc48acff4689bd35b64e875f`
- Ngay: 2022-07-10
- Contract target da co: 2 (0x4e21f48add00e579b774cdad1656c6625c280381, 0x50c7a557d408a5f5a7fdbe1091831728ae7eba45)

## Can bo sung

- `eth_0x4e21f48add00e579b774cdad1656c6625c280381.sol`
  - Pool gọi nToken.burn; NFT callback reenter borrow/liquidation của Pool.
  - trang thai: requires_component_and_call_edge_review
- `eth_0x50c7a557d408a5f5a7fdbe1091831728ae7eba45.sol`
  - Pool gọi nToken.burn; NFT callback reenter borrow/liquidation của Pool.
  - trang thai: requires_component_and_call_edge_review

> Thu muc con dat ten theo **dia chi contract**, khong theo ten du an,
> de path khong tiet lo dau hieu nhan dang.
