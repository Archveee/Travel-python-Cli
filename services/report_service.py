import csv
import os
from datetime import datetime
from config import OUTPUT_DIR, PAYMENT_PAID, STATUS_ACTIVE, STATUS_CANCELLED
from repositories.booking_repository import get_all_bookings_data
from repositories.route_repository import get_all_routes
from repositories.schedule_repository import get_all_schedules_data


def get_dashboard_summary():
    """Menghitung ringkasan metrik untuk Admin Dashboard."""
    routes = get_all_routes()
    schedules = get_all_schedules_data()
    bookings = get_all_bookings_data()

    active_routes = sum(1 for r in routes if r["status"] == STATUS_ACTIVE)
    active_schedules = sum(1 for s in schedules if s["status"] == STATUS_ACTIVE)

    valid_bookings = [
        b
        for b in bookings
        if b["booking_status"] == STATUS_ACTIVE and b["payment_status"] == PAYMENT_PAID
    ]
    cancelled_bookings = [b for b in bookings if b["booking_status"] == STATUS_CANCELLED]

    total_tickets = sum(b["quantity"] for b in valid_bookings)
    total_revenue = sum(b["total_amount"] for b in valid_bookings)

    return {
        "total_routes": active_routes,
        "total_schedules": active_schedules,
        "total_transactions": len(bookings),
        "valid_transactions": len(valid_bookings),
        "cancelled_transactions": len(cancelled_bookings),
        "total_tickets_sold": total_tickets,
        "total_revenue": total_revenue,
    }


def calculate_revenue_by_period(start_date=None, end_date=None):
    """Menghitung rincian transaksi lunas & aktif dalam rentang tanggal (YYYY-MM-DD)."""
    bookings = get_all_bookings_data()
    matched = []

    for b in bookings:
        if b["booking_status"] != STATUS_ACTIVE or b["payment_status"] != PAYMENT_PAID:
            continue

        booked_date = b["booked_at"][:10]
        if start_date and booked_date < start_date:
            continue
        if end_date and booked_date > end_date:
            continue
        matched.append(b)

    total_revenue = sum(b["total_amount"] for b in matched)
    total_tickets = sum(b["quantity"] for b in matched)
    return {
        "bookings": matched,
        "total_transactions": len(matched),
        "total_tickets": total_tickets,
        "total_revenue": total_revenue,
    }


def get_popular_routes():
    """Mengurutkan rute berdasarkan jumlah tiket terjual terbanyak."""
    bookings = get_all_bookings_data()
    route_stats = {}

    for b in bookings:
        if b["booking_status"] != STATUS_ACTIVE or b["payment_status"] != PAYMENT_PAID:
            continue

        snap = b.get("route_snapshot", {})
        route_label = f"{snap.get('origin', '-')} -> {snap.get('destination', '-')}"

        if route_label not in route_stats:
            route_stats[route_label] = {"route": route_label, "tickets": 0, "revenue": 0}

        route_stats[route_label]["tickets"] += b["quantity"]
        route_stats[route_label]["revenue"] += b["total_amount"]

    sorted_routes = sorted(route_stats.values(), key=lambda x: x["tickets"], reverse=True)
    return sorted_routes


def export_report_csv(bookings, filename=None):
    """Mengekspor daftar transaksi ke file CSV di folder output/."""
    if not filename:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"laporan_transaksi_{timestamp}.csv"

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    file_path = os.path.join(OUTPUT_DIR, filename)

    try:
        with open(file_path, mode="w", newline="", encoding="utf-8") as csv_file:
            writer = csv.writer(csv_file)
            writer.writerow(
                [
                    "Kode Booking",
                    "Tanggal Transaksi",
                    "Nama Pelanggan",
                    "Rute",
                    "Jadwal Berangkat",
                    "Kursi",
                    "Jumlah Tiket",
                    "Subtotal",
                    "Diskon",
                    "Total Bayar",
                    "Metode Bayar",
                    "Status Booking",
                ]
            )
            for b in bookings:
                snap = b.get("route_snapshot", {})
                route_str = f"{snap.get('origin', '')} - {snap.get('destination', '')}"
                writer.writerow(
                    [
                        b["booking_code"],
                        b["booked_at"].replace("T", " "),
                        b["customer_name"],
                        route_str,
                        b["departure_snapshot"].replace("T", " "),
                        ", ".join(b.get("seat_numbers", [])),
                        b["quantity"],
                        b["subtotal"],
                        b["discount_amount"],
                        b["total_amount"],
                        b["payment_method"],
                        b["booking_status"],
                    ]
                )
        return {"success": True, "message": f"Laporan berhasil diekspor ke:\n{file_path}", "data": file_path}
    except OSError as error:
        return {"success": False, "message": f"Gagal mengekspor CSV: {error}", "data": None}