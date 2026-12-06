from utils.formatter import print_header


def show_main_menu():
    """Menampilkan menu utama aplikasi."""
    print()
    print_header("SISTEM PEMESANAN TIKET TRAVEL & BUS")
    print("1. Login")
    print("2. Registrasi Pelanggan")
    print("3. Keluar")
    print("=" * 54)


def logout(user):
    """Mengakhiri sesi pengguna."""
    print(f"\nAnda telah logout dari akun {user['name']}.")
    return None