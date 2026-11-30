"""Chạy SSDlite320 trên dev + pool, giữ mọi detection person có score >= det_score_floor."""
import platform
import torch
import torchvision
from PIL import Image
from tqdm import tqdm
from torchvision.models.detection import ssdlite320_mobilenet_v3_large, SSDLite320_MobileNet_V3_Large_Weights
from common import IMG_DIR, WORK, load_cfg, read_json, write_json


def main():
    cfg = load_cfg()
    torch.manual_seed(cfg["seed"])
    torch.set_num_threads(max(1, torch.get_num_threads()))
    weights = SSDLite320_MobileNet_V3_Large_Weights.COCO_V1
    model = ssdlite320_mobilenet_v3_large(weights=weights, score_thresh=cfg["det_score_floor"], detections_per_img=300)
    model.eval()
    cats = weights.meta["categories"]
    person_idx = cats.index("person")
    preprocess = weights.transforms()

    split = read_json(WORK / "split.json")
    recs = {r["id"]: r for r in read_json(WORK / "sampled_images.json")}
    ids = sorted(int(k) for k, v in split.items() if v in ("dev", "pool"))

    out = {}
    with torch.no_grad():
        for i in tqdm(ids, desc="detect"):
            img = Image.open(IMG_DIR / recs[i]["file_name"]).convert("RGB")
            pred = model([preprocess(img)])[0]
            keep = pred["labels"] == person_idx
            boxes = pred["boxes"][keep].tolist()
            scores = pred["scores"][keep].tolist()
            out[str(i)] = [{"box": [round(v, 2) for v in b], "score": round(s, 5)} for b, s in zip(boxes, scores)]
    meta = {
        "model": "torchvision.models.detection.ssdlite320_mobilenet_v3_large",
        "weights": "SSDLite320_MobileNet_V3_Large_Weights.COCO_V1",
        "torch": torch.__version__, "torchvision": torchvision.__version__,
        "python": platform.python_version(), "device": "cpu",
        "score_floor": cfg["det_score_floor"],
    }
    write_json(WORK / "detections.json", {"meta": meta, "detections": out})
    print(meta)


if __name__ == "__main__":
    main()
