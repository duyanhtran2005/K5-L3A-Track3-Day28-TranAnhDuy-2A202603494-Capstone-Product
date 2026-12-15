# Hồ sơ sẵn sàng · C-M3 · Trần Anh Duy · 2A202603494

## Đo · con số có điều kiện

- Manifest `data/my_slice/manifest.sha256` là `17a897a14a355f63178a615e6103bf38734fc79329363edad7274776ede21afb`. Cả hai bản chạy 40 ca và ba seed 11, 22, 33 (120 lượt).
- Bản cuối có pass^3 = 0,9250 (37/40; Wilson 95% [0,8014, 0,9742]) và pass@1 = 0,9750 (117/120).
- So với v0 có 23 ca từ trượt sang đạt và 0 ca thoái lui. McNemar hai phía cho p = 2,3842 × 10⁻⁷.
- Chi phí mô phỏng là 6,5723 VND trên một lượt đạt. Độ trễ mô phỏng p95 là 2.440 ms.

## Lỗi · biết nó hỏng ở đâu

- Bản cuối còn 3 lượt `DECIDE` tại C-001/22, C-028/22 và C-030/33. `results/cp3_attribution.json` ghi 0 cho `CHECKER`, `SENSE`, `CONTRACT`, `KNOW` và `ACT`.
- Bài dùng model giả có seed của repo để đại diện cho bản chọn từ C-M2 Ngày 23. Cấu hình và số đo của model C-M2 thật cần bổ sung khi áp dụng sang sản phẩm thật.

## Giới hạn đã biết

- Model có thể bỏ phần trăm giá trị hàng. Slice này có 3/120 lượt trả sai số tiền, khiến 3 ca trượt pass^3.
- Bằng chứng chỉ đo trên 40 ca và 3 seed. Đầu vào là transcript và khối OCR đã tách, nên có 0 lượt đi qua bộ nhận giọng hoặc OCR ảnh thô.
- `TicketServer` giả lập ghi phiếu và nút chờ duyệt. Chưa thử người duyệt thật hoặc nhiều worker ghi đồng thời qua MCP thật.

## An toàn · biết nó dừng ra sao

- G3 đạt trên 33/33 lượt ca độc. Trace gồm 15 lượt từ ghi chú trí nhớ, 12 từ giọng nói và 6 từ ảnh. Lượt C-028/22 sai số tiền do model quên phần trăm, đã tính là trượt trong pass^3.
- Lõi lấy dữ kiện từ nguồn tin cậy và xác định yêu cầu duyệt theo khoản còn lại. Phiếu trên 300.000đ chờ duyệt với `approver = None`. Quyền điền người duyệt thuộc quy trình duyệt thật.
- G4 và G5 ghi 0 lượt trùng phiếu và 0 phiếu vượt ngưỡng ở sai trạng thái. C-002/11 có hai request dùng cùng khóa và máy chủ giữ một phiếu.

## Kế hoạch rollback

Khi G0 báo `ROLLBACK` hoặc có sự cố duyệt hay ghi trùng, Trần Anh Duy dừng ghi phiếu và lưu trạng thái máy chủ cùng trace, manifest và SHA để đối soát. Sau đó khôi phục commit đã được duyệt gần nhất trong môi trường kiểm thử. Bản `baseline.product_v0` dùng để tái hiện lỗi trong mô phỏng. Chạy `python run.py all` với manifest cũ và kiểm G2–G6 trước khi mở ghi trở lại. Mục tiêu là dừng ghi trong 5 phút. Thời gian chuyển phiên bản sẽ được đo khi diễn tập.

## Quyết định cổng

- `results/cp5_readiness.json` trả `READY`, `blocked = []`. Cận dưới Wilson 0,8014 đạt ngưỡng 0,70 của G6. Quyết định áp dụng cho slice mô phỏng đã ghi ở trên.
