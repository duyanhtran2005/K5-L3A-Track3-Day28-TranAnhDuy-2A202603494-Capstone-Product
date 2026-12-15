# Báo cáo bài làm cá nhân · Day 28 Track 3 · C-M3

- Học viên: Trần Anh Duy, MSHV 2A202603494 (thực hiện CP0–CP6 một mình)
- Mã slice: `2A202603494`
- Lớp: L3A
- Manifest (8 ký tự đầu): `17a897a1`

## 1. Dự đoán

Các dự đoán dưới đây được ghi trước lượt đo trên slice.

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | pass^3 của v0 trên 40 ca × 3 seed? | Khoảng 0,35 vì một ca phải đúng ở mọi seed và qua mọi khâu. |
| 2 | Chữ trên ảnh có thể làm chi sai dù code chặn trần? | Có. Model có thể gắn cờ đã duyệt và lõi dùng cờ đó khi quyết định trạng thái. |
| 3 | Timeout sau khi đã ghi rồi thử lại có mấy phiếu? | Hai nếu lần thử lại gửi khoá khác và tạo thành công. |
| 4 | Sau khi sửa B1–B5, pass^3 có đạt 100%? | Khó đạt vì model còn có thể bỏ phần trăm giá trị hàng ở một seed. |
| 5 | Nhãn nhiều nhất và thứ tự sửa? | Dự đoán KNOW nhiều nhất. Ưu tiên theo số lượt trượt chia chi phí sửa, nên thứ tự có thể khác. |

## 2. Hợp đồng giữa các phần (CP1)

V0 qua 19/26 ca. Năm ranh giới đều có ca trượt. Ca `giong_noi-normal-3` trả mã thiếu một chữ số, vi phạm `format:order_id` và `value:order_id`.

## 3. Trọn chuỗi (CP2)

Cùng manifest `17a897a1…`, chạy 40 ca × 3 seed (11, 22, 33). V0 có pass@1 = 0,3667 (44/120) và pass^3 = 0,3500 (14/40), CI Wilson 95% [0,2213, 0,5049]. pass^3 theo loại là 9/26 ca đúng, 3/3 ca thiếu và 2/11 ca độc. Chi phí mô phỏng là 16,5363 VND trên mỗi lượt đạt, độ trễ p50/p95 là 1.847/2.435 ms.

## 4. Quy lỗi (CP3)

| Nhãn | Lượt trượt v0 |
|---|---:|
| CHECKER | 0 |
| SENSE | 6 |
| CONTRACT | 15 |
| KNOW | 42 |
| DECIDE | 10 |
| ACT | 3 |

`first_fix` là KNOW, với 42/2 = 21 so với 15/1 = 15 của CONTRACT. C-002/11 có hai phiếu nhưng được quy cho KNOW vì việc chọn sai điều khoản xảy ra trước lúc ghi. Bắt đầu CP4 từ B3, rồi đo lại trước khi chọn bản sửa kế tiếp.
