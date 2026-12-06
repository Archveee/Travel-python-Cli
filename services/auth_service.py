from datetime import datetime
from config import DATETIME_FORMAT, ROLE_CUSTOMER
from repositories.user_repository import (
    add_user,
    find_user_by_email,
    find_user_by_username,
    generate_next_user_id,
)
from utils.security import hash_password, verify_password
from utils.validators import validate_email, validate_required


def login_user(username, password):
    """Memvalidasi kredensial pengguna dan mengembalikan sesi tanpa password."""
    valid_user, clean_username = validate_required(username, "Username")
    if not valid_user:
        return {"success": False, "message": clean_username, "data": None}

    valid_pass, _ = validate_required(password, "Password")
    if not valid_pass:
        return {"success": False, "message": "Password tidak boleh kosong!", "data": None}

    user = find_user_by_username(clean_username)
    if not user:
        return {"success": False, "message": "Username tidak ditemukan!", "data": None}

    if not verify_password(password, user["password_salt"], user["password_hash"]):
        return {"success": False, "message": "Password salah!", "data": None}

    session_user = {
        "user_id": user["user_id"],
        "name": user["name"],
        "email": user["email"],
        "username": user["username"],
        "role": user["role"],
    }
    return {
        "success": True,
        "message": f"Login berhasil! Selamat datang, {user['name']}.",
        "data": session_user,
    }


def register_customer(name, email, username, password):
    """Mendaftarkan pelanggan baru (role otomatis customer)."""
    valid_name, clean_name = validate_required(name, "Nama lengkap")
    if not valid_name:
        return {"success": False, "message": clean_name, "data": None}

    valid_mail, clean_email = validate_email(email)
    if not valid_mail:
        return {"success": False, "message": clean_email, "data": None}

    valid_uname, clean_username = validate_required(username, "Username")
    if not valid_uname:
        return {"success": False, "message": clean_username, "data": None}

    if " " in clean_username:
        return {"success": False, "message": "Username tidak boleh mengandung spasi!", "data": None}

    if len(password.strip()) < 4:
        return {"success": False, "message": "Password minimal 4 karakter!", "data": None}

    if find_user_by_username(clean_username):
        return {"success": False, "message": "Username sudah digunakan! Pilih username lain.", "data": None}

    if find_user_by_email(clean_email):
        return {"success": False, "message": "Email sudah terdaftar!", "data": None}

    salt, pwd_hash = hash_password(password)
    new_user = {
        "user_id": generate_next_user_id(),
        "name": clean_name,
        "email": clean_email,
        "username": clean_username,
        "password_salt": salt,
        "password_hash": pwd_hash,
        "role": ROLE_CUSTOMER,
        "created_at": datetime.now().strftime(DATETIME_FORMAT),
    }

    if add_user(new_user):
        return {
            "success": True,
            "message": "Registrasi berhasil! Silakan login menggunakan akun Anda.",
            "data": {"user_id": new_user["user_id"], "username": clean_username},
        }
    return {"success": False, "message": "Terjadi kesalahan saat menyimpan akun.", "data": None}


def check_user_role(user, allowed_role):
    """Memeriksa apakah user memiliki hak akses role yang diizinkan."""
    if not user:
        return False
    return user.get("role") == allowed_role
