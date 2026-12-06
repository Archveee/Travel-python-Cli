from config import BOOKINGS_FILE
from utils.storage import load_json, save_json

DEFAULT_BOOKINGS_DATA = {"bookings": []}


def get_all_bookings_data():
    """Mengambil seluruh data pemesanan dari JSON."""
    data = load_json(BOOKINGS_FILE, DEFAULT_BOOKINGS_DATA)
    return data.get("bookings", [])


def find_booking_by_code(booking_code):
    """Mencari pemesanan berdasarkan kode booking."""
    bookings = get_all_bookings_data()
    for booking in bookings:
        if booking["booking_code"].upper() == booking_code.strip().upper():
            return booking
    return None


def get_bookings_by_user(user_id):
    """Mengambil seluruh riwayat pemesanan milik user tertentu."""
    bookings = get_all_bookings_data()
    return [b for b in bookings if b["user_id"] == user_id]


def get_active_bookings_by_schedule(schedule_id, active_status="Aktif"):
    """Mengambil semua pemesanan aktif untuk suatu jadwal."""
    bookings = get_all_bookings_data()
    return [
        b
        for b in bookings
        if b["schedule_id"].upper() == schedule_id.strip().upper()
        and b["booking_status"] == active_status
    ]


def add_booking_data(new_booking):
    """Menambahkan transaksi booking baru ke JSON."""
    data = load_json(BOOKINGS_FILE, DEFAULT_BOOKINGS_DATA)
    bookings = data.get("bookings", [])
    bookings.append(new_booking)
    data["bookings"] = bookings
    return save_json(BOOKINGS_FILE, data)


def update_booking_data(booking_code, updated_fields):
    """Memperbarui status atau data booking berdasarkan kode booking."""
    data = load_json(BOOKINGS_FILE, DEFAULT_BOOKINGS_DATA)
    bookings = data.get("bookings", [])
    updated = False

    for index, booking in enumerate(bookings):
        if booking["booking_code"].upper() == booking_code.strip().upper():
            bookings[index].update(updated_fields)
            updated = True
            break

    if not updated:
        return False

    data["bookings"] = bookings
    return save_json(BOOKINGS_FILE, data)