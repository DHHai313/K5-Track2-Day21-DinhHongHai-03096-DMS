# Bảng Phân Công Chi Tiết — Day 21: DMS Annotation & Quality Lab (Nhóm 3 Thành Viên · Gói `day21-g01`)

> **Mục tiêu:** Hoàn thành toàn bộ quy trình gán nhãn, kiểm tra chất lượng 2 vòng (`before` → `after`), đo đồng thuận độc lập (`overlap`), lập báo cáo, làm Bonus (nếu kịp) và nộp repo public gắn tag `day21-submission` lên LMS trước **23:59 ngày làm lab (UTC+7)**.

---

## 1. Thông tin gói đề `day21-g01` & Quy tắc chung bắt buộc

| Thông số | Giá trị cố định cho nhóm `day21-g01` |
|---|---|
| `driver_id` (trên track `face_state`) | `drv-g01` |
| `role` (trên `face_state` và box `face`) | `driver` |
| `face_uid` (trên box `face` ở task landmark) | `<clip_id>-drv` (ví dụ: `g01-c1-drv`, `g01-c1r-drv`, `g01-c2-drv`, `g01-c2r-drv`, `g01-c3-drv`, `g01-c3r-drv`) |
| Phiên bản chuẩn ghi trong báo cáo | `CVAT 2.75.0, dms_lab 1.1.0, guideline dms-lab-v1.1` |
| Độ dài mỗi clip | 16 giây · CFR 30 fps · 480 frame (`0` → `479`) |

### Quy tắc đỏ (vi phạm = Hold / 0 điểm)
1. **Độc lập tuyệt đối cho bản overlap (`c1-r2`):** Thành viên 3 phải hoàn thành và xuất xong 2 ZIP `g01-c1` bản `--replica 2` **trước khi** xem bất kỳ nhãn, ảnh chụp màn hình hay file ZIP `g01-c1` nào của Thành viên 2.
2. **Bảo mật dữ liệu & giấy phép LaPa:** Tuyệt đối **không** commit ảnh (`.png`/`.jpg`), video (`.mp4`), `day21-g01-package.zip`, hay `.env` lên Git. **Không** upload 3 ảnh người thật LaPa lên dịch vụ AI ngoài hay chia sẻ công khai. Không tra cứu nhãn gốc LaPa.
3. **Sạch PII trước khi `normalize`:** Mọi file ZIP gửi nhau phải là **annotations-only** (tắt *Save images*), và xóa email/tên thật trong thẻ `<owner>`/`<assignee>` của `annotations.xml` trước khi chạy `normalize`, `check`, `compare`.
4. **Git email ẩn danh:** Cả 3 thành viên cấu hình `git config user.email` bằng email `noreply` của GitHub trong repo clone.

---

## 2. Tổng quan phân vai cho 3 thành viên

Thiết kế phân vai này đảm bảo:
* **Khối lượng cân bằng (~2,5–3 giờ/người)** và đủ **3 thành viên khác nhau** để đạt trọn 2/2 điểm bảng Đóng góp trong `submission/README.md`.
* **`c1` gốc (TV2)** và **`c1-r2` độc lập (TV3)** do 2 người tách biệt gán; **Trưởng nhóm (TV1)** không gán `c1` nên đóng vai **Trọng tài trung lập (Adjudicator)** khi phân xử bất đồng.

| Thành viên | Vai trò chính | Nhiệm vụ CVAT (Gán nhãn) | Nhiệm vụ Kỹ thuật / QC / Báo cáo | Ước tính |
|---|---|---|---|---|
| **Thành viên 1 (Trưởng nhóm)** | **Lead · Annotator C (`c3`) · Data Engineer · Trọng tài (`Adjudicator`) · Chốt nộp** | **1 clip gốc:** `g01-c3` (`synthetic_rgb`, kịch bản `occlusion`) + 3 ảnh synth + 1 ảnh thật `c3r` | Quản trị repo fork public & quyền push; gom 6+6+2 ZIP & lọc PII; chạy pipeline `normalize`/`check`/`compare`/`qc`; làm trọng tài phân xử bất đồng `c1` vs `c1-r2`; chốt `qc_summary.json`; kiểm duyệt `submission/`, commit, gắn tag `day21-submission` & nộp LMS | ~2 giờ 30 phút |
| **Thành viên 2** | **Annotator A (`c1` gốc) · Report Writer · Bonus Engineer** | **1 clip gốc:** `g01-c1` (`synthetic_rgb`, kịch bản `fatigue`) + 3 ảnh synth + 1 ảnh thật `c1r` | Sửa lỗi `c1` sau review; tham gia giải trình bất đồng `c1`; chủ trì viết `submission/README.md` và `submission/report.md` (1–2 trang); triển khai **1–2 hướng Bonus** (A — Geometry và/hoặc B — Temporal / C — EAR) trong `submission/bonus/` | ~2 giờ 45 phút |
| **Thành viên 3** | **Annotator độc lập (`c1-r2`) · Annotator B (`c2` gốc) · Reviewer (`review_log` & `qc_form`)** | **2 bộ task:**<br>1) `g01-c1 --replica 2` (video + 3 ảnh synth, **làm trước tiên, độc lập**)<br>2) `g01-c2` (`simulated_gray`, kịch bản `distraction`) + 3 ảnh synth + 1 ảnh thật `c2r` | Sửa lỗi `c2` sau review; mở `reports/before/report.html` soát flag và chủ trì điền `qc/review_log.csv` (≥ 3 flag có bằng chứng); tham gia phân xử `c1-r2`; chủ trì điền phiếu kiểm `qc/qc_form.csv` (A1–A8, B1–B7 cho từng clip) | ~2 giờ 45 phút |

*(Ghi chú: Cả 3 thành viên đều có thể dùng AI chat/coding agent hỗ trợ tra guideline, đọc CSV/JSON/XML flag, chạy script lọc PII, viết code Bonus và soạn báo cáo — **trừ việc upload ảnh/video thật LaPa ra dịch vụ ngoài**.)*

---

## 3. Chi tiết công việc & lệnh thực thi cho từng thành viên

### Setup chung cho cả 3 máy (0:00 – 0:15)
Mỗi thành viên thực hiện tại **thư mục gốc của repo đã clone** (lưu ý: giải nén `day21-g01-package.zip` **ngay bên trong thư mục gốc repo**, tạo ra `data/manifests/` và `data/prepared/`):

```powershell
# 1. Cấu hình Git dùng email noreply
git config user.name "TEN_HIEN_THI"
git config user.email "EMAIL_NOREPLY_GITHUB"

# 2. Tạo môi trường ảo, cài thư viện, tạo .env và giải nén gói đề vào gốc repo
py -3.11 -m venv .venv
$env:Path = "$((Resolve-Path '.venv\Scripts').Path);$env:Path"
python -m pip install -r requirements.txt
if (-not (Test-Path -LiteralPath '.env')) { Copy-Item -LiteralPath '.env.example' -Destination '.env' }
Expand-Archive -LiteralPath 'day21-g01-package.zip' -DestinationPath '.'

# 3. Điền CVAT_HOST=http://localhost:8080 và CVAT_TOKEN vào .env, sau đó kiểm tra:
python -m dms_lab prepare --manifest data/manifests/clips.csv --out data/prepared --seed 21
python -m dms_lab preflight --config config/lab.yaml --cvat on
# Yêu cầu: 0 FAIL và [PASS] CVAT auth
```

---

### A. Thành viên 1 — Trưởng nhóm (`c3` + Data Engineer + Trọng tài + Nộp bài)

#### 1. Quản trị bước đầu (trước khi bắt đầu gán)
- [ ] Kiểm tra tên repo fork public có đúng quy ước lớp (`K5-<LevelHoacLop>-Track2-DAY21-<TenNhom>-DMS`) không; mời **Thành viên 2** và **Thành viên 3** quyền `Write/Push` vào fork.
- [ ] Gửi `day21-g01-package.zip` cho TV2 và TV3 qua kênh riêng (Zalo/Discord/Drive nội bộ).
- [ ] Di chuyển/giải nén `data/` vào **đúng gốc repo** (tránh để `data/` nằm ngoài repo).

#### 2. Gán nhãn CVAT — Clip `g01-c3`
```powershell
python -m dms_lab create-tasks --clips c3          # Dry-run kiểm tra tên task
python -m dms_lab create-tasks --clips c3 --apply  # Tạo 2 task: state-g01-c3 và landmark-g01-c3
```
- **Video `day21-g01-state-g01-c3` (`simulated` RGB, kịch bản `occlusion`):**
  - 1 track `face_state`, `role=driver`, `driver_id=drv-g01`. Chú ý các đoạn che khuất (khẩu trang/kính/tay che): **không đoán bừa**, dùng `occluded`/`unknown` + đặt `review_reason` và bật `can_review`. Không nối event qua đoạn `unknown`/`outside`.
- **Landmark `day21-g01-landmark-g01-c3` (4 ảnh):**
  - 3 ảnh tổng hợp: `g01-c3_f00095.png`, `g01-c3_f00170.png`, `g01-c3_f00217.png` → `face_uid=g01-c3-drv`.
  - 1 ảnh thật LaPa: `g01-c3r_lapa_3499930831_0.jpg` (biểu cảm mạnh/há miệng) → chỉ gán khuôn mặt có tâm gần **`(343, 394)`**, rộng ~`302 px`, đặt `face_uid=g01-c3r-drv`.
- Xuất lượt 1:
```powershell
python -m dms_lab export --out exports/before
```

#### 3. Data Engineer — Pipeline vòng `before`, `after`, `overlap` và `qc`
- **Vòng `before` (1:15 – 1:35):**
  1. Gom đủ **6 ZIP** vào `exports/before/` (2 ZIP của TV2 `c1`, 2 ZIP của TV3 `c2`, 2 ZIP của TV1 `c3`).
  2. Kiểm tra từng ZIP không chứa ảnh và **xóa email/tên thật trong `<owner>`/`<assignee>`** của `annotations.xml`.
  3. Chạy kiểm tra gộp (đảm bảo **không còn** dòng `NOTE "not in these exports"`):
  ```powershell
  python -m dms_lab normalize --input exports/before --out work/before
  python -m dms_lab check --input work/before --out reports/before
  ```
  4. Gửi `reports/before/issues.csv` và `reports/before/report.html` cho TV3 (Reviewer) và TV2.
- **Sửa lỗi `c3` + Vòng `after` (1:55 – 2:20):**
  1. Sửa các flag `confirmed` của `c3` trên CVAT, Save, xuất ra `exports/after/`.
  2. Nhận 2 ZIP `after` của `c1` (từ TV2) và 2 ZIP `after` của `c2` (từ TV3) → gom đủ **6 ZIP mới** vào `exports/after/`, làm sạch PII rồi chạy:
  ```powershell
  python -m dms_lab normalize --input exports/after --out work/after
  python -m dms_lab check --input work/after --out reports/after
  ```
- **Overlap & Phân xử (2:20 – 2:35):**
  1. Nhận 2 ZIP `-r2` từ TV3 đặt vào `exports/overlap/`, làm sạch PII rồi chạy:
  ```powershell
  python -m dms_lab normalize --input exports/overlap --out work/overlap
  python -m dms_lab compare --ref work/after --pred work/overlap --intersect --out qc/agreement.json
  ```
  2. Đọc `qc/agreement.json`, làm **trọng tài trung lập** cùng TV2 và TV3 phân xử các khung/điểm bất đồng giữa `c1` và `c1-r2`, ghi tóm tắt kết quả phân xử chuyển cho TV2 đưa vào `report.md`.
- **Chốt quyết định QC (2:35 – 2:45):**
  1. Lập `qc/qc_input_before.yaml` và `qc/qc_input_after.yaml` (nhập đúng mẫu số từng tầng riêng: `A_state_frames`, `A_landmark_points`, `B_events`, **không cộng gộp mẫu số**).
  2. Chạy lệnh sinh quyết định và mẫu phiếu QC:
  ```powershell
  python -m dms_lab qc --input qc/qc_input_after.yaml --before qc/qc_input_before.yaml --out qc/qc_summary.json
  python -m dms_lab qc --form-template qc/qc_form.csv
  ```
  3. Gửi `qc/qc_form.csv` cho TV3 điền xong rồi rà soát lại.

#### 4. Gom `submission/`, Tag & Nộp LMS (2:45 – 3:00)
```powershell
New-Item -ItemType Directory -Force -Path 'submission/manifest','submission/exports','submission/normalized','submission/qc' | Out-Null
Copy-Item -LiteralPath 'data/manifests/clips.csv','data/manifests/frame_map.csv' -Destination 'submission/manifest'
Copy-Item -LiteralPath 'exports/before','exports/after','exports/overlap' -Destination 'submission/exports' -Recurse -Force
Copy-Item -Path 'work/after/*' -Destination 'submission/normalized' -Force
Copy-Item -LiteralPath 'reports/before','reports/after' -Destination 'submission/qc' -Recurse -Force
Copy-Item -LiteralPath 'qc/review_log.csv','qc/agreement.json','qc/qc_form.csv','qc/qc_summary.json' -Destination 'submission/qc'
```
- Nhận `submission/README.md`, `submission/report.md` và `submission/bonus/` (nếu có) từ TV2.
- Soát danh sách file chuẩn bị commit (tuyệt đối không có ảnh/video/`.env`/`data/`):
```powershell
git add -- submission
git diff --cached --name-only
git commit -m "Day 21 submission"
git push
git tag day21-submission
git push origin day21-submission
```
- Mở fork trên GitHub kiểm tra tag `day21-submission` trỏ đúng commit cuối, rồi nộp link fork public tại mục **Day 21** trên LMS.

---

### B. Thành viên 2 — Annotator A (`c1` gốc) + Report & Bonus Engineer

#### 1. Gán nhãn CVAT — Clip `g01-c1` (0:15 – 1:15)
```powershell
python -m dms_lab create-tasks --clips c1          # Dry-run
python -m dms_lab create-tasks --clips c1 --apply  # Tạo state-g01-c1 và landmark-g01-c1
```
- **Video `day21-g01-state-g01-c1` (`synthetic_rgb`, kịch bản `fatigue`):**
  - 1 track `face_state`, `role=driver`, `driver_id=drv-g01`.
  - Chú ý đặc biệt kịch bản buồn ngủ (`fatigue`): phân biệt chớp mắt ngắn (< 16 frame → `eyes_closed_event=false`) với `eyes_closed` thật (**≥ 16 frame** liên tục `eye=closed`), và `yawn` thật (**≥ 30 frame** liên tục `mouth=yawn`). Đặt `true` tại `start`, `false` tại **`end + 1`**.
- **Landmark `day21-g01-landmark-g01-c1` (4 ảnh):**
  - 3 ảnh tổng hợp: `g01-c1_f00024.png`, `g01-c1_f00143.png`, `g01-c1_f00292.png` → `face_uid=g01-c1-drv`.
  - 1 ảnh thật LaPa: `g01-c1r_lapa_3955689260_0.jpg` (mặt quay nghiêng) → chỉ gán khuôn mặt có tâm gần **`(336, 348)`**, rộng ~`189 px`, đặt `face_uid=g01-c1r-drv`. Các điểm bên má khuất giữ nguyên trong skeleton, đặt `occluded`/`outside` + `visibility_reason`.
- Tự kiểm cục bộ và gửi **2 ZIP** `before` cho Trưởng nhóm (không chia sẻ cho TV3 trước khi TV3 export xong `c1-r2`!):
```powershell
python -m dms_lab export --out exports/before
python -m dms_lab normalize --input exports/before --out work/before
python -m dms_lab check --input work/before --out reports/before
```

#### 2. Sửa lỗi `c1` (1:45 – 2:10)
- Nhận danh sách flag `confirmed` của `c1` từ TV3 (Reviewer) → mở CVAT sửa, Save, xuất vào thư mục mới `exports/after/` và gửi 2 ZIP mới cho Trưởng nhóm:
```powershell
python -m dms_lab export --out exports/after
```
- Tham gia phiên phân xử bất đồng `c1` vs `c1-r2` cùng TV1 và TV3 (2:20 – 2:30).

#### 3. Viết Báo cáo & README bài nộp (2:15 – 2:45)
- **`submission/README.md`:**
  - Ghi đầy đủ các lệnh `python -m dms_lab` nhóm đã dùng để tái lập toàn bộ kết quả từ `exports/`.
  - Ghi rõ phiên bản: `CVAT 2.75.0, dms_lab 1.1.0, guideline dms-lab-v1.1`.
  - Điền bảng **Thành viên** và **Đóng góp** có đủ cả 3 người (xem mẫu mục 6).
- **`submission/report.md` (1–2 trang, bám sát rubric):**
  1. Tóm tắt dữ liệu & quyền (`day21-g01`, `synthetic_rgb`/`simulated_gray` không gọi là NIR, LaPa theo `ATTRIBUTION.md`).
  2. Phân tích **ca khó** của từng clip (`c1` fatigue, `c2` distraction/gray, `c3` occlusion) và 3 ảnh thật LaPa (`c1r` pose, `c2r` occlusion, `c3r` expression).
  3. Bảng số liệu **trước/sau (`before` vs `after`)** tách riêng mẫu số theo 3 tầng (`A_state_frames`, `A_landmark_points`, `B_events`) + tóm tắt các lỗi đã sửa có dẫn chứng `issue_id`.
  4. Kết quả đo đồng thuận `qc/agreement.json` (`c1` vs `c1-r2`) và **quy tắc phân xử bất đồng** của nhóm.
  5. Quyết định QC cuối cùng (`Release` / `Hold` / `Rework`) và **phân tích hạn chế** (dữ liệu tổng hợp không đại diện NIR/mặt thật, checker chỉ phát hiện flag quy tắc chứ không đo accuracy so với gold, cỡ mẫu 16 s chưa đủ kết luận PERCLOS 60 s).

#### 4. Bonus (tối đa 2 hướng, +20 điểm — làm song song từ 1:20 nếu xong sớm)
Viết checker **chỉ đọc** theo giao diện `dms_lab/student_extensions/protocol.py` (rule ID tiền tố `X_`), đặt toàn bộ code, test và kết quả thực nghiệm trong `submission/bonus/`:
- **Gợi ý ưu tiên 1 — Hướng A (Geometry):** kiểm tra cạnh skeleton cắt nhau, đảo thứ tự ID trong cụm, điểm `moitrong` vượt ra ngoài đa giác `moingoai`, dùng ngưỡng chuẩn hóa theo khoảng cách hai khoé mắt ngoài (điểm `14`–`26`) thay vì pixel cố định; đảm bảo mắt nhắm / môi khép **không** báo nhầm (FP = 0).
- **Gợi ý ưu tiên 2 — Hướng B (Temporal) hoặc Hướng C (Eye signal — EAR/PERCLOS):**
  - *Hướng B:* bắt nhãn nhảy 1–2 frame bất thường, kiểm biên event `15` vs `16` frame, phát hiện event bị cắt/kéo dài qua `unknown`.
  - *Hướng C:* tính EAR từ tọa độ `config/skeleton50.yaml` (tham khảo Soukupová & Čech 2016), bỏ qua khi điểm không `visible` hoặc mẫu số nhỏ, đối chiếu mâu thuẫn với nhãn `eye`; tính PERCLOS proxy kèm `coverage` và giải thích rõ giới hạn clip 16 s vs chuẩn 60 s (tham khảo PERCLOS review 2023).
- **Bắt buộc cho mỗi hướng Bonus để lấy đủ +10/+10:**
  1. Chạy được bằng `python -m dms_lab.student_extensions.run --module <module> --input work/after --out reports/x`.
  2. Có trích dẫn ít nhất 1 tài liệu kỹ thuật đã đọc.
  3. Có bộ `pytest` chứa **cả ca hợp lệ (valid) và ca lỗi (invalid)** (gieo lỗi + đối chứng).
  4. Có bảng số liệu **Precision / Recall** (hoặc thời gian review) và **phân tích False Positive / False Negative**.

---

### C. Thành viên 3 — Annotator độc lập (`c1-r2`) + Annotator B (`c2`) + Reviewer

#### 1. Gán nhãn CVAT — BẮT BUỘC LÀM `c1-r2` TRƯỚC TIÊN (0:15 – 1:40)

> **Lưu ý độc lập:** Không xem màn hình, không hỏi đáp án hay xem ZIP `c1` của TV2 cho tới khi chạy xong lệnh export `exports/overlap` bên dưới!

- **Bước 1 — Bản độc lập `g01-c1 --replica 2` (ưu tiên làm trước, ~40–45 phút):**
  ```powershell
  python -m dms_lab create-tasks --clips c1 --replica 2          # Dry-run
  python -m dms_lab create-tasks --clips c1 --replica 2 --apply  # Tạo ...-c1-r2 (video + 3 ảnh synth)
  ```
  - Gán 1 track `face_state` (`role=driver`, `driver_id=drv-g01`) và 3 ảnh tổng hợp (`f00024`, `f00143`, `f00292`, `face_uid=g01-c1-drv`).
  - Save trên CVAT và **export ngay bản overlap** gửi Trưởng nhóm:
  ```powershell
  python -m dms_lab export --replica 2 --out exports/overlap
  ```
- **Bước 2 — Clip gốc `g01-c2` (~50 phút):**
  ```powershell
  python -m dms_lab create-tasks --clips c2          # Dry-run
  python -m dms_lab create-tasks --clips c2 --apply  # Tạo state-g01-c2 và landmark-g01-c2
  ```
  - **Video `day21-g01-state-g01-c2` (`simulated_gray`, kịch bản `distraction`):**
    - 1 track `face_state`, `role=driver`, `driver_id=drv-g01`.
    - Lưu ý `gaze=phone` **chỉ đặt khi thấy rõ đang nhìn điện thoại** (cúi xuống nhìn đùi là `other`); sự kiện `phone_event=true` khi `gaze=phone` liên tục **≥ 30 frame**. Ghi nhớ đây là `simulated_gray`, không bao giờ gọi là NIR.
  - **Landmark `day21-g01-landmark-g01-c2` (4 ảnh):**
    - 3 ảnh tổng hợp: `g01-c2_f00057.png`, `g01-c2_f00179.png`, `g01-c2_f00274.png` → `face_uid=g01-c2-drv`.
    - 1 ảnh thật LaPa: `g01-c2r_lapa_9241149237_0.jpg` (bị che: kính/tay/tóc/micro) → chỉ gán khuôn mặt có tâm gần **`(262, 302)`**, rộng ~`205 px`, đặt `face_uid=g01-c2r-drv`.
  - Xuất lượt 1 và gửi **2 ZIP của `c2`** cho Trưởng nhóm:
  ```powershell
  python -m dms_lab export --out exports/before
  python -m dms_lab normalize --input exports/before --out work/before
  python -m dms_lab check --input work/before --out reports/before
  ```

#### 2. Reviewer — Soát flag & Lập `qc/review_log.csv` (1:40 – 2:05)
1. Nhận `reports/before/issues.csv` và `reports/before/report.html` gộp của cả nhóm từ Trưởng nhóm.
2. Tạo file `qc/review_log.csv` từ `reports/before/issues.csv`:
   ```powershell
   New-Item -ItemType Directory -Force -Path 'qc' | Out-Null
   Copy-Item -LiteralPath 'reports/before/issues.csv' -Destination 'qc/review_log.csv'
   ```
3. Với mỗi flag (bắt buộc ít nhất **3 flag khác nhau**, tốt nhất soát toàn bộ các lỗi `error` và các cờ `review` quan trọng):
   - Đối chiếu với người sở hữu clip (`c1` hỏi TV2, `c2` tự xem trên CVAT máy mình, `c3` hỏi TV1) theo `clip_id` + số `frame` (video) hoặc tên ảnh (landmark).
   - Điền đủ 3 cột bắt buộc (thiếu sẽ không được tính điểm):
     - `status`: `confirmed` (lỗi thật, chưa sửa) / `fixed` (lỗi thật, đã sửa trên CVAT) / `false_positive` (flag báo nhầm, nhãn đúng) / `unresolved` (chưa đủ căn cứ).
     - `decision`: ghi ngắn gọn quyết định xử lý.
     - `evidence_ref`: ghi rõ bằng chứng đã xem (ví dụ: `g01-c1 frame 150-164: eye=closed 15 frames < 16 threshold -> set eyes_closed_event=false`).
4. Phân loại lỗi `confirmed` trả về đúng chủ clip (`c1` → TV2, `c3` → TV1) để sửa.

#### 3. Sửa lỗi `c2`, Phân xử & Điền `qc/qc_form.csv` (2:05 – 2:45)
- Sửa các flag `confirmed` của `c2` trên CVAT máy mình, Save, xuất vào `exports/after/` và gửi 2 ZIP mới của `c2` cho Trưởng nhóm:
  ```powershell
  python -m dms_lab export --out exports/after
  ```
- Cập nhật trạng thái các flag đã sửa trong `qc/review_log.csv` thành `fixed`, gửi lại file `qc/review_log.csv` cho Trưởng nhóm.
- Tham gia phiên phân xử `c1` vs `c1-r2` cùng TV1 và TV2 (2:20 – 2:30).
- Nhận mẫu `qc/qc_form.csv` từ Trưởng nhóm và điền đủ các cột `result` (`pass` / `fail` / `n/a`), `issue_id`, `evidence`, `reviewer`, `reviewed_at` cho từng clip:
  - `g01-c1`, `g01-c2`, `g01-c3`: điền đầy đủ **A1–A8** và **B1–B7**.
  - 3 ảnh thật `g01-c1r`, `g01-c2r`, `g01-c3r`: chỉ điền mục landmark **A6–A8** (các mục video/event để `n/a`).
- Gửi lại `qc/qc_form.csv` cho Trưởng nhóm gom vào `submission/qc/`.

---

## 4. Lịch phối hợp & Điểm bàn giao (Timeline 3 giờ)

| Khung giờ | TV1 (Trưởng nhóm · `c3` · DE) | TV2 (`c1` · Report · Bonus) | TV3 (`c1-r2` · `c2` · Reviewer) | Điểm bàn giao (Gate) |
|---|---|---|---|---|
| **0:00–0:15** | Chốt repo, quyền push, giải nén `data/`, `prepare`, `preflight --cvat on`, thử E1–E4 | Giải nén `data/`, `prepare`, `preflight --cvat on`, thử E1–E4 | Giải nén `data/`, `prepare`, `preflight --cvat on`, thử E1–E4 | Cả 3 máy `0 FAIL` + `[PASS] CVAT auth` |
| **0:15–1:00** | Gán `g01-c3` (video + 4 ảnh) | Gán `g01-c1` (video + 4 ảnh) | Gán **độc lập** `g01-c1 --replica 2` (video + 3 ảnh synth) | TV3 xuất xong **2 ZIP `overlap`** gửi TV1 |
| **1:00–1:35** | Xuất 2 ZIP `c3` `before`; chuẩn bị script lọc PII | Xuất 2 ZIP `c1` `before` gửi TV1; khởi tạo khung Bonus & sườn `report.md` | Gán `g01-c2` (video + 4 ảnh) → xuất 2 ZIP `c2` `before` gửi TV1 | TV1 có đủ **6 ZIP `before`** |
| **1:35–1:55** | Lọc PII 6 ZIP `before`, chạy `normalize` + `check` → gửi `reports/before/` | Làm Bonus / viết nháp ca khó `c1` | Mở `reports/before/report.html`, lập `qc/review_log.csv`, phân phát flag cần sửa | `reports/before/` sạch `NOTE` + có `review_log.csv` nháp |
| **1:55–2:20** | Sửa `c3` trên CVAT → xuất `after`; nhận 4 ZIP `after` từ TV2 & TV3; lọc PII & chạy `normalize`/`check` bản `after` | Sửa `c1` trên CVAT → xuất 2 ZIP `after` gửi TV1; tiếp tục Bonus & `report.md` | Sửa `c2` trên CVAT → xuất 2 ZIP `after` gửi TV1; cập nhật `fixed` trong `review_log.csv` | Có đủ **6 ZIP `after`** + `reports/after/` + `work/after/` |
| **2:20–2:35** | Lọc PII 2 ZIP `overlap`, chạy `compare --intersect` → chủ trì phân xử `c1` vs `c1-r2` | Giải trình `c1` khi phân xử → ghi nhận quy tắc phân xử vào `report.md` | Giải trình `c1-r2` khi phân xử → bắt đầu điền `qc/qc_form.csv` | Có `qc/agreement.json` & kết quả phân xử |
| **2:35–2:50** | Lập `qc_input_before/after.yaml`, chạy `qc` xuất `qc_summary.json` | Hoàn thiện `submission/README.md`, `submission/report.md`, chạy test Bonus trên `work/after/` | Hoàn thiện `qc/review_log.csv` và `qc/qc_form.csv` gửi TV1 | Đủ toàn bộ sản phẩm QC, Report, Bonus |
| **2:50–3:00** | Gom `submission/`, chạy checklist an toàn, `git commit`, `push`, gắn tag `day21-submission`, nộp link LMS | Soát chéo link/file trong `submission/` trên GitHub | Soát chéo `qc/` và bảng đóng góp trên GitHub | Tag `day21-submission` xanh trên GitHub + đã nộp LMS |

---

## 5. Nhắc nhanh Guideline v1.1 (Tránh lỗi mất điểm oan)

* **Trái / phải luôn tính theo ảnh** (không phải theo góc nhìn tài xế).
* **Quy tắc tổng hợp `eye` từ `eye_left` & `eye_right`:**
  * 1 mắt `occluded` → `eye=occluded`
  * 1 mắt `unknown` → `eye=unknown`
  * Cả 2 `open` → `open` · Cả 2 `closed` → `closed`
  * `half` + (`open` hoặc `half`) → `half`
  * `closed` + (`open` hoặc `half`) → **`eye=unknown` + `review_reason=asymmetric` + bật `can_review`**
* **Ngưỡng sự kiện ở 30 fps (tính inclusive `n = end - start + 1`):**
  * `eyes_closed`: `eye=closed` liên tục **≥ 16 frame** (15 frame = 0,5 s → `false`)
  * `yawn`: `mouth=yawn` liên tục **≥ 30 frame**
  * `phone`: `gaze=phone` liên tục **≥ 30 frame**
  * Đặt `true` ở `start`, đặt `false` ở **`end + 1`**. Nếu chạm biên clip (frame `0` hoặc `479`) và ngắn hơn ngưỡng → vẫn đặt `true` + `review_reason=partial_event`.
* **Landmark 50 điểm (7 cụm):**
  * `longmaytrai` (0–4, min 3), `longmayphai` (5–9, min 3), `songmui` (10–13, min 2), `mattrai` (14–21, min 4), `matphai` (22–29, min 4), `moingoai` (30–41, min 6), `moitrong` (42–49, min 4).
  * **Bắt buộc gộp** 1 box `face` + đủ 7 cụm skeleton vào **cùng 1 group** trên mỗi ảnh.
  * Điểm không thấy rõ: **không xóa, không đặt `(0,0)`** → đặt `occluded` (ước lượng được) hoặc `outside` (ngoài ảnh / mất căn cứ) + điền `visibility_reason` cho cụm.

---

## 6. Checklist nộp bài & Mẫu bảng đóng góp (`submission/README.md`)

### Kiểm tra bắt buộc trước khi push tag `day21-submission`
- [ ] Thư mục nộp tên là **`submission/`** (số ít, không phải `submissions/`).
- [ ] `submission/README.md` (lệnh chạy lại, phiên bản, bảng đóng góp đủ 3 thành viên).
- [ ] `submission/report.md` (1–2 trang: ca khó, số liệu before/after theo từng tầng, phân xử, hạn chế).
- [ ] `submission/manifest/`: `clips.csv`, `frame_map.csv`.
- [ ] `submission/exports/before/` (**6 ZIP**), `submission/exports/after/` (**6 ZIP**), `submission/exports/overlap/` (**2 ZIP `-r2`**) — tất cả annotations-only và đã xóa PII trong XML.
- [ ] `submission/normalized/`: toàn bộ output `normalize` chạy từ `exports/after/`.
- [ ] `submission/qc/before/` & `submission/qc/after/`: mỗi nơi đủ `issues.csv`, `summary.json`, `report.html`.
- [ ] `submission/qc/review_log.csv` (≥ 3 flag đủ cột), `agreement.json`, `qc_form.csv`, `qc_summary.json`.
- [ ] `submission/bonus/` *(nếu làm Bonus)*: mã nguồn read-only `X_*`, test valid/invalid, tài liệu tham khảo, số liệu precision/recall, phân tích FP/FN.
- [ ] `git diff --cached --name-only` **không chứa** `.mp4`, `.png`, `.jpg`, `.jpeg`, `.env`, `day21-g01-package.zip`.
- [ ] Kiểm tra trên GitHub: repo **public**, tag **`day21-submission`** trỏ đúng commit cuối, đã nộp link trên LMS trước **23:59**.

### Mẫu bảng đóng góp dán vào `submission/README.md`
*(Thay tên / mã thành viên thực tế trước khi nộp)*

```markdown
| Thành viên | Vai trò | Đóng góp |
|---|---|---|
| Thành viên 1 (Trưởng nhóm) | Annotator C · Data Engineer · Adjudicator | Quản trị repo fork, gán và sửa `g01-c3` + `g01-c3r`, lọc PII và gom 14 ZIP, chạy pipeline `normalize`/`check`/`compare`/`qc`, làm trọng tài phân xử `c1` vs `c1-r2`, lập `qc_summary.json`, gom `submission/` và gắn tag nộp bài. |
| Thành viên 2 | Annotator A · Report · Bonus | Gán và sửa `g01-c1` + `g01-c1r`, tham gia phân xử `c1`, viết `submission/README.md` và `submission/report.md`, xây dựng và kiểm thử module Bonus trong `submission/bonus/`. |
| Thành viên 3 | Annotator độc lập · Annotator B · Reviewer | Gán độc lập `g01-c1` bản `--replica 2` (`overlap`), gán và sửa `g01-c2` + `g01-c2r`, review toàn bộ flag trên CVAT để lập `qc/review_log.csv`, tham gia phân xử `c1-r2` và điền phiếu `qc/qc_form.csv`. |
```
