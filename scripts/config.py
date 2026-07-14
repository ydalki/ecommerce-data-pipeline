"""
Proje genelinde kullanılan ayarlar.

Veritabanı bilgileri kod içine gömülmez; `.env` dosyasından okunur.
Local geliştirmede `.env` yoksa aşağıdaki varsayılan değerler kullanılır
(docker-compose.yml içindeki varsayılanlarla eşleşir).
"""

import os
from pathlib import Path

from dotenv import load_dotenv

# Proje kök dizini (bu dosyanın 2 üst klasörü)
BASE_DIR = Path(__file__).resolve().parent.parent

# .env dosyasını yükle (varsa)
load_dotenv(BASE_DIR / ".env")

# --- Veri yolları ---
RAW_DATA_PATH = BASE_DIR / "data" / "raw" / "data.csv"
PROCESSED_DATA_PATH = BASE_DIR / "data" / "processed" / "orders_clean.csv"
SQL_ANALYTICS_PATH = BASE_DIR / "sql" / "create_analytics_tables.sql"

# --- Veritabanı bağlantı bilgileri ---
DB_USER = os.getenv("DB_USER", "user")
DB_PASSWORD = os.getenv("DB_PASSWORD", "password")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "ecommerce")

ORDERS_TABLE_NAME = "orders"


def get_database_url() -> str:
    return f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
