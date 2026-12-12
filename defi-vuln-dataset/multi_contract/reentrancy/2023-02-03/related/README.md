# Contract lien quan — CHUA CO trong dataset

Vu nay can them contract khac moi chung minh duoc lo hong, nhung source cua chung
chua duoc thu thap. Thu muc nay co chu dinh de trong.

- Vu: `case_50be2101a2d1446b38e1c8d5`
- Ngay: 2023-02-03
- Contract target da co: 1 (0x420a50a62b17c18b36c64478784536ba980feac8)

## Can bo sung

- `eth_0x420a50a62b17c18b36c64478784536ba980feac8.sol`
  - Exchange gọi module swap; callback reenter depositAsset của Exchange.
  - trang thai: requires_component_and_call_edge_review

> Thu muc con dat ten theo **dia chi contract**, khong theo ten du an,
> de path khong tiet lo dau hieu nhan dang.
