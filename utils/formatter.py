import os


def clear_screen():
    """Membersihkan layar terminal lintas OS."""
    os.system("cls" if os.name == "nt" else "clear")


def format_rupiah(amount):
    """Mengubah angka menjadi format mata uang Rupiah (contoh: Rp250.000)."""
    return f"Rp{int(amount):,}".replace(",", ".")


def print_header(title, width=54):
    """Menampilkan header menu yang rapi."""
    print("=" * width)
    print(title.center(width))
    print("=" * width)


def print_divider(width=54):
    """Menampilkan garis pemisah."""
    print("-" * width)


def pause_screen(message="\nTekan Enter untuk melanjutkan..."):
    """Menjeda layar terminal hingga pengguna menekan Enter."""
    input(message)
