import re
from datetime import datetime
from config import DATE_FORMAT, TIME_FORMAT


def validate_required(value, field_name="Input"):
    """Memastikan string tidak kosong."""
    if not value or not str(value).strip():
        return False, f"{field_name} tidak boleh kosong!"
    return True, str(value).strip()


def validate_email(email):
    """Memvalidasi format email dasar."""
    pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    if not re.match(pattern, email.strip()):
        return False, "Format email tidak valid (contoh: nama@email.com)."
    return True, email.strip().lower()


def validate_positive_integer(value_str, field_name="Angka"):
    """Memvalidasi bilangan bulat positif (> 0)."""
    try:
        value = int(value_str)
        if value <= 0:
            return False, f"{field_name} harus lebih besar dari 0!"
        return True, value
    except ValueError:
        return False, f"{field_name} harus berupa angka bulat!"


def validate_non_negative_integer(value_str, field_name="Angka"):
    """Memvalidasi bilangan bulat non-negatif (>= 0)."""
    try:
        value = int(value_str)
        if value < 0:
            return False, f"{field_name} tidak boleh negatif!"
        return True, value
    except ValueError:
        return False, f"{field_name} harus berupa angka bulat!"


def validate_date(date_str):
    """Memvalidasi format tanggal YYYY-MM-DD."""
    try:
        datetime.strptime(date_str.strip(), DATE_FORMAT)
        return True, date_str.strip()
    except ValueError:
        return False, "Format tanggal tidak valid! Gunakan format YYYY-MM-DD (contoh: 2026-12-15)."


def validate_time(time_str):
    """Memvalidasi format waktu HH:MM."""
    try:
        datetime.strptime(time_str.strip(), TIME_FORMAT)
        return True, time_str.strip()
    except ValueError:
        return False, "Format jam tidak valid! Gunakan format HH:MM (contoh: 08:30)."
