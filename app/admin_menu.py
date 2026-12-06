from app.menu import logout
from config import ROLE_ADMIN, STATUS_ACTIVE, STATUS_INACTIVE
from repositories.booking_repository import get_all_bookings_data
from services.auth_service import check_user_role
from services.report_service import (
    calculate_revenue_by_period,
    export_report_csv,
    get_dashboard_summary,
    get_popular_routes,
)
from services.route_service import (
    add_route,
    delete_route,
    get_all_routes,
    update_route,
)
from services.schedule_service import (
    add_schedule,
    delete_schedule,
    get_all_schedules,
    update_schedule,
)
from utils.formatter import format_rupiah, pause_screen, print_divider, print_header
from utils.validators import validate_date


def _display_routes_table(routes):
    """Menampilkan daftar rute dalam format tabel CLI."""
    if not routes:
        print("\nBelum ada data rute tersimpan.")
        return

    print()
    print(f"{'ID':<9} {'Kota Asal':<16} {'Kota Tujuan':<16} {'Jarak':<9} {'Durasi':<11} {'Status':<10}")
    print_divider(75)
    for r in routes:
        print(
            f"{r['route_id']:<9} {r['origin']:<16} {r['destination']:<16} "
            f"{str(r['distance_km']) + ' km':<9} {r['estimated_duration']:<11} {r['status']:<10}"
        )
    print_divider(75)


def route_management_menu():
    """Sub-menu CRUD Rute."""
    while True:
        print()
        print_header("MANAJEMEN DATA RUTE")
        print("1. Tambah Rute")
        print("2. Lihat Semua Rute")
        print("3. Ubah Rute")
        print("4. Nonaktifkan Rute")
        print("5. Kembali")
        print("=" * 54)
        choice = input("Pilih Menu (1-5): ").strip()

        if choice == "1":
            print("\n--- Tambah Rute Baru ---")
            origin = input("Kota Asal              : ")
            destination = input("Kota Tujuan            : ")
            distance = input("Jarak Tempuh (km)      : ")
            duration = input("Estimasi Durasi        : ")
            res = add_route(origin, destination, distance, duration)
            print(f"\n{res['message']}")
            pause_screen()

        elif choice == "2":
            routes = get_all_routes(include_inactive=True)
            _display_routes_table(routes)
            pause_screen()

        elif choice == "3":
            routes = get_all_routes(include_inactive=True)
            _display_routes_table(routes)
            if not routes:
                pause_screen()
                continue
            route_id = input("Masukkan ID Rute yang akan diubah: ").strip()
            print("(Kosongkan input jika tidak ingin mengubah field tersebut)")
            origin = input("Kota Asal Baru         : ")
            destination = input("Kota Tujuan Baru       : ")
            distance = input("Jarak Baru (km)        : ")
            duration = input("Estimasi Durasi Baru   : ")
            status_in = input("Status (Aktif/Nonaktif): ").strip().title()
            status_val = status_in if status_in in (STATUS_ACTIVE, STATUS_INACTIVE) else None

            res = update_route(
                route_id,
                {
                    "origin": origin,
                    "destination": destination,
                    "distance_km": distance,
                    "estimated_duration": duration,
                    "status": status_val,
                },
            )
            print(f"\n{res['message']}")
            pause_screen()

        elif choice == "4":
            routes = get_all_routes(include_inactive=False)
            _display_routes_table(routes)
            if not routes:
                pause_screen()
                continue
            route_id = input("Masukkan ID Rute yang akan dinonaktifkan: ").strip()
            res = delete_route(route_id)
            print(f"\n{res['message']}")
            pause_screen()

        elif choice == "5":
            break
        else:
            print("Pilihan tidak valid!")


def _display_schedules_table(schedules):
    """Menampilkan daftar jadwal dalam format tabel CLI."""
    if not schedules:
        print("\nBelum ada data jadwal tersedia.")
        return

    print()
    print(
        f"{'ID':<9} {'Rute':<26} {'Armada':<18} {'Berangkat':<17} "
        f"{'Harga':<13} {'Kursi':<8} {'Status':<9}"
    )
    print_divider(104)
    for s in schedules:
        rute_str = f"{s['origin']}->{s['destination']}"
        dep_str = s["departure_at"].replace("T", " ")[:16]
        kursi_str = f"{s['available_seats_count']}/{s['capacity']}"
        print(
            f"{s['schedule_id']:<9} {rute_str:<26} {s['vehicle_name']:<18} "
            f"{dep_str:<17} {format_rupiah(s['ticket_price']):<13} {kursi_str:<8} {s['status']:<9}"
        )
    print_divider(104)


def schedule_management_menu():
    """Sub-menu CRUD Jadwal Keberangkatan."""
    while True:
        print()
        print_header("MANAJEMEN JADWAL KEBERANGKATAN")
        print("1. Tambah Jadwal")
        print("2. Lihat Semua Jadwal")
        print("3. Ubah Jadwal")
        print("4. Nonaktifkan Jadwal")
        print("5. Kembali")
        print("=" * 54)
        choice = input("Pilih Menu (1-5): ").strip()

        if choice == "1":
            active_routes = get_all_routes(include_inactive=False)
            if not active_routes:
                print("\nTidak ada rute aktif! Tambahkan rute terlebih dahulu.")
                pause_screen()
                continue

            _display_routes_table(active_routes)
            print("\n--- Tambah Jadwal Baru ---")
            route_id = input("Pilih ID Rute (misal RTE-001)   : ")
            v_name = input("Nama Armada (misal Bus Eksekutif): ")
            v_type = input("Jenis Kendaraan (Bus / Travel)  : ")
            dep_date = input("Tanggal Berangkat (YYYY-MM-DD)  : ")
            dep_time = input("Jam Berangkat (HH:MM)           : ")
            arr_est = input("Estimasi Tiba (opsional)        : ")
            price = input("Harga Tiket (Rp)                : ")
            capacity = input("Kapasitas Kursi                 : ")

            res = add_schedule(route_id, v_name, v_type, dep_date, dep_time, arr_est, price, capacity)
            print(f"\n{res['message']}")
            pause_screen()

        elif choice == "2":
            schedules = get_all_schedules(include_inactive=True)
            _display_schedules_table(schedules)
            pause_screen()

        elif choice == "3":
            schedules = get_all_schedules(include_inactive=True)
            _display_schedules_table(schedules)
            if not schedules:
                pause_screen()
                continue
            schedule_id = input("Masukkan ID Jadwal yang akan diubah: ").strip()
            print("(Kosongkan jika tidak ingin mengubah field tersebut)")
            v_name = input("Nama Armada Baru              : ")
            v_type = input("Jenis Kendaraan Baru          : ")
            dep_date = input("Tanggal Baru (YYYY-MM-DD)     : ")
            dep_time = input("Jam Baru (HH:MM)              : ")
            price = input("Harga Tiket Baru (Rp)         : ")
            capacity = input("Kapasitas Kursi Baru          : ")
            status_in = input("Status (Aktif/Nonaktif)       : ").strip().title()
            status_val = status_in if status_in in (STATUS_ACTIVE, STATUS_INACTIVE) else None

            res = update_schedule(
                schedule_id,
                {
                    "vehicle_name": v_name,
                    "vehicle_type": v_type,
                    "date": dep_date,
                    "time": dep_time,
                    "ticket_price": price,
                    "capacity": capacity,
                    "status": status_val,
                },
            )
            print(f"\n{res['message']}")
            pause_screen()

        elif choice == "4":
            schedules = get_all_schedules(include_inactive=False)
            _display_schedules_table(schedules)
            if not schedules:
                pause_screen()
                continue
            schedule_id = input("Masukkan ID Jadwal yang akan dinonaktifkan: ").strip()
            res = delete_schedule(schedule_id)
            print(f"\n{res['message']}")
            pause_screen()

        elif choice == "5":
            break
        else:
            print("Pilihan tidak valid!")


def transaction_menu():
    """Menampilkan seluruh data transaksi pelanggan."""
    print()
    print_header("DATA SELURUH TRANSAKSI PELANGGAN", width=98)
    bookings = get_all_bookings_data()
    if not bookings:
        print("Belum ada transaksi pemesanan.")
        pause_screen()
        return

    print(
        f"{'Kode Booking':<17} {'Pelanggan':<18} {'Rute':<24} "
        f"{'Kursi':<12} {'Total':<13} {'Status':<11}"
    )
    print_divider(98)
    for b in bookings:
        snap = b.get("route_snapshot", {})
        rute_str = f"{snap.get('origin', '')}->{snap.get('destination', '')}"
        kursi_str = ",".join(b.get("seat_numbers", []))
        print(
            f"{b['booking_code']:<17} {b['customer_name'][:17]:<18} {rute_str:<24} "
            f"{kursi_str:<12} {format_rupiah(b['total_amount']):<13} {b['booking_status']:<11}"
        )
    print_divider(98)
    pause_screen()


def report_menu():
    """Menampilkan laporan pendapatan, rute populer, dan ekspor CSV."""
    while True:
        print()
        print_header("LAPORAN PENDAPATAN & STATISTIK")
        print("1. Rekap Pendapatan Keseluruhan & Rute Terpopuler")
        print("2. Filter Pendapatan Berdasarkan Periode Tanggal")
        print("3. Ekspor Seluruh Laporan Transaksi ke CSV")
        print("4. Kembali")
        print("=" * 54)
        choice = input("Pilih Menu (1-4): ").strip()

        if choice == "1":
            summary = get_dashboard_summary()
            popular = get_popular_routes()

            print("\n--- RINGKASAN KEUANGAN & OPERASIONAL ---")
            print(f"Total Transaksi Masuk     : {summary['total_transactions']}")
            print(f"Transaksi Aktif (Lunas)   : {summary['valid_transactions']}")
            print(f"Transaksi Dibatalkan      : {summary['cancelled_transactions']}")
            print(f"Total Tiket Terjual       : {summary['total_tickets_sold']} tiket")
            print(f"Total Pendapatan Bersih   : {format_rupiah(summary['total_revenue'])}")

            print("\n--- RUTE PALING BANYAK DIPESAN ---")
            if not popular:
                print("Belum ada data penjualan tiket.")
            else:
                for idx, item in enumerate(popular, start=1):
                    print(
                        f"{idx}. {item['route']:<28} | {item['tickets']} tiket | "
                        f"{format_rupiah(item['revenue'])}"
                    )
            pause_screen()

        elif choice == "2":
            print("\n--- Filter Laporan Periode (YYYY-MM-DD) ---")
            start_in = input("Tanggal Mulai (kosongkan jika dari awal) : ").strip()
            end_in = input("Tanggal Akhir (kosongkan jika sampai akhir): ").strip()

            if start_in:
                ok_s, msg_s = validate_date(start_in)
                if not ok_s:
                    print(msg_s)
                    pause_screen()
                    continue
            if end_in:
                ok_e, msg_e = validate_date(end_in)
                if not ok_e:
                    print(msg_e)
                    pause_screen()
                    continue

            report = calculate_revenue_by_period(start_in or None, end_in or None)
            print(f"\nJumlah Transaksi Lunas : {report['total_transactions']}")
            print(f"Total Tiket Terjual    : {report['total_tickets']} tiket")
            print(f"Total Pendapatan       : {format_rupiah(report['total_revenue'])}")
            pause_screen()

        elif choice == "3":
            bookings = get_all_bookings_data()
            if not bookings:
                print("\nBelum ada data transaksi untuk diekspor.")
            else:
                res = export_report_csv(bookings)
                print(f"\n{res['message']}")
            pause_screen()

        elif choice == "4":
            break
        else:
            print("Pilihan tidak valid!")


def admin_dashboard(user):
    """Menu utama khusus pengguna dengan role Admin."""
    if not check_user_role(user, ROLE_ADMIN):
        print("Akses ditolak! Halaman ini khusus Admin.")
        return

    while True:
        summary = get_dashboard_summary()
        print()
        print_header("ADMIN DASHBOARD - TRAVEL & BUS SYSTEM")
        print(f"Login sebagai          : {user['name']}")
        print_divider()
        print(f"Total Rute Aktif       : {summary['total_routes']}")
        print(f"Total Jadwal Aktif     : {summary['total_schedules']}")
        print(f"Total Transaksi        : {summary['total_transactions']}")
        print(f"Total Tiket Terjual    : {summary['total_tickets_sold']}")
        print(f"Total Pendapatan       : {format_rupiah(summary['total_revenue'])}")
        print_divider()
        print("1. Manajemen Data Rute")
        print("2. Manajemen Jadwal Keberangkatan")
        print("3. Lihat Data Transaksi")
        print("4. Laporan Pendapatan & Statistik")
        print("5. Logout")
        print("=" * 54)

        choice = input("Pilih Menu (1-5): ").strip()

        if choice == "1":
            route_management_menu()
        elif choice == "2":
            schedule_management_menu()
        elif choice == "3":
            transaction_menu()
        elif choice == "4":
            report_menu()
        elif choice == "5":
            logout(user)
            break
        else:
            print("Pilihan tidak valid! Masukkan angka 1-5.")
            pause_screen()