"""Trích embedding CLIP (open_clip ViT-B-32 openai). Nếu lỗi → ghi cờ clip_unavailable."""
import traceback
import numpy as np
from PIL import Image
from tqdm import tqdm
from common import IMG_DIR, WORK, load_cfg, read_json, write_json


def main():
    cfg = load_cfg()
    try:
        import torch
        import open_clip
        model, _, preprocess = open_clip.create_model_and_transforms(cfg["clip_model"], pretrained=cfg["clip_pretrained"])
        tokenizer = open_clip.get_tokenizer(cfg["clip_model"])
        model.eval()
        split = read_json(WORK / "split.json")
        recs = {r["id"]: r for r in read_json(WORK / "sampled_images.json")}
        ids = sorted(int(k) for k, v in split.items() if v in ("dev", "pool"))
        feats = []
        with torch.no_grad():
            for b in tqdm(range(0, len(ids), 16), desc="clip"):
                batch = ids[b:b + 16]
                x = torch.stack([preprocess(Image.open(IMG_DIR / recs[i]["file_name"]).convert("RGB")) for i in batch])
                f = model.encode_image(x)
                f = f / f.norm(dim=-1, keepdim=True)
                feats.append(f.cpu().numpy())
            t = model.encode_text(tokenizer([cfg["clip_text_prompt"]]))
            t = t / t.norm(dim=-1, keepdim=True)
        np.save(WORK / "clip_img.npy", np.concatenate(feats).astype("float32"))
        np.save(WORK / "clip_txt.npy", t.cpu().numpy().astype("float32"))
        write_json(WORK / "clip_ids.json", ids)
        write_json(WORK / "clip_meta.json", {"model": cfg["clip_model"], "pretrained": cfg["clip_pretrained"],
                                              "open_clip": open_clip.__version__})
        (WORK / "clip_unavailable.txt").unlink(missing_ok=True)
        print("CLIP OK", len(ids))
    except Exception:  # noqa: BLE001
        (WORK / "clip_unavailable.txt").write_text(traceback.format_exc(), encoding="utf-8")
        print("CLIP UNAVAILABLE – các biến thể CLIP sẽ bị bỏ qua. Xem data/work/clip_unavailable.txt")


if __name__ == "__main__":
    main()
