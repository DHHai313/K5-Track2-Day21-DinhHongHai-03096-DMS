# Day 21 — DMS Annotation & Quality Lab · Nhóm `vtv24h` (`day21-g01`)

Nhóm: **`vtv24h`** · Mã nhóm: **`03096`** · Gói đề: **`day21-g01`** (xem thêm [group.md](group.md))  
Phiên bản: `CVAT 2.75.0 (TV2/TV3) & 2.81.0 (TV1), dms_lab 1.1.0, guideline dms-lab-v1.1`

## Thành viên và đóng góp

| Thành viên | MSSV | Vai trò | Đóng góp |
|---|---|---|---|
| Đinh Hồng Hải (Thành viên 1 · Lead) | `2A202603096` | Annotator C · Data Engineer · Adjudicator | Quản trị repo fork, gán và sửa `g01-c3` + `g01-c3r`, lọc PII và gom ZIP, chạy pipeline `normalize`/`check`/`compare`/`qc`, làm trọng tài phân xử `c1` vs `c1-r2`, lập `qc_summary.json`, gom `submission/` và gắn tag nộp bài. |
| Bùi Thảo Linh (Thành viên 2) | `2A202603093` | Annotator A · Report · Bonus | Gán và sửa `g01-c1` + `g01-c1r`, tham gia phân xử `c1`, viết `submission/README.md` và `submission/report.md`, xây dựng và kiểm thử Bonus A (Geometry) + C (EAR/PERCLOS) trong `submission/bonus/`. |
| Vũ Văn Đằng (Thành viên 3) | `2A202603046` | Annotator độc lập · Annotator B · Reviewer | Gán độc lập `g01-c1` bản `--replica 2` (`overlap`), gán và sửa `g01-c2` + `g01-c2r`, review flag để lập `qc/review_log.csv`, cập nhật đo đồng thuận `qc/agreement.json`, tham gia phân xử `c1-r2` và điền `qc/qc_form.csv`. |

## Lệnh chạy lại (từ gốc repo)

```powershell
python -m dms_lab prepare   --manifest data/manifests/clips.csv --out data/prepared --seed 21
python -m dms_lab preflight --config config/lab.yaml --cvat on
python -m dms_lab create-tasks --clips c1 --apply            # tương tự c2, c3; c1 --replica 2 cho overlap
python -m dms_lab export --out exports/before                # sau khi sửa: --out exports/after ; overlap: --replica 2 --out exports/overlap
python -m dms_lab normalize --input exports/before  --out work/before
python -m dms_lab check     --input work/before     --out reports/before
python -m dms_lab normalize --input exports/after   --out work/after
python -m dms_lab check     --input work/after      --out reports/after
python -m dms_lab normalize --input exports/overlap --out work/overlap
python -m dms_lab compare   --ref work/after --pred work/overlap --intersect --out qc/agreement.json
python -m dms_lab qc --input qc/qc_input_after.yaml --before qc/qc_input_before.yaml --out qc/qc_summary.json
python -m dms_lab qc --form-template qc/qc_form.csv
```

Bonus (xem [bonus/README.md](bonus/README.md)):

```powershell
python -m dms_lab.student_extensions.run --module submission.bonus.x_geometry   --input work/after --out reports/x_geometry
python -m dms_lab.student_extensions.run --module submission.bonus.x_eye_signal --input work/after --out reports/x_eye
python -m pytest -q submission/bonus/tests
```

Tất cả ZIP trong `exports/` là annotations-only, đã xoá email/tên trong `<owner>`/`<assignee>`; repo không chứa ảnh, video, `.env`
hay gói dữ liệu.
