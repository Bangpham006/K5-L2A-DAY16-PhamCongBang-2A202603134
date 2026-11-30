"""Tải nhãn COCO val2017 + 200 ảnh ngẫu nhiên (seed 16, không dùng nhãn khi lấy)."""
import datetime as dt
import random
import zipfile
import requests
from tqdm import tqdm
from common import RAW, IMG_DIR, WORK, HIDDEN, load_cfg, read_json, write_json, sha256_file

ZIP_URL = "http://images.cocodataset.org/annotations/annotations_trainval2017.zip"
ZIP_PATH = RAW / "annotations_trainval2017.zip"
JSON_PATH = RAW / "instances_val2017.json"


def download(url, dst, retries=3):
    if dst.exists() and dst.stat().st_size > 0:
        return True
    tmp = dst.with_suffix(dst.suffix + ".part")
    for a in range(retries):
        try:
            with requests.get(url, stream=True, timeout=60) as r:
                r.raise_for_status()
                with open(tmp, "wb") as f:
                    for chunk in r.iter_content(1 << 20):
                        f.write(chunk)
            tmp.rename(dst)
            return True
        except Exception as e:  # noqa: BLE001
            print(f"[retry {a+1}] {url}: {e}")
    return False


def main():
    cfg = load_cfg()
    today = dt.date.today().isoformat()
    if not JSON_PATH.exists():
        print("Downloading COCO annotations (~241MB)...")
        assert download(ZIP_URL, ZIP_PATH), "Không tải được annotations zip"
        with zipfile.ZipFile(ZIP_PATH) as z:
            with z.open("annotations/instances_val2017.json") as src, open(JSON_PATH, "wb") as dst:
                dst.write(src.read())
    coco = read_json(JSON_PATH)
    cats = {c["id"]: c["name"] for c in coco["categories"]}
    person_cat = [k for k, v in cats.items() if v == "person"]
    assert len(person_cat) == 1
    person_cat = person_cat[0]

    images = sorted(coco["images"], key=lambda im: im["id"])
    rng = random.Random(cfg["seed"])
    chosen = rng.sample(images, cfg["n_total"])  # KHÔNG lọc theo nhãn

    lic = {l["id"]: {"name": l["name"], "url": l["url"]} for l in coco["licenses"]}
    write_json(WORK / "licenses.json", lic)

    records = []
    for im in tqdm(chosen, desc="images"):
        dst = IMG_DIR / im["file_name"]
        ok = download(im["coco_url"], dst)
        records.append({
            "id": im["id"], "file_name": im["file_name"], "coco_url": im["coco_url"],
            "flickr_url": im.get("flickr_url", ""), "license_id": im["license"],
            "width": im["width"], "height": im["height"],
            "downloaded": bool(ok), "sha256": sha256_file(dst) if ok else "",
            "access_date": today,
        })
    write_json(WORK / "sampled_images.json", records)

    chosen_ids = {r["id"] for r in records}
    gt = {str(i): [] for i in chosen_ids}
    for a in coco["annotations"]:
        if a["image_id"] in chosen_ids and a["category_id"] == person_cat:
            gt[str(a["image_id"])].append({"bbox": a["bbox"], "iscrowd": a.get("iscrowd", 0)})
    write_json(HIDDEN / "gt_all.json", gt)  # sẽ tách dev/pool ở bước 01
    print(f"OK: {sum(r['downloaded'] for r in records)}/{len(records)} ảnh tải thành công")


if __name__ == "__main__":
    main()
