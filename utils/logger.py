import logging
import sys
from pathlib import Path
from config.settings import config


def setup_logging():
    """Настройка системы логирования"""

    # Форматтер
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    # Обработчики
    handlers = []

    # Файловый обработчик
    file_handler = logging.FileHandler(
        "app.log",
        encoding='utf-8'
    )
    file_handler.setFormatter(formatter)
    handlers.append(file_handler)

    # Консольный обработчик
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    handlers.append(console_handler)

    # Настройка корневого логгера
    logging.basicConfig(
        level=logging.INFO,
        handlers=handlers
    )


class LogMixin:
    """Миксин для добавления логирования в классы"""

    def __init__(self):
        self._logger = logging.getLogger(self.__class__.__name__)

    def log_info(self, message: str):
        self._logger.info(message)

    def log_error(self, message: str):
        self._logger.error(message)

    def log_warning(self, message: str):
        self._logger.warning(message)

    def log_debug(self, message: str):
        self._logger.debug(message)