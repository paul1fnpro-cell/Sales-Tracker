import logging
import os

LOG_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "app.log"))


def get_logger(name):
    """Возвращает логгер, который пишет сообщения в файл app.log"""
    logger = logging.getLogger(name)

    if not logger.handlers:
        logger.setLevel(logging.INFO)
        handler = logging.FileHandler(LOG_PATH, encoding="utf-8")
        handler.setFormatter(logging.Formatter(
            "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
        ))
        logger.addHandler(handler)

    return logger