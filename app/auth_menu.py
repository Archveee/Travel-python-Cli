from services.auth_service import login_user, register_customer
from utils.formatter import pause_screen, print_header


def input_credentials():
    """Mengambil input username dan password dari pengguna."""
    username = input("Username : ").strip()
    password = input("Password : ").strip()
    return username, password


def login_menu():
    """Menampilkan form login dan mengembalikan data sesi user jika valid."""
    print()
    print_header("LOGIN PENGGUNA")
    username, password = input_credentials()
    result = login_user(username, password)
    print(f"\n{result['message']}")
    pause_screen()
    if result["success"]:
        return result["data"]
    return None


def register_menu():
    """Menampilkan form registrasi khusus pelanggan."""
    print()
    print_header("REGISTRASI PELANGGAN BARU")
    name = input("Nama Lengkap : ").strip()
    email = input("Email        : ").strip()
    username = input("Username     : ").strip()
    password = input("Password     : ").strip()

    result = register_customer(name, email, username, password)
    print(f"\n{result['message']}")
    pause_screen()
