# Báo cáo cá nhân · Day 23

- MSSV: 2A202603165
- Họ và tên: Phan Thanh Hào
- Nhóm: N53 · K5-L2

## Phần việc và bằng chứng

Phần được phân công trong `TEAM.md`: DMS: sự kiện, EAR, landmark. Bằng chứng nhóm đã chuẩn bị: `src/kiem_cabin.py`: `todo3_dms_su_kien_vs_frame`, `todo4_dms_ear`, `todo5_bai3_cau_truc`; `ket-qua/issue_list.csv`: I-012–I-017.

I-012 đối chiếu `events.csv` dòng 4 với frame 140 clip `cab_1002`: start/end bị đảo. I-014 cho thấy frame 250 clip `cab_1001` có `mouth=yawn` nhưng sự kiện đặt lệch. I-015 là cờ EAR cần giữ lại nhãn `eye=open` sau khi xem frame 160 qua kính.

## Điều rút ra

Ngưỡng EAR phải hiệu chỉnh theo từng clip và từng mắt. Cờ từ số đo chỉ đặt câu hỏi; ảnh và điểm mặt quyết định sửa nhãn hay giữ nguyên.

## Việc trước Day 24

Soát lại I-012–I-017, ưu tiên những đoạn EAR qua kính; xác nhận số liệu sau khi chạy lại report. Ô 5 là tự chấm cá nhân trong `local/tu_cham_2A202603165.csv` và nộp riêng trên LMS.

## Xác nhận cá nhân

Đã đối chiếu và xác nhận nội dung phần DMS (`todo3_dms_su_kien_vs_frame`, `todo4_dms_ear`, `todo5_bai3_cau_truc` và các issue I-012–I-017 trong `ket-qua/issue_list.csv`) đúng với phần việc thực tế của Phan Thanh Hào (2A202603165).
