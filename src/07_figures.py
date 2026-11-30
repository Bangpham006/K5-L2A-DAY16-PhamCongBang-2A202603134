"""≥3 ảnh minh hoạ (chỉ ảnh share_allowed=yes) + biểu đồ cột kết quả."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from PIL import Image, ImageDraw
from common import IMG_DIR, WORK, HIDDEN, EXTRA, EVID, FIG, load_cfg, read_json, write_json, analyze_image, sid


def shareable(lic_name: str) -> bool:
    return "NoDerivs" not in lic_name  # ND: không chia sẻ bản phái sinh (ảnh vẽ box)


def draw(rec, gt, dets, cfg, lic, title, out):
    a = analyze_image(gt, dets, cfg)
    im = Image.open(IMG_DIR / rec["file_name"]).convert("RGB")
    d = ImageDraw.Draw(im)
    for b in a["small_matched_boxes"]:
        d.rectangle(b, outline=(0, 200, 0), width=2)              # xanh lá: người nhỏ được phát hiện
    for b in a["missed_boxes"]:
        d.rectangle(b, outline=(255, 0, 0), width=3)              # đỏ: người nhỏ bị bỏ sót
    for p in dets:
        x1, y1, x2, y2 = p["box"]
        if p["score"] >= cfg["conf_thr"]:
            d.rectangle(p["box"], outline=(0, 120, 255), width=2)  # xanh dương: dự đoán >= 0.30
        elif (x2 - x1) * (y2 - y1) < 4096 and p["score"] >= 0.05:
            d.rectangle(p["box"], outline=(255, 165, 0), width=1)  # cam: ứng viên nhỏ điểm thấp
    W, H = im.size
    canvas = Image.new("RGB", (W, H + 46), "white")
    canvas.paste(im, (0, 0))
    t = ImageDraw.Draw(canvas)
    t.text((6, H + 4), f"{title} | {sid(rec['id'])} | small GT={a['n_small_gt']} missed={a['n_small_missed']}", fill="black")
    t.text((6, H + 24), f"License: {lic['name']} | Source: {rec['flickr_url'] or rec['coco_url']}", fill="black")
    canvas.save(out)
    return a


def main():
    cfg = load_cfg()
    recs = {sid(r["id"]): r for r in read_json(WORK / "sampled_images.json")}
    lic = read_json(WORK / "licenses.json")
    pool_gt = read_json(HIDDEN / "pool_gt.json")  # chạy SAU 06, danh sách đã khoá
    dets = read_json(WORK / "detections.json")["detections"]
    sel = pd.read_csv(EVID / "selected.csv")

    def candidates(method, verified):
        rows = sel[(sel.method == method) & (sel.verified.astype(str).str.lower() == str(verified).lower())]
        return [s for s in rows.sort_values("rank").sample_id if shareable(lic[str(recs[s]["license_id"])]["name"])]

    plan = [("proposed", True, 2, "PROPOSED-HIT"), ("proposed", False, 1, "PROPOSED-MISS"),
            ("baseline", True, 1, "BASELINE-HIT"), ("baseline", False, 1, "BASELINE-MISS")]
    made, used = [], set()
    for m, v, n, tag in plan:
        for s in [c for c in candidates(m, v) if c not in used][:n]:
            r = recs[s]
            out = FIG / f"{tag}_{s}.png"
            draw(r, pool_gt[str(r["id"])], dets[str(r["id"])], cfg, lic[str(r["license_id"])], tag, out)
            made.append({"file": f"evidence/figures/{out.name}", "sample_id": s, "tag": tag,
                         "license": lic[str(r["license_id"])]["name"], "source": r["flickr_url"] or r["coco_url"]})
            used.add(s)
    write_json(EXTRA / "figures_index.json", made)
    print(f"{len(made)} figures")
    if len(made) < 3:
        print("CẢNH BÁO: <3 ảnh minh hoạ chia sẻ được – ghi rõ giới hạn trong README.")

    res = read_json(EXTRA / "results.json")
    names = ["baseline (random, seed 16)", f"proposed ({res['proposed']['variant']})"]
    vals = [res["baseline"]["rate"] * 100, res["proposed"]["rate"] * 100]
    fig, ax = plt.subplots(figsize=(6, 3.5))
    ax.bar(names, vals, color=["#9aa0a6", "#1a73e8"])
    for x, (v, h) in enumerate(zip(vals, [res["baseline"]["hits"], res["proposed"]["hits"]])):
        ax.text(x, v + 1, f"{h}/{res['k']} ({v:.0f}%)", ha="center")
    ax.axhline(res["pool_prevalence"]["rate"] * 100, ls="--", color="gray", lw=1, label="tỷ lệ lỗi toàn kho")
    ax.set_ylabel("% ảnh có người nhỏ bị bỏ sót"); ax.set_ylim(0, 100); ax.legend()
    fig.tight_layout(); fig.savefig(FIG / "results_bar.png", dpi=150)


if __name__ == "__main__":
    main()
