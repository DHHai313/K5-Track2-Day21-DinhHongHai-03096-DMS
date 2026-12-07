# Báo cáo Day 21 — DMS Nhóm `vtv24h` (`03096` · `day21-g01`)

> **Bản cập nhật TV2 + TV3 (nhánh `tv3`).** Đã điền đủ phần việc của Thành viên 2 (`c1` + Bonus) và Thành viên 3 (`c1-r2`, `c2`, `c2r`, `qc/agreement.json`, `qc/review_log.csv`, `qc/qc_form.csv` trên phần dữ liệu hiện có). Các mục đánh dấu `⟦Chờ TV1 bổ sung…⟧` cần số liệu sau khi Thành viên 1 gán xong `c3`/`c3r`, Thành viên 2 bổ sung `c1r`, và gộp toàn bộ 6+6+2 ZIP để lập `qc_summary.json` trước khi gắn tag `day21-submission`.

## 1. Dữ liệu và quyền

* Gói `day21-g01`: 3 clip 16 s, 30 fps CFR, 480 frame: `g01-c1` (`synthetic_rgb`, fatigue), `g01-c2` (`simulated_gray`,
  distraction), `g01-c3` (`synthetic_rgb`, occlusion). `simulated_gray` là ảnh xám mô phỏng, **không phải NIR**.
* 3 ảnh người thật LaPa (`c1r`, `c2r`, `c3r`) dùng theo `ATTRIBUTION.md`; không upload ra dịch vụ ngoài, không commit ảnh.
* Guideline `dms-lab-v1.1`, CVAT 2.75.0, `dms_lab` 1.1.0.

## 2. Ca khó

| Clip | Ca khó | Cách xử lý |
|---|---|---|
| `c1` fatigue | Chớp mắt ngắn vs nhắm mắt thật; ngáp. Nhắm mắt cần ≥ 16 frame liên tục, ngáp ≥ 30 frame; `true` tại `start`, `false` tại `end+1`. | Nhắm mắt 18–33 và 278–293 đúng 16 frame (`eyes_closed_event=true`, sát ngưỡng); 193–195 chỉ 3 frame (`false`); 468–479 nhắm 12 frame chạm cuối clip: `true` + `partial_event`. Ngáp 331–359 chỉ 29 frame, thiếu 1 frame so với ngưỡng 30, nên `yawn_event=false`. Frame 140–147 chỉ nhắm mắt trái: `eye=unknown`, `asymmetric`, `can_review=true`. Nói chuyện (`talk`) 71–109 không phải ngáp. |
| `c2` distraction (gray) | `gaze=phone` chỉ khi nhìn rõ điện thoại (nhìn xuống đùi là `other`), ≥ 30 frame. | Giữ nguyên bản chất `simulated_gray`. Frame `118–125` (8 frame) `outside`: đặt toàn bộ nhãn `unknown` và không nối event qua khoảng trống. Frame `55–79` nhìn xuống không rõ điện thoại → `head=down, gaze=other`; `162–180` → `head=right, gaze=mirror`; `211–228` → `head=right, gaze=side`; `376–399` → `head=front, gaze=cluster`. Đoạn nhìn điện thoại `267–295` chỉ dài `29` frame (< ngưỡng `30` frame @30fps) nên đặt `phone_event=false`; chớp mắt ngắn `331–340` (`half`–`closed`–`half`) < 16 frame nên `eyes_closed_event=false`. Toàn bộ `c2` không phát sinh flag `error`/`blocker`. |
| `c3` occlusion | Che khuất: dùng `occluded`/`unknown` + `review_reason`, không nối event qua đoạn `unknown`. | ⟦Chờ TV1 bổ sung sau khi gán `c3`⟧ |
| `c1r` (LaPa, nghiêng mặt) | Điểm má khuất giữ trong skeleton, đặt `occluded`/`outside` + `visibility_reason`. | ⟦Chờ TV2/TV1 bổ sung `c1r`: hiện ảnh `g01-c1r_lapa_3955689260_0.jpg` trong ZIP `c1` đang `0` shape (Task 14 mới có 3 ảnh synth = 150 điểm)⟧ |
| `c2r` (LaPa, bị che) | Kính/tay/tóc che điểm; chỉ gán khuôn mặt gần `(262, 302)`. | Gán đúng 1 khuôn mặt bbox `[159.0, 150.0, 358.0, 410.0]` (`face_uid=g01-c2r-drv`, đủ 7 cụm / 50 điểm trong 1 group). Do đeo kính râm che mắt và phần lông mày trái: `27` điểm `visible` (`songmui` 4/4, `moingoai` 12/12, `moitrong` 8/8, `longmayphai` 3/5) và `23` điểm `occluded` (`longmaytrai` 5/5, `mattrai` 8/8, `matphai` 8/8, `longmayphai` 2/5) kèm `visibility_reason=sunglasses`. Cả 3 cờ `VISIBILITY_MIN` đều được review `false_positive` vì vẫn bám được khung kính/hốc mắt. |
| `c3r` (LaPa, biểu cảm) | Há miệng mạnh, kiểm thứ tự `moingoai`/`moitrong`. | ⟦Chờ TV1 bổ sung sau khi gán `c3r`⟧ |

## 3. Số liệu trước / sau (mẫu số tách theo tầng)

| Tầng | Mẫu số | Flag `before` | Flag `after` | Ghi chú |
|---|---|---|---|---|
| `A_state_frames` | `960` *(hiện có `c1 + c2`; chờ `c3`)* | `0` | `0` | `952` frame visible + `8` frame `outside` (`c2`: `118–125`). Chờ TV1 bổ sung `c3` (+480 frame). |
| `A_landmark_points` | `350` *(7 ảnh / 7 mặt; chờ `c1r, c3, c3r`)* | `3` (`review`) | `3` (`review`) | `c1` (150) + `c2` (150) + `c2r` (50). `3` cờ `VISIBILITY_MIN` trên `c2r` giữ `occluded` (`sunglasses`), review `false_positive`. Cần TV2 bổ sung `c1r` (+50 điểm). |
| `B_events` | `3` *(`c1`: 2 confirmed + 1 pending; chờ `c3`)* | `1` (`review`) | `1` (`review`) | `EVENT_DURATION-af1e991e14` (`c1` `468..479`, 12 frame chạm cuối clip) là `false_positive`. `c2` có 0 event đạt ngưỡng `≥ 30` frame. |

Riêng `c1` (video + 3 ảnh synth), vòng `before` và `after` đều chỉ có 1 flag mức `review`: `EVENT_DURATION-af1e991e14` (`g01-c1` frame 468, `eyes_closed` 12 frame, `partial_end=1`). Đây là sự kiện bị cắt ở biên cuối clip; theo guideline v1.1 nhãn đúng (`true` + `partial_event`) nên đề xuất `false_positive`, không sửa nhãn; hai vòng giống nhau. Kết hợp thêm `c2` + `c2r`, tổng pipeline hiện có (`960` frame, `350` điểm, `3` event) đạt **`0 blocker`, `0 error`, `4 review`** (toàn bộ `4` cờ đã được TV3 rà soát trong `qc/review_log.csv`); phần `c3`/`c3r` và tổng kết toàn nhóm: ⟦Chờ TV1 bổ sung `c3` + TV2 bổ sung `c1r` rồi chạy lại `before`/`after` đủ 6+6 ZIP⟧.

## 4. Đồng thuận và phân xử

* `qc/agreement.json` (`work/after` `c1` vs `work/overlap` `c1-r2`, `--intersect`):
  * **States (`480` frame):** `frame_error_rate = 0.0` (`frames_any_error = 0`), đồng thuận `100%` (`Cohen's kappa = 1.0` ở mọi trường đa lớp `eye_left`, `eye_right`, `eye`, `mouth`, `eyes_closed_event`; `8` frame bất đối xứng `140–147` cả hai đều gán `eye=unknown`).
  * **Events (`eyes_closed`):** `TP = 2, FP = 0, FN = 0, F1 = 1.0`, `boundary_violations = 0` (`start_err = 0`, `end_err = 0` cho hai đoạn `18..33` và `278..293`); ca biên `468..479` được loại trừ đối xứng (`ref_pending = 1, pred_pending = 1`).
  * **Landmarks (`3` ảnh synth, `150` điểm):** `missing = 0`, `status_errors = 0`, `within_tolerance = 149/150` (ngưỡng `5 px`), **`coord_errors = 1` (`point_error_rate = 0.0067`, `NME = 0.00629`)**. Điểm lệch vượt ngưỡng nằm ở `g01-c1@143` điểm `24` (`matphai` mi trên khi nhắm mắt trái/mở mắt phải): `c1` đặt `(359.0, 228.5)`, `c1-r2` đặt `(359.5, 234.0)` (`dist = 5.52 px`); ngoài ra có sai khác nhỏ quanh `3.07–5.02 px` ở `p28` (`5.02 px`) và `p48` (`3.07 px`).
* Quy tắc phân xử: Các lớp trạng thái và sự kiện đạt đồng thuận tuyệt đối (`F1 = 1.0`, `frame_error_rate = 0.0`) nên giữ nguyên nhãn chung. Với điểm `matphai` (`p24`/`p28`) trên `g01-c1_f00143.png`, thống nhất đặt landmark đúng đường khe mi khép/mở sát giác mạc thay vì viền lông mi trên để đảm bảo nhất quán hình học và chỉ số EAR (`c1-r2` bám sát khe mi). ⟦Chờ TV1 chốt biên bản phân xử cuối nếu điều chỉnh `c1` @143⟧.

## 5. Quyết định QC và hạn chế

* Quyết định `qc_summary.json`: ⟦Chờ TV1 bổ sung `c3`/`c3r`, TV2 bổ sung `c1r` và chạy `dms_lab qc` xuất `qc_summary.json`. Theo rule QC, khi còn thiếu `c1r`/`c3` quyết định phải là `Hold` cho tới khi đủ 100% đơn vị và được kiểm tra lại⟧.
* Hạn chế: dữ liệu tổng hợp không đại diện NIR hay mặt thật; checker chỉ phát hiện vi phạm quy tắc chứ không đo accuracy so
  với gold; clip 16 s chưa đủ kết luận PERCLOS 60 s (checker Bonus chỉ cho proxy kèm `coverage`).

## 6. Bonus (A Geometry, C EAR/PERCLOS)

Chi tiết, tài liệu tham khảo và phân tích FP/FN ở [bonus/README.md](bonus/README.md). Tóm tắt: FP = 0 trên control khó
(mắt nhắm, môi khép, đổi scale, điểm bị che); recall 0,50–0,73 do các ca biên được chủ động bỏ qua. Trên dữ liệu thật của nhóm đã có (`work/after/` gồm `c1 + c2`: `960` state frame, `7` ảnh / `350` điểm landmark), cả hai checker `submission.bonus.x_geometry` và `submission.bonus.x_eye_signal` đều trả về **`flags_total = 0` (`blocker = 0, error = 0, review = 0`)**, và bộ unit test `pytest -q submission/bonus/tests` đạt **`28 passed`**. ⟦Chờ TV1 chạy lại trên `work/after/` đầy đủ sau khi gộp `c3` và `c1r`⟧.
