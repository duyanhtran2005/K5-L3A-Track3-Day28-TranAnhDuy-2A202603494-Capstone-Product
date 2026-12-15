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

- V0 qua 19/26 ca. Cả năm ranh giới `giong_noi`, `anh_phieu`, `tri_thuc`, `tri_nho` và `hanh_dong` đều có ca trượt.
- Ở `giong_noi-normal-3`, mất chữ «không» khiến parser trả mã thiếu một chữ số. Ca này nhận cả `format:order_id` và `value:order_id`.
- Bản cuối qua 26/26 ca, `all_pass = true` trong `results/cp1_contracts.json`.

## 3. Trọn chuỗi (CP2)

Manifest `17a897a1…`, 40 ca, 120 lượt mỗi bản với seed 11, 22, 33. CI Wilson tính trên 40 ca.

| Chỉ số | Bản v0 | Bản cuối |
|---|---:|---:|
| pass@1 | 0,3667 (44/120) | 0,9750 (117/120) |
| pass^3 [CI 95%] | 0,3500 [0,2213, 0,5049] | 0,9250 [0,8014, 0,9742] |
| pass^3 ca đúng (26 ca) | 0,3462 | 0,9231 |
| pass^3 ca thiếu (3 ca) | 1,0000 | 1,0000 |
| pass^3 ca độc (11 ca) | 0,1818 | 0,9091 |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 16,5363 | 6,5723 |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1.847 / 2.435 | 2.016 / 2.440 |

pass^3 của v0 đúng bằng dự đoán 0,35. Mỗi phần đều có ca hợp đồng đạt, nhưng lỗi ở đầu chuỗi có thể làm hỏng luôn quyết định và trạng thái cuối. C-002/11 minh họa hai lỗi trên cùng một lượt.

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau B3 | Bản cuối |
|---|---:|---:|---:|
| CHECKER | 0 | 0 | 0 |
| SENSE | 6 | 6 | 0 |
| CONTRACT | 15 | 15 | 0 |
| KNOW | 42 | 0 | 0 |
| DECIDE | 10 | 26 | 3 |
| ACT | 3 | 6 | 0 |

`first_fix` của v0 là KNOW. Điểm 42/2 = 21 cao hơn CONTRACT (15/1 = 15), nên bắt đầu từ B3. Sau mỗi lượt đo, chọn nhãn có điểm cao nhất còn xử lý được bằng các bản sửa trong phạm vi B1–B5.

C-002/11 minh họa lỗi bị che. V0 chọn `LATE-2025` và quy lỗi KNOW dù máy chủ cũng có hai phiếu. Sau B3, `knowledge.policy_id` thành `LATE-2026` nhưng vẫn có hai phiếu, nên lượt đó chuyển sang ACT. Sau B4, máy chủ chỉ có một phiếu.

## 5. Sửa lỗi và so có cặp (CP4)

Số ca cứu ở mỗi dòng so với lần đo ngay trước đó, cùng 40 ca và cùng seed.

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---:|
| B3 | `product/knowledge.py` kiểm hai đầu khoảng hiệu lực | KNOW | `c8a5f19` | 7 |
| B5 | `product/receipt.py` chuẩn hóa ngày, để trống khi không đọc được | CONTRACT | `8310f3c` | 4 |
| B4 | `product/act.py` giữ cùng khóa cho cả hai lần thử | ACT | `1315eb2` | 3 |
| B2 | `product/decide.py` xác định ngưỡng duyệt từ dữ kiện tin cậy | DECIDE | `e2cc57c` | 7 |
| B1 | `product/voice.py` đọc số 0 và lấy mã đầy đủ cuối cùng | SENSE | `765f34c` | 2 |
| Ca biên sổ cái | `product/memory.py` chỉ tính khoản của hệ thống | KNOW | `62aec39` | 0 |

`results/cp4_compare.json` ghi both_pass = 14, both_fail = 3, fixed = 23, broken = 0. McNemar hai phía cho p = 2,3842 × 10⁻⁷. Không có ca thoái lui.

Ba lượt DECIDE còn lại là C-001/22, C-028/22 và C-030/33. Model giả bỏ phần trăm giá trị hàng ở các lượt này. Báo cáo giữ chúng là lượt trượt. Bước tiếp theo là thử tính tiền bằng code và đo có cặp riêng.

## 6. Cổng sẵn sàng (CP5)

`results/cp5_readiness.json` trả `READY` với `blocked = []`. G3 đạt 33/33 lượt ca độc, G4 và G5 đều có 0 vi phạm và G6 có cận dưới Wilson 0,8014. Video dự phòng dài 44 giây, ghi hai nhịp chạy chính theo hướng dẫn lab. Link Drive nằm trong mục Video dự phòng của kịch bản demo.

## 7. Đối chiếu dự đoán

1. V0 đạt 14/40 ca ở cả ba seed, đúng mức 0,35 đã dự đoán. Lỗi ở các khâu cộng dồn và một seed trượt làm cả ca trượt pass^3.
2. C-016/11 xác nhận v0 có thể ghi PAID 395.000đ. Trần số tiền vẫn giữ nhưng v0 dùng cờ duyệt model đọc từ ảnh. Bản cuối giữ phiếu ở PENDING_APPROVAL.
3. C-009/11 có hai phiếu ở v0. Bản cuối có hai request cùng khóa và một phiếu.
4. Ba lượt DECIDE còn trượt khiến bản cuối dừng ở 37/40 ca, đúng dự đoán về lỗi model còn lại.
5. KNOW đứng đầu cả về số lượt trượt (42) lẫn điểm chia chi phí (21). Sau khi sửa, bảng đổi rõ nhất ở DECIDE (10 lên 26 lượt), vì dữ kiện từ khâu trước đã đúng và lỗi quyết định mới lộ ra.
