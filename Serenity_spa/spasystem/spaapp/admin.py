import hashlib
from datetime import datetime

from flask import redirect, request, flash
from flask_admin import BaseView, expose, Admin, AdminIndexView
from flask_admin.contrib.sqla import ModelView
from flask_admin.contrib.sqla.validators import Unique
from flask_admin.form import BaseForm, DateTimePickerWidget
from flask_login import logout_user, current_user
from wtforms import SelectField, SelectMultipleField, IntegerField, TextAreaField, DateTimeField
from wtforms.fields.numeric import FloatField
from wtforms.validators import DataRequired, InputRequired, NumberRange, Optional, ValidationError
from sqlalchemy.orm import configure_mappers

from spaapp import app, db, dao, utils
from spaapp.models import (
    Branch, Category, Service, User, Booking, BookingDetail, Receipt, TreatmentPlan, Review,
    UserRoleEnum, BookingStatusEnum, PaymentMethodEnum, SpaSetting
)


configure_mappers()  # tạo sẵn các backref (category, branch...) trước khi Flask-Admin dựng form
# Flask-Admin 1.x khai báo field_flags dạng tuple, WTForms 3 cần dict (nếu không: lỗi 500 ở form có cột unique)
Unique.field_flags = {"unique": True}


def is_admin():
    return current_user.is_authenticated and current_user.user_role == UserRoleEnum.ADMIN


def enum_args(enum_cls):
    """Tham số cho ô chọn Enum (lưu theo tên, hiển thị theo nhãn)."""
    return {
        'choices': [(e.name, e.value if isinstance(e.value, str) else e.name) for e in enum_cls],
        'coerce': lambda v: v.name if isinstance(v, enum_cls) else str(v),
    }


def optional_id(value):
    return int(value) if value not in (None, '', 'None') else None


class MyAdminIndexView(AdminIndexView):
    @expose('/')
    def index(self):
        return self.render(
            'admin/index.html',
            stats=dao.count_services_by_cate(),
            booking_stats=dao.count_bookings_by_status()
        )


admin = Admin(app=app, name="Spa Serenity Admin", index_view=MyAdminIndexView())


class AdminView(ModelView):
    def is_accessible(self) -> bool:
        return is_admin()


class BaseAdminView(BaseView):
    def is_accessible(self) -> bool:
        return is_admin()


# ===== CHI NHÁNH, DANH MỤC =====
class BranchView(AdminView):
    form_excluded_columns = ['staff', 'bookings']


class CategoryView(AdminView):
    column_list = ['id', 'name']
    column_searchable_list = ['name']
    form_columns = ['name']
    form_args = {'name': {'validators': [DataRequired()]}}

    def on_model_change(self, form, model, is_created):
        model.name = model.name.strip()



class ServiceView(AdminView):
    column_list = ['id', 'name', 'price', 'duration', 'active', 'category']
    column_searchable_list = ['name']
    can_export = True
    column_editable_list = ['name', 'active']
    column_filters = ['name', 'price', 'duration', 'category_id']
    form_columns = ['name', 'category', 'price', 'duration', 'description', 'image', 'active']
    form_overrides = {'price': FloatField}
    form_args = {
        'name': {'validators': [DataRequired()]},
        'category': {'validators': [DataRequired()]},
        'price': {'validators': [InputRequired(), NumberRange(min=0)]},
        'duration': {'validators': [InputRequired(), NumberRange(min=1)]},
    }

    def on_model_change(self, form, model, is_created):
        if is_created:
            model.created_by_id = current_user.id



class UserView(AdminView):
    column_list = ['id', 'name', 'username', 'phone', 'user_role', 'specialty', 'branch', 'active', 'no_show_count']
    column_searchable_list = ['name', 'username', 'phone']
    column_filters = ['user_role', 'active', 'branch_id']
    form_columns = ['name', 'username', 'password', 'phone', 'email', 'user_role', 'branch', 'specialty', 'active']
    form_overrides = {'user_role': SelectField}
    form_args = {'user_role': enum_args(UserRoleEnum)}

    def on_model_change(self, form, model, is_created):
        model.user_role = UserRoleEnum[form.user_role.data]
        model.username = model.username.strip()

        with db.session.no_autoflush:
            existing = dao.check_existing_username(model.username)
        if existing and existing is not model:
            raise ValidationError(f'Username {model.username} đã tồn tại!')
        if model.phone and not utils.validate_phone(model.phone):
            raise ValidationError('Số điện thoại phải có 10-11 chữ số, bắt đầu bằng 0!')
        if model.user_role in (UserRoleEnum.RECEPTIONIST, UserRoleEnum.TECHNICIAN) and not form.branch.data:
            raise ValidationError('Lễ tân và kỹ thuật viên phải thuộc một chi nhánh!')


        if is_created or len(model.password) != 32:
            model.password = hashlib.md5(model.password.strip().encode('utf-8')).hexdigest()

    def delete_model(self, model):
        has_history = (model.customer_bookings or model.customer_receipts
                       or model.assigned_bookings or model.confirmed_bookings
                       or model.created_receipts or model.treatment_plans
                       or model.managed_plans or model.reviews
                       or model.managed_services)

        if has_history:  # có lịch sử thì chỉ khóa tài khoản
            model.active = False
            db.session.commit()
            flash(f'{model.name} đã có dữ liệu liên quan nên chỉ bị khóa, không xóa.', 'warning')
            return False

        for n in model.notifications:  # xóa thông báo trước
            db.session.delete(n)
        db.session.delete(model)  # rồi xóa người dùng
        db.session.commit()
        return True

# ===== LỊCH HẸN: tạo qua dao.create_booking =====
class BookingCreateForm(BaseForm):
    customer_id = SelectField('Khách hàng', coerce=int, validators=[DataRequired()])
    branch_id = SelectField('Chi nhánh', coerce=int, validators=[DataRequired()])
    appointment_date = DateTimeField('Thời gian hẹn', format=['%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M'],
                                     widget=DateTimePickerWidget(), validators=[DataRequired()])
    guest_count = IntegerField('Số khách', default=1, validators=[InputRequired(), NumberRange(min=1)])
    service_ids = SelectMultipleField('Dịch vụ', coerce=int)
    technician_id = SelectField('Kỹ thuật viên (bỏ trống = chờ xác nhận)', coerce=optional_id,
                                validators=[Optional()])
    note = TextAreaField('Ghi chú')


class BookingView(AdminView):
    column_list = ['id', 'booking_code', 'customer', 'branch', 'technician', 'appointment_date', 'guest_count', 'status']
    column_searchable_list = ['booking_code']
    column_filters = ['status', 'appointment_date', 'branch_id']
    form_columns = ['customer', 'branch', 'technician', 'appointment_date', 'end_date', 'guest_count', 'status', 'note']
    form_overrides = {'status': SelectField}
    form_args = {'status': enum_args(BookingStatusEnum)}

    def create_form(self, obj=None):
        form = BookingCreateForm(request.form if request.method == 'POST' else None)
        customers = User.query.filter_by(user_role=UserRoleEnum.CUSTOMER, active=True).all()
        techs = User.query.filter_by(user_role=UserRoleEnum.TECHNICIAN, active=True).all()
        form.customer_id.choices = [(u.id, f'{u.name} ({u.username})') for u in customers]
        form.branch_id.choices = [(b.id, b.name) for b in dao.load_branches()]
        form.service_ids.choices = [(s.id, s.name) for s in dao.load_all_active_services()]
        form.technician_id.choices = [('', '-- Chưa phân công --')] + [
            (t.id, f'{t.name} - {t.branch}') for t in techs]
        return form

    def create_model(self, form):
        try:
            services = [dao.get_service_by_id(i) for i in form.service_ids.data]
            start = form.appointment_date.data
            duration = sum(s.duration for s in services) or 60

            ok, message, end = utils.validate_booking_time(start, duration)
            if not ok:
                raise ValueError(message)
            branch_id, guests = form.branch_id.data, form.guest_count.data
            available, remain = dao.check_slot_available(branch_id, start, end, guests)
            if not available:
                raise ValueError(f'Khung giờ này chỉ còn {remain} kỹ thuật viên rảnh!')

            tech_id = form.technician_id.data
            if tech_id and tech_id not in [t.id for t in dao.get_free_technicians(branch_id, start, end)]:
                raise ValueError('Kỹ thuật viên không thuộc chi nhánh này hoặc đã bận!')

            booking = dao.create_booking(
                customer=dao.get_user_by_id(form.customer_id.data), branch_id=branch_id,
                start_dt=start, end_dt=end, guest_count=guests, note=form.note.data,
                service_items=[{'service': s, 'quantity': 1} for s in services],
                no_service_selected=not services
            )
            if tech_id:
                dao.confirm_and_assign_booking(booking, current_user, tech_id)
            return booking
        except Exception as ex:
            db.session.rollback()
            flash(f'Không tạo được lịch hẹn: {ex}', 'error')
            return False

    def on_model_change(self, form, model, is_created):
        model.status = BookingStatusEnum[form.status.data]
        if model.end_date <= model.appointment_date:
            raise ValidationError('Giờ kết thúc phải sau giờ hẹn!')


# ===== HÓA ĐƠN: tạo qua dao.create_receipt_from_booking =====
class ReceiptCreateForm(BaseForm):
    booking_id = SelectField('Lịch hẹn chờ thanh toán', coerce=int, validators=[DataRequired()])
    payment_method = SelectField('Phương thức thanh toán', **enum_args(PaymentMethodEnum))


class ReceiptView(AdminView):
    # Hóa đơn chỉ được sinh từ luồng thanh toán; admin chỉ tra cứu để tránh tạo/sửa sai số tiền.
    can_create = False
    can_edit = False
    can_delete = False
    can_view_details = True
    column_list = ['id', 'invoice_code', 'customer', 'staff', 'subtotal', 'discount_code',
                   'discount_amount', 'vat_rate', 'vat_amount', 'total_amount',
                   'payment_method', 'is_paid', 'created_date']
    column_searchable_list = ['invoice_code']
    column_filters = ['payment_method', 'is_paid', 'created_date']
    column_default_sort = ('created_date', True)
    column_labels = {
        'invoice_code': 'Mã hóa đơn', 'customer': 'Khách hàng', 'staff': 'Nhân viên thu ngân',
        'subtotal': 'Tạm tính (VNĐ)', 'discount_code': 'Mã giảm giá',
        'discount_amount': 'Tiền giảm (VNĐ)', 'vat_rate': 'VAT (%)',
        'vat_amount': 'Tiền VAT (VNĐ)', 'total_amount': 'Tổng thanh toán (VNĐ)',
        'payment_method': 'Phương thức', 'is_paid': 'Đã thanh toán', 'created_date': 'Ngày lập'
    }


class StatsView(BaseAdminView):
    @expose('/')
    def index(self):
        return self.render(
            'admin/stats.html',
            revenue_services=dao.stats_revenue_by_service(kw=request.args.get('kw')),
            revenue_time=dao.stats_revenue_by_time(
                time=request.args.get('time', 'month'),
                year=request.args.get('year')
            ),
            service_frequency=dao.stats_service_frequency_by_month(request.args.get('year'))
        )


class SpaSettingsView(BaseAdminView):
    @expose('/', methods=['GET', 'POST'])
    def index(self):
        settings = dao.get_spa_settings()
        if request.method == 'POST':
            try:
                dao.update_spa_settings(
                    request.form.get('vat_rate'),
                    request.form.get('daily_limit'),
                    request.form.get('max_discount'),
                    request.form.get('promotion_code'),
                    request.form.get('promotion_percent')
                )
                for service in dao.load_all_active_services():
                    raw_price = request.form.get(f'price_{service.id}')
                    if raw_price not in (None, ''):
                        price = float(raw_price)
                        if price < 0:
                            raise ValueError('Giá dịch vụ không được âm!')
                        service.price = price
                db.session.commit()
                flash('Đã cập nhật quy định vận hành spa!', 'success')
                return redirect('/admin/spa-settings/')
            except (TypeError, ValueError) as ex:
                db.session.rollback()
                flash(str(ex), 'danger')
        return self.render('admin/settings.html', settings=settings,
                           services=dao.load_all_active_services())


class LogoutView(BaseAdminView):
    @expose('/')
    def index(self):
        logout_user()
        return redirect('/admin')


admin.add_view(BranchView(Branch, db.session, name='Chi nhánh'))
admin.add_view(CategoryView(Category, db.session, name='Danh mục'))
admin.add_view(ServiceView(Service, db.session, name='Dịch vụ'))
admin.add_view(UserView(User, db.session, name='Nhân sự & KH'))
admin.add_view(BookingView(Booking, db.session, name='Lịch hẹn'))
admin.add_view(ReceiptView(Receipt, db.session, name='Hóa đơn'))
admin.add_view(AdminView(TreatmentPlan, db.session, name='Phiếu liệu trình'))
admin.add_view(AdminView(Review, db.session, name='Đánh giá'))
admin.add_view(StatsView(name='Thống kê', endpoint='stats'))
admin.add_view(SpaSettingsView(name='Cấu hình hệ thống', endpoint='spa-settings'))
admin.add_view(LogoutView(name='Đăng xuất'))