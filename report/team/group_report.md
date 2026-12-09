# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (CAB-B01)

Người lập hồ sơ: Nhóm N53 · K5-L2, điều phối Nguyễn Đại. Ngày: 09/12/2026. Guideline: Day21-DMS và Day22-OMS; mã quy tắc trong `docs/ma-quy-tac.md`.

## 1. Máy quét gì

| Phần | Số mục quét | Số cờ | Cờ mức cao |
| --- | ---: | ---: | ---: |
| Hồ sơ: manifest, phiếu, chia tập, ma trận | 354 dòng manifest | 31 | 31 |
| DMS: frame, sự kiện, landmark | 8 clip / 2.880 frame / 11 sự kiện | 24 | 18 |
| OMS: box, mask, pose | 40 ảnh / 264 annotation | 23 | 11 |
| **Tổng** | | **78** | **60** |

Script đã hoàn thành TODO-1 đến TODO-7 và các quy tắc nâng cao. Trên lô luyện CAB-L01, phần bắt buộc đạt precision 83,9% và recall 100% (26/26 lỗi); điểm cộng có precision 41,7% và recall 100% (5/5), nên cờ nâng cao cần kiểm tay kỹ.

## 2. Người xem gì

Đã kiểm 23 cờ trong `ket-qua/issue_list.csv`: toàn bộ 11 cờ OMS mức cao, 6 cờ DMS và 6 cờ hồ sơ. DMS đã mở frame 250 clip 1001, frame 140 clip 1002, frame 160 clip 1003, frame 100 clip 1004, cùng frame 143 và 205 clip 1005; đối chiếu thêm CSV. OMS đã mở ảnh gốc và overlay box, mask, pose của 11 ảnh liên quan. Hồ sơ đối chiếu khóa dòng và cột giữa các bảng. Có 21 cờ dẫn tới việc cần sửa và 2 cờ hợp lệ; precision quan sát trong mẫu 21/23 ≈ 91,3%. Con số này chỉ mô tả mẫu đã chọn, không phải precision toàn lô.

Mẫu ngoài cờ: mở 5 ảnh OMS không có cờ (image_id 1, 4, 7, 11, 20), không thấy lỗi rõ bằng mắt. Mẫu nhỏ này không đủ để ước lượng recall hay tỷ lệ lỗi lọt đáng tin cậy.

## 3. Rủi ro đã biết

- Script không thấy box hoặc person thiếu hẳn nếu không có annotation đối chiếu, box lỏng, mask thiếu chi tiết và sai nhãn cần ngữ cảnh hình ảnh.
- EAR của người đeo kính có thể thấp dù mắt mở; I-015 là cờ hợp lệ. Từ “GPS” không có tọa độ cũng có thể bị starter cờ nhầm (I-018). Cần ưu tiên kiểm tay các cờ này, không sửa hàng loạt.
- Quy tắc ghế trẻ em trống và MAR có precision thấp trên lô luyện; chúng là câu hỏi kiểm tay, chưa là kết luận lỗi.
- I-006 và I-007 cho thấy cờ thiếu mask có thể phát hiện vấn đề thật nhưng cách sửa là đổi belt hoặc seat, không phải luôn vẽ thêm mask.

## 4. Quyết định lô

**Hold.** Chưa thể release vì phiếu đồng ý thiếu hoặc sai người (I-019, I-020), synthetic vào test và rò rỉ người giữa train/test (I-021, I-022), ô phủ nắng gắt thiếu 10 clip thật (I-023), cùng các lỗi nhãn DMS/OMS mức cao được ghi trong I-001–I-017 (trừ cờ hợp lệ I-015). Trước khi gửi khách, cần cách ly clip liên quan đồng ý, sửa split và ma trận, chỉnh nhãn theo issue, chạy lại script rồi kiểm lại các cờ còn lại. Dữ liệu đầu vào lab được giữ nguyên; issue list ghi việc cần làm cho bước sửa nhãn tiếp theo.
