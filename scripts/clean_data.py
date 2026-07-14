import logging
import sys

import pandas as pd

from config import PROCESSED_DATA_PATH, RAW_DATA_PATH

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

COLUMN_RENAME_MAP = {
    "InvoiceNo": "invoice_no",
    "StockCode": "stock_code",
    "Description": "description",
    "Quantity": "quantity",
    "InvoiceDate": "invoice_date",
    "UnitPrice": "unit_price",
    "CustomerID": "customer_id",
    "Country": "country",
    "TotalAmount": "total_amount",
}


def transform(df: pd.DataFrame) -> pd.DataFrame:
    """Ham veriyi alir, temiz ve SQL'e yuklenmeye hazir bir DataFrame doner.

    Ayri bir fonksiyon olarak tutuluyor ki dosya okuma/yazma olmadan
    unit test ile dogrulanabilsin.
    """
    df_clean = df.copy()

    # CustomerID veya Description eksik olan satirlarin analitik degeri yok
    df_clean = df_clean[df_clean["CustomerID"].notnull()]
    df_clean = df_clean[df_clean["Description"].notnull()]

    df_clean["CustomerID"] = df_clean["CustomerID"].astype(int)
    df_clean["InvoiceDate"] = pd.to_datetime(df_clean["InvoiceDate"], errors="coerce")
    df_clean = df_clean[df_clean["InvoiceDate"].notnull()]

    for col in ["InvoiceNo", "StockCode", "Description", "Country"]:
        df_clean[col] = df_clean[col].astype(str)

    # Iade/iptal edilen siparisler (negatif quantity) ve hatali fiyatlar
    # analiz tablolarini bozdugu icin cikariliyor
    df_clean = df_clean[df_clean["Quantity"] > 0]
    df_clean = df_clean[df_clean["UnitPrice"] > 0]

    df_clean["TotalAmount"] = df_clean["Quantity"] * df_clean["UnitPrice"]

    df_clean = df_clean.rename(columns=COLUMN_RENAME_MAP)

    return df_clean.reset_index(drop=True)


def clean_data() -> None:
    if not RAW_DATA_PATH.exists():
        logger.error(
            "Ham veri bulunamadi: %s\n"
            "Kaggle'dan 'Online Retail' veri setini indirip bu yola koymaniz gerekiyor "
            "(bkz. README.md).",
            RAW_DATA_PATH,
        )
        sys.exit(1)

    logger.info("Ham veri okunuyor: %s", RAW_DATA_PATH)
    df = pd.read_csv(RAW_DATA_PATH, encoding="ISO-8859-1")
    logger.info("Ham veri boyutu: %s", df.shape)

    required_columns = {
        "InvoiceNo", "StockCode", "Description", "Quantity",
        "InvoiceDate", "UnitPrice", "CustomerID", "Country",
    }
    missing = required_columns - set(df.columns)
    if missing:
        logger.error("Beklenen kolonlar eksik: %s", missing)
        sys.exit(1)

    df_clean = transform(df)

    PROCESSED_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    df_clean.to_csv(PROCESSED_DATA_PATH, index=False)

    logger.info("Temiz veri boyutu: %s", df_clean.shape)
    logger.info(
        "Cikarilan satir sayisi: %d (%.1f%%)",
        len(df) - len(df_clean),
        100 * (len(df) - len(df_clean)) / len(df),
    )
    logger.info("Temiz veri kaydedildi: %s", PROCESSED_DATA_PATH)


if __name__ == "__main__":
    clean_data()
