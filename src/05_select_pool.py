"""Chọn K ảnh pool cho baseline & proposed, khoá danh sách bằng SHA-256. Không đọc data/hidden."""
import csv
import datetime as dt
import random
from common import WORK, EXTRA, load_cfg, read_json, write_json, sha256_file, sid
from scoring import Ctx, available_variants, score_variant, rank_ids


def main():
    cfg = load_cfg()
    ctx = Ctx(cfg)
    locked = read_json(WORK / "locked_method.json")
    pool_ids = sorted(r["id"] for r in read_json(WORK / "pool_unlabeled.json"))
    K = cfg["k"]
    assert len(pool_ids) >= K

    def random_pick(seed):
        return random.Random(seed).sample(pool_ids, K)

    base = random_pick(cfg["seed"])
    sc = score_variant(locked["variant"], pool_ids, ctx, locked["lowsmall_params"], locked["seed_ids"])
    prop = rank_ids(sc)[:K]

    with open(EXTRA / "selection_locked.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["method", "rank", "sample_id", "score"])
        for r, i in enumerate(base, 1):
            w.writerow(["baseline", r, sid(i), ""])
        for r, i in enumerate(prop, 1):
            w.writerow(["proposed", r, sid(i), f"{sc[i]:.6f}"])

    # Danh sách phụ cho bonus: baseline nhiều seed + ablation các biến thể
    with open(EXTRA / "ablation_locked.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["list_name", "rank", "sample_id"])
        for s in cfg["baseline_extra_seeds"]:
            for r, i in enumerate(random_pick(s), 1):
                w.writerow([f"baseline_seed{s}", r, sid(i)])
        for name in available_variants(ctx, len(locked["seed_ids"])):
            s2 = score_variant(name, pool_ids, ctx, locked["lowsmall_params"], locked["seed_ids"])
            for r, i in enumerate(rank_ids(s2)[:K], 1):
                w.writerow([f"ablation_{name}", r, sid(i)])

    write_json(EXTRA / "selection_lock.json", {
        "selection_locked.csv": sha256_file(EXTRA / "selection_locked.csv"),
        "ablation_locked.csv": sha256_file(EXTRA / "ablation_locked.csv"),
        "proposed_variant": locked["variant"],
        "locked_at_utc": dt.datetime.utcnow().isoformat() + "Z",
        "note": "Danh sách được khoá TRƯỚC khi mở nhãn pool (data/hidden/pool_gt.json).",
    })
    print("Locked baseline & proposed lists. K =", K)


if __name__ == "__main__":
    main()
