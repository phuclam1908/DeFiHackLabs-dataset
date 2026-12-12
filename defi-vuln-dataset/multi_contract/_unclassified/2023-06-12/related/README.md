# Contract lien quan — CHUA CO trong dataset

Vu nay can them contract khac moi chung minh duoc lo hong, nhung source cua chung
chua duoc thu thap. Thu muc nay co chu dinh de trong.

- Vu: `case_e23b9cd3bfbb0a51715202f2`
- Ngay: 2023-06-12
- Contract target da co: 2 (0x46bea99d977f269399fb3a4637077bb35f075516, 0x9f72dc67cec672bb99e3d02cbea0a21536a2b657)

## Can bo sung

- `eth_0x46bea99d977f269399fb3a4637077bb35f075516.sol`
  - Curve read-only reentrancy và PriceOracle ngoài LendingPool.
  - trang thai: requires_component_and_call_edge_review
- `eth_0x9f72dc67cec672bb99e3d02cbea0a21536a2b657.sol`
  - Curve read-only reentrancy và PriceOracle ngoài LendingPool.
  - trang thai: requires_component_and_call_edge_review

> Thu muc con dat ten theo **dia chi contract**, khong theo ten du an,
> de path khong tiet lo dau hieu nhan dang.
