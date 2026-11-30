"""Hàm dùng chung cho toàn pipeline Day16 - Đề A."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RAW = DATA / "raw"
IMG_DIR = DATA / "images"
WORK = DATA / "work"
HIDDEN = DATA / "hidden"
EVID = ROOT / "evidence"
FIG = EVID / "figures"
EXTRA = EVID / "extra"

for _d in (RAW, IMG_DIR, WORK, HIDDEN, FIG, EXTRA):
    _d.mkdir(parents=True, exist_ok=True)


def load_cfg() -> dict:
    with open(ROOT / "config.json", encoding="utf-8") as f:
        return json.load(f)


def read_json(p: Path):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def write_json(p: Path, obj) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sid(image_id: int) -> str:
    """sample_id dùng trong mọi bảng minh chứng."""
    return f"coco-{int(image_id):012d}"


def xywh_to_xyxy(b):
    x, y, w, h = b
    return [x, y, x + w, y + h]


def iou_xyxy(a, b) -> float:
    ix1, iy1 = max(a[0], b[0]), max(a[1], b[1])
    ix2, iy2 = min(a[2], b[2]), min(a[3], b[3])
    iw, ih = max(0.0, ix2 - ix1), max(0.0, iy2 - iy1)
    inter = iw * ih
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / union if union > 0 else 0.0


def analyze_image(gt_list: list, dets: list, cfg: dict) -> dict:
    """Xác định ảnh có lỗi mục tiêu hay không.

    gt_list: [{"bbox":[x,y,w,h], "iscrowd":0|1}]  (chỉ lớp person)
    dets:    [{"box":[x1,y1,x2,y2], "score":float}] (chỉ lớp person)
    Quy tắc: khớp tham lam một-một các dự đoán score>=conf_thr (giảm dần theo score)
    với GT person iscrowd=0, IoU>=iou_thr. Người nhỏ = w*h < small_area_max.
    """
    gts = [g for g in gt_list if int(g.get("iscrowd", 0)) == 0]
    gt_boxes = [xywh_to_xyxy(g["bbox"]) for g in gts]
    preds = sorted([d for d in dets if d["score"] >= cfg["conf_thr"]], key=lambda d: -d["score"])
    matched = set()
    for p in preds:
        best_iou, best_i = -1.0, None
        for i, g in enumerate(gt_boxes):
            if i in matched:
                continue
            v = iou_xyxy(p["box"], g)
            if v > best_iou:
                best_iou, best_i = v, i
        if best_i is not None and best_iou >= cfg["iou_thr"]:
            matched.add(best_i)
    small = [i for i, g in enumerate(gts) if g["bbox"][2] * g["bbox"][3] < cfg["small_area_max"]]
    missed = [i for i in small if i not in matched]
    return {
        "n_person_gt": len(gts),
        "n_small_gt": len(small),
        "n_small_missed": len(missed),
        "missed_boxes": [gt_boxes[i] for i in missed],
        "small_matched_boxes": [gt_boxes[i] for i in small if i in matched],
        "has_target_failure": len(missed) > 0,
    }


def lowsmall_score(dets: list, score_low: float, area_max: float, conf_thr: float) -> float:
    s = 0.0
    for d in dets:
        x1, y1, x2, y2 = d["box"]
        if score_low <= d["score"] < conf_thr and (x2 - x1) * (y2 - y1) < area_max:
            s += d["score"]
    return s


def b2s(v: bool) -> str:
    return "true" if v else "false"
