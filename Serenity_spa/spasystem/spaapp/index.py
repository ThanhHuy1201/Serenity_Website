import math
from datetime import datetime, timedelta
from functools import wraps

from flask import render_template, request, redirect, flash, session, url_for
from flask_login import login_user, logout_user, login_required, current_user

from spaapp import app, dao, login, utils
from spaapp.models import UserRoleEnum, BookingStatusEnum, PaymentMethodEnum, User


def role_required(*roles):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if not current_user.is_authenticated:
                return redirect(url_for('login_view', next=request.path))
            if current_user.user_role not in roles:
                flash('Bạn không có quyền truy cập chức năng này!', 'danger')
                return redirect('/')
            return f(*args, **kwargs)
        return wrapper
    return decorator


@app.route('/')
def index():
    kw = request.args.get('kw')
    cate_id = request.args.get('category_id')
    page = int(request.args.get('page', 1))

    services = dao.load_services(kw=kw, cate_id=cate_id, page=page)
    page_size = app.config['PAGE_SIZE']
    total = dao.count_services(kw=kw, cate_id=cate_id)
    return render_template('index.html', services=services, pages=math.ceil(total / page_size))


@app.route('/services/<int:service_id>')
def service_detail(service_id):
    service = dao.get_service_by_id(service_id)
    if not service:
        flash('Không tìm thấy dịch vụ!', 'danger')
        return redirect('/')
    reviews = dao.get_service_reviews(service_id)
    avg_rating = round(sum(r.rating for r in reviews) / len(reviews), 1) if reviews else 0
    return render_template('service_detail.html', service=service, reviews=reviews, avg_rating=avg_rating)


@app.route('/services/<int:service_id>/review', methods=['post'])
@login_required
def add_service_review(service_id):
    rating = request.form.get('rating', 5)
    comment = request.form.get('comment', '').strip()
    dao.add_review(current_user.id, service_id, rating, comment)
    flash('Cảm ơn bạn đã đánh giá dịch vụ!', 'success')
    return redirect(f'/services/{service_id}')


@app.route('/login')
def login_view():
    return render_template('login.html')


@app.route('/login', methods=['post'])
def login_process():
    username = request.form.get('username')
    password = request.form.get('password')

    u = dao.authenticate(username=username, password=password)
    next_url = request.args.get('next')
    if u:
        login_user(user=u)
        if next_url:
            return redirect(next_url)
        if u.user_role == UserRoleEnum.ADMIN:
            return redirect('/admin')
        if u.user_role == UserRoleEnum.RECEPTIONIST:
            return redirect('/receptionist')
        if u.user_role == UserRoleEnum.TECHNICIAN:
            return redirect('/technician')
        return redirect('/')

    flash('Thông tin đăng nhập không hợp lệ!', 'danger')
    return redirect('/login' + (f'?next={next_url}' if next_url else ''))


@app.route('/logout')
def logout_process():
    logout_user()
    return redirect('/login')


@app.route('/register')
def register_view():
    return render_template('register.html')


@app.route('/register', methods=['post'])
def register_process():
    name = request.form.get('name')
    phone = request.form.get('phone')
    email = request.form.get('email')
    username = request.form.get('username')
    password = request.form.get('password')
    confirm = request.form.get('confirm')

    if not password or not confirm or password != confirm:
        flash('Mật khẩu KHÔNG khớp!', 'danger')
    elif phone and not utils.validate_phone(phone):
        flash('Số điện thoại không đúng định dạng (10-11 chữ số, bắt đầu bằng 0)!', 'danger')
    elif dao.check_existing_username(username=username):
        flash(f'Username {username} đã tồn tại!', 'danger')
    else:
        avatar = request.files.get('avatar')
        try:
            dao.add_user(name=name, username=username, password=password,
                         phone=phone, email=email, avatar=avatar)
        except Exception as ex:
            flash(f'Đăng ký thất bại: {str(ex)}', 'danger')
        else:
            flash('Đăng ký thành công, vui lòng đăng nhập!', 'success')
            return redirect('/login')

    return redirect('/register')


@app.route('/api/bookings', methods=['post'])
def add_to_booking():
    booking = session.get('booking') or {}
    svc_id = str(request.json.get('id'))
    svc = dao.get_service_by_id(int(svc_id))
    if not svc or not svc.active:
        return {'error': 'Dịch vụ hiện đã ngừng cung cấp!'}, 400

    if svc_id in booking:
        booking[svc_id]['quantity'] += 1
    else:
        booking[svc_id] = {
            'id': svc.id,
            'name': svc.name,
            'price': svc.price,
            'duration': svc.duration,
            'quantity': 1
        }
    session['booking'] = booking
    return utils.count_booking(booking)


@app.route('/api/bookings/<service_id>', methods=['put'])
def update_booking_cart(service_id):
    booking = session.get('booking') or {}
    if service_id in booking:
        qty = int(request.json.get('quantity', 1))
        if qty > 0:
            booking[service_id]['quantity'] = qty
            session['booking'] = booking
    return utils.count_booking(booking)


@app.route('/api/bookings/<service_id>', methods=['delete'])
def delete_booking_cart(service_id):
    booking = session.get('booking') or {}
    if service_id in booking:
        del booking[service_id]
        session['booking'] = booking
    return utils.count_booking(booking)


@app.route('/api/available-slots')
def api_available_slots():
    branch_id = request.args.get('branch_id', type=int)
    date_str = request.args.get('date')
    guest_count = request.args.get('guest_count', 1, type=int)
    duration = request.args.get('duration', 60, type=int)
    exclude_id = request.args.get('exclude_id', type=int)

    if not branch_id or not date_str:
        return {'slots': [], 'suggestions': []}

    slots = dao.get_available_slots(branch_id, date_str, guest_count, duration, exclude_id)
    suggestions = []
    if not any(s['is_ok'] for s in slots):
        try:
            ref_dt = datetime.strptime(f"{date_str} 09:00", '%Y-%m-%d %H:%M')
            suggestions = dao.get_nearest_suggestions(branch_id, ref_dt, guest_count, duration)
        except ValueError:
            pass
    return {'slots': slots, 'suggestions': suggestions}

@app.route('/booking')
def booking_view():
    min_date = datetime.now().strftime('%Y-%m-%d')
    max_date = (datetime.now() + timedelta(days=utils.MAX_ADVANCE_DAYS)).strftime('%Y-%m-%d')
    return render_template('booking.html', branches=dao.load_branches(),
                           min_date=min_date, max_date=max_date)


@app.route('/booking/review', methods=['post'])
@login_required
def booking_review():
    # B5.2: kiểm tra số lịch Chờ xác nhận & số lần no-show
    if (current_user.no_show_count or 0) >= utils.MAX_NO_SHOW:
        flash('Tài khoản đã nhiều lần không đến hẹn. Vui lòng liên hệ hotline Spa!', 'danger')
        return redirect('/booking')

    if dao.count_pending_bookings(current_user.id) >= utils.MAX_PENDING_BOOKINGS:
        flash(f'Bạn đã có tối đa {utils.MAX_PENDING_BOOKINGS} lịch "Chờ xác nhận". Vui lòng chờ xử lý!', 'danger')
        return redirect('/booking')

    phone = request.form.get('phone', '').strip()
    if not utils.validate_phone(phone):
        flash('Số điện thoại không hợp lệ (10-11 số, bắt đầu bằng 0)!', 'danger')
        return redirect('/booking')

    branch_id = request.form.get('branch_id', type=int)
    guest_count = request.form.get('guest_count', 1, type=int)
    date_str = request.form.get('date')
    time_str = request.form.get('time')
    note = request.form.get('note', '').strip()
    no_service = request.form.get('no_service_selected') == 'on'
    discount_code = request.form.get('discount_code', '').strip().upper()
    settings = dao.get_spa_settings()
    if discount_code and (discount_code != (settings.promotion_code or '').upper() or settings.promotion_percent <= 0):
        flash('Mã giảm giá không hợp lệ hoặc đã hết hiệu lực!', 'danger')
        return redirect('/booking')

    if not branch_id or not date_str or not time_str or guest_count < 1:
        flash('Vui lòng chọn đầy đủ chi nhánh, ngày hẹn, khung giờ và số người!', 'danger')
        return redirect('/booking')

    cart = session.get('booking') or {}
    service_items = []
    if not cart or no_service:
        no_service = True
        total_duration = utils.DEFAULT_CONSULT_DURATION
        total_amount = 0
    else:
        total_duration, total_amount = 0, 0
        for sid, item in cart.items():
            svc = dao.get_service_by_id(int(sid))
            if not svc or not svc.active:
                flash(f"Dịch vụ '{item['name']}' vừa ngừng cung cấp. Vui lòng chọn dịch vụ khác!", 'danger')
                return redirect('/booking')
            qty = int(item['quantity'])
            service_items.append({'service': svc, 'quantity': qty})
            total_duration += svc.duration
            total_amount += svc.price * qty

    try:
        start_dt = datetime.strptime(f"{date_str} {time_str}", '%Y-%m-%d %H:%M')
    except ValueError:
        flash('Ngày giờ hẹn không hợp lệ!', 'danger')
        return redirect('/booking')

    ok_time, err_msg, end_dt = utils.validate_booking_time(start_dt, total_duration)
    if not ok_time:
        flash(err_msg, 'danger')
        return redirect('/booking')

    is_ok, available = dao.check_slot_available(branch_id, start_dt, end_dt, guest_count)
    free_techs = dao.get_free_technicians(branch_id, start_dt, end_dt)
    if not is_ok or len(free_techs) < guest_count:
        suggestions = dao.get_nearest_suggestions(branch_id, start_dt, guest_count, total_duration)
        sug_text = ', '.join([f"{s['date']} {s['time']}" for s in suggestions])
        flash(f'Khung giờ đã hết chỗ (chỉ còn {available} KTV rảnh). Gợi ý gần nhất: {sug_text or "Liên hệ hotline"}', 'danger')
        return redirect('/booking')

    session['booking_draft'] = {
        'branch_id': branch_id,
        'guest_count': guest_count,
        'date': date_str,
        'time': time_str,
        'phone': phone,
        'note': note,
        'no_service_selected': no_service,
        'total_duration': total_duration,
        'total_amount': total_amount,
        'discount_code': discount_code
    }

    branch = next((b for b in dao.load_branches() if b.id == branch_id), None)
    return render_template('booking_review.html', draft=session['booking_draft'], branch=branch,
                           selected_services=service_items, start_dt=start_dt, end_dt=end_dt, settings=dao.get_spa_settings())


@app.route('/api/confirm-booking', methods=['post'])
@login_required
def confirm_booking():
    draft = session.get('booking_draft')
    if not draft:
        return {'status': 400, 'err_msg': 'Phiên đặt lịch đã hết hạn, vui lòng thực hiện lại!'}

    if dao.count_pending_bookings(current_user.id) >= utils.MAX_PENDING_BOOKINGS:
        return {'status': 400, 'err_msg': f'Bạn đã đạt giới hạn {utils.MAX_PENDING_BOOKINGS} lịch Chờ xác nhận!'}

    cart = session.get('booking') or {}
    service_items = []
    if not draft.get('no_service_selected') and cart:
        for sid, item in cart.items():
            svc = dao.get_service_by_id(int(sid))
            if not svc or not svc.active:
                return {'status': 400, 'err_msg': f"Dịch vụ '{item['name']}' vừa ngừng cung cấp!"}
            service_items.append({'service': svc, 'quantity': int(item['quantity'])})

    start_dt = datetime.strptime(f"{draft['date']} {draft['time']}", '%Y-%m-%d %H:%M')
    end_dt = start_dt + timedelta(minutes=int(draft['total_duration']))

    # B4.3: kiểm tra lại lần cuối phòng trường hợp khách khác vừa đặt mất chỗ
    is_ok, _ = dao.check_slot_available(draft['branch_id'], start_dt, end_dt, draft['guest_count'])
    if not is_ok or len(dao.get_free_technicians(draft['branch_id'], start_dt, end_dt)) < draft['guest_count']:
        return {'status': 409, 'err_msg': 'Khung giờ vừa hết chỗ! Vui lòng chọn khung giờ khác.'}

    try:
        b = dao.create_booking(
            customer=current_user,
            branch_id=draft['branch_id'],
            start_dt=start_dt,
            end_dt=end_dt,
            guest_count=draft['guest_count'],
            note=draft.get('note'),
            service_items=service_items,
            no_service_selected=draft.get('no_service_selected', False),
            phone=draft.get('phone'),
            discount_code=draft.get('discount_code')
        )
    except Exception as ex:
        return {'status': 500, 'err_msg': str(ex)}

    session.pop('booking', None)
    session.pop('booking_draft', None)
    return {'status': 200, 'booking_code': b.booking_code}


@app.route('/my-bookings')
@login_required
def my_bookings():
    return render_template(
        'my_bookings.html',
        bookings_list=dao.get_customer_bookings(current_user.id),
        notifications=dao.get_user_notifications(current_user.id)
    )


@app.route('/notifications/read', methods=['post'])
@login_required
def read_notifications():
    dao.mark_notifications_read(current_user.id)
    return redirect(request.referrer or '/my-bookings')


@app.route('/my-bookings/<int:booking_id>/cancel', methods=['post'])
@login_required
def customer_cancel_booking(booking_id):
    b = dao.get_booking_by_id(booking_id)
    if not b or b.customer_id != current_user.id:
        flash('Không tìm thấy lịch hẹn!', 'danger')
        return redirect('/my-bookings')
    if b.status not in (BookingStatusEnum.PENDING, BookingStatusEnum.CONFIRMED):
        flash('Không thể hủy lịch hẹn ở trạng thái hiện tại!', 'danger')
        return redirect('/my-bookings')
    dao.cancel_booking(b, request.form.get('reason', 'Khách hàng chủ động hủy'))
    flash(f'Đã hủy lịch hẹn {b.booking_code}.', 'info')
    return redirect('/my-bookings')


@app.route('/my-bookings/<int:booking_id>/reschedule', methods=['get', 'post'])
@login_required
def customer_reschedule_booking(booking_id):
    b = dao.get_booking_by_id(booking_id)
    if not b or b.customer_id != current_user.id or b.status not in (BookingStatusEnum.PENDING, BookingStatusEnum.CONFIRMED):
        flash('Không thể đổi lịch hẹn này!', 'danger')
        return redirect('/my-bookings')

    duration = int((b.end_date - b.appointment_date).total_seconds() // 60) or 60
    if request.method == 'POST':
        branch_id = request.form.get('branch_id', type=int)
        date_str = request.form.get('date')
        time_str = request.form.get('time')
        try:
            start_dt = datetime.strptime(f"{date_str} {time_str}", '%Y-%m-%d %H:%M')
        except (ValueError, TypeError):
            flash('Ngày giờ không hợp lệ!', 'danger')
            return redirect(request.path)

        ok_time, err_msg, end_dt = utils.validate_booking_time(start_dt, duration)
        if not ok_time:
            flash(err_msg, 'danger')
            return redirect(request.path)

        is_ok, _ = dao.check_slot_available(branch_id, start_dt, end_dt, b.guest_count, exclude_booking_id=b.id)
        free_techs = dao.get_free_technicians(branch_id, start_dt, end_dt, exclude_booking_id=b.id)
        if not is_ok or len(free_techs) < b.guest_count:
            flash('Khung giờ mới đã hết chỗ!', 'danger')
            return redirect(request.path)

        dao.reschedule_booking(b, start_dt, end_dt, branch_id)
        flash(f'Đã gửi yêu cầu đổi lịch {b.booking_code}, chờ lễ tân xác nhận lại!', 'success')
        return redirect('/my-bookings')

    min_date = datetime.now().strftime('%Y-%m-%d')
    max_date = (datetime.now() + timedelta(days=utils.MAX_ADVANCE_DAYS)).strftime('%Y-%m-%d')
    return render_template('reschedule.html', booking=b, branches=dao.load_branches(),
                           duration=duration, min_date=min_date, max_date=max_date)


@app.route('/receptionist')
@role_required(UserRoleEnum.RECEPTIONIST, UserRoleEnum.ADMIN)
def receptionist_dashboard():
    status_filter = request.args.get('status')
    branch_id = None if current_user.user_role == UserRoleEnum.ADMIN else current_user.branch_id
    bookings_list = dao.get_receptionist_bookings(branch_id=branch_id, status_filter=status_filter)

    techs_map = {}
    for b in bookings_list:
        if b.status == BookingStatusEnum.PENDING:
            techs_map[b.id] = dao.get_free_technicians(b.branch_id, b.appointment_date, b.end_date, exclude_booking_id=b.id)

    return render_template('receptionist.html', bookings_list=bookings_list,
                           status_filter=status_filter, techs_map=techs_map, now=datetime.now())


@app.route('/receptionist/bookings/create', methods=['GET', 'POST'])
@role_required(UserRoleEnum.RECEPTIONIST, UserRoleEnum.ADMIN)
def receptionist_create_booking():
    branch_id = request.form.get('branch_id', type=int) if request.method == 'POST' else current_user.branch_id
    branch_id = branch_id or current_user.branch_id
    if request.method == 'POST':
        try:
            customer = dao.get_user_by_id(request.form.get('customer_id', type=int))
            service = dao.get_service_by_id(request.form.get('service_id', type=int))
            start = datetime.strptime(request.form.get('appointment_date'), '%Y-%m-%dT%H:%M')
            guests = request.form.get('guest_count', 1, type=int)
            if not customer or customer.user_role != UserRoleEnum.CUSTOMER or not service or guests < 1:
                raise ValueError('Vui lòng chọn khách hàng, dịch vụ và số khách hợp lệ!')
            ok, message, end = utils.validate_booking_time(start, service.duration)
            if not ok:
                raise ValueError(message)
            if (not dao.check_slot_available(branch_id, start, end, guests)[0]
                    or len(dao.get_free_technicians(branch_id, start, end)) < guests):
                raise ValueError('Khung giờ đã hết chỗ hoặc không còn nhân viên phù hợp!')
            booking = dao.create_booking(customer, branch_id, start, end, guests,
                request.form.get('note', ''), [{'service': service, 'quantity': 1}])
            flash(f'Đã ghi nhận lịch tại quầy: {booking.booking_code}. Lịch đang chờ phân công.', 'success')
            return redirect('/receptionist')
        except Exception as ex:
            flash(f'Không thể tạo lịch: {ex}', 'danger')
    branch_filter = None if current_user.user_role == UserRoleEnum.ADMIN else current_user.branch_id
    return render_template('receptionist_create_booking.html',
        customers=User.query.filter_by(user_role=UserRoleEnum.CUSTOMER, active=True).all(),
        services=dao.load_all_active_services(), branches=dao.load_branches(),
        selected_branch=branch_id, branch_filter=branch_filter,
        min_datetime=datetime.now().strftime('%Y-%m-%dT%H:%M'))


@app.route('/receptionist/bookings/<int:booking_id>/confirm', methods=['post'])
@role_required(UserRoleEnum.RECEPTIONIST, UserRoleEnum.ADMIN)
def receptionist_confirm(booking_id):
    b = dao.get_booking_by_id(booking_id)
    tech_id = request.form.get('technician_id', type=int)
    if not b or not tech_id:
        flash('Vui lòng chọn kỹ thuật viên phụ trách!', 'danger')
        return redirect('/receptionist')
    try:
        dao.confirm_and_assign_booking(b, current_user, tech_id)
    except ValueError as ex:
        flash(str(ex), 'danger')
        return redirect('/receptionist')
    flash(f'Đã xác nhận & phân công lịch hẹn {b.booking_code}!', 'success')
    return redirect('/receptionist')


@app.route('/receptionist/bookings/<int:booking_id>/reject', methods=['post'])
@role_required(UserRoleEnum.RECEPTIONIST, UserRoleEnum.ADMIN)
def receptionist_reject(booking_id):
    b = dao.get_booking_by_id(booking_id)
    if b:
        dao.cancel_booking(b, request.form.get('reason', 'Spa từ chối lịch hẹn'))
        flash(f'Đã hủy lịch hẹn {b.booking_code}.', 'info')
    return redirect('/receptionist')


@app.route('/receptionist/bookings/<int:booking_id>/noshow', methods=['post'])
@role_required(UserRoleEnum.RECEPTIONIST, UserRoleEnum.ADMIN)
def receptionist_noshow(booking_id):
    b = dao.get_booking_by_id(booking_id)
    if b:
        dao.cancel_booking(b, 'Khách không đến (No-show)', is_noshow=True)
        flash(f'Đã ghi nhận không đến cho lịch hẹn {b.booking_code}.', 'warning')
    return redirect('/receptionist')


@app.route('/receptionist/bookings/<int:booking_id>/checkin', methods=['post'])
@role_required(UserRoleEnum.RECEPTIONIST, UserRoleEnum.ADMIN)
def receptionist_checkin(booking_id):
    b = dao.get_booking_by_id(booking_id)
    if b and b.status == BookingStatusEnum.CONFIRMED:
        dao.start_booking(b)
        flash(f'Đã tiếp nhận khách cho lịch hẹn {b.booking_code}.', 'success')
    return redirect('/receptionist')


@app.route('/receptionist/checkout/<int:booking_id>')
@role_required(UserRoleEnum.RECEPTIONIST, UserRoleEnum.ADMIN)
def receptionist_checkout(booking_id):
    b = dao.get_booking_by_id(booking_id)
    if not b:
        flash('Không tìm thấy lịch hẹn!', 'danger')
        return redirect('/receptionist')
    if b.receipt:
        return redirect(f'/receipts/{b.receipt.id}/print')
    total_amount = sum(d.price * d.quantity for d in b.details)
    return render_template('checkout.html', booking=b,
                           all_services=dao.load_all_active_services(), total_amount=total_amount, settings=dao.get_spa_settings())


@app.route('/receptionist/checkout/<int:booking_id>/add-service', methods=['post'])
@role_required(UserRoleEnum.RECEPTIONIST, UserRoleEnum.ADMIN)
def checkout_add_service(booking_id):
    b = dao.get_booking_by_id(booking_id)
    svc = dao.get_service_by_id(request.form.get('service_id', type=int))
    qty = request.form.get('quantity', 1, type=int)
    if b and svc and qty > 0:
        dao.add_service_to_booking(b, svc, qty)
        flash(f'Đã thêm dịch vụ "{svc.name}" vào hóa đơn.', 'success')
    return redirect(f'/receptionist/checkout/{booking_id}')


@app.route('/receptionist/checkout/<int:booking_id>/pay', methods=['post'])
@role_required(UserRoleEnum.RECEPTIONIST, UserRoleEnum.ADMIN)
def checkout_pay(booking_id):
    b = dao.get_booking_by_id(booking_id)
    if not b or not b.details:
        flash('Chưa có dịch vụ nào để lập hóa đơn!', 'danger')
        return redirect(f'/receptionist/checkout/{booking_id}')
    method_key = request.form.get('payment_method', 'CASH')
    method_enum = PaymentMethodEnum[method_key] if method_key in PaymentMethodEnum.__members__ else PaymentMethodEnum.CASH
    try:
        receipt = dao.create_receipt_from_booking(b, current_user, method_enum,
            request.form.get('discount_percent', 0, type=float),
            request.form.get('discount_code') or b.discount_code)
    except (ValueError, TypeError) as ex:
        flash(str(ex), 'danger')
        return redirect(f'/receptionist/checkout/{booking_id}')
    flash(f'Thanh toán thành công hóa đơn {receipt.invoice_code}!', 'success')
    return redirect(f'/receipts/{receipt.id}/print')


@app.route('/receipts/<int:receipt_id>/print')
@login_required
def print_receipt(receipt_id):
    from spaapp.models import Receipt
    r = Receipt.query.get(receipt_id)
    if not r:
        flash('Không tìm thấy hóa đơn!', 'danger')
        return redirect('/')
    if current_user.user_role == UserRoleEnum.CUSTOMER and r.customer_id != current_user.id:
        flash('Bạn không có quyền xem hóa đơn này!', 'danger')
        return redirect('/')
    return render_template('receipt_print.html', receipt=r)


@app.route('/technician')
@role_required(UserRoleEnum.TECHNICIAN, UserRoleEnum.ADMIN)
def technician_dashboard():
    today_list, upcoming_list = dao.get_technician_bookings(current_user.id)
    return render_template('technician.html', today_bookings=today_list,
                           upcoming_bookings=upcoming_list, today_str=datetime.now().strftime('%d/%m/%Y'))


@app.route('/technician/booking/<int:booking_id>')
@role_required(UserRoleEnum.TECHNICIAN, UserRoleEnum.ADMIN)
def technician_detail(booking_id):
    b = dao.get_booking_by_id(booking_id)
    if not b:
        flash('Không tìm thấy lịch hẹn!', 'danger')
        return redirect('/technician')
    return render_template('technician_detail.html', booking=b,
                           treatment_logs=dao.get_booking_treatment_logs(booking_id))


@app.route('/technician/booking/<int:booking_id>/start', methods=['post'])
@role_required(UserRoleEnum.TECHNICIAN, UserRoleEnum.ADMIN)
def technician_start(booking_id):
    b = dao.get_booking_by_id(booking_id)
    if b:
        dao.start_booking(b)
        flash('Đã cập nhật trạng thái: Đang thực hiện.', 'success')
    return redirect(f'/technician/booking/{booking_id}')


@app.route('/technician/booking/<int:booking_id>/detail/<int:detail_id>/complete', methods=['post'])
@role_required(UserRoleEnum.TECHNICIAN, UserRoleEnum.ADMIN)
def technician_complete_service(booking_id, detail_id):
    from spaapp.models import BookingDetail
    b = dao.get_booking_by_id(booking_id)
    d = BookingDetail.query.get(detail_id)
    if b and d and d.booking_id == b.id:
        dao.complete_service_detail(
            b, d,
            condition=request.form.get('condition', ''),
            result=request.form.get('result', ''),
            products_used=request.form.get('products_used', ''),
            note=request.form.get('note', '')
        )
        flash(f'Đã ghi nhận kết quả liệu trình cho "{d.service.name}"!', 'success')
    return redirect(f'/technician/booking/{booking_id}')


@app.route('/technician/booking/<int:booking_id>/finish', methods=['post'])
@role_required(UserRoleEnum.TECHNICIAN, UserRoleEnum.ADMIN)
def technician_finish(booking_id):
    b = dao.get_booking_by_id(booking_id)
    if b:
        dao.finish_booking_to_payment(b)
        flash(f'Đã chuyển lịch {b.booking_code} sang "Chờ thanh toán" và báo lễ tân!', 'success')
    return redirect('/technician')


@app.context_processor
def common_responses():
    unread = dao.count_unread_notifications(current_user.id) if current_user.is_authenticated else 0
    return {
        'categories': dao.load_categories(),
        'cart_info': utils.count_booking(session.get('booking')),
        'BookingStatusEnum': BookingStatusEnum,
        'PaymentMethodEnum': PaymentMethodEnum,
        'UserRoleEnum': UserRoleEnum,
        'unread_notif_count': unread
    }


@login.user_loader
def get_user(user_id):
    return dao.get_user_by_id(user_id)


if __name__ == '__main__':
    with app.app_context():
        from spaapp import admin
        app.run(debug=True)