import json
import os


def ensure_directories(directories):
    """Memastikan seluruh folder yang dibutuhkan tersedia."""
    for directory in directories:
        os.makedirs(directory, exist_ok=True)


def initialize_json(file_path, default_data):
    """Membuat file JSON dengan struktur default jika belum ada atau kosong."""
    if not os.path.exists(file_path) or os.path.getsize(file_path) == 0:
        save_json(file_path, default_data)


def load_json(file_path, default_data=None):
    """Membaca data dari file JSON dengan penanganan error."""
    if default_data is None:
        default_data = {}

    if not os.path.exists(file_path):
        initialize_json(file_path, default_data)
        return default_data

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError) as error:
        print(f"[PERINGATAN] Gagal membaca {os.path.basename(file_path)}: {error}")
        return default_data


def save_json(file_path, data):
    """Menyimpan data ke file JSON menggunakan atomic write (file sementara)."""
    temp_file = f"{file_path}.tmp"
    try:
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(temp_file, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)
        os.replace(temp_file, file_path)
        return True
    except OSError as error:
        print(f"[ERROR] Gagal menyimpan data ke {os.path.basename(file_path)}: {error}")
        if os.path.exists(temp_file):
            os.remove(temp_file)
        return False
