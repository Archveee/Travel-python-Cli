import os

# Base Directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
TICKETS_DIR = os.path.join(OUTPUT_DIR, "tickets")

# File Paths JSON
USERS_FILE = os.path.join(DATA_DIR, "users.json")
ROUTES_FILE = os.path.join(DATA_DIR, "routes.json")
SCHEDULES_FILE = os.path.join(DATA_DIR, "schedules.json")
BOOKINGS_FILE = os.path.join(DATA_DIR, "bookings.json")
PROMOS_FILE = os.path.join(DATA_DIR, "promos.json")

# Konstanta Role
ROLE_ADMIN = "admin"
ROLE_CUSTOMER = "customer"

# Konstanta Status
STATUS_ACTIVE = "Aktif"
STATUS_INACTIVE = "Nonaktif"
STATUS_CANCELLED = "Dibatalkan"
PAYMENT_PAID = "Lunas"
PAYMENT_CANCELLED = "Dibatalkan"

# Format Tanggal & Waktu
DATETIME_FORMAT = "%Y-%m-%dT%H:%M:%S"
DATE_FORMAT = "%Y-%m-%d"
TIME_FORMAT = "%H:%M"
