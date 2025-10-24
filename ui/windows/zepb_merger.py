import threading
import datetime
import subprocess
from pathlib import Path
from typing import Dict
import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox

from core.base_app import BaseApp
from core.pdf_processor import PDFProcessor
from core.file_utils import FileProcessor
from ui.components import FolderSelector, LogWidget, ProgressWidget
from config.settings import config


class ZEPBMergerApp(BaseApp):
    """Приложение для объединения ЗЭПБ и уведомлений"""

    def __init__(self, mode_selector):
        super().__init__(mode_selector)
        self.root = ctk.CTkToplevel()
        self.setup_window()

        # Инициализация процессоров
        self.pdf_processor = PDFProcessor()
        self.file_processor = FileProcessor()

        # Переменные для путей и настроек
        self.main_folder = tk.StringVar()
        self.insert_folder = tk.StringVar()
        self.output_folder = tk.StringVar()
        self.main_recursive = tk.BooleanVar(value=True)
        self.insert_recursive = tk.BooleanVar(value=True)

        # Словари для файлов
        self.insert_dict: Dict[str, Path] = {}
        self.zepb_dict: Dict[str, Path] = {}

        self.setup_ui()
        self.load_settings()
        self.on_folder_change()

    def setup_window(self):
        """Настройка окна"""
        self.root.title("PDF Tools - Объединение ЗЭПБ и уведомлений")
        self.root.geometry("1200x700")
        self.root.resizable(True, True)
        self.center_window(self.root)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def setup_ui(self):
        """Настройка пользовательского интерфейса"""
        main_frame = ctk.CTkFrame(self.root)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Шапка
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
            text="Объединение ЗЭПБ и уведомлений",
            font=ctk.CTkFont(
                family=config.FONT_FAMILY,
                size=22,
                weight="bold"
            )
        )
        title_label.pack(side="left", padx=(20, 0))

        # Основной контент с боковой панелью
        content_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        content_frame.pack(fill="both", expand=True)

        # Левая панель - настройки
        sidebar_frame = ctk.CTkFrame(content_frame, width=350)
        sidebar_frame.pack(side="left", fill="y", padx=(0, 10))
        sidebar_frame.pack_propagate(False)

        # Правая панель - журнал и кнопки
        right_frame = ctk.CTkFrame(content_frame)
        right_frame.pack(side="right", fill="both", expand=True)

        # Настройка левой панели
        self.setup_sidebar(sidebar_frame)

        # Настройка правой панели
        self.setup_right_panel(right_frame)

    def setup_sidebar(self, parent):
        """Настройка боковой панели с настройками"""
        # Заголовок выбора папок
        folders_label = ctk.CTkLabel(
            parent,
            text="📁 Выбор папок",
            font=ctk.CTkFont(
                family=config.FONT_FAMILY,
                size=16,
                weight="bold"
            )
        )
        folders_label.pack(anchor="w", pady=(0, 15), padx=15)

        # Селекторы папок
        self.main_selector = FolderSelector(
            parent,
            "Папка с ЗЭПБ:",
            self.main_folder,
            self.browse_folder_with_recursive,
            self.main_recursive,
            "Искать в подпапках"
        )
        self.main_selector.pack(fill="x", pady=8, padx=15)

        self.insert_selector = FolderSelector(
            parent,
            "Папка с уведомлениями:",
            self.insert_folder,
            self.browse_folder_with_recursive,
            self.insert_recursive,
            "Искать в подпапках"
        )
        self.insert_selector.pack(fill="x", pady=8, padx=15)

        self.output_selector = FolderSelector(
            parent,
            "Папка для результатов:",
            self.output_folder,
            self.browse_simple_folder
        )
        self.output_selector.pack(fill="x", pady=8, padx=15)

        # Разделитель
        separator = ctk.CTkFrame(parent, height=2, fg_color="gray")
        separator.pack(fill="x", pady=20, padx=15)

        # Статистика
        self.setup_stats_section(parent)

    def setup_stats_section(self, parent):
        """Настройка секции статистики"""
        stats_label = ctk.CTkLabel(
            parent,
            text="📊 Статистика",
            font=ctk.CTkFont(
                family=config.FONT_FAMILY,
                size=16,
                weight="bold"
            )
        )
        stats_label.pack(anchor="w", pady=(0, 15), padx=15)

        stats_content = ctk.CTkFrame(parent, fg_color="transparent")
        stats_content.pack(fill="x", padx=15)

        self.stats_zepb = ctk.CTkLabel(
            stats_content,
            text="📄 ЗЭПБ: 0",
            font=ctk.CTkFont(family=config.FONT_FAMILY, size=14)
        )
        self.stats_zepb.pack(anchor="w", pady=5)

        self.stats_notif = ctk.CTkLabel(
            stats_content,
            text="📋 Уведомления: 0",
            font=ctk.CTkFont(family=config.FONT_FAMILY, size=14)
        )
        self.stats_notif.pack(anchor="w", pady=5)

        self.stats_status = ctk.CTkLabel(
            stats_content,
            text="❌ Выберите все папки",
            font=ctk.CTkFont(
                family=config.FONT_FAMILY,
                size=14,
                weight="bold"
            ),
            text_color="red"
        )
        self.stats_status.pack(anchor="w", pady=5)

    def setup_right_panel(self, parent):
        """Настройка правой панели с логом и кнопками"""
        # Виджет лога
        self.log_widget = LogWidget(parent, "📝 Журнал обработки", height=300)
        self.log_widget.pack(fill="both", expand=True, pady=(0, 10))

        # Виджет прогресса (изначально скрыт)
        self.progress_widget = ProgressWidget(parent)

        # Панель кнопок
        self.setup_buttons_panel(parent)

    def setup_buttons_panel(self, parent):
        """Настройка панели кнопок"""
        buttons_frame = ctk.CTkFrame(parent, height=60)
        buttons_frame.pack(fill="x", pady=(0, 0))
        buttons_frame.pack_propagate(False)

        self.btn_run = ctk.CTkButton(
            buttons_frame,
            text="Начать объединение",
            command=self.run_merge,
            height=45,
            width=200,
            font=ctk.CTkFont(
                family=config.FONT_FAMILY,
                size=14,
                weight="bold"
            ),
            state="disabled",
            fg_color=config.SUCCESS_COLOR
        )
        self.btn_run.pack(side="left", padx=(10, 5), pady=5)

        self.btn_open_output = ctk.CTkButton(
            buttons_frame,
            text="Открыть папку",
            command=self.open_output_folder,
            height=45,
            width=150,
            font=ctk.CTkFont(family=config.FONT_FAMILY, size=13),
            state="disabled"
        )
        self.btn_open_output.pack(side="left", padx=5, pady=5)

        self.btn_clear_settings = ctk.CTkButton(
            buttons_frame,
            text="Очистить",
            command=self.clear_settings,
            height=45,
            width=120,
            font=ctk.CTkFont(family=config.FONT_FAMILY, size=13),
            fg_color=config.ERROR_COLOR,
            hover_color="#C04B48"
        )
        self.btn_clear_settings.pack(side="left", padx=5, pady=5)

    def browse_folder_with_recursive(self, variable: tk.StringVar):
        """Обзор папки с рекурсивным поиском"""
        folder = filedialog.askdirectory()
        if folder:
            variable.set(folder)
            self.on_folder_change()

    def browse_simple_folder(self, variable: tk.StringVar):
        """Простой обзор папки"""
        folder = filedialog.askdirectory()
        if folder:
            variable.set(folder)
            self.check_ready()

    def on_folder_change(self):
        """Обработчик изменения папок"""
        # Построение словарей файлов
        if self.main_folder.get():
            recursive = self.main_recursive.get()
            self.zepb_dict = self.file_processor.build_file_dict(
                Path(self.main_folder.get()),
                recursive,
                "zepb"
            )

        if self.insert_folder.get():
            recursive = self.insert_recursive.get()
            self.insert_dict = self.file_processor.build_file_dict(
                Path(self.insert_folder.get()),
                recursive,
                "notification"
            )

        self.update_stats()
        self.check_ready()
        self.save_settings()

    def load_settings(self):
        """Загрузка настроек"""
        settings = super().load_settings()

        if 'main_folder' in settings and Path(settings['main_folder']).exists():
            self.main_folder.set(settings['main_folder'])
            self.main_recursive.set(settings.get('main_recursive', True))

        if 'insert_folder' in settings and Path(settings['insert_folder']).exists():
            self.insert_folder.set(settings['insert_folder'])
            self.insert_recursive.set(settings.get('insert_recursive', True))

        if 'output_folder' in settings and Path(settings['output_folder']).exists():
            self.output_folder.set(settings['output_folder'])

        self.safe_ui_update(self.log_widget.log, "⚙️ Настройки загружены из предыдущей сессии")

    def save_settings(self):
        """Сохранение настроек"""
        settings = {
            'main_folder': self.main_folder.get(),
            'insert_folder': self.insert_folder.get(),
            'output_folder': self.output_folder.get(),
            'main_recursive': self.main_recursive.get(),
            'insert_recursive': self.insert_recursive.get(),
            'mode': 'zepb_merger',
            'last_saved': datetime.datetime.now().isoformat()
        }
        super().save_settings(settings)

    def update_stats(self):
        """Обновление статистики"""
        self.safe_ui_update(self.stats_zepb.configure, text=f"📄 ЗЭПБ: {len(self.zepb_dict)}")
        self.safe_ui_update(self.stats_notif.configure, text=f"📋 Уведомления: {len(self.insert_dict)}")

    def check_ready(self):
        """Проверка готовности к работе"""
        if (self.main_folder.get() and
                self.insert_folder.get() and
                self.output_folder.get()):

            self.safe_ui_update(self.btn_run.configure, state="normal")
            self.safe_ui_update(self.stats_status.configure,
                              text="✅ Можно начинать",
                              text_color=config.SUCCESS_COLOR)
        else:
            self.safe_ui_update(self.btn_run.configure, state="disabled")
            self.safe_ui_update(self.stats_status.configure,
                              text="❌ Выберите все папки",
                              text_color=config.ERROR_COLOR)

    def clear_settings(self):
        """Очистка настроек"""
        try:
            # Удаление файла настроек
            settings_file = Path(config.SETTINGS_FILE)
            if settings_file.exists():
                settings_file.unlink()

            # Сброс переменных
            self.main_folder.set("")
            self.insert_folder.set("")
            self.output_folder.set("")
            self.insert_dict.clear()
            self.zepb_dict.clear()

            self.update_stats()
            self.check_ready()
            self.safe_ui_update(self.log_widget.log, "🗑️ Все настройки очищены")

        except Exception as e:
            self.safe_ui_update(self.log_widget.log, f"❌ Ошибка очистки настроек: {str(e)}")

    def process_files(self):
        """Основной метод обработки файлов - вызывает run_merge"""
        self.run_merge()

    def run_merge(self):
        """Запуск процесса объединения"""
        if self.is_processing:
            return

        self.is_processing = True
        self.set_interface_enabled(False)
        self.safe_ui_update(self.progress_widget.pack, fill="x", pady=(0, 10))
        self.safe_ui_update(self.progress_widget.reset)
        self.safe_ui_update(self.log_widget.clear)
        self.safe_ui_update(self.btn_open_output.configure, state="disabled")

        # Запуск в отдельном потоке
        thread = threading.Thread(target=self._run_merge_thread)
        thread.daemon = True
        thread.start()

    def _run_merge_thread(self):
        """Поток обработки объединения"""
        try:
            total = len(self.insert_dict)
            if total == 0:
                self.safe_ui_update(self.log_widget.log, "❌ Не найдено ни одного уведомления для обработки.")
                return

            log_entries = []
            processed = 0
            skipped = 0

            self.safe_ui_update(self.log_widget.log, f"🚀 Начинаем обработку {total} уведомлений...")

            for i, (notif_code, notif_path) in enumerate(self.insert_dict.items(), 1):
                if not self.is_processing or self._is_closing:
                    break

                # Обновление прогресса
                progress = i / total
                self.safe_ui_update(self.progress_widget.update_progress, progress, f"Обработка: {notif_code}")

                # Поиск соответствующего ЗЭПБ
                zepb_path = self.find_matching_zepb(notif_code, notif_path.name)

                if not zepb_path:
                    msg = f"⚠️ Не найден ЗЭПБ для: {notif_path.name}"
                    self.safe_ui_update(self.log_widget.log, msg)
                    log_entries.append(msg)
                    skipped += 1
                    continue

                # Объединение файлов
                if self.merge_files(notif_path, zepb_path, notif_code):
                    processed += 1
                else:
                    skipped += 1

            # Финальный отчет
            if not self._is_closing:
                self.finalize_processing(processed, skipped, total, log_entries)

        except Exception as e:
            if not self._is_closing:
                self.safe_ui_update(self.log_widget.log, f"💥 Критическая ошибка: {str(e)}")
                self.safe_ui_update(messagebox.showerror, "Ошибка", f"Произошла критическая ошибка:\n{str(e)}")

        finally:
            self.is_processing = False
            if not self._is_closing:
                self.set_interface_enabled(True)
                self.safe_ui_update(self.progress_widget.pack_forget)
                self.save_settings()

    def find_matching_zepb(self, notif_code: str, notif_filename: str) -> Path:
        """Поиск соответствующего ЗЭПБ файла"""
        # Извлечение числовой части из кода уведомления
        notif_num = self.file_processor.extract_notification_code(notif_filename)

        # Поиск по полному коду
        for zepb_num, zepb_path in self.zepb_dict.items():
            zepb_filename = zepb_path.name.upper()
            if notif_code in zepb_filename:
                return zepb_path

        # Поиск по числовой части
        if notif_num and notif_num in self.zepb_dict:
            return self.zepb_dict[notif_num]

        return None

    def merge_files(self, notif_path: Path, zepb_path: Path, notif_code: str) -> bool:
        """Объединение уведомления и ЗЭПБ"""
        try:
            # Проверка на уже обработанный файл
            if self.file_processor.is_already_processed(zepb_path.name):
                self.safe_ui_update(self.log_widget.log, f"⏭️ Пропущен обработанный: {zepb_path.name}")
                return False

            # Создание имени выходного файла
            base_name = self.create_output_filename(zepb_path.name)
            output_path = Path(self.output_folder.get()) / f"{base_name} (с увед).pdf"

            # Объединение PDF
            if self.pdf_processor.merge_pdfs(notif_path, zepb_path, output_path):
                msg = f"✅ Объединено: {output_path.name}"
                self.safe_ui_update(self.log_widget.log, msg)
                return True
            else:
                msg = f"❌ Ошибка объединения: {notif_code}"
                self.safe_ui_update(self.log_widget.log, msg)
                return False

        except Exception as e:
            self.safe_ui_update(self.log_widget.log, f"❌ Ошибка при обработке {notif_code}: {str(e)}")
            return False

    def create_output_filename(self, zepb_filename: str) -> str:
        """Создание имени для выходного файла"""
        base_name = Path(zepb_filename).stem

        # Удаление указаний на уже обработанные файлы
        patterns_to_remove = [
            r'\s*\(с увед.*?\)\s*$',
            r'\s*с увед.*?$'
        ]

        for pattern in patterns_to_remove:
            base_name = self.file_processor._remove_pattern(base_name, pattern)

        return base_name

    def finalize_processing(self, processed: int, skipped: int, total: int, log_entries: list):
        """Завершение обработки и сохранение результатов"""
        result_msg = f"""
🎉 Обработка завершена!

📊 Результаты:
✅ Успешно объединено: {processed}
⏭️ Пропущено: {skipped}
📋 Всего обработано: {total}
        """

        self.safe_ui_update(self.log_widget.log, result_msg)
        log_entries.append(result_msg)

        # Сохранение лога в файл
        self.save_processing_log(log_entries)

        self.safe_ui_update(self.btn_open_output.configure, state="normal")
        self.safe_ui_update(self.progress_widget.update_progress, 1.0, "Обработка завершена")

    def save_processing_log(self, log_entries: list):
        """Сохранение лога обработки в файл"""
        try:
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            log_filename = f"log_обработки_{timestamp}.txt"
            log_path = Path(self.output_folder.get()) / log_filename

            with open(log_path, "w", encoding="utf-8") as log_file:
                log_file.write("\n".join(log_entries))

            self.safe_ui_update(self.log_widget.log, f"📄 Лог сохранён: {log_filename}")

        except Exception as e:
            self.safe_ui_update(self.log_widget.log, f"❌ Ошибка сохранения лога: {e}")

    def set_interface_enabled(self, enabled: bool):
        """Включение/отключение интерфейса"""
        state = "normal" if enabled else "disabled"
        self.safe_ui_update(self.btn_run.configure, state=state)
        self.safe_ui_update(self.btn_clear_settings.configure, state=state)
        self.safe_ui_update(self.btn_open_output.configure, state=state)

    def open_output_folder(self):
        """Открытие папки с результатами"""
        if self.output_folder.get() and Path(self.output_folder.get()).exists():
            subprocess.Popen(f'explorer "{self.output_folder.get()}"')
        else:
            self.safe_ui_update(self.log_widget.log, "❌ Папка результата не найдена или не выбрана.")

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