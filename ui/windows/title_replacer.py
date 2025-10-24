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
        self.single_title_file = tk.StringVar()  # Для одного файла
        self.reports_folder = tk.StringVar()
        self.output_folder = tk.StringVar()

        # Режим работы (True - один титул для всех, False - индивидуальные титулы)
        self.single_title_mode = tk.BooleanVar(value=True)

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
        header_frame.pack(fill="x", pady=(0, 20))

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

        # Фрейм выбора режима
        mode_frame = ctk.CTkFrame(main_frame)
        mode_frame.pack(fill="x", pady=(0, 15))

        mode_label = ctk.CTkLabel(
            mode_frame,
            text="Режим работы:",
            font=ctk.CTkFont(family=config.FONT_FAMILY, size=14, weight="bold")
        )
        mode_label.pack(anchor="w", padx=15, pady=(10, 5))

        # Сегментированная кнопка вместо радиокнопок
        self.mode_segmented = ctk.CTkSegmentedButton(
            mode_frame,
            values=["Один титул для всех", "Индивидуальные титулы"],
            command=self.on_mode_segmented_change,
            font=ctk.CTkFont(family=config.FONT_FAMILY, size=13),
            height=35,
            fg_color=config.PRIMARY_COLOR,
            selected_color=config.SUCCESS_COLOR,
            selected_hover_color=config.SUCCESS_COLOR
        )
        self.mode_segmented.pack(fill="x", padx=15, pady=(0, 10))
        self.mode_segmented.set("Один титул для всех")

        # Фрейм выбора папок
        self.folders_frame = ctk.CTkFrame(main_frame)
        self.folders_frame.pack(fill="x", pady=(0, 20))

        # Селекторы папок
        self.setup_folder_selectors()

        # Фрейм кнопок
        buttons_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        buttons_frame.pack(fill="x", pady=(0, 15))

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
        self.log_widget = LogWidget(main_frame, height=200)
        self.log_widget.pack(fill="both", expand=True)

        self.log_widget.log("Программа готова к работе. Выберите режим и папки, затем нажмите 'Начать обработку'.")

    def setup_folder_selectors(self):
        """Настройка селекторов папок в зависимости от режима"""
        # Очищаем фрейм
        for widget in self.folders_frame.winfo_children():
            widget.destroy()

        if self.single_title_mode.get():
            # Режим 1: Один титул для всех
            self.single_title_selector = FolderSelector(
                self.folders_frame,
                "📄 Выберите один титульный лист (PDF):",
                self.single_title_file,
                self.browse_single_file
            )
            self.single_title_selector.pack(fill="x", pady=8, padx=15)

        else:
            # Режим 2: Индивидуальные титулы
            self.titles_selector = FolderSelector(
                self.folders_frame,
                "📁 Папка с титульными листами:",
                self.titles_folder,
                self.browse_folder
            )
            self.titles_selector.pack(fill="x", pady=8, padx=15)

        # Общие селекторы
        self.reports_selector = FolderSelector(
            self.folders_frame,
            "📁 Папка с исходными PDF:",
            self.reports_folder,
            self.browse_folder
        )
        self.reports_selector.pack(fill="x", pady=8, padx=15)

        self.output_selector = FolderSelector(
            self.folders_frame,
            "📁 Папка для сохранения результатов:",
            self.output_folder,
            self.browse_folder
        )
        self.output_selector.pack(fill="x", pady=8, padx=15)

    def on_mode_segmented_change(self, value):
        """Обработчик изменения сегментированной кнопки"""
        self.single_title_mode.set(value == "Один титул для всех")
        self.setup_folder_selectors()
        self.safe_ui_update(self.log_widget.log, f"🔁 Режим изменен на: {value}")

    def browse_folder(self, variable: tk.StringVar):
        """Открытие диалога выбора папки"""
        folder = filedialog.askdirectory()
        if folder:
            variable.set(folder)
            self.save_settings()

    def browse_single_file(self, variable: tk.StringVar):
        """Открытие диалога выбора одного файла"""
        file = filedialog.askopenfilename(
            title="Выберите титульный лист",
            filetypes=[("PDF files", "*.pdf")]
        )
        if file:
            variable.set(file)
            self.save_settings()

    def load_settings(self):
        """Загрузка настроек"""
        settings = super().load_settings()
        self.titles_folder.set(settings.get('titles_folder', ''))
        self.single_title_file.set(settings.get('single_title_file', ''))
        self.reports_folder.set(settings.get('reports_folder', ''))
        self.output_folder.set(settings.get('output_folder', ''))
        self.single_title_mode.set(settings.get('single_title_mode', True))

        # Устанавливаем сегментированную кнопку в соответствии с настройками
        if hasattr(self, 'mode_segmented'):
            self.mode_segmented.set("Один титул для всех" if self.single_title_mode.get() else "Индивидуальные титулы")

    def save_settings(self):
        """Сохранение настроек"""
        settings = {
            'titles_folder': self.titles_folder.get(),
            'single_title_file': self.single_title_file.get(),
            'reports_folder': self.reports_folder.get(),
            'output_folder': self.output_folder.get(),
            'single_title_mode': self.single_title_mode.get(),
            'mode': 'title_replacer'
        }
        super().save_settings(settings)

    def validate_inputs(self) -> bool:
        """Проверка корректности введенных данных"""
        if self.single_title_mode.get():
            # Режим 1: проверяем один файл
            if not self.single_title_file.get():
                self.safe_ui_update(messagebox.showerror, "Ошибка", "Не выбран титульный лист")
                return False
            if not Path(self.single_title_file.get()).exists():
                self.safe_ui_update(messagebox.showerror, "Ошибка", "Выбранный титульный лист не существует")
                return False
        else:
            # Режим 2: проверяем папку с титулами
            if not self.titles_folder.get():
                self.safe_ui_update(messagebox.showerror, "Ошибка", "Не выбрана папка с титульными листами")
                return False
            if not Path(self.titles_folder.get()).exists():
                self.safe_ui_update(messagebox.showerror, "Ошибка", "Папка с титульными листами не существует")
                return False

        # Общие проверки
        if not self.reports_folder.get():
            self.safe_ui_update(messagebox.showerror, "Ошибка", "Не выбрана папка с исходными PDF")
            return False
        if not Path(self.reports_folder.get()).exists():
            self.safe_ui_update(messagebox.showerror, "Ошибка", "Папка с исходными PDF не существует")
            return False

        if not self.output_folder.get():
            self.safe_ui_update(messagebox.showerror, "Ошибка", "Не выбрана папка для сохранения результатов")
            return False

        return True

    def clear_all(self):
        """Очистка всех полей"""
        self.titles_folder.set("")
        self.single_title_file.set("")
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
            folder_reports = Path(self.reports_folder.get())
            folder_output = Path(self.output_folder.get())

            # Создание выходной директории
            folder_output.mkdir(parents=True, exist_ok=True)

            # Поиск PDF файлов в папке с отчетами
            report_files = list(folder_reports.glob("*.pdf"))
            total_files = len(report_files)

            if total_files == 0:
                self.safe_ui_update(self.log_widget.log, "❌ В папке с отчетами не найдено PDF файлов")
                return

            self.safe_ui_update(self.log_widget.log, f"📁 Найдено отчетов для обработки: {total_files}")

            processed = 0
            errors = 0

            if self.single_title_mode.get():
                # Режим 1: Один титул для всех
                single_title_path = Path(self.single_title_file.get())
                self.safe_ui_update(self.log_widget.log,
                                    f"🎯 Используется один титульный лист: {single_title_path.name}")

                for i, report_file in enumerate(report_files):
                    if not self.is_processing or self._is_closing:
                        break

                    if self.process_single_file(single_title_path, report_file, folder_output, i, total_files):
                        processed += 1
                    else:
                        errors += 1

            else:
                # Режим 2: Индивидуальные титулы
                folder_titles = Path(self.titles_folder.get())
                title_files = {f.name: f for f in folder_titles.glob("*.pdf")}

                for i, report_file in enumerate(report_files):
                    if not self.is_processing or self._is_closing:
                        break

                    title_file = title_files.get(report_file.name)
                    if title_file:
                        if self.process_single_file(title_file, report_file, folder_output, i, total_files):
                            processed += 1
                        else:
                            errors += 1
                    else:
                        self.safe_ui_update(self.log_widget.log, f"❌ Не найден титульный лист для: {report_file.name}")
                        errors += 1

            # Финальный отчет
            if not self._is_closing:
                self.safe_ui_update(self.progress_widget.update_progress, 1.0, "Обработка завершена")
                self.safe_ui_update(self.log_widget.log, "=" * 50)
                self.safe_ui_update(self.log_widget.log, f"🎉 ОБРАБОТКА ЗАВЕРШЕНА!")
                self.safe_ui_update(self.log_widget.log, f"✅ Успешно обработано: {processed} файлов")
                self.safe_ui_update(self.log_widget.log, f"❌ Ошибок: {errors}")
                self.safe_ui_update(self.log_widget.log, f"📁 Результаты сохранены в: {folder_output}")

        except Exception as e:
            if not self._is_closing:
                error_msg = f"💥 Критическая ошибка: {str(e)}"
                self.safe_ui_update(self.log_widget.log, error_msg)
                self.safe_ui_update(messagebox.showerror, "Ошибка", f"Произошла критическая ошибка:\n{str(e)}")

        finally:
            self.is_processing = False
            if not self._is_closing:
                self.safe_ui_update(self.process_btn.configure, state="normal")
                self.safe_ui_update(self.clear_btn.configure, state="normal")
                self.save_settings()

    def process_single_file(self, title_path: Path, report_path: Path, output_folder: Path, index: int,
                            total: int) -> bool:
        """Обработка одного файла"""
        try:
            filename = report_path.name
            self.safe_ui_update(self.progress_widget.update_progress, (index + 1) / total, f"Обработка: {filename}")

            self.safe_ui_update(self.log_widget.log, f"🔹 Обрабатывается: {filename}")

            output_path = output_folder / filename

            # Замена титульной страницы
            if self.pdf_processor.replace_first_page(title_path, report_path, output_path):
                self.safe_ui_update(self.log_widget.log, f"✅ Успешно обработан: {filename}")
                return True
            else:
                self.safe_ui_update(self.log_widget.log, f"❌ Ошибка обработки: {filename}")
                return False

        except Exception as e:
            self.safe_ui_update(self.log_widget.log, f"❌ Ошибка при обработке {filename}: {str(e)}")
            return False

    def on_close(self):
        """Обработчик закрытия окна"""
        self.stop_processing()  # Останавливаем все процессы
        self.root.destroy()
        # Убираем из списка открытых окон
        if hasattr(self.mode_selector, 'open_windows') and self in self.mode_selector.open_windows:
            self.mode_selector.open_windows.remove(self)
        self.mode_selector.show_selector()

    def run(self):
        """Запуск приложения"""
        self.root.mainloop()