#!/usr/bin/env python3
"""
PDF Tools Pro - Главный файл приложения
"""

import sys
import os
from pathlib import Path

# Добавляем текущую директорию в путь Python
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

from utils.logger import setup_logging
from ui.windows.mode_selector import ModeSelectorApp
import tkinter as tk
from tkinter import messagebox

def main():
    """Основная функция запуска приложения"""
    try:
        print(f"🚀 Запуск из: {current_dir}")

        # Настройка логирования
        setup_logging()

        # Создание и запуск приложения
        app = ModeSelectorApp()
        app.run()

    except Exception as e:
        error_msg = f"Критическая ошибка при запуске:\n{str(e)}"
        print(error_msg)

        # Показать сообщение об ошибке
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Ошибка запуска", error_msg)
        root.destroy()

        sys.exit(1)

if __name__ == "__main__":
    main()