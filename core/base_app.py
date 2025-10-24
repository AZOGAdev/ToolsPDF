import json
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Dict, Any, Optional
import customtkinter as ctk
import tkinter as tk
from config.settings import config
from utils.logger import LogMixin


class BaseApp(LogMixin):
    """Базовый класс для всех приложений"""

    def __init__(self, mode_selector=None):
        super().__init__()
        self.mode_selector = mode_selector
        self.settings_file = config.SETTINGS_FILE
        self.is_processing = False
        self._is_closing = False  # Флаг закрытия приложения

    def setup_ui(self):
        """Настройка пользовательского интерфейса - можно переопределить"""
        pass

    def process_files(self):
        """Основной метод обработки файлов - можно переопределить"""
        pass

    def center_window(self, window):
        """Центрирование окна на экране"""
        window.update_idletasks()
        width = window.winfo_width()
        height = window.winfo_height()
        x = (window.winfo_screenwidth() // 2) - (width // 2)
        y = (window.winfo_screenheight() // 2) - (height // 2)
        window.geometry(f'{width}x{height}+{x}+{y}')

    def safe_ui_update(self, func, *args, **kwargs):
        """Безопасное обновление UI (проверяет, что окно еще существует)"""
        if hasattr(self, 'root') and self.root.winfo_exists() and not self._is_closing:
            try:
                func(*args, **kwargs)
            except (tk.TclError, Exception) as e:
                self.log_debug(f"UI update failed (window closed): {e}")

    def stop_processing(self):
        """Остановка всех процессов"""
        self.is_processing = False
        self._is_closing = True

    def load_settings(self) -> Dict[str, Any]:
        """Загрузка настроек из файла"""
        try:
            if Path(self.settings_file).exists():
                with open(self.settings_file, 'r', encoding='utf-8') as f:
                    settings = json.load(f)
                    self.log_info("Настройки загружены")
                    return settings
        except Exception as e:
            self.log_error(f"Ошибка загрузки настроек: {e}")
        return {}

    def save_settings(self, settings: Dict[str, Any]):
        """Сохранение настроек в файл"""
        try:
            with open(self.settings_file, 'w', encoding='utf-8') as f:
                json.dump(settings, f, ensure_ascii=False, indent=2)
            self.log_info("Настройки сохранены")
        except Exception as e:
            self.log_error(f"Ошибка сохранения настроек: {e}")