# Báo cáo Day 21 — DMS `day21-g01`

> **Bản nháp của Thành viên 2.** Các mục đánh dấu `⟦…⟧` cần số liệu thật từ CVAT / `reports/` / `qc/` của nhóm;
> chưa điền để không bịa số. Thay hết `⟦…⟧` trước khi gắn tag `day21-submission`.

## 1. Dữ liệu và quyền

* Gói `day21-g01`: 3 clip 16 s, 30 fps CFR, 480 frame: `g01-c1` (`synthetic_rgb`, fatigue), `g01-c2` (`simulated_gray`,
  distraction), `g01-c3` (`synthetic_rgb`, occlusion). `simulated_gray` là ảnh xám mô phỏng, **không phải NIR**.
* 3 ảnh người thật LaPa (`c1r`, `c2r`, `c3r`) dùng theo `ATTRIBUTION.md`; không upload ra dịch vụ ngoài, không commit ảnh.
* Guideline `dms-lab-v1.1`, CVAT 2.75.0, `dms_lab` 1.1.0.

## 2. Ca khó

| Clip | Ca khó | Cách xử lý |
|---|---|---|
| `c1` fatigue | Chớp mắt ngắn vs nhắm mắt thật; ngáp. Nhắm mắt cần ≥ 16 frame liên tục, ngáp ≥ 30 frame; `true` tại `start`, `false` tại `end+1`. | ⟦ví dụ frame + issue_id⟧ |
| `c2` distraction (gray) | `gaze=phone` chỉ khi nhìn rõ điện thoại (nhìn xuống đùi là `other`), ≥ 30 frame. | ⟦…⟧ |
| `c3` occlusion | Che khuất: dùng `occluded`/`unknown` + `review_reason`, không nối event qua đoạn `unknown`. | ⟦…⟧ |
| `c1r` (LaPa, nghiêng mặt) | Điểm má khuất giữ trong skeleton, đặt `occluded`/`outside` + `visibility_reason`. | ⟦…⟧ |
| `c2r` (LaPa, bị che) | Kính/tay/tóc che điểm; chỉ gán khuôn mặt gần `(262, 302)`. | ⟦…⟧ |
| `c3r` (LaPa, biểu cảm) | Há miệng mạnh, kiểm thứ tự `moingoai`/`moitrong`. | ⟦…⟧ |

## 3. Số liệu trước / sau (mẫu số tách theo tầng)

| Tầng | Mẫu số | Flag `before` | Flag `after` | Ghi chú |
|---|---|---|---|---|
| `A_state_frames` | ⟦…⟧ | ⟦…⟧ | ⟦…⟧ | ⟦…⟧ |
| `A_landmark_points` | ⟦…⟧ | ⟦…⟧ | ⟦…⟧ | ⟦…⟧ |
| `B_events` | ⟦…⟧ | ⟦…⟧ | ⟦…⟧ | ⟦…⟧ |

Các lỗi đã sửa (kèm `issue_id` từ `qc/review_log.csv`): ⟦…⟧.

## 4. Đồng thuận và phân xử

* `qc/agreement.json` (`c1` vs `c1-r2`): ⟦số liệu⟧.
* Quy tắc phân xử: ⟦ghi theo kết quả phiên phân xử với Thành viên 1 và 3⟧.

## 5. Quyết định QC và hạn chế

* Quyết định `qc_summary.json`: ⟦Release / Hold / Rework + lý do⟧.
* Hạn chế: dữ liệu tổng hợp không đại diện NIR hay mặt thật; checker chỉ phát hiện vi phạm quy tắc chứ không đo accuracy so
  với gold; clip 16 s chưa đủ kết luận PERCLOS 60 s (checker Bonus chỉ cho proxy kèm `coverage`).

## 6. Bonus (A Geometry, C EAR/PERCLOS)

Chi tiết, tài liệu tham khảo và phân tích FP/FN ở [bonus/README.md](bonus/README.md). Tóm tắt: FP = 0 trên control khó
(mắt nhắm, môi khép, đổi scale, điểm bị che); recall 0,50–0,73 do các ca biên được chủ động bỏ qua. Số liệu trên dữ liệu
tổng hợp gieo lỗi, chưa đo trên nhãn thật của nhóm ⟦cập nhật khi chạy trên `work/after/`⟧.
