# Bonus — Hướng A (Geometry) và Hướng C (Eye signal: EAR / PERCLOS)

Tác giả: Thành viên 2. Cả hai checker **chỉ đọc** (không sửa export hay CSV đã normalize), implement
`dms_lab.student_extensions.Extension`, rule ID có tiền tố `X_`.

## Chạy lại

Chạy từ gốc repo, sau khi đã có `work/after/` từ `normalize`:

```powershell
python -m dms_lab.student_extensions.run --module submission.bonus.x_geometry   --input work/after --out reports/x_geometry
python -m dms_lab.student_extensions.run --module submission.bonus.x_eye_signal --input work/after --out reports/x_eye
python -m pytest -q submission/bonus/tests            # 28 test (valid + invalid)
python -m submission.bonus.evaluate --out submission/bonus/results.md   # bảng Precision / Recall
```

## Rule

| Rule | Hướng | Phát hiện | Tránh báo nhầm |
|---|---|---|---|
| `X_GEOM_CROSSING` | A | 2 cạnh **không kề nhau** của cụm đóng (`mattrai`, `matphai`, `moingoai`, `moitrong`) cắt nhau thật sự (đảo ID) | Chạm đầu mút / chồng cộng tuyến (mắt nhắm, môi khép) không tính là cắt; sai số = 1 % khoảng cách 2 khoé mắt ngoài |
| `X_GEOM_INNER_OUTSIDE` | A | Điểm `moitrong` *visible* nằm ngoài đa giác `moingoai` | Cho phép nằm trên biên ≤ 2 % khoảng cách 2 khoé mắt ngoài; bỏ qua nếu `moingoai` thiếu điểm visible |
| `X_EAR_CONFLICT` | C | EAR từ landmark mâu thuẫn nhãn `eye_left`/`eye_right` cùng `source_frame`: nhãn `open` mà EAR < 0,15, hoặc `closed` mà EAR > 0,22 | Vùng xám 0,15–0,22 và nhãn `half`/`occluded`/`unknown` không bao giờ bị flag; điểm không `visible` hoặc mẫu số < 2 px → EAR = `None`, bỏ qua |
| `X_PERCLOS_INSUFFICIENT` | C | Coverage khung có nhãn `eye` ∈ {open, half, closed} và `visible_track=1` < 80 % | Mẫu số rỗng → PERCLOS = `None`, không báo |
| `X_PERCLOS_HIGH` | C | PERCLOS proxy ≥ 0,15 khi coverage ≥ 80 % (chỉ là chỉ báo buồn ngủ, mức `review`) | — |

Mọi ngưỡng hình học được chuẩn hoá theo **khoảng cách hai khoé mắt ngoài (điểm 14 và 26)**, không dùng pixel cố định;
test `test_valid_scale_invariance` kiểm ở scale 0,4× / 1× / 2,5×.

**EAR** (Soukupová & Čech, 2016): `EAR = (|p2−p6| + |p3−p5|) / (2·|p1−p4|)`, ánh xạ lên 8 điểm mí bằng
`cfg.skeleton_raw["ear"]` (mắt trái: góc 14–18, cặp 15–21 và 17–19; mắt phải: góc 22–26, cặp 23–29 và 25–27).
EAR chỉ tính được tại **ảnh landmark** (anchor frame) nên chỉ đối chiếu với nhãn state cùng `source_frame`; ảnh người
thật LaPa không có nhãn state nên được bỏ qua.

**PERCLOS proxy** = số khung `eye=closed` / số khung dùng được. Chuẩn PERCLOS dùng cửa sổ 60 s, clip lab chỉ 16 s
(480 frame) nên đây chỉ là *proxy* và luôn kèm `coverage`; không dùng để kết luận mức buồn ngủ.

## Tài liệu tham khảo

1. T. Soukupová, J. Čech, *Real-Time Eye Blink Detection using Facial Landmarks*, CVWW 2016 (định nghĩa EAR, ngưỡng ≈ 0,2).
2. D. F. Dinges, R. Grace, *PERCLOS: A Valid Psychophysiological Measure of Alertness*, FHWA-MCRT-98-006, 1998
   (PERCLOS = tỷ lệ thời gian mắt nhắm ≥ 80 % trong cửa sổ 60 s).
3. M. de Berg et al., *Computational Geometry* — kiểm tra giao đoạn thẳng bằng dấu định hướng (orientation test) và
   point-in-polygon (ray casting).

## Thực nghiệm (Precision / Recall)

Dữ liệu: khuôn mặt tổng hợp từ `synth.py` (chỉ toạ độ, **không** dùng ảnh/mặt thật), seed 21, 40 mẫu mỗi mẫu lỗi. Mỗi
case *positive* mang đúng một lỗi gieo; *control* là mặt hợp lệ khó (nhắm mắt/khép môi + nhiễu, đổi scale, điểm bị che,
nhãn `half`, EAR vùng xám). Chi tiết ở [results.md](results.md).

| Rule | cases | TP | FP | FN | Precision | Recall |
|---|---|---|---|---|---|---|
| `X_GEOM_CROSSING` | 240 | 88 | 0 | 32 | 1,000 | 0,733 |
| `X_GEOM_INNER_OUTSIDE` | 120 | 40 | 0 | 40 | 1,000 | 0,500 |
| `X_EAR_CONFLICT` | 320 | 80 | 0 | 40 | 1,000 | 0,667 |

### Phân tích False Positive / False Negative

* **FP = 0 trên mọi control**, kể cả mắt nhắm / môi khép (đoạn cộng tuyến), nhiễu 0,2 % khoảng cách khoé mắt, scale 0,4–2,5×,
  điểm bị che. Đây là mục tiêu thiết kế: checker là hàng đợi review, FP gây tốn công người soát hơn là FN.
* **FN `X_GEOM_CROSSING` (32)**: toàn bộ là *đảo hai ID liền kề trên cùng một mí/viền* (ví dụ 15↔16, 24↔25, 34↔35). Hai điểm
  gần như thẳng hàng nên không tạo cạnh cắt thật sự. Cần luật bổ sung (đơn điệu theo trục x trong một mí) — chưa làm.
* **FN `X_GEOM_INNER_OUTSIDE` (40)**: điểm môi trong lệch ra ngoài chỉ 1,5 % khoảng cách khoé mắt — nằm trong dung sai 2 %, bỏ qua
  có chủ đích. Hạ dung sai sẽ tăng recall nhưng có nguy cơ FP khi môi khép (điểm nằm đúng trên biên).
* **FN `X_EAR_CONFLICT` (40)**: nhãn `closed` nhưng EAR 0,17–0,21 (vùng xám) không bị flag. Vùng xám tránh FP khi
  chớp mắt/mắt nheo, đổi lại giảm recall; ngưỡng cố định 0,15/0,22 chưa thích nghi theo từng người.
* **Hạn chế chung**: số liệu trên là dữ liệu tổng hợp do chính tác giả gieo lỗi nên Precision/Recall phản ánh thiết kế
  chứ không phải độ chính xác trên nhãn thật; chưa đo thời gian review.

## Ch\u1ea1y tr\u00ean nh\u00e3n th\u1eadt c\u1ee7a g01-c1 (work/after)

C\u1ea3 hai checker ch\u1ea1y tr\u00ean exports/after c\u1ee7a g01-c1 (480 frame state, 3 \u1ea3nh landmark synth) cho **0 flag**: kh\u00f4ng c\u00f3 c\u1ea1nh c\u1eaft, m\u00f4i trong n\u1eb1m trong m\u00f4i ngo\u00e0i, EAR nh\u1ea5t qu\u00e1n v\u1edbi nh\u00e3n m\u1eaft (g\u1ed3m frame 143: m\u1eaft tr\u00e1i nh\u1eafm, m\u1eaft ph\u1ea3i m\u1edf). PERCLOS proxy c\u1ee7a c1 = 47/480 = 0,098 (coverage 1,0) < 0,15 n\u00ean kh\u00f4ng b\u00e1o X_PERCLOS_HIGH. \u0110\u00e2y l\u00e0 k\u1ebft qu\u1ea3 tr\u00ean m\u1ed9t clip n\u00ean ch\u1ec9 x\u00e1c nh\u1eadn kh\u00f4ng c\u00f3 FP tr\u00ean d\u1eef li\u1ec7u th\u1eadt, kh\u00f4ng \u0111o \u0111\u01b0\u1ee3c recall.

