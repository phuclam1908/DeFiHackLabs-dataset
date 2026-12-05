#!/usr/bin/env python3
"""
Tier 2 cham theo HAM (function_range) thay vi theo dong, cho ground truth defi-dataset.

Ly do: nhan cua defi-dataset la dong khai bao `function X(` (khong phai dong lenh loi nhu SmartBugs),
nen tool/LLM chi ra dung dong loi ben trong ham van bi tinh truot khi cham ±1 dong.
O day moi nhan GT la 1 khoang [start, end] (khoa "function_range" trong vulnerabilities.json);
dong du doan p trung neu  start - k <= p <= end + k.

- Entry khong co function_range (vd. SmartBugs-curated goc) -> khoang [l, l] -> ket qua TRUNG KHOP evaluate.py.
- Dung lai loader / Tier 1 / chuan hoa loai loi cua evaluate.py (import truc tiep file do, khong sua no).
- Cac cot giu nguyen ten nhu evaluate.py, nhung don vi GT la ham:
    TLR@k  = ti le ham loi co >=1 dong du doan nam trong (dung sai k dong)
    TLP@k  = ti le dong du doan nam trong 1 ham loi bat ky (dung sai k)
    Coverage@n, FCLR = nhu evaluate.py, dung sai LINE_TOLERANCE, tinh tren ham
    N_func = so ham loi (don vi GT) trung binh / contract

Chay:
  python _tools/evaluate_function.py --gt smartbugs_format/vulnerabilities.json \
      --models phase1:"C:/.../output" phase2:"C:/.../output_phase2" --out-dir results_func [--run 1]
Ket qua: <out-dir>/tier2_function_localization.csv, tier2_function_localization_per_type.csv
(Tier 1 khong phu thuoc dong -> dung ket qua cua evaluate.py.)
"""
import argparse, importlib.util, json, os
from evaluation_identity import Catalog, load_model_results

DEFAULT_EVALUATE = r"C:\HK4\ĐACN+NCKH\smartbugs-curated\evaluate.py"


def load_evaluate(path):
    spec = importlib.util.spec_from_file_location("sb_evaluate", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def load_gt_ranges(ev, gt_file):
    """{stem: {"gt_types": set, "ranges_by_type": {type: set((s,e))}, "ranges_all": set((s,e))}}"""
    with open(gt_file, encoding="utf-8") as stream:
        data = json.load(stream)
    gt = {}
    for identity, entry in Catalog(data).entries.items():
        types, by_type, allr = set(), {}, set()
        for v in entry.get("vulnerabilities", []):
            t = ev.normalize_type(v.get("category", ""))
            if t in ("normal", "other", ""):
                continue
            types.add(t)
            fr = v.get("function_range")
            rs = {(int(fr[0]), int(fr[1]))} if fr else {(int(l), int(l)) for l in v.get("lines") or []}
            by_type.setdefault(t, set()).update(rs)
            allr |= rs
        gt[identity] = {"gt_types": types, "ranges_by_type": by_type, "ranges_all": allr}
    return gt


def inside(p, r, k):
    return r[0] - k <= p <= r[1] + k


def recall(pred, ranges, k):
    return sum(1 for r in ranges if any(inside(p, r, k) for p in pred)) / len(ranges) if ranges else 0.0


def precision(pred, ranges, k):
    return sum(1 for p in pred if any(inside(p, r, k) for r in ranges)) / len(pred) if pred else 0.0


def fclr(pred, ranges, k):
    for i, p in enumerate(pred):
        if any(inside(p, r, k) for r in ranges):
            return 1.0 / (i + 1)
    return 0.0


def score(ev, pred_lines, ranges):
    tol = ev.LINE_TOLERANCE
    return {
        "tlr1": recall(pred_lines, ranges, 1), "tlr3": recall(pred_lines, ranges, 3),
        "tlp1": precision(pred_lines, ranges, 1), "tlp3": precision(pred_lines, ranges, 3),
        "cov1": recall(pred_lines[:1], ranges, tol), "cov3": recall(pred_lines[:3], ranges, tol),
        "cov5": recall(pred_lines[:5], ranges, tol),
        "fclr": fclr(pred_lines, ranges, tol), "apl": len(pred_lines), "nfunc": len(ranges),
    }


def summarise(ev, subset):
    row = ev._summarise_tier2(subset)
    row["N_func"] = f"{sum(s['nfunc'] for s in subset) / len(subset):.4f}" if subset else ""
    return row


EMPTY = {"pred_types": set(), "pred_lines_flat": []}


def tier2_rows(ev, name, results, gt):
    per = []
    for stem, g in gt.items():
        if not g["ranges_all"]:
            continue
        p = results.get(stem, EMPTY)
        s = score(ev, p["pred_lines_flat"], g["ranges_all"])
        s["correct_type"] = bool(g["gt_types"] & p["pred_types"])
        per.append(s)
    rows = []
    for scen, sub in (("global", per), ("conditional", [s for s in per if s["correct_type"]])):
        rows.append({"model": name, "scenario": scen, **summarise(ev, sub)})
    return rows


def tier2_type_rows(ev, name, results, gt):
    rows = []
    for vt in ev.ALL_VULN_TYPES:
        per = []
        for stem, g in gt.items():
            rs = g["ranges_by_type"].get(vt)
            if vt not in g["gt_types"] or not rs:
                continue
            p = results.get(stem, EMPTY)
            s = score(ev, p["pred_lines_flat"], rs)
            s["correct_type"] = vt in p["pred_types"]
            per.append(s)
        for scen, sub in (("global", per), ("conditional", [s for s in per if s["correct_type"]])):
            rows.append({"model": name, "vuln_type": vt, "scenario": scen, **summarise(ev, sub)})
    return rows


def main():
    ap = argparse.ArgumentParser(description="Tier 2 cham theo function_range")
    ap.add_argument("--gt", required=True)
    ap.add_argument("--models", nargs="+", metavar="NAME:DIR")
    ap.add_argument("--run", type=int, default=None)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--evaluate-py", default=DEFAULT_EVALUATE, help="duong dan evaluate.py de dung lai loader")
    a = ap.parse_args()

    ev = load_evaluate(a.evaluate_py)
    models = dict(s.split(":", 1) for s in a.models) if a.models else ev.DEFAULT_MODELS
    gt = load_gt_ranges(ev, a.gt)
    with open(a.gt, encoding="utf-8") as stream:
        catalog = Catalog(json.load(stream))
    has_fr = sum(1 for g in gt.values() for r in g["ranges_all"] if r[0] != r[1])
    print(f"GT: {len(gt)} contract, {has_fr} nhan co function_range")

    t2, t2t = [], []
    for name, d in models.items():
        if not os.path.isdir(d):
            print(f"[WARN] khong thay thu muc '{name}': {d}")
            continue
        res = load_model_results(ev.load_model_results, d, catalog, run=a.run)
        print(f"\n── {name}: {len(res)} contract co du doan, "
              f"{len(set(res) & set(gt))}/{len(gt)} trung ten voi GT")
        r1, r2 = tier2_rows(ev, name, res, gt), tier2_type_rows(ev, name, res, gt)
        t2 += r1
        t2t += r2
        ev._print_tier2(r1, name)
        ev._print_tier2_type(r2, name)

    if not t2:
        print("Khong co model nao duoc cham.")
        return
    ev.save_csv(t2, ev.TIER2_FIELDS + ["N_func"], os.path.join(a.out_dir, "tier2_function_localization.csv"))
    ev.save_csv(t2t, ev.TIER2_TYPE_FIELDS + ["N_func"], os.path.join(a.out_dir, "tier2_function_localization_per_type.csv"))


if __name__ == "__main__":
    main()
