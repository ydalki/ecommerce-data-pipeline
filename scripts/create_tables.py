import logging
import sys

from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError

from config import SQL_ANALYTICS_PATH, get_database_url

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def create_tables() -> None:
    if not SQL_ANALYTICS_PATH.exists():
        logger.error("SQL dosyasi bulunamadi: %s", SQL_ANALYTICS_PATH)
        sys.exit(1)

    logger.info("SQL dosyasi okunuyor: %s", SQL_ANALYTICS_PATH)
    sql_query = SQL_ANALYTICS_PATH.read_text()

    try:
        engine = create_engine(get_database_url())
        logger.info("Analiz tablolari olusturuluyor...")
        with engine.begin() as connection:
            connection.exec_driver_sql(sql_query)
    except SQLAlchemyError:
        logger.exception(
            "Analiz tablolari olusturulurken hata olustu. "
            "'orders' tablosunun onceden yuklenmis oldugundan emin olun."
        )
        sys.exit(1)

    logger.info("Analiz tablolari basariyla olusturuldu.")


if __name__ == "__main__":
    create_tables()
