from app.menu import logout
from config import ROLE_CUSTOMER
from services.auth_service import check_user_role
from services.booking_service import (
    cancel_booking,
    create_booking,
    get_booking_by_code,
    get_user_bookings,
)
from services.payment_service import calculate_subtotal, calculate_total, validate_payment
from services.promo_service import get_active_promos, validate_promo
from services.schedule_service import get_schedule_by_id, search_schedules
from services.seat_service import show_seat_map, validate_seat_selection
from utils.formatter import format_rupiah, pause_screen, print_divider, print_header
from utils.ticket_printer import export_ticket, print_ticket
from utils.validators import validate_date


def _display_customer_schedules(schedules):
    """Menampilkan tabel jadwal keberangkatan untuk pelanggan."""
    if not schedules:
        print("\nTidak ada jadwal perjalanan yang tersedia.")
        return

    print()
    print(
        f"{'ID':<9} {'Rute Perjalanan':<28} {'Armada':<19} "
        f"{'Berangkat':<17} {'Harga':<13} {'Sisa Kursi':<10}"
    )
    print_divider(100)
    for s in schedules:
        rute_str = f"{s['origin']} -> {s['destination']}"
        dep_str = s["departure_at"].replace("T", " ")[:16]
        sisa_str = f"{s['available_seats_count']}/{s['capacity']}"
        print(
            f"{s['schedule_id']:<9} {rute_str:<28} {s['vehicle_name']:<19} "
            f"{dep_str:<17} {format_rupiah(s['ticket_price']):<13} {sisa_str:<10}"
        )
    print_divider(100)


def _search_schedule_menu():
    """Menu pencarian jadwal berdasarkan kota asal, tujuan, dan tanggal."""
    print()
    print_header("PENCARIAN JADWAL PERJALANAN")
    print("(Kosongkan filter jika ingin menampilkan semua jadwal)")
    origin = input("Kota Asal              : ").strip()
    destination = input("Kota Tujuan            : ").strip()
    date_in = input("Tanggal (YYYY-MM-DD)   : ").strip()

    if date_in:
        valid_d, msg_d = validate_date(date_in)
        if not valid_d:
            print(f"\n{msg_d}")
            pause_screen()
            return

    results = search_schedules(origin, destination, date_in)
    _display_customer_schedules(results)
    pause_screen()


def _book_ticket_menu(user):
    """Alur lengkap pemesanan tiket, pemilihan kursi, promo, dan pembayaran."""
    schedules = search_schedules()
    if not schedules:
        print("\nSaat ini belum ada jadwal perjalanan aktif yang dapat dipesan.")
        pause_screen()
        return

    print()
    print_header("PEMESANAN TIKET TRAVEL & BUS", width=100)
    _display_customer_schedules(schedules)

    schedule_id = input("Masukkan ID Jadwal yang dipilih (misal SCH-001): ").strip()
    schedule = get_schedule_by_id(schedule_id)
    if not schedule or schedule["status"] != "Aktif":
        print("\nID Jadwal tidak ditemukan!")
        pause_screen()
        return

    if schedule["available_seats_count"] <= 0:
        print("\nMaaf, kursi untuk jadwal ini sudah penuh!")
        pause_screen()
        return

    # 1. Tampilkan denah kursi & pilih kursi
    show_seat_map(schedule)
    print("Tips: Pisahkan dengan koma jika memesan lebih dari 1 kursi (contoh: 01, 02)")
    raw_seats = input("Pilih Nomor Kursi: ").strip()
    seat_list = [s.strip() for s in raw_seats.split(",") if s.strip()]

    valid_seats, seat_msg, clean_seats = validate_seat_selection(schedule, seat_list)
    if not valid_seats:
        print(f"\n{seat_msg}")
        pause_screen()
        return

    # 2. Kalkulasi subtotal & promo
    qty = len(clean_seats)
    subtotal = calculate_subtotal(schedule["ticket_price"], qty)

    active_promos = get_active_promos()
    if active_promos:
        print("\nPromo Tersedia:")
        for p in active_promos:
            print(f" - {p['promo_code']}: {p['description']} (Min. {format_rupiah(p['minimum_purchase'])})")

    promo_in = input("\nMasukkan Kode Promo (kosongkan jika tidak ada): ").strip()
    valid_promo, promo_msg, discount_amount, applied_promo = validate_promo(promo_in, subtotal)
    if not valid_promo:
        print(f"\n[INFO PROMO] {promo_msg} Pemesanan dilanjutkan tanpa promo.")
        discount_amount = 0
        applied_promo = None
    elif applied_promo:
        print(f"\n[INFO PROMO] {promo_msg}")

    total_amount = calculate_total(subtotal, discount_amount)

    # 3. Ringkasan tagihan & simulasi pembayaran
    print()
    print_header("RINGKASAN & SIMULASI PEMBAYARAN")
    print(f"Rute             : {schedule['origin']} -> {schedule['destination']}")
    print(f"Jadwal           : {schedule['departure_at'].replace('T', ' ')[:16]}")
    print(f"Nomor Kursi      : {', '.join(clean_seats)} ({qty} tiket)")
    print(f"Subtotal         : {format_rupiah(subtotal)}")
    print(f"Diskon           : -{format_rupiah(discount_amount)}")
    print(f"TOTAL TAGIHAN    : {format_rupiah(total_amount)}")
    print_divider()
    print("Pilih Metode Pembayaran:")
    print("1. Transfer Bank")
    print("2. E-Wallet")
    print("3. Tunai")
    method_choice = input("Metode (1-3): ").strip()

    method_map = {"1": "Transfer Bank", "2": "E-Wallet", "3": "Tunai"}
    selected_method = method_map.get(method_choice)
    if not selected_method:
        print("\nMetode pembayaran tidak valid! Pemesanan dibatalkan.")
        pause_screen()
        return

    paid_str = input("Masukkan Nominal Pembayaran (Rp): ").strip()
    pay_res = validate_payment(total_amount, selected_method, paid_str)
    if not pay_res["success"]:
        print(f"\n[PEMBAYARAN GAGAL] {pay_res['message']}")
        pause_screen()
        return

    # 4. Simpan transaksi booking
    booking_res = create_booking(
        user=user,
        schedule_id=schedule["schedule_id"],
        selected_seats=clean_seats,
        promo_code=applied_promo,
        discount_amount=discount_amount,
        payment_method=selected_method,
    )

    if not booking_res["success"]:
        print(f"\n{booking_res['message']}")
        pause_screen()
        return

    booking = booking_res["data"]
    print(f"\n{pay_res['message']}")
    if pay_res["data"]["change"] > 0:
        print(f"Kembalian        : {format_rupiah(pay_res['data']['change'])}")

    print_ticket(booking)
    export_choice = input("\nEkspor E-Ticket ke file .txt sekarang? (y/n): ").strip().lower()
    if export_choice == "y":
        exp_res = export_ticket(booking)
        print(exp_res["message"])

    pause_screen()


def _booking_history_menu(user):
    """Menampilkan daftar riwayat pemesanan milik pelanggan."""
    print()
    print_header("RIWAYAT PEMESANAN SAYA", width=92)
    bookings = get_user_bookings(user["user_id"])
    if not bookings:
        print("Anda belum memiliki riwayat pemesanan tiket.")
        pause_screen()
        return

    print(
        f"{'Kode Booking':<17} {'Rute':<26} {'Jadwal':<17} "
        f"{'Kursi':<12} {'Total':<13} {'Status':<10}"
    )
    print_divider(92)
    for b in bookings:
        route = b.get("route_snapshot", {})
        rute_str = f"{route.get('origin', '')}->{route.get('destination', '')}"
        dep_str = b["departure_snapshot"].replace("T", " ")[:16]
        kursi_str = ",".join(b.get("seat_numbers", []))
        print(
            f"{b['booking_code']:<17} {rute_str:<26} {dep_str:<17} "
            f"{kursi_str:<12} {format_rupiah(b['total_amount']):<13} {b['booking_status']:<10}"
        )
    print_divider(92)
    pause_screen()


def _view_eticket_menu(user):
    """Melihat detail E-Ticket dan mengekspornya ke file .txt."""
    bookings = get_user_bookings(user["user_id"])
    if not bookings:
        print("\nAnda belum memiliki tiket.")
        pause_screen()
        return

    code = input("\nMasukkan Kode Booking (misal TRV-2026-XXXXXX): ").strip()
    booking = get_booking_by_code(code)
    if not booking or booking["user_id"] != user["user_id"]:
        print("Kode booking tidak ditemukan pada akun Anda!")
        pause_screen()
        return

    print_ticket(booking)
    exp = input("\nSimpan E-Ticket ini ke file .txt? (y/n): ").strip().lower()
    if exp == "y":
        res = export_ticket(booking)
        print(res["message"])
    pause_screen()


def _cancel_booking_menu(user):
    """Membatalkan pemesanan aktif milik pelanggan."""
    bookings = [b for b in get_user_bookings(user["user_id"]) if b["booking_status"] == "Aktif"]
    if not bookings:
        print("\nTidak ada pemesanan aktif yang dapat dibatalkan.")
        pause_screen()
        return

    _booking_history_menu(user)
    code = input("Masukkan Kode Booking yang ingin dibatalkan: ").strip()
    confirm = input(f"Yakin ingin membatalkan booking {code.upper()}? (y/n): ").strip().lower()
    if confirm != "y":
        print("Proses pembatalan dibatalkan.")
        pause_screen()
        return

    res = cancel_booking(code, user["user_id"])
    print(f"\n{res['message']}")
    pause_screen()


def customer_dashboard(user):
    """Menu utama khusus pengguna dengan role Pelanggan."""
    if not check_user_role(user, ROLE_CUSTOMER):
        print("Akses ditolak! Halaman ini khusus Pelanggan.")
        return

    while True:
        print()
        print_header("CUSTOMER DASHBOARD - TRAVEL & BUS")
        print(f"Selamat Datang, {user['name']} ({user['username']})")
        print_divider()
        print("1. Lihat Semua Jadwal Perjalanan")
        print("2. Cari Jadwal Perjalanan")
        print("3. Pesan Tiket & Pilih Kursi")
        print("4. Riwayat Pemesanan")
        print("5. Lihat & Cetak E-Ticket (.txt)")
        print("6. Batalkan Pemesanan")
        print("7. Logout")
        print("=" * 54)

        choice = input("Pilih Menu (1-7): ").strip()

        if choice == "1":
            schedules = search_schedules()
            _display_customer_schedules(schedules)
            pause_screen()
        elif choice == "2":
            _search_schedule_menu()
        elif choice == "3":
            _book_ticket_menu(user)
        elif choice == "4":
            _booking_history_menu(user)
        elif choice == "5":
            _view_eticket_menu(user)
        elif choice == "6":
            _cancel_booking_menu(user)
        elif choice == "7":
            logout(user)
            break
        else:
            print("Pilihan tidak valid! Masukkan angka 1-7.")
            pause_screen()
