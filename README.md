# Day 16 · Đề A · Tìm thêm ảnh có người nhỏ bị bỏ sót

Tìm thêm ảnh chứa người nhỏ mà mô hình đã bỏ sót. So sánh cách tìm của nhóm với chọn ngẫu nhiên. Đây là bài làm theo nhóm.

## Nộp bài theo 4 bước

1. Sao chép cả thư mục mẫu của đề A. Giữ nguyên tên tệp và tiêu đề cột CSV.
2. Mở `submission.json`. Điền mã nhóm vào `group_id` và cấu hình thử nghiệm vào mục `protocol`. Giữ nguyên `schema` và `track`. Đổi `status` thành `completed` nếu đã hoàn thành, hoặc `partial` nếu nộp phần đã làm. Với bài chạy lỗi, ghi bước lỗi, log và hướng sửa trong báo cáo.
3. Điền `data_manifest.csv` và các bảng trong `evidence/` rồi lưu CSV dạng UTF-8. Hoàn thành phần **Khung báo cáo nộp bài** bên dưới.
4. Chuẩn bị một link repo hoặc notebook mà người chấm có quyền xem. Đặt README, JSON và CSV cùng bài nộp. Nếu dùng notebook, đính kèm hoặc liên kết tới các tệp minh chứng từ notebook. Xem thông báo của Lab Coach về kênh nộp, thời hạn và ai cần gửi link.

## Cách làm và ghi kết quả

- Trong `protocol.target_failure`, định nghĩa người nhỏ và thế nào là một ca bỏ sót. Nếu dùng mô hình phát hiện, ghi phiên bản, ngưỡng tin cậy và ngưỡng IoU (độ chồng giữa hai khung bao) dùng để xác minh.
- Chọn cùng `K` ảnh từ cùng kho ứng viên cho hai cách. Dùng chọn ngẫu nhiên làm đối chứng. Tách tập dùng để phát triển phương pháp khỏi kho ứng viên. Nếu giả lập kho chưa gán nhãn, chỉ mở nhãn sau khi đã chốt danh sách.
- Điền `evidence/selected.csv`. Đặt `method=baseline` cho chọn ngẫu nhiên và `method=proposed` cho cách của nhóm. Đánh `rank` từ 1 đến `K` riêng cho mỗi cách. `verified=true` khi ảnh có lỗi mục tiêu đã xác minh, `false` khi đã kiểm và ảnh không có lỗi đó.
- Báo tỷ lệ ảnh có lỗi mục tiêu cho từng cách và mức chênh theo điểm phần trăm. Nếu đối chứng bằng 0, chỉ báo chênh lệch. Minh họa ít nhất **3 ảnh** đúng hoặc sai bằng tư liệu được phép chia sẻ.

## Các cột dễ nhầm

| Trường | Cách điền |
| --- | --- |
| `group_id` | Trong `submission.json` là mã **nhóm học viên**. Trong `data_manifest.csv` là mã **cảnh, chuyến, phiên thu hoặc người tham gia** dùng để gom mẫu liên quan. Dùng `unknown` khi chưa xác định. |
| `sample_id`, `source_item_id` | `sample_id` là mã nhóm đặt để nối manifest với các bảng minh chứng. `source_item_id` là mã mẫu tại nguồn. |
| `role` | `train` = huấn luyện, `dev` = phát triển, `pool` = kho ứng viên hoặc nguồn đang phân tích, `test` = kiểm tra độc lập, `excluded` = loại khỏi thử nghiệm. Mẫu trong danh sách đã chọn phải thuộc `pool`. Tách các nhóm mẫu liên quan khi chúng thuộc những tập cần độc lập. |
| Quyền sử dụng | Ghi nguồn, URL, giấy phép hoặc điều khoản dùng, mục đích dùng, ngày và người kiểm quyền. `rights_status` dùng `allowed`, `review` hoặc `blocked`. `share_allowed` dùng `yes`, `no` hoặc `review`. Đưa mẫu chưa rõ quyền dùng vào `excluded`. Chỉ chia sẻ tư liệu gốc khi có quyền chia sẻ. |
| `seed`, `reference` | `seed` là số nguyên để có thể lặp lại lựa chọn ngẫu nhiên. Dùng `null` cho cách chạy tất định. `reference` ghi vị trí bằng chứng đã kiểm trong báo cáo hoặc tệp được phép chia sẻ. Các cờ trong CSV dùng `true` hoặc `false`. |

## Ví dụ điền mẫu

Các ID, số liệu và nguồn dưới đây là dữ liệu giả lập. Khi nộp, thay bằng dữ liệu của nhóm.

`submission.json`

```json
{
  "schema": "day16-codex-v1",
  "group_id": "NHOM-DEMO",
  "track": "A",
  "status": "completed",
  "protocol": {
    "pool": "kho-demo-v1",
    "evaluation_unit": "image",
    "baseline": {
      "name": "Lấy mẫu ngẫu nhiên",
      "seed": 16
    },
    "proposed": {
      "name": "Tìm ảnh tương tự",
      "seed": null
    },
    "split_rule": "Tách tập dev khỏi kho ứng viên theo cảnh.",
    "verification_rule": "Đối chiếu nhãn gốc và dự đoán sau khi khóa danh sách. Ngưỡng tin cậy 0,30 và IoU 0,50.",
    "k": 2,
    "target_failure": "Ảnh có ít nhất một người cao dưới 32 px mà detector bỏ sót."
  }
}
```

`data_manifest.csv` minh họa một dòng. Thêm một dòng cho mỗi mẫu dùng trong các bảng minh chứng.

```csv
sample_id,source_name,source_url,source_version,source_item_id,access_date,license_ref,rights_status,approved_use,rights_checked_on,rights_checked_by,share_allowed,transformations,checksum,role,group_id
img-01,DuLieuDemo,https://example.org/day16-demo,v1,goc-01,2026-11-29,Giay-phep-demo,allowed,lab,2026-11-29,Nguoi-kiem-demo,no,none,,pool,scene-01
```

`evidence/selected.csv`

```csv
method,rank,sample_id,verified,reference
baseline,1,img-02,false,README.md
baseline,2,img-03,false,README.md
proposed,1,img-01,true,README.md
proposed,2,img-02,false,README.md
```

Kết quả ví dụ: đối chứng 0/2, cách của nhóm 1/2, chênh lệch **+50 điểm phần trăm**.

## Báo cáo nộp bài

### Vấn đề và nghiên cứu

- **Bài toán:** Mô hình `SSDlite320-MobileNetV3` (torchvision, trọng số `COCO_V1`) thường bỏ sót người kích thước nhỏ (`< 32×32 px`). Nhóm cần tìm cách lọc ra các ảnh có khả năng chứa lỗi này từ một kho ảnh chưa có nhãn, sao cho tỷ lệ tìm trúng cao hơn chọn ngẫu nhiên với cùng ngân sách `K = 20`.
- **Ý tưởng thử nghiệm:**
  - **Hướng 1 (Uncertainty - `lowsmall`):** Khi mô hình bỏ sót người nhỏ, nó vẫn hay tạo ra các box `person` kích thước nhỏ nhưng điểm tin cậy thấp hơn ngưỡng `0,30`. Ảnh nào có nhiều box như vậy thì khả năng cao đang chứa người nhỏ bị sót.
  - **Hướng 2 (Similarity - CLIP):** Ảnh có bối cảnh giống các ảnh lỗi mẫu trong tập `dev` (cảnh rộng, người đứng xa, đám đông) sẽ dễ lặp lại lỗi tương tự. Nhóm dùng CLIP để đo độ tương đồng cosine với ảnh lỗi mẫu và với câu mô tả văn bản.
- **Các biến thể thử trên `dev`:** Nhóm thử 5 phương án `V1_lowsmall`, `V2_clip_seed`, `V3_clip_text`, `V4_fuse_lowsmall_clipseed`, `V5_fuse_all` (các bản kết hợp lấy trung bình percentile-rank). Quy tắc chọn là lấy `hits@15` cao nhất trên `dev`, nếu hòa thì ưu tiên phương án ít thành phần hơn.
- **Tài liệu tham khảo:**
  - *Microsoft COCO: Common Objects in Context* (Lin et al., ECCV 2014) — tham khảo định nghĩa đối tượng nhỏ (`diện tích < 32×32`).
  - *Searching for MobileNetV3* (Howard et al., ICCV 2019) và tài liệu Torchvision `SSDlite320`.
  - *CLIP* (Radford et al., ICML 2021) và *Uncertainty Meets Diversity* (Wang & Zhao, CVPR 2025) — cơ sở cho việc dùng embedding và kết hợp tín hiệu bất định.
- **Kết quả chọn phương pháp trên `dev`** (`data/work/locked_method.json`, `evidence/extra/dev_method_selection.csv`):
  - Tập `dev` có **12/60** ảnh bị lỗi mục tiêu (nếu chọn ngẫu nhiên `15` ảnh thì kỳ vọng trúng khoảng `3` ảnh).
  - Sau khi thử các ngưỡng trên `dev`, `V1_lowsmall` (`score_low=0.01`, `area_max=1024`) đạt **10/15**, cao hơn `V2` (5/15), `V3` (7/15), `V4` (6/15) và `V5` (9/15).
  - Nhóm chốt dùng **`V1_lowsmall`** làm phương pháp đề xuất (`proposed`).

### Dữ liệu và quyền sử dụng

- **Nguồn dữ liệu:** Chọn 200 ảnh ngẫu nhiên từ `COCO 2017 val` (`seed=16`, không nhìn nhãn khi lấy mẫu). Lý do chọn là có sẵn nhãn `person` chuẩn để kiểm chứng khách quan sau khi chốt danh sách, ảnh nhẹ chạy được trên CPU và không trùng với tập `train2017` của trọng số `COCO_V1`.
- **Cách chia tập:** Chia ngẫu nhiên với `seed=16` thành **60 ảnh `dev`** (được mở nhãn để thử phương pháp) và **140 ảnh `pool`** (tách nhãn riêng vào `data/hidden/`, chỉ mở để chấm điểm sau khi đã khóa danh sách). Mỗi ảnh coi như một cảnh độc lập (`group_id=coco-img-<id>`). Nhóm dùng pHash (ngưỡng `≤ 6` bit) kiểm tra trùng lặp giữa `dev` và `pool` nhưng không có cặp nào bị trùng (`excluded = 0`).
- **Giấy phép & Quyền dùng:**
  - Ảnh COCO lấy từ Flickr nên từng ảnh có giấy phép Creative Commons riêng (ghi rõ trong `data_manifest.csv`), nhãn COCO dùng theo `CC BY 4.0`. Mục đích sử dụng là `lab-day16-giao-duc-phi-thuong-mai`.
  - Có **56/200** ảnh gắn giấy phép `NoDerivs` nên nhóm đánh dấu `share_allowed=no` và không dùng vẽ box minh họa. **144** ảnh còn lại (`share_allowed=yes`) mới được dùng làm hình minh họa và giữ nguyên nguồn/giấy phép gốc. Ảnh gốc trong `data/` không commit lên GitHub.
- **Mô hình sử dụng:** `torchvision` (BSD-3-Clause) với trọng số `SSDlite320 COCO_V1`, và `open_clip` (MIT) với trọng số `OpenAI CLIP ViT-B/32`.
- **Giới hạn dữ liệu:** Ảnh COCO là ảnh đời thường chứ không phải ảnh camera hành trình trên xe, nên chưa phản ánh hết điều kiện giao thông thực tế. Ngoài ra quy mô kho `pool` chỉ có 140 ảnh (21 ảnh lỗi).

### Cài đặt và chạy lại

- **Môi trường:** Python 3.11.6, `torch 2.2.2`, `torchvision 0.17.2`, `open_clip_torch 3.3.0`, `numpy 1.26.4`, `scipy 1.17.1`, `pandas 3.0.6` (chạy CPU trên macOS x86_64; lưu ý `torch 2.2.2` không tương thích `numpy >= 2` nên phải giữ `numpy 1.26.4` trong `requirements.txt`).
- **Cách chạy toàn bộ pipeline:**
  ```bash
  python3 -m venv .venv && source .venv/bin/activate
  pip install -r requirements.txt
  bash run_all.sh        # chạy từ 00_download đến 09_validate, log lưu tại evidence/extra/run_log.txt
  ```
- **Cấu hình chính (`config.json`):** `seed=16`, `n_dev=60`, `k=20`, `k_dev=15`, `conf_thr=0.30`, `iou_thr=0.50`, `small_area_max=1024`, `phash_max_hamming=6`, CLIP `ViT-B-32`/`openai`.
- **Lệnh chạy lại nhanh khi demo:** `python src/06_verify.py` (kiểm tra hash SHA-256 của file khóa danh sách `evidence/extra/selection_lock.json`, mở nhãn `pool` và xuất lại `evidence/selected.csv` cùng `evidence/extra/results.json`).

### Đối chứng và kết quả

Cả hai cách đều chạy trên cùng kho `pool` 140 ảnh, cùng ngân sách `K = 20` ảnh, cùng quy tắc chấm và danh sách được khóa trước khi mở nhãn:

| Phương pháp | Số ảnh chứa lỗi / K | Tỷ lệ trúng |
|---|---|---|
| Baseline (chọn ngẫu nhiên, `seed=16`) | 4/20 | 20,0% |
| Proposed (`V1_lowsmall`, `score_low=0.01`, `area_max=1024`) | 13/20 | 65,0% |
| Tỷ lệ lỗi thực tế trong toàn kho `pool` | 21/140 | 15,0% |

- **So sánh:** Cách đề xuất tìm trúng nhiều hơn **+45,0 điểm phần trăm** (gấp **3,25 lần** so với chọn ngẫu nhiên), xác suất ngẫu nhiên đạt được mức này rất thấp (`p < 0,00001`).
- Hai danh sách chỉ trùng nhau 3 ảnh. Tổng số người nhỏ bị bỏ sót trong 20 ảnh được chọn: `baseline` có 35 người, `proposed` có 59 người.
- **Thử nghiệm mở rộng:**
  - Chạy `baseline` qua 5 seed (`16–20`) thu được lần lượt `4, 2, 4, 3, 6` ảnh lỗi trên 20 ảnh (trung bình **19,0% ± 6,6%**).
  - Kiểm tra cả 5 biến thể trên `pool` để đối chiếu xu hướng (không dùng để chọn lại):

    | Biến thể | Ảnh lỗi / K trên `pool` | Tỷ lệ | `hits@15` trên `dev` |
    |---|---|---|---|
    | `V1_lowsmall` (proposed) | 13/20 | 65% | 10/15 |
    | `V2_clip_seed` | 6/20 | 30% | 5/15 |
    | `V3_clip_text` | 6/20 | 30% | 7/15 |
    | `V4_fuse_lowsmall_clipseed` | 9/20 | 45% | 6/15 |
    | `V5_fuse_all` | 10/20 | 50% | 9/15 |

    Kết quả cho thấy tín hiệu uncertainty (`lowsmall`) hiệu quả hơn hẳn dùng CLIP trên bài toán người nhỏ; khi ghép thêm CLIP vào thì tín hiệu bị loãng nên tỷ lệ trúng giảm xuống.
- **File bằng chứng:** `evidence/selected.csv`, `evidence/extra/verification_details.csv`, `evidence/extra/selection_locked.csv`, `evidence/extra/selection_lock.json`, `evidence/extra/ablation_locked.csv`, `evidence/extra/results.json`, `evidence/extra/run_log.txt`, `evidence/figures/results_bar.png`.

![Kết quả baseline và proposed](evidence/figures/results_bar.png)

**Ảnh minh họa** *(đỏ = người nhỏ bị sót, xanh lá = người nhỏ phát hiện đúng, xanh dương = dự đoán `≥ 0,30`, cam = box nhỏ điểm thấp; đều là ảnh `share_allowed=yes`)*:

![PROPOSED-HIT coco-000000007511](evidence/figures/PROPOSED-HIT_coco-000000007511.png)
*PROPOSED-HIT (hạng 1, `coco-000000007511`): bãi biển có 12 người nhỏ bị bỏ sót. Giấy phép CC BY-SA 2.0. Nguồn: http://farm1.staticflickr.com/51/173980729_349afaca85_z.jpg*

![PROPOSED-HIT coco-000000292225](evidence/figures/PROPOSED-HIT_coco-000000292225.png)
*PROPOSED-HIT (hạng 3, `coco-000000292225`): 1 người nhỏ ở xa bị bỏ sót. Giấy phép CC BY 2.0. Nguồn: http://farm3.staticflickr.com/2481/3863153706_214a8c8682_z.jpg*

![PROPOSED-MISS coco-000000292908](evidence/figures/PROPOSED-MISS_coco-000000292908.png)
*PROPOSED-MISS (hạng 5, `coco-000000292908`): người lướt sóng ngược sáng, không phải người nhỏ. Giấy phép CC BY 2.0. Nguồn: http://farm6.staticflickr.com/5060/5530326316_1ae963ae28_z.jpg*

![BASELINE-HIT coco-000000282037](evidence/figures/BASELINE-HIT_coco-000000282037.png)
*BASELINE-HIT (`coco-000000282037`): 10 người nhỏ bị bỏ sót. Giấy phép CC BY-NC 2.0. Nguồn: http://farm9.staticflickr.com/8301/7742601288_016a746af3_z.jpg*

![BASELINE-MISS coco-000000383921](evidence/figures/BASELINE-MISS_coco-000000383921.png)
*BASELINE-MISS (`coco-000000383921`). Giấy phép CC BY-NC-SA 2.0. Nguồn: http://farm8.staticflickr.com/7380/9143656781_25bfc18ac1_z.jpg*

### Phân tích lỗi và hướng tiếp theo

- **Phân tích các ca chọn nhầm:** `Proposed` chọn nhầm `7/20` ảnh (hạng 4, 5, 14, 15, 16, 17, 18 trong `verification_details.csv`):
  - **Ảnh hạng 5 (`coco-000000292908`):** Ảnh người lướt sóng ngược sáng. Nhãn gốc có 1 người nhưng kích thước box `≥ 32×32` nên không tính là người nhỏ. Ảnh vẫn lọt top 5 vì vệt nắng và bọt sóng tạo ra nhiều box `person` nhỏ điểm thấp (hard negative).
  - **Ảnh hạng 14–18:** Cả 5 ảnh đều không có người trong nhãn COCO, các box nhỏ điểm thấp đều là nhận nhầm trên nền (false positive).
  - **Ảnh hạng 4 (`coco-000000109992`):** Chỉ có 1 người cỡ lớn đã được phát hiện đúng, các box nhỏ còn lại là nhiễu nền.
- **Hạn chế hiện tại:**
  - Ngưỡng `IoU = 0,50` khá chặt với các box chỉ vài pixel (lệch nhẹ vài pixel đã bị tính là sót), và nhãn gốc COCO đôi khi cũng bỏ sót người quá nhỏ.
  - Kích thước `K = 20` và `pool = 140` ảnh còn nhỏ nên kết quả mang tính thử nghiệm PoC.
  - Khi chạy `open_clip` có cảnh báo *QuickGELU mismatch* do cấu hình `ViT-B-32` mặc định dùng GELU thường trong khi trọng số `openai` dùng QuickGELU, có thể làm giảm nhẹ chất lượng embedding của `V2–V5`. Tuy nhiên `V1_lowsmall` không dùng CLIP nên không bị ảnh hưởng.
  - Thử nghiệm này mới đánh giá khả năng **chọn đúng ảnh lỗi**, chưa thực hiện bước gán nhãn và huấn luyện lại để đo recall sau train.
- **Hướng làm tiếp:**
  - Kết hợp thêm một detector khác (như Faster R-CNN) để lọc bớt các false positive nền như bọt sóng hay vệt nắng.
  - Lọc ảnh gần trùng trong danh sách chọn để tăng độ đa dạng, đổi sang `ViT-B-32-quickgelu` ở lần thử nghiệm sau, và thử trên bộ dữ liệu giao thông (`BDD100K`/`KITTI`).

### Demo và đóng góp

| Thành viên | Vai trò | Công việc thực hiện |
|---|---|---|
| Phạm Công Bằng (`2A202603134`) | Nghiên cứu & Code PoC | Đọc tài liệu tham khảo, đặt giả thuyết; viết và chạy pipeline `src/00–05` (tải dữ liệu, chạy detector/CLIP, chọn phương pháp trên `dev`, khóa danh sách) |
| Trần Quang Vinh (`2A202603054`) | Dữ liệu, quyền & Kiểm chứng | Kiểm tra giấy phép từng ảnh (`data_manifest.csv`), lọc pHash, chia tập `dev/pool`; chạy `src/06–09` (xác minh, thử nghiệm mở rộng, xuất ảnh minh họa, viết báo cáo) |

- **Demo nhanh:** Chạy `python src/06_verify.py` để kiểm tra lại hash khóa danh sách và tính lại kết quả `4/20` vs `13/20`, sau đó mở `evidence/figures/PROPOSED-MISS_coco-000000292908.png` để giải thích ca hard negative.
- **Phần mở rộng:** Kết quả `ablation` 5 biến thể, `baseline` 5 seed (`19,0% ± 6,6%`) và `p-value` được lưu trong `evidence/extra/results.json`.
