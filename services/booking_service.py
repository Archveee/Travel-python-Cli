import secrets
from datetime import datetime
from config import (
    DATETIME_FORMAT,
    PAYMENT_CANCELLED,
    PAYMENT_PAID,
    STATUS_ACTIVE,
    STATUS_CANCELLED,
)
from repositories.booking_repository import (
    add_booking_data,
    find_booking_by_code,
    get_all_bookings_data,
    get_bookings_by_user,
    update_booking_data,
)
from services.payment_service import calculate_subtotal, calculate_total
from services.schedule_service import get_schedule_by_id
from services.seat_service import validate_seat_selection


def generate_booking_code():
    """Menghasilkan kode booking unik berformat TRV-TAHUN-XXXXXX."""
    existing_codes = {b["booking_code"] for b in get_all_bookings_data()}
    year = datetime.now().year
    while True:
        random_part = secrets.token_hex(3).upper()
        code = f"TRV-{year}-{random_part}"
        if code not in existing_codes:
            return code


def create_booking(user, schedule_id, selected_seats, promo_code, discount_amount, payment_method):
    """Memvalidasi ulang jadwal & kursi, lalu menyimpan transaksi pemesanan."""
    schedule = get_schedule_by_id(schedule_id)
    if not schedule or schedule["status"] != STATUS_ACTIVE:
        return {"success": False, "message": "Jadwal tidak ditemukan atau sudah tidak aktif!", "data": None}

    dep_dt = datetime.strptime(schedule["departure_at"], DATETIME_FORMAT)
    if dep_dt <= datetime.now():
        return {"success": False, "message": "Jadwal keberangkatan sudah lewat!", "data": None}

    # Re-validasi kursi tepat sebelum menyimpan transaksi
    valid_seats, seat_msg, clean_seats = validate_seat_selection(schedule, selected_seats)
    if not valid_seats:
        return {"success": False, "message": seat_msg, "data": None}

    quantity = len(clean_seats)
    subtotal = calculate_subtotal(schedule["ticket_price"], quantity)
    total_amount = calculate_total(subtotal, discount_amount)
    booking_code = generate_booking_code()

    new_booking = {
        "booking_code": booking_code,
        "user_id": user["user_id"],
        "schedule_id": schedule["schedule_id"],
        "vehicle_name": schedule["vehicle_name"],
        "customer_name": user["name"],
        "route_snapshot": {
            "origin": schedule["origin"],
            "destination": schedule["destination"],
        },
        "departure_snapshot": schedule["departure_at"],
        "seat_numbers": clean_seats,
        "quantity": quantity,
        "ticket_price": schedule["ticket_price"],
        "subtotal": subtotal,
        "promo_code": promo_code,
        "discount_amount": discount_amount,
        "total_amount": total_amount,
        "payment_method": payment_method,
        "payment_status": PAYMENT_PAID,
        "booking_status": STATUS_ACTIVE,
        "booked_at": datetime.now().strftime(DATETIME_FORMAT),
        "cancelled_at": None,
    }

    if add_booking_data(new_booking):
        return {
            "success": True,
            "message": f"Pemesanan berhasil! Kode Booking Anda: {booking_code}",
            "data": new_booking,
        }
    return {"success": False, "message": "Gagal menyimpan transaksi pemesanan.", "data": None}


def get_booking_by_code(booking_code):
    """Mencari transaksi berdasarkan kode booking."""
    return find_booking_by_code(booking_code)


def get_user_bookings(user_id):
    """Mengambil riwayat pemesanan milik user tertentu."""
    return get_bookings_by_user(user_id)


def cancel_booking(booking_code, user_id):
    """Membatalkan pemesanan milik pelanggan sehingga kursi otomatis tersedia kembali."""
    booking = find_booking_by_code(booking_code)
    if not booking:
        return {"success": False, "message": "Kode booking tidak ditemukan!", "data": None}

    if booking["user_id"] != user_id:
        return {"success": False, "message": "Akses ditolak! Kode booking ini bukan milik akun Anda.", "data": None}

    if booking["booking_status"] != STATUS_ACTIVE:
        return {"success": False, "message": "Pemesanan ini sudah dibatalkan sebelumnya.", "data": None}

    dep_dt = datetime.strptime(booking["departure_snapshot"], DATETIME_FORMAT)
    if dep_dt <= datetime.now():
        return {"success": False, "message": "Tiket tidak dapat dibatalkan karena waktu keberangkatan sudah lewat!", "data": None}

    updated_fields = {
        "booking_status": STATUS_CANCELLED,
        "payment_status": PAYMENT_CANCELLED,
        "cancelled_at": datetime.now().strftime(DATETIME_FORMAT),
    }

    if update_booking_data(booking["booking_code"], updated_fields):
        released_seats = ", ".join(booking["seat_numbers"])
        return {
            "success": True,
            "message": f"Booking {booking['booking_code']} berhasil dibatalkan. Kursi [{released_seats}] kini tersedia kembali.",
            "data": None,
        }
    return {"success": False, "message": "Gagal membatalkan pemesanan.", "data": None}
