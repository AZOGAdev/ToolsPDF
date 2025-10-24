import os
import sys
import subprocess
import shutil
from pathlib import Path


def build_exe():
    """Сборка приложения в EXE"""

    # Пути
    project_dir = Path(__file__).parent
    build_dir = project_dir / "build"
    dist_dir = project_dir / "dist"

    print("🚀 Начинаем сборку PDF Tools Pro...")

    # Очистка предыдущих сборок
    if build_dir.exists():
        shutil.rmtree(build_dir)
        print("✅ Очищена папка build")

    if dist_dir.exists():
        shutil.rmtree(dist_dir)
        print("✅ Очищена папка dist")

    # Команда для PyInstaller
    cmd = [
        "pyinstaller",
        "--name=PDF_Tools_Pro",
        "--onefile",
        "--windowed",
        "--icon=NONE",  # Можно добавить иконку later
        "--add-data=config;config",
        "--add-data=core;core",
        "--add-data=ui;ui",
        "--add-data=utils;utils",
        "--hidden-import=tkinter",
        "--hidden-import=customtkinter",
        "--hidden-import=PIL",
        "--hidden-import=PIL._tkinter_finder",
        "--hidden-import=PyPDF2",
        "--collect-all=customtkinter",
        "--noconfirm",
        "main.py"
    ]

    try:
        print("📦 Запуск PyInstaller...")
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("✅ Сборка завершена успешно!")

        # Проверяем результат
        exe_path = dist_dir / "PDF_Tools_Pro.exe"
        if exe_path.exists():
            print(f"🎉 EXE файл создан: {exe_path}")
            print(f"📏 Размер файла: {exe_path.stat().st_size / (1024 * 1024):.2f} MB")
        else:
            print("❌ EXE файл не найден!")

    except subprocess.CalledProcessError as e:
        print(f"❌ Ошибка сборки: {e}")
        print(f"Stderr: {e.stderr}")
    except Exception as e:
        print(f"❌ Неожиданная ошибка: {e}")


if __name__ == "__main__":
    build_exe()