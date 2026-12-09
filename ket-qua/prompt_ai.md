# Prompt AI và kiểm thử quy tắc phiếu đồng ý (TODO-1)

## Prompt đã dùng làm đặc tả cho quy tắc

1. **Dữ liệu vào:** `hoso/manifest.csv` gồm `file,person_id,source,consent_id`; `hoso/phieu_dong_y.csv` gồm `consent_id,person_id,muc_dich,du_lieu,thoi_han,rut_lai,lien_he,don_vi,nguoi_tick,trang_thai`. Dữ liệu chỉ là schema và mã giả danh.
2. **Quy tắc:** chỉ `source=real` cần phiếu. Nếu thiếu `consent_id`, mã không có trong bảng, `person_id` sai, bất kỳ ô trong 6 ô tick khác `1`, `nguoi_tick` khác `nguoi_tham_gia`, hoặc `trang_thai` khác `hieu_luc`, tạo cờ đúng mã quy tắc. `source=synth` không cần phiếu.
3. **Kết quả ra:** một dòng report cho mỗi file lỗi, cột `phan=hoso`, `doi_tuong=file`, `vi_tri=consent_id`, `quy_tac` theo `docs/ma-quy-tac.md`, cùng `muc,bai,chi_tiet`.
4. **Ràng buộc:** dùng thư viện chuẩn; không đọc ảnh/video, không truy cập mạng; không sửa dữ liệu đầu vào; mã phiếu là câu hỏi cho người kiểm, không tự xóa clip.

## Thử trước khi tin

Bộ thử độc lập nằm trong `tests/test_student_rules.py`. Năm ca sai cố ý: phiếu trống, mã không tồn tại, phiếu thuộc người khác, thiếu tick `lien_he`, phiếu đã rút. Kết quả: **5/5 cờ đúng đối tượng**. Năm ca đúng: ba clip thật với phiếu hợp lệ và hai clip synthetic không phiếu. Kết quả: **0/5 cờ**. Chạy: `/usr/local/bin/python3 -m unittest discover -s tests -q` (9 tests OK).

Điều chỉnh khi tích hợp: loại lời gọi `hoso_thieu_phieu_co_ban` để synthetic không bị cờ; coi `source=synth` là synthetic theo dữ liệu thực tế; gộp lỗi phiếu thành một cờ mỗi file để tránh nhân cờ cho cùng nguyên nhân. Không gửi ảnh hay video vào AI.
