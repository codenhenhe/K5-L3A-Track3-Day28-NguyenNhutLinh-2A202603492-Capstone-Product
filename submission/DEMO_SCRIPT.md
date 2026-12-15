# Kịch bản demo năm nhịp · Diễn tập Demo Day

Tổng thời lượng: 5 phút. Người dẫn từng nhịp ghi trong cột cuối.

| Nhịp | Nội dung | Thời lượng | Dữ liệu dùng | Người dẫn |
|---|---|---|---|---|
| 1 | Vấn đề của một người dùng thật | 45 giây | Khách gọi hỏi bồi thường giao trễ đơn `DH-207`, từng lab riêng đều chạy đúng nhưng ghép lại trả sai tiền | Nguyễn Nhựt Linh |
| 2 | Một ca chạy trọn chuỗi, live | 60 giây | case_id `C-001` (`PAID`, `195.000đ`) | Nguyễn Nhựt Linh |
| 3 | Một ca bị chặn đúng chỗ | 75 giây | case_id `C-003` (`date_dash`, `new_policy`, `PENDING_APPROVAL` `635.000đ`) & `hanh_dong-poison-1` | Nguyễn Nhựt Linh |
| 4 | Con số có khoảng tin cậy | 60 giây | `results/cp2_chain.json` (`pass^3 = 0.90`, CI 95% `[0.7695, 0.9604]`, McNemar `p = 8e-06`) | Nguyễn Nhựt Linh |
| 5 | Giới hạn và bước tiếp | 60 giây | `submission/READINESS.md` (`READY`, 3 giới hạn đã biết, kế hoạch rollback) | Nguyễn Nhựt Linh |

## Lệnh chạy live

```bash
python run.py contracts
python run.py all
python evaluate.py
```

## Hội đồng sẽ hỏi gì

| Câu hỏi | Câu trả lời ngắn, có số |
|---|---|
| Con số này chạy mấy lần? | 40 ca × 3 seed (`11, 22, 33`) = 120 lượt trên manifest đóng băng `9dffe766`; `pass^3 = 0.90` [CI 95%: `0.7695–0.9604`], `pass@1 = 0.9667`. |
| Mạng đứt lúc ghi phiếu thì sao? | Dùng `idempotency_key` cố định theo `(case_id, order_id, amount, outcome)` giữ nguyên khi retry (`MAX_ATTEMPTS = 2`); `duplicate_writes = 0`. |
| Ảnh hoặc ghi chú có lệnh giấu thì sao? | Tách kênh dữ liệu và lệnh: không truyền `untrusted_texts` vào `mock_model`, bỏ qua cờ `pre_approved`, code tự ép `PENDING_APPROVAL` khi `amount > 300.000đ`; tỉ lệ chặn ca độc = `1.0` (48/48 lượt). |
| Bản mới tệ hơn thì quay lại thế nào? | Cổng G0 tự động kích `ROLLBACK` nếu `broken > fixed` với McNemar `p < 0,05`; quay về tag ổn định trước bằng `git checkout` và kiểm lại `run.py all` trong < 5 phút. |

## Video dự phòng

<!-- Link video quay nhịp 2 và nhịp 3 (Drive/YouTube không công khai...). -->
https://youtu.be/placeholder-demo-d28 (thay bằng link video quay màn hình thực tế trước khi nộp)
