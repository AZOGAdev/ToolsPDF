import threading
from pathlib import Path
from typing import List
import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox

from core.base_app import BaseApp
from core.pdf_processor import PDFProcessor
from core.file_utils import FileProcessor
from ui.components import FolderSelector, LogWidget, ProgressWidget
from config.settings import config


class TitleReplacerApp(BaseApp):
    """Приложение для замены титульных листов в PDF"""

    def __init__(self, mode_selector):
        super().__init__(mode_selector)
        self.root = ctk.CTkToplevel()
        self.setup_window()

        # Инициализация процессоров
        self.pdf_processor = PDFProcessor()
        self.file_processor = FileProcessor()

        # Переменные для путей
        self.titles_folder = tk.StringVar()
        self.reports_folder = tk.StringVar()
        self.output_folder = tk.StringVar()

        self.setup_ui()
        self.load_settings()

    def setup_window(self):
        """Настройка окна"""
        self.root.title("PDF Tools - Замена титульных листов")
        self.root.geometry("1000x700")
        self.root.resizable(True, True)
        self.center_window(self.root)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def setup_ui(self):
        """Настройка пользовательского интерфейса"""
        main_frame = ctk.CTkFrame(self.root)
        main_frame.pack(fill="both", expand=True, padx=25, pady=25)

        # Шапка с кнопкой назад
        header_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 25))

        back_btn = ctk.CTkButton(
            header_frame,
            text="← Назад",
            command=self.on_close,
            width=100,
            height=35,
            font=ctk.CTkFont(family=config.FONT_FAMILY, size=14)
        )
        back_btn.pack(side="left")

        title_label = ctk.CTkLabel(
            header_frame,
            text="Замена титульных листов в PDF",
            font=ctk.CTkFont(
                family=config.FONT_FAMILY,
                size=24,
                weight="bold"
            )
        )
        title_label.pack(side="left", padx=(20, 0))

        # Фрейм выбора папок
        folders_frame = ctk.CTkFrame(main_frame)
        folders_frame.pack(fill="x", pady=(0, 25))

        # Селекторы папок
        self.titles_selector = FolderSelector(
            folders_frame,
            "📁 Папка с титульными листами:",
            self.titles_folder,
            self.browse_folder
        )
        self.titles_selector.pack(fill="x", pady=8, padx=15)

        self.reports_selector = FolderSelector(
            folders_frame,
            "📁 Папка с исходными PDF:",
            self.reports_folder,
            self.browse_folder
        )
        self.reports_selector.pack(fill="x", pady=8, padx=15)

        self.output_selector = FolderSelector(
            folders_frame,
            "📁 Папка для сохранения результатов:",
            self.output_folder,
            self.browse_folder
        )
        self.output_selector.pack(fill="x", pady=8, padx=15)

        # Фрейм кнопок
        buttons_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        buttons_frame.pack(fill="x", pady=(0, 20))

        self.process_btn = ctk.CTkButton(
            buttons_frame,
            text="Начать обработку",
            command=self.start_processing,
            font=ctk.CTkFont(
                family=config.FONT_FAMILY,
                size=16,
                weight="bold"
            ),
            height=45,
            width=200,
            fg_color=config.PRIMARY_COLOR
        )
        self.process_btn.pack(side="left", padx=(0, 15))

        self.clear_btn = ctk.CTkButton(
            buttons_frame,
            text="Очистить все",
            command=self.clear_all,
            font=ctk.CTkFont(family=config.FONT_FAMILY, size=16),
            fg_color=config.ERROR_COLOR,
            hover_color="#C04B48",
            height=45,
            width=150
        )
        self.clear_btn.pack(side="left")

        # Виджет прогресса
        self.progress_widget = ProgressWidget(main_frame)
        self.progress_widget.pack(fill="x", pady=(0, 15))

        # Виджет лога
        self.log_widget = LogWidget(main_frame, height=250)
        self.log_widget.pack(fill="both", expand=True)

        self.log_widget.log("Программа готова к работе. Выберите папки и нажмите 'Начать обработку'.")

    def browse_folder(self, variable: tk.StringVar):
        """Открытие диалога выбора папки"""
        folder = filedialog.askdirectory()
        if folder:
            variable.set(folder)
            self.save_settings()

    def load_settings(self):
        """Загрузка настроек"""
        settings = super().load_settings()
        self.titles_folder.set(settings.get('titles_folder', ''))
        self.reports_folder.set(settings.get('reports_folder', ''))
        self.output_folder.set(settings.get('output_folder', ''))

    def save_settings(self):
        """Сохранение настроек"""
        settings = {
            'titles_folder': self.titles_folder.get(),
            'reports_folder': self.reports_folder.get(),
            'output_folder': self.output_folder.get(),
            'mode': 'title_replacer'
        }
        super().save_settings(settings)

    def validate_inputs(self) -> bool:
        """Проверка корректности введенных данных"""
        paths_to_check = [
            (self.titles_folder.get(), "Папка с титульными листами"),
            (self.reports_folder.get(), "Папка с исходными PDF"),
            (self.output_folder.get(), "Папка для сохранения результатов")
        ]

        for path, name in paths_to_check:
            if not path:
                messagebox.showerror("Ошибка", f"{name} не выбрана")
                return False

            if not Path(path).exists() and name != "Папка для сохранения результатов":
                messagebox.showerror("Ошибка", f"{name} не существует")
                return False

        return True

    def clear_all(self):
        """Очистка всех полей"""
        self.titles_folder.set("")
        self.reports_folder.set("")
        self.output_folder.set("")
        self.log_widget.clear()
        self.progress_widget.reset()
        self.log_widget.log("Все поля очищены. Программа готова к новой работе.")

    def start_processing(self):
        """Запуск обработки файлов"""
        if self.is_processing:
            return

        if not self.validate_inputs():
            return

        self.is_processing = True
        self.process_btn.configure(state="disabled")
        self.clear_btn.configure(state="disabled")
        self.progress_widget.reset()

        # Запуск в отдельном потоке
        thread = threading.Thread(target=self.process_files)
        thread.daemon = True
        thread.start()

    def process_files(self):
        """Основной процесс обработки файлов"""
        try:
            folder_titles = Path(self.titles_folder.get())
            folder_reports = Path(self.reports_folder.get())
            folder_output = Path(self.output_folder.get())

            # Создание выходной директории
            folder_output.mkdir(parents=True, exist_ok=True)

            # Поиск PDF файлов
            pdf_files = self.file_processor.find_pdf_files(folder_titles, recursive=False)
            total_files = len(pdf_files)

            if total_files == 0:
                self.log_widget.log("❌ В папке с титульными листами не найдено PDF файлов")
                return

            self.log_widget.log(f"📁 Найдено файлов для обработки: {total_files}")

            processed = 0
            errors = 0

            for i, title_file in enumerate(pdf_files):
                if not self.is_processing:
                    break

                try:
                    filename = title_file.name
                    self.progress_widget.update_progress(
                        (i + 1) / total_files,
                        f"Обработка: {filename}"
                    )

                    self.log_widget.log(f"🔹 Обрабатывается: {filename}")

                    # Пути к файлам
                    report_path = folder_reports / filename

                    if not report_path.exists():
                        self.log_widget.log(f"❌ Отчет не найден: {filename}")
                        errors += 1
                        continue

                    output_path = folder_output / filename

                    # Замена титульной страницы
                    if self.pdf_processor.replace_first_page(title_file, report_path, output_path):
                        self.log_widget.log(f"✅ Успешно обработан: {filename}")
                        processed += 1
                    else:
                        self.log_widget.log(f"❌ Ошибка обработки: {filename}")
                        errors += 1

                except Exception as e:
                    self.log_widget.log(f"❌ Ошибка при обработке {filename}: {str(e)}")
                    errors += 1

            # Финальный отчет
            self.progress_widget.update_progress(1.0, "Обработка завершена")
            self.log_widget.log("=" * 50)
            self.log_widget.log(f"🎉 ОБРАБОТКА ЗАВЕРШЕНА!")
            self.log_widget.log(f"✅ Успешно обработано: {processed} файлов")
            self.log_widget.log(f"❌ Ошибок: {errors}")
            self.log_widget.log(f"📁 Результаты сохранены в: {folder_output}")

        except Exception as e:
            error_msg = f"💥 Критическая ошибка: {str(e)}"
            self.log_widget.log(error_msg)
            messagebox.showerror("Ошибка", f"Произошла критическая ошибка:\n{str(e)}")

        finally:
            self.is_processing = False
            self.process_btn.configure(state="normal")
            self.clear_btn.configure(state="normal")
            self.save_settings()

    def on_close(self):
        """Обработчик закрытия окна - возврат в главное меню"""
        self.is_processing = False
        self.root.destroy()
        # Убираем из списка открытых окон
        if self in self.mode_selector.open_windows:
            self.mode_selector.open_windows.remove(self)
        self.mode_selector.show_selector()

    def run(self):
        """Запуск приложения"""
        self.root.mainloop()