from config import STATUS_ACTIVE
from repositories.booking_repository import get_active_bookings_by_schedule
from utils.formatter import print_header


def generate_seat_numbers(capacity):
    """Membuat daftar nomor kursi terformat 2 digit (01, 02, ...)."""
    return [f"{num:02d}" for num in range(1, capacity + 1)]


def get_occupied_seats(schedule_id):
    """Mengambil himpunan nomor kursi yang sudah terisi dari booking aktif."""
    active_bookings = get_active_bookings_by_schedule(schedule_id, STATUS_ACTIVE)
    occupied = set()
    for booking in active_bookings:
        for seat in booking.get("seat_numbers", []):
            occupied.add(f"{int(seat):02d}")
    return occupied


def get_available_seats(schedule):
    """Mengembalikan daftar nomor kursi yang masih tersedia."""
    all_seats = generate_seat_numbers(schedule["capacity"])
    occupied = get_occupied_seats(schedule["schedule_id"])
    return [seat for seat in all_seats if seat not in occupied]


def show_seat_map(schedule):
    """Menampilkan denah visual kursi di terminal (format 2 kiri - lorong - 2 kanan)."""
    all_seats = generate_seat_numbers(schedule["capacity"])
    occupied = get_occupied_seats(schedule["schedule_id"])

    print()
    print_header(f"DENAH KURSI - {schedule['vehicle_name'].upper()}", width=46)
    print("         [SOPIR]".rjust(40))
    print()
    print("       KIRI                 KANAN")

    for index in range(0, len(all_seats), 4):
        row_seats = all_seats[index : index + 4]
        formatted_cells = []
        for seat in row_seats:
            if seat in occupied:
                formatted_cells.append("[XX]")
            else:
                formatted_cells.append(f"[{seat}]")

        while len(formatted_cells) < 4:
            formatted_cells.append("    ")

        left_side = f"{formatted_cells[0]} {formatted_cells[1]}"
        right_side = f"{formatted_cells[2]} {formatted_cells[3]}"
        print(f"    {left_side}         {right_side}")

    print()
    print("=" * 46)
    print("Keterangan: [01] = Tersedia | [XX] = Terisi")
    print(f"Sisa Kursi: {len(all_seats) - len(occupied)} dari {schedule['capacity']} kursi")
    print("=" * 46)


def validate_seat_selection(schedule, raw_seat_inputs):
    """Memvalidasi daftar kursi yang dipilih pelanggan."""
    if not raw_seat_inputs:
        return False, "Anda belum memilih nomor kursi!", []

    all_seats = set(generate_seat_numbers(schedule["capacity"]))
    occupied = get_occupied_seats(schedule["schedule_id"])
    normalized_seats = []

    for item in raw_seat_inputs:
        clean_item = item.strip()
        if not clean_item.isdigit():
            return False, f"Nomor kursi '{clean_item}' tidak valid! Masukkan angka.", []

        seat_code = f"{int(clean_item):02d}"
        if seat_code not in all_seats:
            return False, f"Nomor kursi {seat_code} tidak tersedia pada armada ini (1-{schedule['capacity']})!", []

        if seat_code in occupied:
            return False, f"Kursi nomor {seat_code} sudah terisi! Silakan pilih kursi lain.", []

        if seat_code in normalized_seats:
            return False, f"Kursi nomor {seat_code} dipilih lebih dari satu kali!", []

        normalized_seats.append(seat_code)

    return True, "Semua kursi valid dan tersedia.", normalized_seats
