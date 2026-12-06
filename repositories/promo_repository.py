from config import PROMOS_FILE
from utils.storage import load_json

DEFAULT_PROMOS_DATA = {"promos": []}


def get_all_promos():
    """Mengambil seluruh data kode promo dari JSON."""
    data = load_json(PROMOS_FILE, DEFAULT_PROMOS_DATA)
    return data.get("promos", [])


def find_promo_by_code(promo_code):
    """Mencari data promo berdasarkan kode promo (case-insensitive)."""
    promos = get_all_promos()
    for promo in promos:
        if promo["promo_code"].upper() == promo_code.strip().upper():
            return promo
    return None
