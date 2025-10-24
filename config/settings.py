from dataclasses import dataclass
from pathlib import Path
from typing import Tuple


@dataclass
class AppConfig:
    """Конфигурация приложения"""
    APP_NAME: str = "PDF Tools Pro"
    VERSION: str = "2.0.0"

    # Окно
    WINDOW_WIDTH: int = 1000
    WINDOW_HEIGHT: int = 700
    MIN_WIDTH: int = 800
    MIN_HEIGHT: int = 600

    # Шрифты
    FONT_FAMILY: str = "Arial"
    TITLE_SIZE: int = 36
    SUBTITLE_SIZE: int = 20
    BODY_SIZE: int = 14

    # Цвета
    PRIMARY_COLOR: str = "#2E86AB"
    SUCCESS_COLOR: str = "#4CAF50"
    ERROR_COLOR: str = "#D35B58"
    WARNING_COLOR: str = "#FF9800"

    # Файлы
    SETTINGS_FILE: str = "app_settings.json"
    SUPPORTED_FORMATS: Tuple[str, ...] = ('.pdf',)
    MAX_WORKERS: int = 4

    @property
    def log_directory(self) -> Path:
        log_dir = Path("logs")
        log_dir.mkdir(exist_ok=True)
        return log_dir


# Глобальный экземпляр конфигурации
config = AppConfig()