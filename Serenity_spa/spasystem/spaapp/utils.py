import re
import uuid
from datetime import datetime, timedelta

OPEN_HOUR = 9
CLOSE_HOUR = 21
SLOT_STEP_MINUTES = 30
MIN_ADVANCE_HOURS = 2
MAX_ADVANCE_DAYS = 30
MAX_PENDING_BOOKINGS = 3
MAX_NO_SHOW = 3
DEFAULT_CONSULT_DURATION = 60


def count_booking(booking):
    total_amount, total_quantity, total_duration = 0, 0, 0

    if booking:
        for c in booking.values():
            qty = int(c['quantity'])
            total_quantity += qty
            total_amount += qty * float(c['price'])
            total_duration += int(c.get('duration', 60))

    return {
        'total_amount': total_amount,
        'total_quantity': total_quantity,
        'total_duration': total_duration
    }


def generate_code(prefix='SPA'):
    return f"{prefix}{datetime.now().strftime('%y%m%d')}{uuid.uuid4().hex[:5].upper()}"


def generate_time_slots():
    slots = []
    hour, minute = OPEN_HOUR, 0
    while hour < CLOSE_HOUR:
        slots.append(f"{hour:02d}:{minute:02d}")
        minute += SLOT_STEP_MINUTES
        if minute >= 60:
            minute -= 60
            hour += 1
    return slots


def validate_phone(phone):
    if not phone:
        return False
    return bool(re.match(r'^0\d{9,10}$', phone.strip()))


def validate_booking_time(start_dt, duration_minutes):
    """Kiểm tra BR1 (09:00-21:00, bước 30p) & BR2 (trước >=2h, <=30 ngày)."""
    now = datetime.now()
    if start_dt.minute not in (0, 30):
        return False, 'Khung giờ phải chia theo bước 30 phút!', None

    if start_dt < now + timedelta(hours=MIN_ADVANCE_HOURS):
        return False, f'Vui lòng đặt trước tối thiểu {MIN_ADVANCE_HOURS} giờ!', None

    if start_dt > now + timedelta(days=MAX_ADVANCE_DAYS):
        return False, f'Chỉ được đặt lịch tối đa trước {MAX_ADVANCE_DAYS} ngày!', None

    if start_dt.hour < OPEN_HOUR or start_dt.hour >= CLOSE_HOUR:
        return False, f'Spa chỉ mở cửa từ {OPEN_HOUR:02d}:00 đến {CLOSE_HOUR:02d}:00!', None

    end_dt = start_dt + timedelta(minutes=duration_minutes)
    if end_dt.date() != start_dt.date() or end_dt.hour > CLOSE_HOUR or (
        end_dt.hour == CLOSE_HOUR and end_dt.minute > 0
    ):
        return False, f'Buổi hẹn dự kiến kết thúc lúc {end_dt.strftime("%H:%M")}, vượt quá giờ đóng cửa {CLOSE_HOUR:02d}:00!', None

    return True, None, end_dt