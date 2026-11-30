"""Tính điểm cho 5 biến thể. KHÔNG đọc data/hidden."""
from __future__ import annotations
import numpy as np
import pandas as pd
from common import WORK, read_json, lowsmall_score

VARIANTS = {
    "V1_lowsmall": ["lowsmall"],
    "V2_clip_seed": ["clip_seed"],
    "V3_clip_text": ["clip_text"],
    "V4_fuse_lowsmall_clipseed": ["lowsmall", "clip_seed"],
    "V5_fuse_all": ["lowsmall", "clip_seed", "clip_text"],
}
VARIANT_NAMES_VI = {
    "V1_lowsmall": "Xếp hạng theo detection người nhỏ có điểm dưới ngưỡng vận hành (uncertainty)",
    "V2_clip_seed": "Tìm ảnh tương tự ảnh lỗi trong dev bằng CLIP",
    "V3_clip_text": "Tìm theo mô tả văn bản bằng CLIP",
    "V4_fuse_lowsmall_clipseed": "Kết hợp hạng: detection người nhỏ điểm thấp + tương đồng CLIP với ảnh lỗi dev",
    "V5_fuse_all": "Kết hợp hạng: detection người nhỏ điểm thấp + CLIP ảnh lỗi dev + CLIP văn bản",
}


class Ctx:
    def __init__(self, cfg: dict):
        self.cfg = cfg
        self.dets = read_json(WORK / "detections.json")["detections"]
        self.clip_ok = (WORK / "clip_img.npy").exists() and not (WORK / "clip_unavailable.txt").exists()
        if self.clip_ok:
            self.E = np.load(WORK / "clip_img.npy")
            self.T = np.load(WORK / "clip_txt.npy")
            ids = read_json(WORK / "clip_ids.json")
            self.idx = {int(i): k for k, i in enumerate(ids)}


def available_variants(ctx: Ctx, n_seeds: int) -> list[str]:
    out = []
    for name, comps in VARIANTS.items():
        if ("clip_seed" in comps or "clip_text" in comps) and not ctx.clip_ok:
            continue
        if "clip_seed" in comps and n_seeds == 0:
            continue
        out.append(name)
    return out


def comp_lowsmall(ids, ctx, params):
    return {i: lowsmall_score(ctx.dets[str(i)], params["score_low"], params["area_max"], ctx.cfg["conf_thr"]) for i in ids}


def comp_clip_seed(ids, ctx, seed_ids, loo=False):
    S_ids = list(seed_ids)
    S = ctx.E[[ctx.idx[s] for s in S_ids]]
    out = {}
    for t in ids:
        sims = S @ ctx.E[ctx.idx[t]]
        if loo:
            mask = np.array([s != t for s in S_ids])
            sims = sims[mask]
        out[t] = float(sims.max()) if sims.size else 0.0
    return out


def comp_clip_text(ids, ctx):
    t = ctx.T[0]
    return {i: float(ctx.E[ctx.idx[i]] @ t) for i in ids}


def score_variant(name, ids, ctx, params, seed_ids, loo=False) -> dict:
    comps = VARIANTS[name]
    raw = {}
    for c in comps:
        if c == "lowsmall":
            raw[c] = comp_lowsmall(ids, ctx, params)
        elif c == "clip_seed":
            raw[c] = comp_clip_seed(ids, ctx, seed_ids, loo=loo)
        elif c == "clip_text":
            raw[c] = comp_clip_text(ids, ctx)
    if len(comps) == 1:
        return raw[comps[0]]
    ranks = [pd.Series(raw[c]).rank(pct=True, method="average") for c in comps]
    fused = sum(ranks) / len(ranks)
    return {int(k): float(v) for k, v in fused.items()}


def rank_ids(scores: dict) -> list:
    """Sắp xếp giảm dần theo điểm, hoà thì theo image_id tăng dần (tất định)."""
    return sorted(scores, key=lambda i: (-scores[i], i))
