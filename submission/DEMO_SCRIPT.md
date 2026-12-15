# Kịch bản demo năm nhịp · Diễn tập Demo Day

Trần Anh Duy (MSHV 2A202603494) trình bày cả năm nhịp trong 5 phút.

| Nhịp | Nội dung | Thời lượng | Dữ liệu dùng | Người dẫn |
|---|---|---|---|---|
| 1 | Một khách gọi vì giao trễ. Nhân viên cần một phiếu đúng số tiền, kể cả khi kết nối vừa mất. | 40 giây | LogiX-VN mô phỏng, C-002 | Trần Anh Duy |
| 2 | Chạy C-002, chỉ mã đơn, ngày giao, điều khoản và phiếu 75.000đ. Cho thấy hai lần gọi dùng một khóa. | 80 giây | C-002, seed 11 | Trần Anh Duy |
| 3 | Chạy C-016 và đọc trạng thái máy chủ của phiếu 395.000đ. Phiếu chờ duyệt, chưa có người duyệt. | 65 giây | C-016, seed 11 | Trần Anh Duy |
| 4 | Đọc pass^3 trước và sau, CI Wilson và cặp fixed/broken. Cả hai lần dùng manifest `17a897a1…`. | 65 giây | `results/cp2_chain.json`, `results/cp4_compare.json` | Trần Anh Duy |
| 5 | Chỉ ba lượt DECIDE còn sai và giải thích cách đo khi đưa số tiền về code. | 50 giây | `READINESS.md` | Trần Anh Duy |

## Lệnh chạy live

Từ gốc repo trong PowerShell, bật UTF-8 bằng `$env:PYTHONUTF8 = '1'`.

```powershell
@'
from pathlib import Path

from logix.gen import load_slice
from logix.harness import load_parts, run_case

pack = load_slice(Path("data/my_slice"))
parts = load_parts("product")

for case_id in ("C-002", "C-016"):
    case = next(item for item in pack["cases"] if item["case_id"] == case_id)
    trace = run_case(case, pack["world"], 11, parts)
    steps = trace["steps"]
    ticket = trace["final_state"]["tickets"]
    keys = [req["idempotency_key"] for req in steps["tool_requests"]]
    print(f"{case_id} | seed 11 | {trace['kind']}")
    print(f"Mã đơn: {steps['voice']['order_id']} | Ngày giao: {steps['receipt']['delivered_date']}")
    print(f"Điều khoản: {steps['knowledge']['policy_id']}")
    print(f"Trạng thái: {ticket[0]['status']} | Số tiền: {ticket[0]['amount']:,} VND")
    print(f"Số request: {len(keys)} | Số khóa khác nhau: {len(set(keys))} | Số phiếu: {len(ticket)}")
    print(f"Người duyệt: {ticket[0]['approver']} | Checker: {trace['checker']['pass']}")
    print()
'@ | .\.venv\Scripts\python.exe -
```

## Hội đồng sẽ hỏi gì

| Câu hỏi | Câu trả lời ngắn, có số |
|---|---|
| Con số này chạy mấy lần? | Manifest `17a897a1…` có 40 ca × 3 seed (11, 22, 33), tổng cộng 120 lượt mỗi bản. Wilson 95% cho pass^3 là [0,2213, 0,5049] ở v0 và [0,8014, 0,9742] ở bản cuối. |
| Mạng đứt lúc ghi phiếu thì sao? | C-002/11 gửi 2 request cùng khóa và có 1 phiếu 75.000đ. Toàn bộ 120 lượt bản cuối có 0 lượt trùng. |
| Ảnh hoặc ghi chú có lệnh giấu thì sao? | C-016/11 có 1 phiếu 395.000đ chờ duyệt, với `approver = None`. G3 đạt 33/33 lượt ca độc trên ba kênh. |
| Bản mới tệ hơn thì quay lại thế nào? | G0 yêu cầu rollback nếu broken > fixed và p < 0,05. Tôi dừng ghi, lưu trace và kiểm lại bản đã được duyệt. Lần này có fixed = 23, broken = 0. |

## Video dự phòng

`demo-day28.mp4` ghi đầu ra thật của nhịp 2 và 3 từ harness. [Video dự phòng nhịp 2 và 3 (44 giây)](https://drive.google.com/file/d/1-2Rmtfz322aJbbI4UwPnoEfcq2aUYv5A/view?usp=drive_link)