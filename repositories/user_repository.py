from config import USERS_FILE
from utils.storage import load_json, save_json

DEFAULT_USERS_DATA = {"users": []}


def get_all_users():
    """Mengambil seluruh data user dari JSON."""
    data = load_json(USERS_FILE, DEFAULT_USERS_DATA)
    return data.get("users", [])


def find_user_by_username(username):
    """Mencari user berdasarkan username (case-insensitive)."""
    users = get_all_users()
    for user in users:
        if user["username"].lower() == username.strip().lower():
            return user
    return None


def find_user_by_email(email):
    """Mencari user berdasarkan email (case-insensitive)."""
    users = get_all_users()
    for user in users:
        if user["email"].lower() == email.strip().lower():
            return user
    return None


def find_user_by_id(user_id):
    """Mencari user berdasarkan user_id."""
    users = get_all_users()
    for user in users:
        if user["user_id"] == user_id:
            return user
    return None


def add_user(new_user):
    """Menyimpan user baru ke JSON."""
    data = load_json(USERS_FILE, DEFAULT_USERS_DATA)
    users = data.get("users", [])
    users.append(new_user)
    data["users"] = users
    return save_json(USERS_FILE, data)


def generate_next_user_id():
    """Menghasilkan ID user berurutan seperti USR-001, USR-002."""
    users = get_all_users()
    if not users:
        return "USR-001"
    max_num = 0
    for user in users:
        try:
            num = int(user["user_id"].split("-")[1])
            if num > max_num:
                max_num = num
        except (IndexError, ValueError):
            continue
    return f"USR-{max_num + 1:03d}"
