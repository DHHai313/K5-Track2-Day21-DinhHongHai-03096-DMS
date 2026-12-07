# Báo cáo Day 21 — DMS Nhóm `vtv24h` (`03096` · `day21-g01`)

**Phiên bản:** `CVAT 2.75.0 (TV2/TV3) & 2.81.0 (TV1), dms_lab 1.1.0, guideline dms-lab-v1.1`  
**Thành viên:** Đinh Hồng Hải (`2A202603096` — TV1 Lead), Bùi Thảo Linh (`2A202603093` — TV2), Vũ Văn Đằng (`2A202603046` — TV3).

---

## 1. Dữ liệu và quyền

* Gói `day21-g01` (`driver_id=drv-g01`): 3 clip tổng hợp CFR 30 fps, 16 s (`480` frame/clip, `CC0-synthetic`, `perm-synth-0001`): `g01-c1` (`synthetic_rgb`, fatigue), `g01-c2` (`simulated_gray`, distraction), `g01-c3` (`synthetic_rgb`, occlusion). `simulated_gray` là ảnh xám mô phỏng, **không phải NIR**.
* 3 ảnh người thật LaPa (`g01-c1r`, `g01-c2r`, `g01-c3r`, giấy phép phi thương mại giảng dạy theo `ATTRIBUTION.md`): chỉ xử lý cục bộ, không gửi lên dịch vụ ngoài, không commit ảnh/video/`.env` lên repo public.
* Toàn bộ **14 ZIP** trong `submission/exports/` (`6 before + 6 after + 2 overlap`) là annotations-only (tắt *Save images*) và đã xóa sạch `<username>`/`<email>` trong `<owner>`/`<assignee>` trước khi chạy `normalize`, `check`, `compare`.

---

## 2. Ca khó (Edge Cases) và cách xử lý

| Clip | Ca khó | Cách xử lý theo Guideline v1.1 |
|---|---|---|
| `c1` fatigue | Chớp mắt ngắn vs nhắm mắt thật (≥ 16 frame); ngáp (≥ 30 frame); `true` tại `start`, `false` tại `end+1`. | Nhắm mắt `18–33` và `278–293` đúng `16` frame (`eyes_closed_event=true`, sát ngưỡng); `193–195` chỉ `3` frame (`false`); `468–479` nhắm `12` frame chạm biên cuối clip (`true` + `partial_event`, `status=pending`). Ngáp `331–359` dài `29` frame (< 30) nên `yawn_event=false`. Frame `140–147` bất đối xứng (mắt trái nhắm, mắt phải mở) → `eye=unknown`, `review_reason=asymmetric`, `can_review=true`. `talk` `71–109` không gán ngáp. |
| `c2` distraction (`simulated_gray`) | `gaze=phone` chỉ khi nhìn rõ điện thoại (cúi nhìn đùi là `other`), ≥ 30 frame; mất mặt `outside`. | Giữ đúng modality `simulated_gray`. Frame `118–125` (`8` frame) `outside` → toàn bộ nhãn `unknown`, không nối event qua khoảng trống. `55–79` (`head=down, gaze=other`), `162–180` (`mirror`), `211–228` (`side`), `376–399` (`cluster`). Đoạn `gaze=phone` `267–295` dài `29` frame (< 30) → `phone_event=false`; chớp mắt `331–340` (< 16) → `eyes_closed_event=false`. |
| `c3` occlusion | Che khuất từng phần / toàn phần mắt & miệng; mờ hình; không nối event qua `unknown`. | Vòng `before` phát hiện 8 lỗi (`MISSING_DRIVER-f1697cd951`, 3 `EYE_AGGREGATE_MISMATCH` tại `20..39`, `170..179`, `220..249`, 4 `BAD_GROUP` trên 4 ảnh landmark) và 13 cờ `review` (`REVIEW_FLAG` tại `130..139` blur, mặc định `unknown` trên `gaze` & events). Vòng `after` sửa toàn bộ: đặt `driver_id=drv-g01`, chuẩn hóa tổng hợp `eye` (`20..29` closed 10 frame < 16 → `false`; `30..39` half; `170..179` & `220..249` occluded), đặt `yawn_event=true` cho đoạn `mouth=yawn` `290–319` (`30` frame), đặt `unknown` + `review_reason=occlusion` + `can_review=true` tại các đoạn che `70..99`, `170..179`, `220..249`, `350..389`, và bổ sung đủ 4 box `face` + `group_id=1`. |
| `c1r` (LaPa, nghiêng mặt) | Mặt quay nghiêng (tâm gần `(336, 348)`). | 50 điểm do MediaPipe FaceLandmarker chạy **cục bộ** đề xuất rồi ánh xạ sang sơ đồ 50 điểm (`face_uid=g01-c1r-drv`, `group_id=1`, ảnh không rời máy). Đạt `0 flag` ở `dms_lab check` và Bonus A (`x_geometry`); ghi nhận hạn chế là toàn bộ 50 điểm đang đặt `visible` và cần người rà kỹ thêm các điểm sát má khuất. |
| `c2r` (LaPa, bị che) | Kính râm che mắt và lông mày trái (tâm gần `(262, 302)`). | Gán 1 mặt bbox `[159.0, 150.0, 358.0, 410.0]` (`face_uid=g01-c2r-drv`, `group_id=1`): `27` điểm `visible` và `23` điểm `occluded` (`longmaytrai`, `mattrai`, `matphai`, 2 điểm `longmayphai`) kèm `visibility_reason=sunglasses`. Cả 3 cờ `VISIBILITY_MIN` đều được review `false_positive` vì bám được khung kính/hốc mắt. |
| `c3r` (LaPa, biểu cảm) | Há miệng mạnh (tâm gần `(343, 394)`). | Gán đủ 50/50 điểm `visible` (`bbox [217.1, 248.6, 455.0, 469.6]`, `face_uid=g01-c3r-drv`). Sau khi bổ sung box `face` và gom `group_id=1` (sửa `BAD_GROUP-51b7fc0c1d`), ảnh đạt `0 flag` ở cả `dms_lab check` và Bonus A (`x_geometry`). |

---

## 3. Số liệu trước / sau (`before` vs `after`, mẫu số tách riêng theo từng tầng)

| Tầng kiểm tra | Mẫu số (`sample_n`) | Lỗi xác nhận `before` | Tỉ lệ `before` | Lỗi xác nhận `after` | Tỉ lệ `after` | Ghi chú |
|---|---:|---:|---:|---:|---:|---|
| `A_state_frames` | `1432` *(1440 tổng − 8 `outside` ở `c2`)* | `480` | `33,52%` | `0` | `0,00%` | `before` lỗi `MISSING_DRIVER`, `EYE_AGGREGATE_MISMATCH` (`60`f), `REVIEW_FLAG` (`10`f), mặc định `unknown` toàn clip `c3`. `after`: `0 error`. |
| `A_landmark_points` | `600` *(12 ảnh × 50 điểm)* | `200` | `33,33%` | `0` | `0,00%` | `before`: 4 ảnh `c3`/`c3r` thiếu box `face` & `group_id=0` (`BAD_GROUP`). `after`: đủ `12/12` mặt, `600/600` điểm; `9` cờ `VISIBILITY_MIN` (`3` trên `c2r`, `6` trên `c3`) đã review `false_positive`. |
| `B_events` | `4` *(`3` confirmed + `1` pending)* | `1` | `25,00%` | `0` | `0,00%` | `before` bỏ sót `yawn` `290..319` (`30`f) trên `c3` do để `yawn_event=unknown`. `after` đủ 4 event; `1` cờ `EVENT_DURATION-af1e991e14` (`c1` `468..479`, `pending`) review `false_positive`. |

* **Tổng số flag tự động (`dms_lab check`):**
  * `before`: **`25 flags`** (`0 blocker`, **`8 error`**, `17 review`).
  * `after`: **`10 flags`** (`0 blocker`, **`0 error`**, `10 review` — toàn bộ 10 cờ `review` còn lại gồm `1 EVENT_DURATION` pending + `9 VISIBILITY_MIN` trên các cụm che khuất đều đã được rà soát và ghi rõ `status=false_positive` cùng bằng chứng trong [qc/review_log.csv](qc/review_log.csv)).
* **Các lỗi tiêu biểu đã sửa (`fixed` trong `qc/review_log.csv`):** `MISSING_DRIVER-f1697cd951`, `EYE_AGGREGATE_MISMATCH-0bfa6f5db2`, `EYE_AGGREGATE_MISMATCH-8a8d88aea8`, `EYE_AGGREGATE_MISMATCH-0a5c879a08`, `REVIEW_FLAG-b6c1a17e5e`, `EVENT_UNKNOWN-c4cb33e78f`, `UNKNOWN_NO_REASON-fbe65c5c0c`, `BAD_GROUP-eabaa8982c`, `BAD_GROUP-74f2862b7a`, `BAD_GROUP-aa3873cf39`, `BAD_GROUP-51b7fc0c1d`.

---

## 4. Đồng thuận độc lập (`overlap`) và phân xử bất đồng

* **Thiết kế độc lập:** TV2 (Bùi Thảo Linh) gán `g01-c1`; TV3 (Vũ Văn Đằng) gán độc lập `g01-c1 --replica 2` (`overlap`) và xuất xong 2 ZIP `-r2` trước khi tiếp cận nhãn của TV2. TV1 (Đinh Hồng Hải — không gán `c1`) đóng vai **trọng tài trung lập (Adjudicator)**.
* **Kết quả `qc/agreement.json` (`compare --ref work/after --pred work/overlap --intersect`):**
  * **States (`480` frame):** `frame_error_rate = 0,0` (`0/480` frame lệch), đồng thuận `100%` (`Cohen's kappa = 1,0` trên `eye_left`, `eye_right`, `eye`, `mouth`, `eyes_closed_event`; cả hai đều đặt `eye=unknown` trên `8` frame bất đối xứng `140–147`).
  * **Events (`eyes_closed`):** `TP = 2, FP = 0, FN = 0, F1 = 1,0`, `boundary_violations = 0` (`start_err = 0, end_err = 0` cho `18..33` và `278..293`); ca chạm biên `468..479` khớp đối xứng (`ref_pending = 1, pred_pending = 1`).
  * **Landmarks (`3` ảnh synth, `150` điểm):** `missing = 0`, `status_errors = 0`, `within_tolerance = 149/150` (ngưỡng `5 px`), **`coord_errors = 1` (`point_error_rate = 0,0067`, `NME = 0,00629`)**. Điểm duy nhất vượt ngưỡng là `g01-c1@143` điểm `p24` (`matphai` mi trên): `c1` đặt `(359.0, 228.5)`, `c1-r2` đặt `(359.5, 234.0)` (`dist = 5,52 px`).
* **Quyết định phân xử (TV1 Adjudicator):** Giữ nguyên toàn bộ nhãn state/event do đồng thuận tuyệt đối (`F1 = 1,0`). Với sai khác `5,52 px` tại `p24` (`g01-c1@143`), thống nhất quy tắc đặt điểm mi mắt bám sát đường khe mi thay vì viền lông mi ngoài để ổn định phép đo EAR; do chỉ lệch `0,52 px` ngoài dung sai trên `1/150` điểm (`NME = 0,0063`) và không gây lỗi hình học hay mâu thuẫn EAR (`x_geometry = 0`, `x_eye_signal = 0`), chốt `reference_ok = true`.

---

## 5. Quyết định QC và phân tích hạn chế

* **Quyết định từ [qc/qc_summary.json](qc/qc_summary.json):**
  * Trước khi sửa (`before`): **`Rework (batch)`** — tỷ lệ lỗi xác nhận vượt ngưỡng `10%` ở cả 3 tầng (`A_state_frames`: `33,52%`, `A_landmark_points`: `33,33%`, `B_events`: `25,00%`).
  * Sau khi sửa (`after`): **`Release`** — tỷ lệ lỗi xác nhận `0,0%` (`≤ 5%`) ở cả 3 tầng, `0 blocker`, `0 error`, không còn lỗi nghiêm trọng chưa phân xử, đã hoàn tất phân xử độc lập (`reference_ok=true`) và phiếu kiểm [qc/qc_form.csv](qc/qc_form.csv).
  * *Lưu ý kèm quyết định:* Quyết định chỉ có giá trị trên mẫu kiểm của bài lab, không phải tuyên bố đạt chuẩn sản phẩm hay Euro NCAP.
* **Phân tích hạn chế:**
  1. Dữ liệu video và 9/12 ảnh là hoạt hình tổng hợp (`synthetic_rgb`/`simulated_gray`), không phản ánh nhiễu quang học, phản xạ kính hay đặc tính camera NIR thật trong khoang xe.
  2. Checker nền và checker Bonus chỉ kiểm tra tính nhất quán quy tắc/hình học/tín hiệu mắt, không dùng gold nên không đo độ chính xác tuyệt đối (`accuracy: not_evaluated`).
  3. Độ dài mỗi clip là `16 s` (`480` frame), chỉ đủ tính **PERCLOS proxy** kèm `coverage`, **không được diễn giải như PERCLOS chuẩn `60 s`**.
  4. Ảnh `g01-c1r` sử dụng đề xuất MediaPipe cục bộ cho 50 điểm nên chưa đánh dấu `occluded` các điểm má khuất trên ảnh quay nghiêng; cần bổ sung bước rà trực quan trên CVAT trong quy trình production.

---

## 6. Bonus (Hướng A — Geometry & Hướng C — Eye Signal)

Chi tiết thiết kế, 3 tài liệu tham khảo (Soukupová & Čech 2016, Dinges & Grace 1998, de Berg et al.), và phân tích FP/FN nằm ở [bonus/README.md](bonus/README.md) và [bonus/results.md](bonus/results.md):
* **Unit test:** `python -m pytest -q submission/bonus/tests` đạt **`28 passed`**.
* **Benchmark tổng hợp (680 ca):** `FP = 0` trên mọi control khó (mắt nhắm, môi khép, đổi tỉ lệ `0,4×–2,5×`, điểm bị che, vùng xám EAR); `Precision = 1,000`, `Recall = 0,500–0,733` (giải thích rõ 3 nhóm FN do ngưỡng bảo thủ tránh FP).
* **Chạy trên dữ liệu thật đầy đủ của nhóm (`work/after/`: `1440` frame, `600` điểm, `12` mặt):** Cả `submission.bonus.x_geometry` và `submission.bonus.x_eye_signal` đều trả về **`0 flag`** (`blocker = 0, error = 0, review = 0`), xác nhận không có cạnh tự cắt, không có điểm môi trong lệch ngoài, và tín hiệu EAR/PERCLOS nhất quán hoàn toàn với nhãn trạng thái mắt.
