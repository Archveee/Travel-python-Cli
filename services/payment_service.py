from utils.validators import validate_positive_integer


def calculate_subtotal(ticket_price, quantity):
    """Menghitung total harga sebelum diskon."""
    return int(ticket_price) * int(quantity)


def calculate_total(subtotal, discount):
    """Menghitung total akhir yang harus dibayar."""
    return max(0, int(subtotal) - int(discount))


def validate_payment(total_amount, method, paid_amount_str):
    """Memvalidasi metode dan nominal simulasi pembayaran."""
    valid_methods = ["Transfer Bank", "E-Wallet", "Tunai"]
    if method not in valid_methods:
        return {"success": False, "message": "Metode pembayaran tidak valid!", "data": None}

    valid_num, paid_amount = validate_positive_integer(paid_amount_str, "Nominal pembayaran")
    if not valid_num:
        return {"success": False, "message": paid_amount, "data": None}

    if method == "Tunai":
        if paid_amount < total_amount:
            return {
                "success": False,
                "message": "Nominal pembayaran tunai kurang dari total tagihan!",
                "data": None,
            }
        change = paid_amount - total_amount
    else:
        if paid_amount != total_amount:
            return {
                "success": False,
                "message": f"Untuk {method}, masukkan nominal tepat sebesar total tagihan!",
                "data": None,
            }
        change = 0

    return {
        "success": True,
        "message": "Pembayaran berhasil diverifikasi!",
        "data": {
            "payment_method": method,
            "paid_amount": paid_amount,
            "change": change,
        },
    }
