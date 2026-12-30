function addToBooking(id, name, price, duration) {
    fetch('/api/bookings', {
        method: 'post',
        body: JSON.stringify({ id: id, name: name, price: price, duration: duration }),
        headers: { 'Content-Type': 'application/json' }
    }).then(res => res.json()).then(data => {
        if (data.error) {
            alert(data.error);
            return;
        }
        document.querySelectorAll('.booking-counter').forEach(el => {
            el.innerText = data.total_quantity;
        });
        alert(`Đã thêm "${name}" vào danh sách đặt lịch!`);
    });
}

function updateBooking(id, obj) {
    fetch(`/api/bookings/${id}`, {
        method: 'put',
        body: JSON.stringify({ quantity: obj.value }),
        headers: { 'Content-Type': 'application/json' }
    }).then(res => res.json()).then(data => {
        document.querySelectorAll('.booking-counter').forEach(el => {
            el.innerText = data.total_quantity;
        });
        document.querySelectorAll('.booking-amount').forEach(el => {
            el.innerText = data.total_amount.toLocaleString('en-US');
        });
    });
}

function deleteBooking(id) {
    if (confirm('Xóa dịch vụ này khỏi danh sách đặt lịch?')) {
        fetch(`/api/bookings/${id}`, { method: 'delete' })
            .then(res => res.json())
            .then(data => {
                document.querySelectorAll('.booking-counter').forEach(el => {
                    el.innerText = data.total_quantity;
                });
                document.querySelectorAll('.booking-amount').forEach(el => {
                    el.innerText = data.total_amount.toLocaleString('en-US');
                });
                let row = document.getElementById(`service${id}`);
                if (row) row.remove();
                location.reload();
            });
    }
}

function loadAvailableSlots(durationDefault, excludeId = '') {
    let branchId = document.getElementById('branch_id')?.value;
    let dateStr = document.getElementById('date')?.value;
    let guestCount = document.getElementById('guest_count')?.value || 1;
    let noService = document.getElementById('no_service_selected')?.checked;
    let duration = noService ? 60 : durationDefault;
    let select = document.getElementById('time_slot');
    let suggestionBox = document.getElementById('slot-suggestions');

    if (!branchId || !dateStr || !select) return;

    fetch(`/api/available-slots?branch_id=${branchId}&date=${dateStr}&guest_count=${guestCount}&duration=${duration}&exclude_id=${excludeId}`)
        .then(res => res.json())
        .then(data => {
            select.innerHTML = '<option value="">-- Chọn khung giờ --</option>';
            data.slots.forEach(s => {
                let opt = document.createElement('option');
                opt.value = s.time;
                opt.textContent = s.is_ok
                    ? `${s.time} - ${s.end_time} (còn ${s.available} KTV rảnh)`
                    : `${s.time} - ${s.end_time} (Hết chỗ)`;
                if (!s.is_ok) opt.disabled = true;
                select.appendChild(opt);
            });

            if (suggestionBox) {
                if (data.suggestions && data.suggestions.length > 0) {
                    let html = 'Không còn khung giờ trống ngày này. Gợi ý gần nhất: ';
                    html += data.suggestions.map(sg =>
                        `<strong>${sg.date} ${sg.time}</strong> (còn ${sg.available} KTV)`
                    ).join(' | ');
                    suggestionBox.innerHTML = html;
                    suggestionBox.classList.remove('d-none');
                } else {
                    suggestionBox.classList.add('d-none');
                }
            }
        });
}

function confirmBooking() {
    if (!confirm('Xác nhận đặt lịch hẹn này?')) return;
    fetch('/api/confirm-booking', {
        method: 'post',
        headers: { 'Content-Type': 'application/json' }
    }).then(res => res.json()).then(data => {
        if (data.status === 200) {
            alert(`Đặt lịch thành công! Mã đặt chỗ của bạn: ${data.booking_code}`);
            window.location.href = '/my-bookings';
        } else {
            alert(data.err_msg || 'Đặt lịch thất bại!');
        }
    });
}