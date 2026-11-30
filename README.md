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

## Khung báo cáo nộp bài

Điền nội dung thật dưới từng mục sau.

### Vấn đề và nghiên cứu

- **Phạm vi:** detector SSDlite320-MobileNetV3 (torchvision, trọng số `COCO_V1`) bỏ sót người nhỏ (< 32×32 px). Mục tiêu: từ một kho ảnh **coi như chưa gán nhãn**, tìm được nhiều ảnh chứa đúng lỗi này hơn so với chọn ngẫu nhiên, cùng K = 20.
- **Giả thuyết:**
  - **H1 (uncertainty, slide 19):** khi detector bỏ sót người nhỏ, nó thường vẫn sinh ra các box `person` **nhỏ** có điểm **thấp hơn ngưỡng vận hành 0,30**. Ảnh có nhiều tín hiệu như vậy dễ chứa ca bỏ sót.
  - **H2 (similarity, slide 16–18, 58):** ảnh trông giống các ảnh lỗi đã biết trong dev (cảnh rộng, người ở xa, đám đông…) dễ chứa cùng loại lỗi. Dùng CLIP để đo độ giống: `max` cosine tới các ảnh lỗi dev, và cosine tới câu mô tả văn bản.
- **5 biến thể** dùng để chốt phương pháp trên dev: `V1_lowsmall`, `V2_clip_seed`, `V3_clip_text`, `V4_fuse_lowsmall_clipseed`, `V5_fuse_all`. Các bản kết hợp lấy trung bình percentile-rank.
  - Luật chốt: lấy `hits@15` cao nhất trên dev. Nếu hoà thì chọn biến thể ít thành phần hơn, rồi theo thứ tự V1 → V5.
- **Tài liệu đã đọc:**
  - Lin et al., *Microsoft COCO: Common Objects in Context*, ECCV 2014. Bài này định nghĩa đối tượng "small" là có diện tích < 32².
  - Howard et al., *Searching for MobileNetV3*, ICCV 2019, cùng tài liệu Torchvision về SSDlite320 [R26].
  - Radford et al., *Learning Transferable Visual Models From Natural Language Supervision* (CLIP), ICML 2021 [R06].
  - Wang & Zhao, *Uncertainty Meets Diversity*, CVPR 2025 [R03]. Đây là cơ sở để kết hợp tiêu chí bất định với tiêu chí tương đồng.
- **Lý do chọn phương pháp:**
  - Chạy được trên CPU và không cần huấn luyện.
  - Score dưới ngưỡng là tín hiệu "gần bị phát hiện".
  - CLIP nắm được bối cảnh như cảnh rộng hay đám đông ở xa.
- **Kết quả chốt trên dev** (`data/work/locked_method.json`, `evidence/extra/dev_method_selection.csv`):
  - Dev có **12/60** ảnh mang lỗi mục tiêu. Nếu chọn ngẫu nhiên, kỳ vọng hits@15 = 3,0.
  - Dò lưới `lowsmall` cho kết quả tốt nhất ở `score_low=0.01, area_max=1024`, đạt 10/15. Đây là cấu hình đầu tiên trong số các cấu hình hoà nhau.
  - Kết quả trên dev: V1 = **10/15**, V2 = 5/15, V3 = 7/15, V4 = 6/15, V5 = 9/15.
  - Vậy **proposed = `V1_lowsmall`**, được khoá lúc `2026-11-30T05:10:40Z` (UTC).

### Dữ liệu và quyền sử dụng

- **Lý do chọn dữ liệu:**
  - COCO 2017 val có nhãn `person` chuẩn, nên phần "verified" được tính tự động và khách quan sau khi khoá danh sách.
  - Ảnh nhỏ gọn, chạy được trên CPU.
  - Trọng số detector được huấn luyện trên COCO **train**2017, không chứa ảnh val.
- **Lấy mẫu và chia tập:**
  - Lấy 200 ảnh ngẫu nhiên từ 5.000 ảnh val2017 với `seed=16`, **không dùng nhãn khi lấy**. Tải thành công 200/200.
  - Chia ngẫu nhiên với `seed=16`: **60 ảnh dev** (được xem nhãn), **140 ảnh pool** (ẩn nhãn trong `data/hidden/` cho tới khi khoá danh sách) và **0 ảnh excluded**. Không có ảnh tải lỗi, không có giấy phép lạ, không có ảnh gần trùng.
  - Mỗi ảnh COCO được coi là một cảnh riêng (`group_id=coco-img-<id>` trong manifest).
  - Chống rò rỉ dev → pool bằng pHash: ảnh pool cách một ảnh dev ≤ 6 bit sẽ bị loại. Lần này không có cặp nào (`evidence/extra/near_duplicates_dev_pool.csv` chỉ có header).
- **Quyền sử dụng:**
  - Ảnh COCO là ảnh Flickr, mỗi ảnh có giấy phép CC riêng (cột `license_ref` trong `data_manifest.csv`). Nhãn COCO theo CC BY 4.0.
  - Mục đích dùng: `lab-day16-giao-duc-phi-thuong-mai`.
  - Ảnh có giấy phép **NoDerivs** được đánh `share_allowed=no` (**56/200** ảnh) và không dùng làm hình minh hoạ, vì ảnh vẽ box là bản phái sinh. 144 ảnh còn lại là `share_allowed=yes`.
  - Hình minh hoạ từ ảnh ShareAlike vẫn giữ cùng giấy phép và ghi nguồn. Ảnh NonCommercial chỉ dùng trong lab phi thương mại.
  - Không commit ảnh gốc: `data/` nằm trong `.gitignore`.
- **Mô hình:**
  - Mã torchvision theo giấy phép BSD-3-Clause. Trọng số SSDlite320 `COCO_V1` do torchvision phát hành, huấn luyện trên COCO train2017.
  - open_clip theo giấy phép MIT. Trọng số OpenAI CLIP ViT-B/32 (MIT) được huấn luyện trên dữ liệu web của OpenAI.
- **Giới hạn:**
  - COCO không phải ảnh camera xe, nên kết quả không suy rộng sang hệ thống thực (slide 37).
  - Kho chỉ có 140 ảnh, tỷ lệ lỗi toàn kho là 21/140.

### Cài đặt và chạy lại

- **Phiên bản** (lấy từ `detections.json.meta`, `clip_meta.json`, `requirements.txt`):
  - Python 3.11.6, torch 2.2.2, torchvision 0.17.2, open_clip_torch 3.3.0.
  - numpy 1.26.4, scipy 1.17.1, pandas 3.0.6. Chạy trên CPU, macOS x86_64.
- **Lệnh chạy:**
  ```bash
  python3 -m venv .venv && source .venv/bin/activate
  pip install -r requirements.txt
  bash run_all.sh        # 00_download → 09_validate, log tại evidence/extra/run_log.txt
  ```
  > Lưu ý môi trường: trên Mac Intel, bản torch mới nhất có sẵn là 2.2.2, và bản này **không tương thích NumPy 2** (`RuntimeError: Numpy is not available`). Vì vậy đã cài `numpy<2` (1.26.4). `requirements.txt` đã được ghi đè bằng `pip freeze` sau khi chạy.
- **Cấu hình:** `config.json`, gồm `seed=16`, `n_dev=60`, `k=20`, `k_dev=15`, `conf_thr=0.30`, `iou_thr=0.50`, `small_area_max=1024`, `phash_max_hamming=6`, CLIP `ViT-B-32`/`openai`.
- **Bước demo chạy lại được:** `python src/06_verify.py`. Lệnh này kiểm SHA-256 của danh sách đã khoá (`evidence/extra/selection_lock.json`), sau đó mở nhãn pool và tính lại `evidence/selected.csv` và `evidence/extra/results.json` trong vài giây.

### Đối chứng và kết quả

Hai cách được so sánh trong cùng điều kiện: **cùng kho pool 140 ảnh**, **cùng K = 20**, cùng quy tắc xác minh, và danh sách được khoá trước khi mở nhãn. Đơn vị đếm là **ảnh**, mẫu số là K = 20.

| Cách | Ảnh có lỗi mục tiêu / K | Tỷ lệ |
|---|---|---|
| Baseline: ngẫu nhiên, seed 16 | 4/20 | 20,0% |
| Proposed: `V1_lowsmall` (score_low=0.01, area_max=1024), chốt trên dev | 13/20 | 65,0% |
| Tỷ lệ lỗi toàn kho (tham chiếu) | 21/140 | 15,0% |

- **Chênh lệch:** **+45,0 điểm phần trăm**. Proposed cao gấp **3,25 lần** baseline.
- **p-value hypergeometric một phía:** đây là xác suất để 20 ảnh chọn ngẫu nhiên từ kho (N=140, M=21) chứa ≥ 13 ảnh lỗi. `results.json` ghi `0.0` vì đã làm tròn 5 chữ số, nghĩa là **p < 0,00001**. Tính đúng công thức `hypergeom.sf(12, 140, 21, 20)` cho ≈ 1,4 × 10⁻⁸.
- **Các số liệu khác:**
  - Hai danh sách trùng nhau 3 ảnh.
  - Tổng số người nhỏ bị bỏ sót trong các ảnh được chọn: baseline 35, proposed 59.
- **Bằng chứng phụ (bonus):**
  - Baseline chạy với 5 seed (16–20) được số ảnh lỗi lần lượt 4, 2, 4, 3, 6 trên 20. Tỷ lệ trung bình **19,0% ± 6,6%** (độ lệch chuẩn tổng thể).
  - **Ablation 5 biến thể trên pool.** Proposed đã được chốt trên dev **trước** khi chạy pool; bảng này chỉ để phân tích, không dùng để chọn lại phương pháp.

    | Biến thể | Ảnh lỗi / K trên pool | Tỷ lệ | hits@15 trên dev |
    |---|---|---|---|
    | `V1_lowsmall` (proposed) | 13/20 | 65% | 10/15 |
    | `V2_clip_seed` | 6/20 | 30% | 5/15 |
    | `V3_clip_text` | 6/20 | 30% | 7/15 |
    | `V4_fuse_lowsmall_clipseed` | 9/20 | 45% | 6/15 |
    | `V5_fuse_all` | 10/20 | 50% | 9/15 |

    Nhận xét: tín hiệu uncertainty (H1) mạnh hơn hẳn similarity bằng CLIP (H2). Ghép CLIP vào làm loãng tín hiệu `lowsmall`, kết quả trên dev và pool cùng xu hướng này.
  - Bảng chọn biến thể trên dev: `evidence/extra/dev_method_selection.csv`.
- **Đường dẫn bằng chứng:**
  - `evidence/selected.csv`
  - `evidence/extra/verification_details.csv`
  - `evidence/extra/selection_locked.csv` và `evidence/extra/selection_lock.json` (SHA-256 và thời điểm khoá)
  - `evidence/extra/ablation_locked.csv`
  - `evidence/extra/results.json`
  - `evidence/extra/run_log.txt`
  - `evidence/figures/results_bar.png`

![Kết quả baseline và proposed](evidence/figures/results_bar.png)

**Ảnh minh hoạ.** Chú giải màu: đỏ = người nhỏ bị bỏ sót, xanh lá = người nhỏ được phát hiện, xanh dương = dự đoán ≥ 0,30, cam = ứng viên nhỏ điểm thấp. Tất cả đều là ảnh `share_allowed=yes`.

![PROPOSED-HIT coco-000000007511](evidence/figures/PROPOSED-HIT_coco-000000007511.png)
*PROPOSED-HIT, hạng 1, `coco-000000007511`: bãi biển với 12 người nhỏ, cả 12 đều bị bỏ sót. Giấy phép CC BY-SA 2.0. Nguồn: http://farm1.staticflickr.com/51/173980729_349afaca85_z.jpg*

![PROPOSED-HIT coco-000000292225](evidence/figures/PROPOSED-HIT_coco-000000292225.png)
*PROPOSED-HIT, hạng 3, `coco-000000292225`: 1 người nhỏ ở xa, bị bỏ sót. Giấy phép CC BY 2.0. Nguồn: http://farm3.staticflickr.com/2481/3863153706_214a8c8682_z.jpg*

![PROPOSED-MISS coco-000000292908](evidence/figures/PROPOSED-MISS_coco-000000292908.png)
*PROPOSED-MISS, hạng 5, `coco-000000292908`: người lướt sóng ngược sáng, không phải người nhỏ. Giấy phép CC BY 2.0. Nguồn: http://farm6.staticflickr.com/5060/5530326316_1ae963ae28_z.jpg*

![BASELINE-HIT coco-000000282037](evidence/figures/BASELINE-HIT_coco-000000282037.png)
*BASELINE-HIT, `coco-000000282037`: 10 người nhỏ bị bỏ sót. Giấy phép CC BY-NC 2.0. Nguồn: http://farm9.staticflickr.com/8301/7742601288_016a746af3_z.jpg*

![BASELINE-MISS coco-000000383921](evidence/figures/BASELINE-MISS_coco-000000383921.png)
*BASELINE-MISS, `coco-000000383921`. Giấy phép CC BY-NC-SA 2.0. Nguồn: http://farm8.staticflickr.com/7380/9143656781_25bfc18ac1_z.jpg*

### Phân tích lỗi và bước tiếp theo

**Ca sai đã phân tích.** Proposed chọn nhầm 7 trên 20 ảnh, ở các hạng 4, 5, 14, 15, 16, 17 và 18 (xem `verification_details.csv`).

- **`PROPOSED-MISS_coco-000000292908` (hạng 5):** ảnh người lướt sóng ngược sáng lúc hoàng hôn.
  - Nhãn COCO có đúng 1 người, nhưng box của người này ≥ 32×32 nên **không tính là người nhỏ**. Vì vậy ảnh không có lỗi mục tiêu (dù detector cũng không đưa ra dự đoán nào ≥ 0,30).
  - Ảnh vẫn được xếp hạng cao vì detector sinh ra **rất nhiều box `person` nhỏ điểm thấp** (màu cam) trên vệt nắng và bọt sóng. Đây là **hard negative** (slide 15): kết cấu lặp, độ tương phản cao bị nhận nhầm thành người nhỏ ở xa.
- **Hạng 14–18:** cả 5 ảnh đều **không có người nào** trong nhãn COCO. Điểm `lowsmall` đến hoàn toàn từ dự đoán sai (FP) trên nền.
- **Hạng 4 (`coco-000000109992`):** ảnh chỉ có 1 người cỡ lớn và người này đã được phát hiện. Các box nhỏ điểm thấp là FP.

**Giới hạn:**

- IoU 0,5 rất khắt khe với box chỉ vài pixel, nên một phần "bỏ sót" có thể là dự đoán lệch vài pixel.
- Nhãn COCO có thể thiếu người rất nhỏ, khiến một số ảnh bị tính là `false` oan.
- K = 20 và kho 140 ảnh là nhỏ, khoảng tin cậy của tỷ lệ rộng. Ví dụ 13/20 có khoảng Wilson 95% vào khoảng 43–82%.
- Proposed và bước xác minh dùng **cùng một detector**. Đây là đặc trưng của khai thác lỗi theo mô hình, không phải rò rỉ nhãn: nhãn pool chỉ được mở sau khi khoá SHA-256.
- Khi nạp CLIP, open_clip cảnh báo *QuickGELU mismatch*: cấu hình `ViT-B-32` dùng GELU thường, trong khi trọng số `openai` được huấn luyện với QuickGELU. Điều này có thể làm embedding CLIP kém đi một chút, khiến V2–V5 bị đánh giá thấp. Proposed `V1` không dùng CLIP nên không bị ảnh hưởng. Theo giao thức, cấu hình **không được đổi sau khi đã xem kết quả pool**.
- Bài này **chỉ chứng minh khả năng chọn dữ liệu** (tỷ lệ tìm đúng), **không** tuyên bố tăng recall sau huấn luyện (slide 51).

**Bước tiếp theo:**

- Thêm tín hiệu bất đồng giữa 2 detector (ví dụ Faster R-CNN) để lọc các FP nền như vệt nắng hay bọt sóng.
- Lọc gần trùng trong danh sách đã chọn để tăng độ đa dạng.
- Ở vòng thử nghiệm mới (chốt trước trên dev), dùng `ViT-B-32-quickgelu` cho đúng trọng số CLIP.
- Thử trên ảnh giao thông (BDD100K/KITTI) sau khi kiểm quyền.
- Gán nhãn các ảnh đã chọn, huấn luyện lại, rồi đo recall người nhỏ trên một tập test độc lập (chưa làm trong lab này).

### Demo và đóng góp

| Thành viên | Vai trò gợi ý | Việc đã làm |
|---|---|---|
| Phạm Công Bằng (`2A202603134`) | Nghiên cứu & Code PoC | Đọc tài liệu (COCO, MobileNetV3/SSDlite, CLIP, Uncertainty Meets Diversity), đặt giả thuyết H1/H2; triển khai pipeline `src/00–05` (detect, CLIP, chốt biến thể trên dev, khoá danh sách) |
| Trần Quang Vinh (`2A202603054`) | Dữ liệu, quyền & Kiểm chứng | Lấy mẫu COCO, chia dev/pool, pHash, kiểm giấy phép từng ảnh (`data_manifest.csv`); chạy `src/06–09` (xác minh, ablation, hình minh hoạ, hoàn thiện README) |

- **Bước demo:** chạy `python src/06_verify.py` để thấy hash khớp và tính lại 4/20 với 13/20. Sau đó mở `evidence/figures/PROPOSED-MISS_coco-000000292908.png` và giải thích ca sai (hard negative vệt nắng/bọt sóng, người duy nhất không phải người nhỏ).
- **Thử thách bổ sung:** xem `evidence/extra/results.json`, gồm các mục `ablation` (5 biến thể), `baseline_multi_seed` (5 seed, 19,0% ± 6,6%) và `hypergeom_p_value_proposed` (< 0,00001).
