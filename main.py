from datetime import datetime
from app.admin_menu import admin_dashboard
from app.auth_menu import login_menu, register_menu
from app.customer_menu import customer_dashboard
from app.menu import logout, show_main_menu
from config import (
    BOOKINGS_FILE,
    DATA_DIR,
    DATETIME_FORMAT,
    OUTPUT_DIR,
    PROMOS_FILE,
    ROLE_ADMIN,
    ROLE_CUSTOMER,
    ROUTES_FILE,
    SCHEDULES_FILE,
    TICKETS_DIR,
    USERS_FILE,
)
from repositories.user_repository import add_user, find_user_by_username
from utils.security import hash_password
from utils.storage import ensure_directories, initialize_json


def seed_admin():
    """Membuat akun admin bawaan jika belum ada di users.json."""
    if not find_user_by_username("admin"):
        salt, pwd_hash = hash_password("admin123")
        admin_user = {
            "user_id": "USR-001",
            "name": "Administrator",
            "email": "admin@travel.com",
            "username": "admin",
            "password_salt": salt,
            "password_hash": pwd_hash,
            "role": ROLE_ADMIN,
            "created_at": datetime.now().strftime(DATETIME_FORMAT),
        }
        add_user(admin_user)


def seed_default_promos():
    """Menyiapkan data promo awal pada promos.json."""
    default_promos = {
        "promos": [
            {
                "promo_code": "HEMAT10",
                "description": "Diskon 10% (Maks. Rp50.000)",
                "discount_type": "percentage",
                "discount_value": 10,
                "max_discount": 50000,
                "minimum_purchase": 100000,
                "is_active": True,
                "valid_until": "2026-12-31",
            },
            {
                "promo_code": "TRAVEL20",
                "description": "Potongan Langsung Rp20.000",
                "discount_type": "fixed",
                "discount_value": 20000,
                "max_discount": None,
                "minimum_purchase": 150000,
                "is_active": True,
                "valid_until": "2026-12-31",
            },
        ]
    }
    initialize_json(PROMOS_FILE, default_promos)


def initialize_app():
    """Mempersiapkan direktori, file JSON, dan data awal sistem."""
    ensure_directories([DATA_DIR, OUTPUT_DIR, TICKETS_DIR])
    initialize_json(USERS_FILE, {"users": []})
    initialize_json(ROUTES_FILE, {"routes": []})
    initialize_json(SCHEDULES_FILE, {"schedules": []})
    initialize_json(BOOKINGS_FILE, {"bookings": []})
    seed_default_promos()
    seed_admin()


def main():
    """Alur utama aplikasi CLI."""
    initialize_app()

    while True:
        show_main_menu()
        choice = input("Pilih Menu (1-3): ").strip()

        if choice == "1":
            current_user = login_menu()
            if current_user:
                if current_user["role"] == ROLE_ADMIN:
                    admin_dashboard(current_user)
                elif current_user["role"] == ROLE_CUSTOMER:
                    customer_dashboard(current_user)
                else:
                    print("Role pengguna tidak dikenali!")

        elif choice == "2":
            register_menu()

        elif choice == "3":
            print("\nTerima kasih telah menggunakan Sistem Pemesanan Tiket Travel & Bus!")
            break

        else:
            print("\nPilihan tidak valid! Masukkan angka 1, 2, atau 3.")


if __name__ == "__main__":
    main()
