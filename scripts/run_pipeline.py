import logging
import subprocess
import sys
import time

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

PIPELINE_STEPS = [
    "scripts/clean_data.py",
    "scripts/load_to_postgres.py",
    "scripts/create_tables.py",
]


def run_step(script_path: str) -> None:
    logger.info("Calistiriliyor: %s", script_path)
    start = time.monotonic()

    result = subprocess.run([sys.executable, script_path])

    elapsed = time.monotonic() - start
    if result.returncode != 0:
        logger.error("Adim basarisiz oldu: %s (%.1fs)", script_path, elapsed)
        sys.exit(result.returncode)

    logger.info("Tamamlandi: %s (%.1fs)", script_path, elapsed)


def run_pipeline() -> None:
    logger.info("E-commerce data pipeline basliyor...")
    pipeline_start = time.monotonic()

    for step in PIPELINE_STEPS:
        run_step(step)

    logger.info(
        "Pipeline basariyla tamamlandi. Toplam sure: %.1fs",
        time.monotonic() - pipeline_start,
    )


if __name__ == "__main__":
    run_pipeline()
