# Báo cáo cá nhân · Day 23

- MSSV: 2A202603202
- Họ và tên: Nguyễn Thanh Thản
- Nhóm: N53 · K5-L2

## Phần việc và bằng chứng

Phần được phân công trong `TEAM.md`: Hồ sơ: đồng ý, chia tập, ma trận phủ. Bằng chứng nhóm đã chuẩn bị: `src/kiem_cabin.py`: `todo1_hoso_phieu`, `todo2_hoso_chia_tap_ma_tran`; `ket-qua/issue_list.csv`: I-018–I-023.

I-019: `cab_2033.mp4` là clip thật nhưng thiếu `consent_id`. I-020: `cab_2094.mp4` của P002 dùng C001 thuộc P001. I-021 và I-022 yêu cầu tách synthetic khỏi test và gom P002 vào một tập. I-023: ô khẩu trang × nắng gắt có 0/10 clip thật.

## Điều rút ra

Từ “GPS” trong ghi chú chưa đủ chứng minh lộ vị trí: I-018 là cờ hợp lệ. Với phiếu đồng ý, cần kiểm cả người ký, sáu ô tick và trạng thái rút lại, không chỉ kiểm mã có tồn tại.

## Việc trước Day 24

Ưu tiên cách ly các clip thiếu/sai phiếu; đối chiếu lại `manifest.csv`, `phieu_dong_y.csv`, `chia_tap.csv` trước khi dùng dữ liệu. Ô 5 là tự chấm cá nhân trong `local/tu_cham_2A202603202.csv` và nộp riêng trên LMS.

## Xác nhận cá nhân

Đã đối chiếu và xác nhận nội dung phần Hồ sơ (`todo1_hoso_phieu`, `todo2_hoso_chia_tap_ma_tran` và các issue I-018–I-023 trong `ket-qua/issue_list.csv`) đúng với phần việc thực tế của Nguyễn Thanh Thản (2A202603202). Đã mở lại `lo/CAB-B01/hoso/`: `cab_2033.mp4` source=real, consent_id rỗng; `cab_2094.mp4` P002 dùng C001 trong khi `phieu_dong_y.csv` ghi C001 thuộc P001 (P002 có C002); `syn_0001.png` source=synth nằm ở split=test; P002 có `cab_2074.mp4`=train và `cab_2094.mp4`=test; ô khau_trang|nang_gat đếm được 0/10 clip thật. `cab_2019.mp4` chỉ ghi "GPS tắt khi thu", không có tọa độ nên I-018 là cờ nhầm, dữ liệu hợp lệ. Chạy lại script trên CAB-B01 cho report trùng khớp `ket-qua/report_CAB-B01.csv`.
