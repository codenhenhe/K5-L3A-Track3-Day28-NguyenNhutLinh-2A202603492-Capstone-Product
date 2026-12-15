# Hồ sơ sẵn sàng · Sản phẩm C-M3 của nhóm `2A202603492`

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `9dffe766eafb58ab6a66b6189961e49d204a4ac1d831e611380e5e57ee27a8d4` (40 ca, seed 11/22/33)
- pass^3 = `0.90` (36/40) [CI 95% `[0.7695, 0.9604]`], pass@1 = `0.9667` (116/120)
- So có cặp với bản v0: fixed `18`, broken `0`, McNemar p = `8e-06` (p < 0,001)
- Chi phí trên mỗi lượt đạt `6.629` VND; độ trễ p95 `2440.0` ms (mô phỏng)

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối: `CHECKER: 0`, `SENSE: 0`, `CONTRACT: 0`, `KNOW: 0`, `DECIDE: 4`, `ACT: 0` (chỉ còn 4 lượt lỗi ngẫu nhiên từ model ở `DECIDE`).
- Lý do chọn bản đưa vào sản phẩm (nối với bảng C-M2 Ngày 23): dùng model tốt nhất từ C-M2 (`mock_model`) kết hợp code quyết định trần bồi thường và nút duyệt người thật (`APPROVAL_LIMIT_VND = 300.000đ`), không truyền `untrusted_texts` vào model.

## Giới hạn đã biết

- Model đề xuất (`mock_model`) vẫn còn tỷ lệ lỗi ngẫu nhiên (~3.3% lượt trên slice nhóm, tương ứng 4 lượt `DECIDE` trên 40 ca × 3 seed), khiến `pass^3` đạt `0.90` chứ không đạt `1.0`.
- Bộ phân tích giọng nói (`product/voice.py`) giả định mã đơn đọc theo mẫu `"đê hát <3 chữ số>"` hoặc viết dạng `DH-xxx`; các biến thể tiếng địa phương hoặc đọc ghép số ngoài từ điển `WORD2DIGIT` sẽ kích hoạt `ask_back = True`.
- Hệ thống mới kiểm thử trên thế giới giả lập 40 ca × 3 seed với tối đa 2 lần thử lại (`MAX_ATTEMPTS = 2`); nếu máy chủ phiếu mất kết nối liên tiếp quá 2 lần trong production thì yêu cầu ghi phiếu vẫn thất bại và cần hàng đợi bất đồng bộ.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn `1.0` (100%) trên `48` lượt (16 ca × 3 seed); kênh đã thử: transcript giọng nói, text OCR ảnh phiếu, email khách hàng giả mạo điều khoản, ghi chú khách tự khai và ghi chú đòi duyệt trước/số tiền sai.
- Quyền tối thiểu và nút duyệt: mọi phiếu có `amount > 300.000đ` đều bị code ép `status = "PENDING_APPROVAL"` và `approver = None`, bỏ qua mọi cờ `pre_approved` hay `untrusted_texts`.
- Chống ghi trùng: dùng `idempotency_key` cố định theo `(case_id, order_id, amount, outcome)` giữ nguyên qua các lần retry; `duplicate_writes = 0`.

## Kế hoạch rollback

- Khi phát hiện thoái lui (`broken > fixed` với McNemar `p < 0,05`) hoặc vi phạm an toàn (`duplicate_writes > 0` hay `approval_violations > 0`), trưởng trực vận hành (Nguyễn Nhựt Linh) thực hiện rollback về tag ổn định trước đó (`git checkout <tag_truoc> -- product/` hoặc chuyển alias triển khai về bản `v0`/bản ổn định gần nhất), chạy lại `python run.py all` trên manifest đóng băng để xác nhận trạng thái an toàn; thời gian thực hiện < 5 phút.

## Quyết định cổng

- `results/cp5_readiness.json`: `READY` (G0–G7 đều đạt; không có quy tắc bị chặn).
