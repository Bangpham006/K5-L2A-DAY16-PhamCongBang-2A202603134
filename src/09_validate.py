"""Tự kiểm bài nộp trước khi gửi. In PASS/FAIL từng mục."""
import csv
import json
import re
from pathlib import Path
from common import ROOT, EVID, FIG

ok = True


def check(cond, msg):
    global ok
    print(("PASS " if cond else "FAIL ") + msg)
    ok &= bool(cond)


sub = json.loads((ROOT / "submission.json").read_text(encoding="utf-8"))
check(sub.get("schema") == "day16-codex-v1", "schema")
check(sub.get("track") == "A", "track = A")
check(sub.get("status") in ("completed", "partial"), "status completed/partial")
check(sub.get("group_id") not in ("", None, "NHOM-XX"), "group_id đã điền (sửa config.json)")
P = sub["protocol"]
check(set(P) == {"pool", "evaluation_unit", "baseline", "proposed", "split_rule", "verification_rule", "k", "target_failure"}, "khoá protocol đúng mẫu")
check(set(P["baseline"]) == {"name", "seed"} and set(P["proposed"]) == {"name", "seed"}, "khoá baseline/proposed")
check(isinstance(P["baseline"]["seed"], int), "baseline seed là số nguyên")
check(all(P[k] for k in ("pool", "split_rule", "verification_rule", "target_failure")), "protocol không rỗng")
K = P["k"]

with open(ROOT / "data_manifest.csv", encoding="utf-8") as f:
    man = list(csv.DictReader(f))
    f.seek(0); mh = f.readline().strip()
check(mh == "sample_id,source_name,source_url,source_version,source_item_id,access_date,license_ref,rights_status,approved_use,rights_checked_on,rights_checked_by,share_allowed,transformations,checksum,role,group_id", "header manifest")
check(all(r["rights_status"] in ("allowed", "review", "blocked") for r in man), "rights_status hợp lệ")
check(all(r["share_allowed"] in ("yes", "no", "review") for r in man), "share_allowed hợp lệ")
check(all(r["role"] in ("train", "dev", "pool", "test", "excluded") for r in man), "role hợp lệ")
check(all(not r["rights_checked_by"].startswith("TODO") for r in man), "rights_checked_by đã điền")
role = {r["sample_id"]: r["role"] for r in man}

with open(EVID / "selected.csv", encoding="utf-8") as f:
    sel = list(csv.DictReader(f))
    f.seek(0); sh = f.readline().strip()
check(sh == "method,rank,sample_id,verified,reference", "header selected.csv")
ver = {}
for m in ("baseline", "proposed"):
    rows = [r for r in sel if r["method"] == m]
    check(len(rows) == K, f"{m}: đủ K={K} dòng")
    check(sorted(int(r["rank"]) for r in rows) == list(range(1, K + 1)), f"{m}: rank 1..K")
    check(len({r["sample_id"] for r in rows}) == K, f"{m}: sample_id không lặp")
    for r in rows:
        check(r["verified"] in ("true", "false"), f"verified hợp lệ {r['sample_id']}") if r["verified"] not in ("true", "false") else None
        if role.get(r["sample_id"]) != "pool":
            check(False, f"{r['sample_id']} phải có trong manifest với role=pool")
        if r["sample_id"] in ver and ver[r["sample_id"]] != r["verified"]:
            check(False, f"{r['sample_id']} verified không nhất quán giữa 2 cách")
        ver[r["sample_id"]] = r["verified"]
        ref = r["reference"].split("#")[0]
        if not (ROOT / ref).exists():
            check(False, f"reference không tồn tại: {ref}")
check(set(r["method"] for r in sel) == {"baseline", "proposed"}, "chỉ có baseline/proposed")

figs = [p for p in FIG.glob("*.png") if p.name != "results_bar.png"]
check(len(figs) >= 3, f"≥3 ảnh minh hoạ (hiện có {len(figs)})")
readme = (ROOT / "README.md").read_text(encoding="utf-8")
check(not re.search(r"\[(Nêu|Ghi) ", readme), "README đã thay hết placeholder [Nêu…]/[Ghi…]")
for p in (ROOT / "README.md", ROOT / "data_manifest.csv", EVID / "selected.csv"):
    p.read_bytes().decode("utf-8")
check(True, "UTF-8")
print("\n==> " + ("ALL PASS" if ok else "CÒN LỖI – sửa rồi chạy lại"))
