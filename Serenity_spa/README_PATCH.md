# Các cập nhật trong bản sửa

- Trang quản trị Hóa đơn: chuyển sang chế độ tra cứu, không cho tạo/sửa/xóa trực tiếp; bổ sung cột tạm tính, mã giảm giá, số tiền giảm, VAT, tiền VAT và tổng thanh toán.
- Cấu hình hệ thống: quản lý VAT, giới hạn khách/KTV/ngày, giảm tối đa 20%/dịch vụ, bảng giá dịch vụ, mã khuyến mãi và tỷ lệ giảm.
- Khách hàng nhập mã giảm giá trong bước đặt lịch. Mã mặc định: `SERENITY20`, giảm 20% (quản lý có thể thay đổi tại Cấu hình hệ thống).
- Khi thanh toán, hệ thống áp dụng giảm giá trước rồi tính VAT trên số tiền còn lại.
- Hóa đơn in rõ: tạm tính, mã giảm giá, tiền giảm, tiền sau giảm, thuế suất VAT, tiền VAT và tổng thanh toán.
- `main.py` bổ sung migration tự thêm cột mới vào cơ sở dữ liệu cũ khi khởi chạy.

## Chạy dự án

Từ thư mục `Serenity_spa/spasystem`:

```bash
python -m pip install -r ../requirements.txt
python main.py
```

Nếu đang dùng cơ sở dữ liệu MySQL, hãy sao lưu DB trước khi chạy bản mới. Migration thêm cột tự động; không xóa dữ liệu cũ.

## Công thức

`Tạm tính = tổng(đơn giá × số lượng)`

`Tiền giảm = tổng(từng dòng dịch vụ × tỷ lệ giảm)` (tỷ lệ không vượt 20%/dịch vụ)

`Tiền chịu thuế = Tạm tính - Tiền giảm`

`Tiền VAT = Tiền chịu thuế × VAT / 100`

`Tổng thanh toán = Tiền chịu thuế + Tiền VAT`

## Kiểm thử

Đã kiểm tra cú pháp Python bằng `compileall`. Môi trường đóng gói hiện tại không có Flask/SQLAlchemy/Flask-Admin nên chưa chạy được kiểm thử tích hợp HTTP và DB tại đây. Hãy kiểm thử trang `/admin/`, `/admin/receipt/`, `/admin/spa-settings/`, đặt lịch có/không có mã giảm giá và in hóa đơn sau khi cài requirements trên máy của bạn.
