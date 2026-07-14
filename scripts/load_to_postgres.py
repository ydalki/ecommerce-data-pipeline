import logging
import sys

import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError

from config import ORDERS_TABLE_NAME, PROCESSED_DATA_PATH, get_database_url

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def load_to_postgres() -> None:
    if not PROCESSED_DATA_PATH.exists():
        logger.error(
            "Temiz veri bulunamadi: %s. Once 'python scripts/clean_data.py' calistirin.",
            PROCESSED_DATA_PATH,
        )
        sys.exit(1)

    logger.info("Temiz CSV okunuyor: %s", PROCESSED_DATA_PATH)
    df = pd.read_csv(PROCESSED_DATA_PATH)
    logger.info("Yuklenecek veri boyutu: %s", df.shape)

    try:
        engine = create_engine(get_database_url())
        logger.info("PostgreSQL'e yukleniyor (tablo: %s)...", ORDERS_TABLE_NAME)
        df.to_sql(ORDERS_TABLE_NAME, engine, if_exists="replace", index=False)
    except SQLAlchemyError:
        logger.exception(
            "Veritabanina yuklerken hata olustu. "
            "PostgreSQL container'inin ayakta oldugundan emin olun: docker compose up -d"
        )
        sys.exit(1)

    logger.info("Veri PostgreSQL'e yuklendi. Tablo adi: %s", ORDERS_TABLE_NAME)


if __name__ == "__main__":
    load_to_postgres()
