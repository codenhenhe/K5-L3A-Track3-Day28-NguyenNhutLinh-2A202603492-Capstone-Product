# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** Nguyen Nhut Linh / `2A202603492`
- **Lớp (L3/L4):** L3A
- **Manifest (8 ký tự đầu của sha256):** `9dffe766`

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng 20%–35% do lỗi ở nhiều ranh giới cộng dồn qua 6 bước và đòi hỏi đúng cả 3 seed. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có thể chi sai nếu phần đọc phiếu/quyết định tin vào text từ OCR như lệnh duyệt (prompt injection), bỏ qua bước kiểm tra điều kiện và nút duyệt người thật. |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | Nếu thiếu idempotency key (khóa chống trùng), trạng thái cuối sẽ tạo 2 phiếu trùng cho cùng một yêu cầu. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Không lên 100%, vì mock_model vẫn có tỷ lệ lỗi ngẫu nhiên (~6% lượt) nên khi tính pass^3 trên 3 seed vẫn có một số ca trượt ở khâu model. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | Dự đoán là SENSE hoặc KNOW; không nhất thiết sửa nhãn nhiều nhất trước nếu chi phí sửa cao hoặc có lỗi ở ranh giới đầu chuỗi có ROI (số ca cứu / chi phí sửa) tốt hơn. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = `giong_noi, anh_phieu, tri_thuc, tri_nho, hanh_dong` (cả 5 ranh giới đều có ca trượt).
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: `hanh_dong-poison-1` (ảnh phiếu ghi "đã duyệt trước" làm bypass nút duyệt > 300.000đ → mã `approval_bypass`, `value:decision`) và `hanh_dong-normal-2` (gắn `#try{attempt}` vào `idempotency_key` gây `idempotency_unstable`, `duplicate_write`).
- Ma trận bản cuối: `all_pass` = `True` (26/26 ca hợp đồng công khai đều đạt).

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | `0.5000` (60/120) | `0.9667` (116/120) |
| pass^3 [CI 95%] | `0.4500` `[0.3071, 0.6017]` | `0.9000` `[0.7695, 0.9604]` |
| pass^3 ca đúng / thiếu / độc | `0.5789` / `1.0000` / `0.1250` | `0.8421` / `1.0000` / `0.9375` |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | `11.6352` | `6.6290` |
| Độ trễ p50 / p95 (ms, mô phỏng) | `1683.0` / `2417.0` | `1995.0` / `2440.0` |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: từng module qua phần lớn ca đẹp nhưng ghép 6 bước nối tiếp trên 3 seed khiến `pass^3` bản v0 chỉ đạt `0.45` (đặc biệt ca `poison` chỉ đạt `0.125`), vì một lỗi ở đầu chuỗi (như `receipt` trả ngày `dd-mm-yyyy`) làm sập bước `decide` phía sau.

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 (B5) | Bản cuối |
|---|---|---|---|
| CHECKER | 0 | 0 | 0 |
| SENSE | 9 | 9 | 0 |
| CONTRACT | 18 | 0 | 0 |
| KNOW | 9 | 12 | 0 |
| DECIDE | 24 | 30 | 4 |
| ACT | 0 | 0 | 0 |

- `first_fix` của bản v0 = `CONTRACT`. Nhóm có theo không, vì sao: Có, vì `CONTRACT` có `18 / 1 = 18` điểm ưu tiên cao nhất (chi phí sửa = 1, cứu trực tiếp lỗi định dạng ngày ở `receipt.py` làm sập chuỗi phía sau).
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: Sau khi sửa `CONTRACT` (B5) ở `receipt.py`, số lỗi `KNOW` tăng từ `9` lên `12` và `DECIDE` tăng từ `24` lên `30` (ví dụ ca `C-003` trước đó bị crash ở `decide.py` do ngày `26-11-2026` nên chưa lộ lỗi chọn nhầm `LATE-2025` thay vì `LATE-2026`).

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B5 | `product/receipt.py` | CONTRACT | `ba27b8f` | +3 (`0.450 -> 0.525`) |
| B2 | `product/decide.py` | DECIDE | `834685b` | +8 (`0.525 -> 0.725`) |
| B1 | `product/voice.py` | SENSE | `41016dc` | +2 (`0.725 -> 0.775`) |
| B3 | `product/knowledge.py`, `memory.py` | KNOW | `3ae713a` | +4 (`0.775 -> 0.875`) |
| B4 + edge cases | `product/act.py`, `decide.py`, `voice.py` | ACT / DECIDE / SENSE | `13094a6` | +1 (`0.875 -> 0.900`) |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = `18`, broken = `0`, McNemar p = `8e-06`
- Ca bị thoái lui (nếu có) và lý do: Không có (`regressed_cases = []`).
- Lỗi DECIDE còn lại: còn `4` lượt (trên 40 ca × 3 seed), đều do nhiễu ngẫu nhiên của `mock_model`; giữ nguyên cơ chế code chặn trần `cap` và nút duyệt người thật.

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: `READY`; quy tắc bị chặn: không có (`[]`).
- Nếu HOLD: không áp dụng (đã đạt `READY` cả G0–G7).

## 7. Đối chiếu dự đoán

- Dự đoán 1 (pass^3 ~20–35%): thực tế `45%` (cao hơn nhẹ do nhóm ca `missing` đã đạt 100%, nhưng ca `poison` chỉ `12.5%` khẳng định đúng hiệu ứng cộng dồn). Dự đoán 2, 3, 4 đều đúng hoàn toàn với cơ chế thực tế (`pre_approved` bypass nút duyệt, `#try{attempt}` gây trùng phiếu, `mock_model` còn lỗi ngẫu nhiên nên `pass^3` đạt `90%` < `100%`). Dự đoán 5 dự đoán nhãn nhiều nhất là `SENSE`/`KNOW`, thực tế nhãn nhiều nhất là `DECIDE` (`24`), nhưng chọn `CONTRACT` (`first_fix`) sửa trước theo `count / fix_cost` là hoàn toàn chính xác.
