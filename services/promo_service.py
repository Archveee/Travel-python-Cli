from datetime import datetime
from config import DATE_FORMAT
from repositories.promo_repository import find_promo_by_code, get_all_promos


def get_active_promos():
    """Mengambil daftar promo yang masih aktif dan belum kedaluwarsa."""
    today = datetime.now().strftime(DATE_FORMAT)
    promos = get_all_promos()
    return [p for p in promos if p.get("is_active") and p.get("valid_until", "9999-12-31") >= today]


def calculate_promo_discount(subtotal, promo):
    """Menghitung nominal diskon berdasarkan tipe promo."""
    if not promo:
        return 0

    if promo["discount_type"] == "percentage":
        discount = int(subtotal * (promo["discount_value"] / 100))
        max_disc = promo.get("max_discount")
        if max_disc is not None and discount > max_disc:
            discount = int(max_disc)
    else:
        discount = int(promo["discount_value"])

    return min(discount, subtotal)


def validate_promo(promo_code, subtotal):
    """Memvalidasi kode promo dan menghitung potongan harga."""
    if not promo_code or not promo_code.strip():
        return True, "Tanpa kode promo.", 0, None

    promo = find_promo_by_code(promo_code)
    if not promo:
        return False, "Kode promo tidak ditemukan!", 0, None

    if not promo.get("is_active"):
        return False, "Kode promo sudah tidak aktif!", 0, None

    today = datetime.now().strftime(DATE_FORMAT)
    if promo.get("valid_until") and today > promo["valid_until"]:
        return False, f"Kode promo sudah kedaluwarsa (berlaku s/d {promo['valid_until']})!", 0, None

    min_purchase = promo.get("minimum_purchase", 0)
    if subtotal < min_purchase:
        return (
            False,
            f"Minimal pembelian untuk promo {promo['promo_code']} adalah Rp{min_purchase:,}!".replace(",", "."),
            0,
            None,
        )

    discount = calculate_promo_discount(subtotal, promo)
    return (
        True,
        f"Promo {promo['promo_code']} berhasil diterapkan ({promo['description']})!",
        discount,
        promo["promo_code"],
    )
