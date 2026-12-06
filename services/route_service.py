from config import STATUS_ACTIVE, STATUS_INACTIVE
from repositories.route_repository import (
    add_route_data,
    find_route_by_id,
    generate_next_route_id,
    get_all_routes as repo_get_all_routes,
    update_route_data,
)
from utils.validators import validate_positive_integer, validate_required


def add_route(origin, destination, distance_str, duration):
    """Menambahkan rute baru setelah validasi."""
    valid_orig, clean_orig = validate_required(origin, "Kota asal")
    if not valid_orig:
        return {"success": False, "message": clean_orig, "data": None}

    valid_dest, clean_dest = validate_required(destination, "Kota tujuan")
    if not valid_dest:
        return {"success": False, "message": clean_dest, "data": None}

    if clean_orig.lower() == clean_dest.lower():
        return {"success": False, "message": "Kota asal dan tujuan tidak boleh sama!", "data": None}

    valid_dist, distance_km = validate_positive_integer(distance_str, "Jarak (km)")
    if not valid_dist:
        return {"success": False, "message": distance_km, "data": None}

    valid_dur, clean_dur = validate_required(duration, "Estimasi durasi")
    if not valid_dur:
        return {"success": False, "message": clean_dur, "data": None}

    # Cek duplikasi rute aktif
    for route in repo_get_all_routes():
        if (
            route["origin"].lower() == clean_orig.lower()
            and route["destination"].lower() == clean_dest.lower()
            and route["status"] == STATUS_ACTIVE
        ):
            return {
                "success": False,
                "message": f"Rute {clean_orig} -> {clean_dest} sudah terdaftar dan aktif!",
                "data": None,
            }

    new_route = {
        "route_id": generate_next_route_id(),
        "origin": clean_orig.title(),
        "destination": clean_dest.title(),
        "distance_km": distance_km,
        "estimated_duration": clean_dur,
        "status": STATUS_ACTIVE,
    }

    if add_route_data(new_route):
        return {
            "success": True,
            "message": f"Rute {new_route['route_id']} berhasil ditambahkan!",
            "data": new_route,
        }
    return {"success": False, "message": "Gagal menyimpan data rute.", "data": None}


def get_all_routes(include_inactive=True):
    """Mengambil daftar rute."""
    routes = repo_get_all_routes()
    if include_inactive:
        return routes
    return [r for r in routes if r["status"] == STATUS_ACTIVE]


def get_route_by_id(route_id):
    """Mencari rute berdasarkan ID."""
    return find_route_by_id(route_id)


def update_route(route_id, new_data):
    """Mengubah informasi rute yang ada."""
    route = find_route_by_id(route_id)
    if not route:
        return {"success": False, "message": "ID Rute tidak ditemukan!", "data": None}

    updated_fields = {}

    if new_data.get("origin"):
        updated_fields["origin"] = new_data["origin"].strip().title()
    if new_data.get("destination"):
        updated_fields["destination"] = new_data["destination"].strip().title()

    final_orig = updated_fields.get("origin", route["origin"])
    final_dest = updated_fields.get("destination", route["destination"])
    if final_orig.lower() == final_dest.lower():
        return {"success": False, "message": "Kota asal dan tujuan tidak boleh sama!", "data": None}

    if new_data.get("distance_km"):
        valid_dist, dist_val = validate_positive_integer(new_data["distance_km"], "Jarak (km)")
        if not valid_dist:
            return {"success": False, "message": dist_val, "data": None}
        updated_fields["distance_km"] = dist_val

    if new_data.get("estimated_duration"):
        updated_fields["estimated_duration"] = new_data["estimated_duration"].strip()

    if new_data.get("status") in (STATUS_ACTIVE, STATUS_INACTIVE):
        updated_fields["status"] = new_data["status"]

    if not updated_fields:
        return {"success": False, "message": "Tidak ada perubahan data yang dimasukkan.", "data": None}

    if update_route_data(route["route_id"], updated_fields):
        return {"success": True, "message": f"Rute {route['route_id']} berhasil diperbarui!", "data": None}
    return {"success": False, "message": "Gagal memperbarui rute.", "data": None}


def delete_route(route_id):
    """Menonaktifkan rute (soft delete) agar referensi histori jadwal tetap aman."""
    route = find_route_by_id(route_id)
    if not route:
        return {"success": False, "message": "ID Rute tidak ditemukan!", "data": None}

    if route["status"] == STATUS_INACTIVE:
        return {"success": False, "message": "Rute tersebut sudah berstatus Nonaktif.", "data": None}

    if update_route_data(route["route_id"], {"status": STATUS_INACTIVE}):
        return {
            "success": True,
            "message": f"Rute {route['route_id']} berhasil dinonaktifkan.",
            "data": None,
        }
    return {"success": False, "message": "Gagal menonaktifkan rute.", "data": None}