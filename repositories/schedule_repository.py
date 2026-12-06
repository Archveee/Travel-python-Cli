from config import SCHEDULES_FILE
from utils.storage import load_json, save_json

DEFAULT_SCHEDULES_DATA = {"schedules": []}


def get_all_schedules_data():
    """Mengambil seluruh data jadwal dari JSON."""
    data = load_json(SCHEDULES_FILE, DEFAULT_SCHEDULES_DATA)
    return data.get("schedules", [])


def find_schedule_by_id(schedule_id):
    """Mencari jadwal berdasarkan schedule_id."""
    schedules = get_all_schedules_data()
    for schedule in schedules:
        if schedule["schedule_id"].upper() == schedule_id.strip().upper():
            return schedule
    return None


def add_schedule_data(new_schedule):
    """Menambahkan data jadwal baru ke JSON."""
    data = load_json(SCHEDULES_FILE, DEFAULT_SCHEDULES_DATA)
    schedules = data.get("schedules", [])
    schedules.append(new_schedule)
    data["schedules"] = schedules
    return save_json(SCHEDULES_FILE, data)


def update_schedule_data(schedule_id, updated_fields):
    """Memperbarui data jadwal berdasarkan schedule_id."""
    data = load_json(SCHEDULES_FILE, DEFAULT_SCHEDULES_DATA)
    schedules = data.get("schedules", [])
    updated = False

    for index, schedule in enumerate(schedules):
        if schedule["schedule_id"].upper() == schedule_id.strip().upper():
            schedules[index].update(updated_fields)
            updated = True
            break

    if not updated:
        return False

    data["schedules"] = schedules
    return save_json(SCHEDULES_FILE, data)


def generate_next_schedule_id():
    """Menghasilkan ID jadwal berurutan seperti SCH-001, SCH-002."""
    schedules = get_all_schedules_data()
    if not schedules:
        return "SCH-001"
    max_num = 0
    for schedule in schedules:
        try:
            num = int(schedule["schedule_id"].split("-")[1])
            if num > max_num:
                max_num = num
        except (IndexError, ValueError):
            continue
    return f"SCH-{max_num + 1:03d}"