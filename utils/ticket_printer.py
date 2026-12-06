import os
from config import TICKETS_DIR
from utils.formatter import format_rupiah


def generate_ticket_text(booking):
    """Menyusun format teks E-Ticket yang rapi."""
    route = booking.get("route_snapshot", {})
    seats = ", ".join(booking.get("seat_numbers", []))
    dep_parts = booking.get("departure_snapshot", "").split("T")
    dep_date = dep_parts[0] if len(dep_parts) > 0 else "-"
    dep_time = dep_parts[1][:5] if len(dep_parts) > 1 else "-"
    promo = booking.get("promo_code") or "-"

    lines = [
        "=" * 54,
        "E-TICKET PEMESANAN TRAVEL & BUS".center(54),
        "=" * 54,
        f"Kode Booking     : {booking['booking_code']}",
        f"Status Tiket     : {booking['booking_status'].upper()}",
        f"Status Bayar     : {booking['payment_status'].upper()}",
        "-" * 54,
        f"Nama Penumpang   : {booking['customer_name']}",
        f"ID Jadwal        : {booking['schedule_id']}",
        f"Armada           : {booking.get('vehicle_name', '-')}",
        f"Rute Perjalanan  : {route.get('origin', '-')} -> {route.get('destination', '-')}",
        f"Tanggal Berangkat: {dep_date}",
        f"Jam Berangkat    : {dep_time} WIB",
        f"Nomor Kursi      : {seats} ({booking['quantity']} tiket)",
        "-" * 54,
        f"Harga Satuan     : {format_rupiah(booking['ticket_price'])}",
        f"Subtotal         : {format_rupiah(booking['subtotal'])}",
        f"Kode Promo       : {promo}",
        f"Diskon           : -{format_rupiah(booking['discount_amount'])}",
        f"Total Dibayar    : {format_rupiah(booking['total_amount'])}",
        f"Metode Bayar     : {booking['payment_method']}",
        f"Waktu Pemesanan  : {booking['booked_at'].replace('T', ' ')}",
        "=" * 54,
        "Harap tunjukkan E-Ticket ini saat keberangkatan.".center(54),
        "=" * 54,
    ]
    return "\n".join(lines)


def print_ticket(booking):
    """Menampilkan E-Ticket langsung di layar terminal."""
    print()
    print(generate_ticket_text(booking))


def export_ticket(booking):
    """Mengekspor E-Ticket ke file .txt di folder output/tickets/."""
    os.makedirs(TICKETS_DIR, exist_ok=True)
    file_name = f"{booking['booking_code']}.txt"
    file_path = os.path.join(TICKETS_DIR, file_name)

    try:
        with open(file_path, "w", encoding="utf-8") as file:
            file.write(generate_ticket_text(booking) + "\n")
        return {"success": True, "message": f"E-Ticket berhasil disimpan ke:\n{file_path}", "data": file_path}
    except OSError as error:
        return {"success": False, "message": f"Gagal mengekspor E-Ticket: {error}", "data": None}
