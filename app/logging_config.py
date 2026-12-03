"""Configuracion de sistema de logs"""

import logging
from pathlib import Path

LOG_PATH = Path(__file__).resolve().parent.parent / "logs.txt"

def configure_logging() -> logging.Logger:
    """Configura los registros en el fichero logs.txt y consola"""

    logger = logging.getLogger("catalogo_api")
    logger.setLevel(logging.INFO)
    logger.propagate = False

    if not logger.handlers:
        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )

        file_handler = logging.FileHandler(LOG_PATH, encoding="utf-8")
        file_handler.setFormatter(formatter)

        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)

        logger.addHandler(file_handler)
        logger.addHandler(console_handler)

    return logger

logger = configure_logging()