# Contract lien quan — CHUA CO trong dataset

Vu nay can them contract khac moi chung minh duoc lo hong, nhung source cua chung
chua duoc thu thap. Thu muc nay co chu dinh de trong.

- Vu: `case_03dc331b1b3adfb9c16130a3`
- Ngay: 2025-07-09
- Contract target da co: 3 (0x09f77e8a13de9a35a7231028187e9fd5db8a2acb, 0x489ee077994b6658eafa855c308275ead8097c4a, 0x75e42e6f01baf1d6022bea862a28774a9f8a4a0c)

## Can bo sung

- `arb_0x09f77e8a13de9a35a7231028187e9fd5db8a2acb.sol`
  - OrderBook, PositionManager và Vault phối hợp; trạng thái short-price nằm ở Vault.
  - trang thai: requires_component_and_call_edge_review
- `arb_0x489ee077994b6658eafa855c308275ead8097c4a.sol`
  - OrderBook, PositionManager và Vault phối hợp; trạng thái short-price nằm ở Vault.
  - trang thai: requires_component_and_call_edge_review
- `arb_0x75e42e6f01baf1d6022bea862a28774a9f8a4a0c.sol`
  - OrderBook, PositionManager và Vault phối hợp; trạng thái short-price nằm ở Vault.
  - trang thai: requires_component_and_call_edge_review

> Thu muc con dat ten theo **dia chi contract**, khong theo ten du an,
> de path khong tiet lo dau hieu nhan dang.
