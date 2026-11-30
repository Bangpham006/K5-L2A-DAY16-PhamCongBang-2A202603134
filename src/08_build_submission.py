"""Sinh data_manifest.csv và điền submission.json (giữ nguyên khoá của mẫu)."""
import csv
import datetime as dt
import json
from common import ROOT, WORK, EXTRA, load_cfg, read_json, sid
from scoring import VARIANT_NAMES_VI

MANIFEST_HEADER = ["sample_id", "source_name", "source_url", "source_version", "source_item_id", "access_date",
                   "license_ref", "rights_status", "approved_use", "rights_checked_on", "rights_checked_by",
                   "share_allowed", "transformations", "checksum", "role", "group_id"]


def main():
    cfg = load_cfg()
    today = dt.date.today().isoformat()
    recs = read_json(WORK / "sampled_images.json")
    lic = read_json(WORK / "licenses.json")
    split = read_json(WORK / "split.json")
    figs = {f["sample_id"] for f in read_json(EXTRA / "figures_index.json")}
    det_meta = read_json(WORK / "detections.json")["meta"]
    locked = read_json(WORK / "locked_method.json")
    res = read_json(EXTRA / "results.json")

    with open(ROOT / "data_manifest.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(MANIFEST_HEADER)
        for r in sorted(recs, key=lambda x: x["id"]):
            L = lic.get(str(r["license_id"]))
            role = split.get(str(r["id"]), "excluded")
            share = "no" if (L is None or "NoDerivs" in L["name"]) else "yes"
            w.writerow([
                sid(r["id"]), "COCO-2017", r["coco_url"], "val2017", str(r["id"]), r["access_date"],
                L["url"] if L else "unknown", "allowed" if L else "review",
                "lab-day16-giao-duc-phi-thuong-mai", today, cfg["rights_checked_by"], share,
                "bbox-overlay-figure" if sid(r["id"]) in figs else "none",
                f"sha256:{r['sha256']}" if r["sha256"] else "", role, f"coco-img-{r['id']}",
            ])

    n_pool = sum(1 for v in split.values() if v == "pool")
    n_dev = sum(1 for v in split.values() if v == "dev")
    p = ROOT / "submission.json"
    sub = json.loads(p.read_text(encoding="utf-8"))
    template_keys = set(sub["protocol"].keys())
    sub["group_id"] = cfg["group_id"]
    sub["status"] = "completed"
    sub["protocol"]["pool"] = f"coco2017-val-seed{cfg['seed']}-pool{n_pool}"
    sub["protocol"]["evaluation_unit"] = "image"
    sub["protocol"]["baseline"] = {"name": "Lấy mẫu ngẫu nhiên đều từ kho ứng viên", "seed": cfg["seed"]}
    sub["protocol"]["proposed"] = {"name": f"{VARIANT_NAMES_VI[locked['variant']]} ({locked['variant']}, chốt trên dev)", "seed": None}
    sub["protocol"]["split_rule"] = (
        f"Lấy ngẫu nhiên {cfg['n_total']} ảnh COCO val2017 (seed {cfg['seed']}, không dùng nhãn). "
        f"Chia ngẫu nhiên {n_dev} ảnh dev (mở nhãn để chọn phương pháp và lấy ảnh lỗi mẫu) và {n_pool} ảnh kho ứng viên "
        f"(ẩn nhãn tới khi khoá danh sách). Mỗi ảnh COCO là một cảnh riêng; ảnh kho có pHash cách ảnh dev "
        f"<= {cfg['phash_max_hamming']} bit bị loại (excluded).")
    sub["protocol"]["verification_rule"] = (
        "Khoá danh sách bằng SHA-256 (evidence/extra/selection_lock.json) rồi mới mở nhãn gốc COCO của kho. "
        f"Đối chiếu nhãn person (iscrowd=0) với dự đoán {det_meta['model'].split('.')[-1]} ({det_meta['weights']}, "
        f"torchvision {det_meta['torchvision']}); khớp tham lam một-một. "
        f"Ngưỡng tin cậy {cfg['conf_thr']:.2f} và IoU {cfg['iou_thr']:.2f}.")
    sub["protocol"]["k"] = cfg["k"]
    sub["protocol"]["target_failure"] = (
        f"Ảnh có ít nhất một người nhỏ (nhãn COCO person, iscrowd=0, diện tích bbox < 32x32 = {cfg['small_area_max']} px² "
        f"theo ảnh gốc) mà detector {det_meta['model'].split('.')[-1]} COCO_V1 bỏ sót: không có dự đoán person "
        f"score >= {cfg['conf_thr']:.2f} nào khớp với IoU >= {cfg['iou_thr']:.2f}.")
    assert set(sub["protocol"].keys()) == template_keys, "Không được thêm/bớt khoá protocol"
    p.write_text(json.dumps(sub, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("submission.json OK; proposed hits", res["proposed"]["hits"], "/", res["k"])


if __name__ == "__main__":
    main()
