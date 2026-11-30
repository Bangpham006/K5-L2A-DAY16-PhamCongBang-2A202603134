"""Chia dev/pool, loại ảnh pool gần trùng dev (pHash), tách nhãn pool vào hidden/."""
import csv
import random
import imagehash
from PIL import Image
from common import IMG_DIR, WORK, HIDDEN, EXTRA, load_cfg, read_json, write_json, sid


def main():
    cfg = load_cfg()
    recs = read_json(WORK / "sampled_images.json")
    lic = read_json(WORK / "licenses.json")
    gt_all = read_json(HIDDEN / "gt_all.json")

    role, reason = {}, {}
    usable = []
    for r in recs:
        if not r["downloaded"]:
            role[r["id"]], reason[r["id"]] = "excluded", "download_failed"
        elif str(r["license_id"]) not in lic:
            role[r["id"]], reason[r["id"]] = "excluded", "unknown_license"
        else:
            usable.append(r["id"])

    usable = sorted(usable)
    rng = random.Random(cfg["seed"])
    rng.shuffle(usable)
    dev = sorted(usable[: cfg["n_dev"]])
    pool = sorted(usable[cfg["n_dev"]:])

    fname = {r["id"]: r["file_name"] for r in recs}
    ph = {i: imagehash.phash(Image.open(IMG_DIR / fname[i]).convert("RGB")) for i in dev + pool}

    rows = []
    pool_final = []
    for p in pool:
        dmin, dbest = min(((ph[p] - ph[d]), d) for d in dev)
        if dmin <= cfg["phash_max_hamming"]:
            role[p], reason[p] = "excluded", f"near_duplicate_of_dev:{sid(dbest)}"
            rows.append([sid(p), sid(dbest), dmin])
        else:
            pool_final.append(p)
    for d in dev:
        role[d] = "dev"
    for p in pool_final:
        role[p] = "pool"

    with open(EXTRA / "near_duplicates_dev_pool.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["pool_sample_id", "dev_sample_id", "phash_hamming"])
        w.writerows(rows)

    write_json(WORK / "split.json", {str(k): v for k, v in role.items()})
    write_json(WORK / "split_reason.json", {str(k): v for k, v in reason.items()})
    write_json(WORK / "phash.json", {str(k): str(v) for k, v in ph.items()})
    write_json(WORK / "dev_gt.json", {str(i): gt_all[str(i)] for i in dev})          # dev: được đọc
    write_json(HIDDEN / "pool_gt.json", {str(i): gt_all[str(i)] for i in pool_final})  # pool: ẩn
    write_json(WORK / "pool_unlabeled.json", [{"id": i, "file_name": fname[i]} for i in pool_final])
    print(f"dev={len(dev)} pool={len(pool_final)} excluded={sum(1 for v in role.values() if v=='excluded')}")


if __name__ == "__main__":
    main()
