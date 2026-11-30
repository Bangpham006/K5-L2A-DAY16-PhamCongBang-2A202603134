"""Kiểm hash khoá → mở nhãn pool → điền verified → tính chỉ số."""
import csv
import json
import statistics
import pandas as pd
from scipy.stats import hypergeom
from common import WORK, HIDDEN, EXTRA, EVID, load_cfg, read_json, write_json, sha256_file, analyze_image, sid, b2s

REF = "evidence/extra/verification_details.csv"


def main():
    cfg = load_cfg()
    lock = read_json(EXTRA / "selection_lock.json")
    for fn in ("selection_locked.csv", "ablation_locked.csv"):
        assert sha256_file(EXTRA / fn) == lock[fn], f"{fn} đã bị sửa sau khi khoá!"

    pool_gt = read_json(HIDDEN / "pool_gt.json")  # chỉ mở ở đây
    dets = read_json(WORK / "detections.json")["detections"]
    pool_ids = sorted(int(k) for k in pool_gt)
    ana = {sid(i): analyze_image(pool_gt[str(i)], dets[str(i)], cfg) for i in pool_ids}
    lab = {k: v["has_target_failure"] for k, v in ana.items()}

    sel = pd.read_csv(EXTRA / "selection_locked.csv")
    abl = pd.read_csv(EXTRA / "ablation_locked.csv")
    K = cfg["k"]

    # evidence/selected.csv – đúng header mẫu
    with open(EVID / "selected.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["method", "rank", "sample_id", "verified", "reference"])
        for m in ("baseline", "proposed"):
            for _, r in sel[sel.method == m].sort_values("rank").iterrows():
                w.writerow([m, int(r["rank"]), r.sample_id, b2s(lab[r.sample_id]), REF])

    base_set = set(sel[sel.method == "baseline"].sample_id)
    prop_set = set(sel[sel.method == "proposed"].sample_id)
    with open(EXTRA / "verification_details.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["sample_id", "n_person_gt", "n_small_gt", "n_small_missed", "has_target_failure", "in_baseline", "in_proposed"])
        for s, a in ana.items():
            w.writerow([s, a["n_person_gt"], a["n_small_gt"], a["n_small_missed"], b2s(a["has_target_failure"]),
                        b2s(s in base_set), b2s(s in prop_set)])

    def hits(ids):
        return int(sum(lab[s] for s in ids))

    N, M = len(pool_ids), int(sum(lab.values()))
    hb = hits(sel[sel.method == "baseline"].sample_id)
    hp = hits(sel[sel.method == "proposed"].sample_id)
    rb, rp = hb / K, hp / K
    p_value = float(hypergeom.sf(hp - 1, N, M, K))  # P(random K ảnh có >= hp ảnh lỗi)

    multi = {cfg["seed"]: hb}
    for s in cfg["baseline_extra_seeds"]:
        multi[s] = hits(abl[abl.list_name == f"baseline_seed{s}"].sample_id)
    rates = [v / K for v in multi.values()]
    ablation = {}
    for name in sorted(n for n in abl.list_name.unique() if n.startswith("ablation_")):
        h = hits(abl[abl.list_name == name].sample_id)
        ablation[name.replace("ablation_", "")] = {"hits": h, "k": K, "rate": round(h / K, 4)}

    res = {
        "k": K, "pool_size": N,
        "pool_prevalence": {"num": M, "den": N, "rate": round(M / N, 4)},
        "baseline": {"hits": hb, "k": K, "rate": round(rb, 4)},
        "proposed": {"hits": hp, "k": K, "rate": round(rp, 4), "variant": lock["proposed_variant"]},
        "diff_pp": round((rp - rb) * 100, 1),
        "ratio": round(rp / rb, 2) if hb > 0 else None,
        "hypergeom_p_value_proposed": round(p_value, 5),
        "overlap_baseline_proposed": len(base_set & prop_set),
        "baseline_multi_seed": {"seeds": list(multi), "hits": list(multi.values()),
                                "mean_rate": round(statistics.mean(rates), 4),
                                "std_rate": round(statistics.pstdev(rates), 4)},
        "ablation": ablation,
        "small_people_total_in_selected": {
            "baseline": int(sum(ana[s]["n_small_missed"] for s in base_set)),
            "proposed": int(sum(ana[s]["n_small_missed"] for s in prop_set)),
        },
    }
    write_json(EXTRA / "results.json", res)
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
