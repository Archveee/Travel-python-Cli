from datetime import datetime
from config import DATETIME_FORMAT, STATUS_ACTIVE, STATUS_INACTIVE
from repositories.booking_repository import get_active_bookings_by_schedule
from repositories.route_repository import find_route_by_id
from repositories.schedule_repository import (
    add_schedule_data,
    find_schedule_by_id,
    generate_next_schedule_id,
    get_all_schedules_data,
    update_schedule_data,
)
from utils.validators import (
    validate_date,
    validate_positive_integer,
    validate_required,
    validate_time,
)


def _enrich_schedule_with_route(schedule):
    """Menambahkan info origin, destination, dan sisa kursi ke dict jadwal."""
    route = find_route_by_id(schedule["route_id"])
    active_bookings = get_active_bookings_by_schedule(schedule["schedule_id"], STATUS_ACTIVE)
    occupied_count = sum(len(b.get("seat_numbers", [])) for b in active_bookings)

    enriched = dict(schedule)
    enriched["origin"] = route["origin"] if route else "Tidak Diketahui"
    enriched["destination"] = route["destination"] if route else "Tidak Diketahui"
    enriched["occupied_seats_count"] = occupied_count
    enriched["available_seats_count"] = max(0, schedule["capacity"] - occupied_count)
    return enriched


def add_schedule(route_id, vehicle_name, vehicle_type, date_str, time_str, arrival_est, price_str, capacity_str):
    """Menambahkan jadwal keberangkatan baru."""
    route = find_route_by_id(route_id)
    if not route or route["status"] != STATUS_ACTIVE:
        return {"success": False, "message": "ID Rute tidak ditemukan atau sudah Nonaktif!", "data": None}

    valid_vname, clean_vname = validate_required(vehicle_name, "Nama armada/kendaraan")
    if not valid_vname:
        return {"success": False, "message": clean_vname, "data": None}

    valid_vtype, clean_vtype = validate_required(vehicle_type, "Jenis kendaraan (Bus/Travel)")
    if not valid_vtype:
        return {"success": False, "message": clean_vtype, "data": None}

    valid_d, clean_date = validate_date(date_str)
    if not valid_d:
        return {"success": False, "message": clean_date, "data": None}

    valid_t, clean_time = validate_time(time_str)
    if not valid_t:
        return {"success": False, "message": clean_time, "data": None}

    departure_dt = datetime.strptime(f"{clean_date} {clean_time}", "%Y-%m-%d %H:%M")
    if departure_dt <= datetime.now():
        return {"success": False, "message": "Waktu keberangkatan harus di masa depan!", "data": None}

    valid_price, price = validate_positive_integer(price_str, "Harga tiket")
    if not valid_price:
        return {"success": False, "message": price, "data": None}

    valid_cap, capacity = validate_positive_integer(capacity_str, "Kapasitas kursi")
    if not valid_cap:
        return {"success": False, "message": capacity, "data": None}

    if capacity > 60:
        return {"success": False, "message": "Kapasitas kursi maksimal adalah 60 kursi!", "data": None}

    now_str = datetime.now().strftime(DATETIME_FORMAT)
    new_schedule = {
        "schedule_id": generate_next_schedule_id(),
        "route_id": route["route_id"],
        "vehicle_name": clean_vname,
        "vehicle_type": clean_vtype.title(),
        "departure_at": departure_dt.strftime(DATETIME_FORMAT),
        "arrival_estimate": arrival_est.strip() if arrival_est.strip() else "-",
        "ticket_price": price,
        "capacity": capacity,
        "status": STATUS_ACTIVE,
        "created_at": now_str,
        "updated_at": now_str,
    }

    if add_schedule_data(new_schedule):
        return {
            "success": True,
            "message": f"Jadwal {new_schedule['schedule_id']} berhasil ditambahkan!",
            "data": new_schedule,
        }
    return {"success": False, "message": "Gagal menyimpan jadwal.", "data": None}


def get_all_schedules(include_inactive=False):
    """Mengambil semua jadwal lengkap dengan informasi rute dan sisa kursi."""
    schedules = get_all_schedules_data()
    result = []
    for sch in schedules:
        if not include_inactive and sch["status"] != STATUS_ACTIVE:
            continue
        result.append(_enrich_schedule_with_route(sch))
    return result


def get_schedule_by_id(schedule_id):
    """Mencari jadwal berdasarkan ID lengkap dengan info rute & sisa kursi."""
    schedule = find_schedule_by_id(schedule_id)
    if not schedule:
        return None
    return _enrich_schedule_with_route(schedule)


def update_schedule(schedule_id, new_data):
    """Mengubah jadwal dengan validasi kursi yang sudah terpesan."""
    schedule = find_schedule_by_id(schedule_id)
    if not schedule:
        return {"success": False, "message": "ID Jadwal tidak ditemukan!", "data": None}

    updated_fields = {}

    if new_data.get("vehicle_name"):
        updated_fields["vehicle_name"] = new_data["vehicle_name"].strip()

    if new_data.get("vehicle_type"):
        updated_fields["vehicle_type"] = new_data["vehicle_type"].strip().title()

    if new_data.get("date") or new_data.get("time"):
        current_dt = datetime.strptime(schedule["departure_at"], DATETIME_FORMAT)
        date_part = new_data.get("date") or current_dt.strftime("%Y-%m-%d")
        time_part = new_data.get("time") or current_dt.strftime("%H:%M")

        valid_d, clean_d = validate_date(date_part)
        if not valid_d:
            return {"success": False, "message": clean_d, "data": None}
        valid_t, clean_t = validate_time(time_part)
        if not valid_t:
            return {"success": False, "message": clean_t, "data": None}

        new_dt = datetime.strptime(f"{clean_d} {clean_t}", "%Y-%m-%d %H:%M")
        updated_fields["departure_at"] = new_dt.strftime(DATETIME_FORMAT)

    if new_data.get("ticket_price"):
        valid_p, price = validate_positive_integer(new_data["ticket_price"], "Harga tiket")
        if not valid_p:
            return {"success": False, "message": price, "data": None}
        updated_fields["ticket_price"] = price

    if new_data.get("capacity"):
        valid_c, new_cap = validate_positive_integer(new_data["capacity"], "Kapasitas kursi")
        if not valid_c:
            return {"success": False, "message": new_cap, "data": None}

        # Validasi agar kapasitas baru tidak merusak kursi yang sudah dipesan
        active_bookings = get_active_bookings_by_schedule(schedule["schedule_id"], STATUS_ACTIVE)
        occupied_seats = []
        for b in active_bookings:
            occupied_seats.extend(b.get("seat_numbers", []))

        if new_cap < len(occupied_seats):
            return {
                "success": False,
                "message": f"Kapasitas tidak boleh lebih kecil dari kursi terpesan ({len(occupied_seats)} kursi)!",
                "data": None,
            }

        for seat in occupied_seats:
            if int(seat) > new_cap:
                return {
                    "success": False,
                    "message": f"Tidak bisa menurunkan kapasitas ke {new_cap} karena kursi nomor {seat} sudah dipesan!",
                    "data": None,
                }
        updated_fields["capacity"] = new_cap

    if new_data.get("status") in (STATUS_ACTIVE, STATUS_INACTIVE):
        updated_fields["status"] = new_data["status"]

    if not updated_fields:
        return {"success": False, "message": "Tidak ada perubahan yang dimasukkan.", "data": None}

    updated_fields["updated_at"] = datetime.now().strftime(DATETIME_FORMAT)
    if update_schedule_data(schedule["schedule_id"], updated_fields):
        return {"success": True, "message": f"Jadwal {schedule['schedule_id']} berhasil diperbarui!", "data": None}
    return {"success": False, "message": "Gagal memperbarui jadwal.", "data": None}


def delete_schedule(schedule_id):
    """Menonaktifkan jadwal keberangkatan."""
    schedule = find_schedule_by_id(schedule_id)
    if not schedule:
        return {"success": False, "message": "ID Jadwal tidak ditemukan!", "data": None}

    if schedule["status"] == STATUS_INACTIVE:
        return {"success": False, "message": "Jadwal sudah berstatus Nonaktif.", "data": None}

    if update_schedule_data(
        schedule["schedule_id"],
        {"status": STATUS_INACTIVE, "updated_at": datetime.now().strftime(DATETIME_FORMAT)},
    ):
        return {"success": True, "message": f"Jadwal {schedule['schedule_id']} berhasil dinonaktifkan.", "data": None}
    return {"success": False, "message": "Gagal menonaktifkan jadwal.", "data": None}


def search_schedules(origin="", destination="", date_str=""):
    """Mencari jadwal aktif berdasarkan filter kota asal, tujuan, dan tanggal."""
    schedules = get_all_schedules(include_inactive=False)
    filtered = []
    now = datetime.now()

    for sch in schedules:
        dep_dt = datetime.strptime(sch["departure_at"], DATETIME_FORMAT)
        if dep_dt <= now:
            continue

        if origin.strip() and origin.strip().lower() not in sch["origin"].lower():
            continue

        if destination.strip() and destination.strip().lower() not in sch["destination"].lower():
            continue

        if date_str.strip() and not sch["departure_at"].startswith(date_str.strip()):
            continue

        filtered.append(sch)

    return filtered