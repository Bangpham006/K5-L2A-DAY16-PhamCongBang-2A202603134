"""Chọn biến thể proposed trên dev rồi KHOÁ lại. Không đọc data/hidden."""
import csv
import datetime as dt
import itertools
from common import WORK, EXTRA, load_cfg, read_json, write_json, analyze_image, sid
from scoring import Ctx, VARIANTS, available_variants, score_variant, rank_ids


def hits_at_k(scores, labels, k):
    return sum(labels[i] for i in rank_ids(scores)[:k])


def main():
    cfg = load_cfg()
    ctx = Ctx(cfg)
    split = read_json(WORK / "split.json")
    dev_ids = sorted(int(k) for k, v in split.items() if v == "dev")
    dev_gt = read_json(WORK / "dev_gt.json")
    labels = {i: analyze_image(dev_gt[str(i)], ctx.dets[str(i)], cfg)["has_target_failure"] for i in dev_ids}
    seeds = [i for i in dev_ids if labels[i]]
    k = cfg["k_dev"]
    prevalence = sum(labels.values()) / len(dev_ids)
    print(f"dev: {sum(labels.values())}/{len(dev_ids)} ảnh có lỗi mục tiêu; random kỳ vọng hits@{k} = {prevalence*k:.2f}")

    # 1) Dò lưới tham số lowsmall trên dev
    grid = cfg["lowsmall_grid"]
    best_params, best_h, rows = None, -1, []
    for sl, am in itertools.product(grid["score_low"], grid["area_max"]):
        p = {"score_low": sl, "area_max": am}
        h = hits_at_k(score_variant("V1_lowsmall", dev_ids, ctx, p, seeds), labels, k)
        rows.append(["V1_lowsmall_grid", sl, am, h, k])
        if h > best_h:  # thứ tự lưới cố định → hoà giữ cấu hình đầu
            best_params, best_h = p, h

    # 2) Đánh giá 5 biến thể trên dev (clip_seed dùng leave-one-out)
    results = []
    for name in available_variants(ctx, len(seeds)):
        sc = score_variant(name, dev_ids, ctx, best_params, seeds, loo=True)
        h = hits_at_k(sc, labels, k)
        results.append((name, len(VARIANTS[name]), h))
        rows.append([name, best_params["score_low"], best_params["area_max"], h, k])

    order = list(VARIANTS)
    results.sort(key=lambda r: (-r[2], r[1], order.index(r[0])))
    chosen = results[0][0]

    with open(EXTRA / "dev_method_selection.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["variant", "score_low", "area_max", "dev_hits", "k_dev"])
        w.writerows(rows)

    write_json(WORK / "locked_method.json", {
        "variant": chosen,
        "lowsmall_params": best_params,
        "seed_ids": seeds,
        "seed_sample_ids": [sid(i) for i in seeds],
        "clip_available": ctx.clip_ok,
        "dev_hits": results[0][2], "k_dev": k,
        "dev_n": len(dev_ids), "dev_n_failure": sum(labels.values()),
        "dev_random_expected_hits": round(prevalence * k, 3),
        "locked_at_utc": dt.datetime.utcnow().isoformat() + "Z",
    })
    print("LOCKED proposed =", chosen, best_params, "dev hits", results[0][2], "/", k)


if __name__ == "__main__":
    main()
