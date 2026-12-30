from sqlalchemy import Column, Integer, Float, String, Text, Boolean, ForeignKey, Enum, DateTime
from sqlalchemy.orm import relationship
from spaapp import db, app
from enum import Enum as RoleEnum
from flask_login import UserMixin
from datetime import datetime, timedelta


class BaseModel(db.Model):
    __abstract__ = True

    id = Column(Integer, primary_key=True, autoincrement=True)


class UserRoleEnum(RoleEnum):
    ADMIN = 1         # Quản trị viên / Quản lý
    RECEPTIONIST = 2  # Lễ tân
    TECHNICIAN = 3    # Kỹ thuật viên (KTV)
    CUSTOMER = 4      # Khách hàng


class BookingStatusEnum(RoleEnum):
    PENDING = 'Chờ xác nhận'
    CONFIRMED = 'Đã xác nhận'
    IN_PROGRESS = 'Đang thực hiện'
    WAITING_PAYMENT = 'Chờ thanh toán'
    COMPLETED = 'Đã hoàn thành'
    CANCELLED = 'Đã hủy'


class PaymentMethodEnum(RoleEnum):
    CASH = 'Tiền mặt'
    ZALOPAY_QR = 'ZaloPay QR'


class SpaSetting(BaseModel):
    """Cấu hình vận hành có thể thay đổi bởi quản lý spa."""
    vat_rate = Column(Float, nullable=False, default=10.0)
    max_guests_per_technician_day = Column(Integer, nullable=False, default=5)
    max_discount_percent = Column(Float, nullable=False, default=20.0)
    promotion_code = Column(String(40), nullable=False, default='SERENITY20')
    promotion_percent = Column(Float, nullable=False, default=20.0)


class Branch(BaseModel):
    """Chi nhánh cửa hàng"""
    name = Column(String(100), nullable=False, unique=True)
    address = Column(String(200), nullable=False)
    phone = Column(String(20))
    open_hour = Column(Integer, default=9)
    close_hour = Column(Integer, default=21)
    staff = relationship('User', backref='branch', lazy=True)
    bookings = relationship('Booking', backref='branch', lazy=True)

    def __str__(self):
        return self.name


class User(BaseModel, UserMixin):
    """KhachHang / NhanVien / QuanTriVien"""
    name = Column(String(50), nullable=False)
    username = Column(String(50), nullable=False, unique=True)
    password = Column(String(100), nullable=False)
    phone = Column(String(20), nullable=True)
    email = Column(String(100), nullable=True)
    avatar = Column(
        String(255),
        default='https://res.cloudinary.com/dxxwcby8l/image/upload/v1647056401/ipmsmnxjydrhpo21xrd8.jpg'
    )
    user_role = Column(Enum(UserRoleEnum), default=UserRoleEnum.CUSTOMER)
    specialty = Column(String(100), nullable=True)  # Chuyên môn dành cho KTV
    active = Column(Boolean, default=True)
    no_show_count = Column(Integer, default=0)      # Đếm số lần khách không đến (UC01 - B5.2)
    branch_id = Column(Integer, ForeignKey('branch.id'), nullable=True)

    def __str__(self):
        return self.name


class Category(BaseModel):
    """Danh mục dịch vụ"""
    name = Column(String(50), nullable=False, unique=True)
    services = relationship('Service', backref='category', lazy=True)

    def __str__(self):
        return self.name


class Service(BaseModel):
    """DichVu"""
    name = Column(String(100), nullable=False)
    description = Column(Text)
    image = Column(String(255))
    active = Column(Boolean, default=True)
    price = Column(Float, default=0)
    duration = Column(Integer, default=60)  # Thời lượng (phút)
    category_id = Column(Integer, ForeignKey('category.id'), nullable=False)
    created_by_id = Column(Integer, ForeignKey('user.id'), nullable=True)
    created_by = relationship('User', foreign_keys=[created_by_id], backref='managed_services')

    def __str__(self):
        return self.name


class Booking(BaseModel):
    """LichHen"""
    booking_code = Column(String(20), nullable=False, unique=True)
    created_date = Column(DateTime, default=datetime.now)
    appointment_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime, nullable=False)
    actual_start_time = Column(DateTime, nullable=True)
    guest_count = Column(Integer, default=1)
    note = Column(Text, nullable=True)
    cancel_reason = Column(Text, nullable=True)
    no_service_selected = Column(Boolean, default=False)
    discount_code = Column(String(40), nullable=True)
    status = Column(Enum(BookingStatusEnum), default=BookingStatusEnum.PENDING)

    customer_id = Column(Integer, ForeignKey('user.id'), nullable=False)
    technician_id = Column(Integer, ForeignKey('user.id'), nullable=True)
    receptionist_id = Column(Integer, ForeignKey('user.id'), nullable=True)
    branch_id = Column(Integer, ForeignKey('branch.id'), nullable=False)

    customer = relationship('User', foreign_keys=[customer_id], backref='customer_bookings')
    technician = relationship('User', foreign_keys=[technician_id], backref='assigned_bookings')
    receptionist = relationship('User', foreign_keys=[receptionist_id], backref='confirmed_bookings')
    details = relationship('BookingDetail', backref='booking', lazy=True, cascade='all, delete-orphan')
    receipt = relationship('Receipt', backref='booking', uselist=False, lazy=True)

    def __str__(self):
        return self.booking_code


class BookingDetail(BaseModel):
    """Chi tiết dịch vụ trong lịch hẹn (chốt đơn giá theo BR5)"""
    quantity = Column(Integer, default=1)
    price = Column(Float, default=0)
    duration = Column(Integer, default=60)
    is_done = Column(Boolean, default=False)
    booking_id = Column(Integer, ForeignKey('booking.id'), nullable=False)
    service_id = Column(Integer, ForeignKey('service.id'), nullable=False)
    service = relationship('Service', backref='booking_details')


class Receipt(BaseModel):
    """HoaDon"""
    invoice_code = Column(String(20), nullable=False, unique=True)
    created_date = Column(DateTime, default=datetime.now)
    total_amount = Column(Float, default=0)
    payment_method = Column(Enum(PaymentMethodEnum), default=PaymentMethodEnum.CASH)
    is_paid = Column(Boolean, default=True)
    subtotal = Column(Float, default=0)
    discount_percent = Column(Float, default=0)
    discount_amount = Column(Float, default=0)
    discount_code = Column(String(40), nullable=True)
    vat_rate = Column(Float, default=10)
    vat_amount = Column(Float, default=0)

    booking_id = Column(Integer, ForeignKey('booking.id'), nullable=True)
    customer_id = Column(Integer, ForeignKey('user.id'), nullable=False)
    staff_id = Column(Integer, ForeignKey('user.id'), nullable=False)

    customer = relationship('User', foreign_keys=[customer_id], backref='customer_receipts')
    staff = relationship('User', foreign_keys=[staff_id], backref='created_receipts')
    details = relationship('ReceiptDetails', backref='receipt', lazy=True, cascade='all, delete-orphan')

    def __str__(self):
        return self.invoice_code


class ReceiptDetails(BaseModel):
    """ChiTietHoaDon"""
    quantity = Column(Integer, default=1)
    price = Column(Float, default=0)
    receipt_id = Column(Integer, ForeignKey('receipt.id'), nullable=False)
    service_id = Column(Integer, ForeignKey('service.id'), nullable=False)
    service = relationship('Service', backref='receipt_details')


class TreatmentPlan(BaseModel):
    """PhieuLieuTrinh"""
    created_date = Column(DateTime, default=datetime.now)
    total_sessions = Column(Integer, default=1)
    note = Column(Text, nullable=True)

    customer_id = Column(Integer, ForeignKey('user.id'), nullable=False)
    technician_id = Column(Integer, ForeignKey('user.id'), nullable=True)
    service_id = Column(Integer, ForeignKey('service.id'), nullable=False)

    customer = relationship('User', foreign_keys=[customer_id], backref='treatment_plans')
    technician = relationship('User', foreign_keys=[technician_id], backref='managed_plans')
    service = relationship('Service', backref='treatment_plans')
    details = relationship('TreatmentDetail', backref='plan', lazy=True, cascade='all, delete-orphan')


class TreatmentDetail(BaseModel):
    """ChiTietLieuTrinh (ghi nhận kết quả buổi làm của KTV)"""
    performed_date = Column(DateTime, default=datetime.now)
    customer_condition = Column(Text, nullable=True)
    result = Column(Text, nullable=True)
    products_used = Column(String(255), nullable=True)
    note = Column(Text, nullable=True)

    plan_id = Column(Integer, ForeignKey('treatment_plan.id'), nullable=False)
    booking_id = Column(Integer, ForeignKey('booking.id'), nullable=True)


class Review(BaseModel):
    """Đánh giá dịch vụ (Bảng 1.1)"""
    rating = Column(Integer, nullable=False)  # 1..5
    comment = Column(Text, nullable=True)
    created_date = Column(DateTime, default=datetime.now)
    customer_id = Column(Integer, ForeignKey('user.id'), nullable=False)
    service_id = Column(Integer, ForeignKey('service.id'), nullable=False)

    customer = relationship('User', foreign_keys=[customer_id], backref='reviews')
    service = relationship('Service', backref='reviews')


class Notification(BaseModel):
    """Thông báo mô phỏng Zalo / SMS / Email"""
    channel = Column(String(20), default='Zalo')
    content = Column(Text, nullable=False)
    is_read = Column(Boolean, default=False)
    created_date = Column(DateTime, default=datetime.now)
    user_id = Column(Integer, ForeignKey('user.id'), nullable=False)

    user = relationship('User', foreign_keys=[user_id], backref='notifications')


if __name__ == '__main__':
    with app.app_context():
        db.create_all()

        import hashlib
        pw = str(hashlib.md5('123456'.encode('utf-8')).hexdigest())

        if Branch.query.count() == 0:
            b1 = Branch(name='Chi nhánh Quận 1', address='123 Nguyễn Huệ, Q.1, TP.HCM', phone='02838221111')
            b2 = Branch(name='Chi nhánh Thủ Đức', address='45 Võ Văn Ngân, Thủ Đức, TP.HCM', phone='02838992222')
            db.session.add_all([b1, b2])
            db.session.commit()

        b1 = Branch.query.first()
        b2 = Branch.query.offset(1).first()

        if User.query.count() == 0:
            users = [
                User(name='Quản lý Spa', username='admin', password=pw, phone='0901000001',
                     email='admin@spa.vn', user_role=UserRoleEnum.ADMIN, branch_id=b1.id),
                User(name='Nguyễn Lan (Lễ tân)', username='letan1', password=pw, phone='0901000002',
                     email='letan1@spa.vn', user_role=UserRoleEnum.RECEPTIONIST, branch_id=b1.id),
                User(name='Trần Thảo (Lễ tân CN2)', username='letan2', password=pw, phone='0901000003',
                     email='letan2@spa.vn', user_role=UserRoleEnum.RECEPTIONIST, branch_id=b2.id),
                User(name='Lê Mai (KTV)', username='ktv1', password=pw, phone='0901000011',
                     specialty='Chăm sóc da mặt', user_role=UserRoleEnum.TECHNICIAN, branch_id=b1.id),
                User(name='Phạm Hoa (KTV)', username='ktv2', password=pw, phone='0901000012',
                     specialty='Massage thư giãn', user_role=UserRoleEnum.TECHNICIAN, branch_id=b1.id),
                User(name='Võ Linh (KTV)', username='ktv3', password=pw, phone='0901000013',
                     specialty='Gội đầu dưỡng sinh', user_role=UserRoleEnum.TECHNICIAN, branch_id=b1.id),
                User(name='Đặng Vy (KTV CN2)', username='ktv4', password=pw, phone='0901000014',
                     specialty='Chăm sóc da & Body', user_role=UserRoleEnum.TECHNICIAN, branch_id=b2.id),
                User(name='Hoàng Ngọc (KTV CN2)', username='ktv5', password=pw, phone='0901000015',
                     specialty='Massage thảo mộc', user_role=UserRoleEnum.TECHNICIAN, branch_id=b2.id),
                User(name='Nguyễn Minh Anh', username='khach1', password=pw, phone='0912345678',
                     email='minhanh@gmail.com', user_role=UserRoleEnum.CUSTOMER),
            ]
            db.session.add_all(users)
            db.session.commit()

        admin_user = User.query.filter_by(user_role=UserRoleEnum.ADMIN).first()

        if Category.query.count() == 0:
            db.session.add_all([
                Category(name='Chăm sóc da mặt'),
                Category(name='Massage thư giãn'),
                Category(name='Gội đầu dưỡng sinh'),
                Category(name='Chăm sóc cơ thể')
            ])
            db.session.commit()

        if Service.query.count() == 0:
            services = [
                ("Chăm sóc da mặt cơ bản", "Làm sạch sâu, xông hơi, hút mụn và đắp mặt nạ cấp ẩm.", 350000, 60, 1,
                 "/static/images/chamsocdamatcoban.jpg"),
                ("Liệu trình cấp ẩm HA", "Điện di tinh chất Hyaluronic Acid giúp da căng bóng.", 650000, 60, 1,
                 "/static/images/lieutrinhcapamha.png"),
                ("Lấy nhân mụn chuẩn y khoa", "Sát khuẩn, lấy nhân mụn kết hợp ánh sáng sinh học.", 450000, 90, 1,
                 "/static/images/nhamun.jpg"),
                ("Massage body đá nóng", "Thư giãn cơ bắp với đá bazan nóng tự nhiên.", 500000, 90, 2,
                 "/static/images/masabody.jpg"),
                ("Massage cổ vai gáy", "Giảm đau nhức vùng vai gáy, phù hợp dân văn phòng.", 300000, 60, 2,
                 "/static/images/masacovai.jpg"),
                ("Massage tinh dầu thảo mộc", "Ấn huyệt nhẹ nhàng kết hợp tinh dầu oải hương.", 480000, 60, 2,
                 "/static/images/masatinhdau.jpg"),
                ("Gội đầu dưỡng sinh Trung Hoa", "Gội thảo dược, massage đầu vai gáy, đắp mắt ấm.", 250000, 60, 3,
                 "/static/images/goidau.jpg"),
                ("Tẩy tế bào chết toàn thân", "Cà phê nguyên chất và dầu dừa giúp sáng mịn da.", 400000, 60, 4,
                 "/static/images/taytebaochet.jpg"),
                ("Ủ trắng phi thuyền collagen", "Nuôi dưỡng làn da đều màu và bổ sung độ ẩm.", 850000, 90, 4,
                 "/static/images/utrang.jpg"),
            ]
            for name, desc, price, duration, cate_id, img in services:
                db.session.add(Service(
                    name=name, description=desc, price=price, duration=duration,
                    image=img, category_id=cate_id, created_by_id=admin_user.id

                ))
            db.session.commit()

        # Dữ liệu mẫu cho Lịch hẹn, Hóa đơn, Liệu trình, Đánh giá để biểu đồ/danh sách có sẵn số liệu
        if Booking.query.count() == 0:
            customer = User.query.filter_by(username='khach1').first()
            letan = User.query.filter_by(username='letan1').first()
            ktv = User.query.filter_by(username='ktv1').first()
            s1 = Service.query.get(1)
            s4 = Service.query.get(4)

            now = datetime.now()
            past_start = (now - timedelta(days=2)).replace(hour=14, minute=0, second=0, microsecond=0)
            b_done = Booking(
                booking_code='SPA260001',
                created_date=now - timedelta(days=3),
                appointment_date=past_start,
                end_date=past_start + timedelta(minutes=s1.duration),
                actual_start_time=past_start,
                guest_count=1,
                note='Khách da nhạy cảm',
                status=BookingStatusEnum.COMPLETED,
                customer_id=customer.id,
                technician_id=ktv.id,
                receptionist_id=letan.id,
                branch_id=b1.id
            )
            db.session.add(b_done)
            db.session.flush()
            db.session.add(BookingDetail(
                booking_id=b_done.id, service_id=s1.id, quantity=1,
                price=s1.price, duration=s1.duration, is_done=True
            ))

            r = Receipt(
                invoice_code='HD260001',
                created_date=past_start + timedelta(hours=1),
                total_amount=s1.price,
                payment_method=PaymentMethodEnum.ZALOPAY_QR,
                is_paid=True,
                booking_id=b_done.id,
                customer_id=customer.id,
                staff_id=letan.id
            )
            db.session.add(r)
            db.session.flush()
            db.session.add(ReceiptDetails(
                receipt_id=r.id, service_id=s1.id, quantity=1, price=s1.price
            ))

            plan = TreatmentPlan(
                customer_id=customer.id, technician_id=ktv.id,
                service_id=s1.id, total_sessions=5, note='Liệu trình phục hồi ẩm'
            )
            db.session.add(plan)
            db.session.flush()
            db.session.add(TreatmentDetail(
                plan_id=plan.id, booking_id=b_done.id, performed_date=past_start,
                customer_condition='Da khô nhẹ vùng má',
                result='Da dịu, đủ ẩm sau buổi 1',
                products_used='Sữa rửa mặt dịu nhẹ, Mặt nạ HA'
            ))

            future_start = (now + timedelta(days=1)).replace(hour=10, minute=0, second=0, microsecond=0)
            b_pending = Booking(
                booking_code='SPA260002',
                appointment_date=future_start,
                end_date=future_start + timedelta(minutes=s4.duration),
                guest_count=1,
                note='Muốn phòng yên tĩnh',
                status=BookingStatusEnum.PENDING,
                customer_id=customer.id,
                branch_id=b1.id
            )
            db.session.add(b_pending)
            db.session.flush()
            db.session.add(BookingDetail(
                booking_id=b_pending.id, service_id=s4.id, quantity=1,
                price=s4.price, duration=s4.duration
            ))

            db.session.add(Review(
                rating=5, comment='Nhân viên nhiệt tình, da mịn rõ rệt!',
                customer_id=customer.id, service_id=s1.id
            ))
            db.session.add(Notification(
                channel='Zalo', user_id=customer.id,
                content='Lịch hẹn SPA260002 đang ở trạng thái Chờ xác nhận. Cảm ơn quý khách!'
            ))
            db.session.commit()