from config import ROUTES_FILE
from utils.storage import load_json, save_json

DEFAULT_ROUTES_DATA = {"routes": []}


def get_all_routes():
    """Mengambil seluruh data rute dari JSON."""
    data = load_json(ROUTES_FILE, DEFAULT_ROUTES_DATA)
    return data.get("routes", [])


def find_route_by_id(route_id):
    """Mencari rute berdasarkan route_id."""
    routes = get_all_routes()
    for route in routes:
        if route["route_id"].upper() == route_id.strip().upper():
            return route
    return None


def add_route_data(new_route):
    """Menambahkan data rute baru ke JSON."""
    data = load_json(ROUTES_FILE, DEFAULT_ROUTES_DATA)
    routes = data.get("routes", [])
    routes.append(new_route)
    data["routes"] = routes
    return save_json(ROUTES_FILE, data)


def update_route_data(route_id, updated_fields):
    """Memperbarui data rute berdasarkan route_id."""
    data = load_json(ROUTES_FILE, DEFAULT_ROUTES_DATA)
    routes = data.get("routes", [])
    updated = False

    for index, route in enumerate(routes):
        if route["route_id"].upper() == route_id.strip().upper():
            routes[index].update(updated_fields)
            updated = True
            break

    if not updated:
        return False

    data["routes"] = routes
    return save_json(ROUTES_FILE, data)


def generate_next_route_id():
    """Menghasilkan ID rute berurutan seperti RTE-001, RTE-002."""
    routes = get_all_routes()
    if not routes:
        return "RTE-001"
    max_num = 0
    for route in routes:
        try:
            num = int(route["route_id"].split("-")[1])
            if num > max_num:
                max_num = num
        except (IndexError, ValueError):
            continue
    return f"RTE-{max_num + 1:03d}"