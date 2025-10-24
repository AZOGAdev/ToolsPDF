import threading
import os
from pathlib import Path
from typing import List, Dict
import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
import pandas as pd
from PyPDF2 import PdfWriter
import tempfile
from reportlab.lib.pagesizes import A4, letter
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
import io

from core.base_app import BaseApp
from ui.components import LogWidget, ProgressWidget
from config.settings import config


class ExcelToPDFConverter(BaseApp):
    """Приложение для конвертации Excel файлов в PDF"""

    def __init__(self, mode_selector):
        super().__init__(mode_selector)
        self.root = ctk.CTkToplevel()
        self.setup_window()

        # Переменные
        self.output_folder = tk.StringVar()
        self.selected_files = []

        self.setup_ui()
        self.load_settings()

    def setup_window(self):
        """Настройка окна"""
        self.root.title("PDF Tools - Конвертация Excel в PDF")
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
            text="Конвертация Excel в PDF",
            font=ctk.CTkFont(
                family=config.FONT_FAMILY,
                size=24,
                weight="bold"
            )
        )
        title_label.pack(side="left", padx=(20, 0))

        # Область Drag & Drop
        self.setup_drag_drop_area(main_frame)

        # Папка для сохранения
        self.setup_output_selector(main_frame)

        # Фрейм кнопок
        buttons_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        buttons_frame.pack(fill="x", pady=(0, 20))

        self.process_btn = ctk.CTkButton(
            buttons_frame,
            text="Начать конвертацию",
            command=self.start_conversion,
            font=ctk.CTkFont(
                family=config.FONT_FAMILY,
                size=16,
                weight="bold"
            ),
            height=45,
            width=200,
            fg_color=config.SUCCESS_COLOR,
            state="disabled"
        )
        self.process_btn.pack(side="left", padx=(0, 15))

        self.clear_btn = ctk.CTkButton(
            buttons_frame,
            text="Очистить список",
            command=self.clear_files,
            font=ctk.CTkFont(family=config.FONT_FAMILY, size=16),
            fg_color=config.WARNING_COLOR,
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

        self.log_widget.log("📎 Перетащите Excel файлы в область выше или выберите вручную")

    def setup_drag_drop_area(self, parent):
        """Настройка области Drag & Drop"""
        drop_frame = ctk.CTkFrame(parent)
        drop_frame.pack(fill="x", pady=(0, 20))

        # Заголовок
        drop_label = ctk.CTkLabel(
            drop_frame,
            text="📎 Перетащите Excel файлы сюда",
            font=ctk.CTkFont(family=config.FONT_FAMILY, size=18, weight="bold")
        )
        drop_label.pack(pady=20)

        # Область для перетаскивания
        self.drop_area = ctk.CTkFrame(
            drop_frame,
            height=150,
            border_width=2,
            border_color=config.PRIMARY_COLOR,
            corner_radius=10
        )
        self.drop_area.pack(fill="x", padx=20, pady=(0, 20))
        self.drop_area.pack_propagate(False)

        # Текст в области
        self.drop_text = ctk.CTkLabel(
            self.drop_area,
            text="Перетащите файлы .xlsx, .xls сюда\nили нажмите для выбора",
            font=ctk.CTkFont(family=config.FONT_FAMILY, size=14),
            text_color="gray"
        )
        self.drop_text.pack(expand=True)

        # Кнопка выбора файлов
        select_btn = ctk.CTkButton(
            drop_frame,
            text="Выбрать файлы вручную",
            command=self.select_files_manual,
            height=40,
            width=200
        )
        select_btn.pack(pady=(0, 10))

        # Настройка Drag & Drop
        self.setup_drag_drop_events()

    def setup_drag_drop_events(self):
        """Настройка событий Drag & Drop"""
        # Для области перетаскивания
        self.drop_area.drop_target_register('DND_Files')
        self.drop_area.dnd_bind('<<Drop>>', self.on_drop)
        self.drop_area.bind('<Button-1>', self.select_files_manual)

        # Изменение внешнего вида при наведении
        self.drop_area.bind('<Enter>', lambda e: self.on_drag_enter())
        self.drop_area.bind('<Leave>', lambda e: self.on_drag_leave())

    def setup_output_selector(self, parent):
        """Настройка выбора папки для сохранения"""
        output_frame = ctk.CTkFrame(parent)
        output_frame.pack(fill="x", pady=(0, 20))

        label = ctk.CTkLabel(
            output_frame,
            text="📁 Папка для сохранения PDF:",
            font=ctk.CTkFont(family=config.FONT_FAMILY, size=14, weight="bold")
        )
        label.pack(anchor="w", pady=(10, 5))

        entry_frame = ctk.CTkFrame(output_frame, fg_color="transparent")
        entry_frame.pack(fill="x", padx=10, pady=5)

        entry = ctk.CTkEntry(
            entry_frame,
            textvariable=self.output_folder,
            font=ctk.CTkFont(family=config.FONT_FAMILY, size=12),
            height=40
        )
        entry.pack(side="left", fill="x", expand=True, padx=(0, 10))

        browse_btn = ctk.CTkButton(
            entry_frame,
            text="Обзор",
            command=self.browse_output_folder,
            width=100,
            height=40,
            font=ctk.CTkFont(family=config.FONT_FAMILY, size=12)
        )
        browse_btn.pack(side="right")

    def on_drag_enter(self):
        """При входе в область Drag & Drop"""
        self.drop_area.configure(border_color=config.SUCCESS_COLOR)
        self.drop_text.configure(text="Отпустите файлы здесь!")

    def on_drag_leave(self):
        """При выходе из области Drag & Drop"""
        self.drop_area.configure(border_color=config.PRIMARY_COLOR)
        self.update_drop_text()

    def on_drop(self, event):
        """Обработка перетаскивания файлов"""
        files = self.root.tk.splitlist(event.data)
        excel_files = self.filter_excel_files(files)

        if excel_files:
            self.selected_files.extend(excel_files)
            self.update_file_list()
            self.drop_area.configure(border_color=config.SUCCESS_COLOR)
            self.log_widget.log(f"✅ Добавлено {len(excel_files)} файлов")
        else:
            self.drop_area.configure(border_color=config.ERROR_COLOR)
            self.log_widget.log("❌ Не найдено Excel файлов")

        self.root.after(1000, lambda: self.drop_area.configure(border_color=config.PRIMARY_COLOR))

    def filter_excel_files(self, files):
        """Фильтрация Excel файлов"""
        excel_extensions = ('.xlsx', '.xls', '.xlsm')
        return [
            f for f in files
            if Path(f).suffix.lower() in excel_extensions
               and Path(f).is_file()
        ]

    def select_files_manual(self, event=None):
        """Ручной выбор файлов"""
        files = filedialog.askopenfilenames(
            title="Выберите Excel файлы",
            filetypes=[
                ("Excel files", "*.xlsx *.xls *.xlsm"),
                ("All files", "*.*")
            ]
        )

        if files:
            excel_files = self.filter_excel_files(files)
            self.selected_files.extend(excel_files)
            self.update_file_list()
            self.log_widget.log(f"✅ Добавлено {len(excel_files)} файлов")

    def browse_output_folder(self):
        """Выбор папки для сохранения"""
        folder = filedialog.askdirectory()
        if folder:
            self.output_folder.set(folder)
            self.check_ready()
            self.save_settings()

    def update_file_list(self):
        """Обновление списка файлов"""
        if self.selected_files:
            file_names = "\n".join([f"• {Path(f).name}" for f in self.selected_files[-10:]])  # Показываем последние 10
            if len(self.selected_files) > 10:
                file_names += f"\n• ... и еще {len(self.selected_files) - 10} файлов"
            self.drop_text.configure(text=f"Выбрано файлов: {len(self.selected_files)}\n{file_names}")
        else:
            self.update_drop_text()

        self.check_ready()

    def update_drop_text(self):
        """Обновление текста в области перетаскивания"""
        self.drop_text.configure(text="Перетащите файлы .xlsx, .xls сюда\nили нажмите для выбора")

    def clear_files(self):
        """Очистка списка файлов"""
        self.selected_files.clear()
        self.update_file_list()
        self.log_widget.log("🗑️ Список файлов очищен")

    def check_ready(self):
        """Проверка готовности к конвертации"""
        if self.selected_files and self.output_folder.get():
            self.process_btn.configure(state="normal")
        else:
            self.process_btn.configure(state="disabled")

    def load_settings(self):
        """Загрузка настроек"""
        settings = super().load_settings()
        self.output_folder.set(settings.get('excel_output_folder', ''))

    def save_settings(self):
        """Сохранение настроек"""
        settings = {
            'excel_output_folder': self.output_folder.get(),
            'mode': 'excel_to_pdf'
        }
        super().save_settings(settings)

    def validate_inputs(self) -> bool:
        """Проверка корректности введенных данных"""
        if not self.selected_files:
            self.safe_ui_update(messagebox.showerror, "Ошибка", "Не выбраны файлы для конвертации")
            return False

        if not self.output_folder.get():
            self.safe_ui_update(messagebox.showerror, "Ошибка", "Не выбрана папка для сохранения")
            return False

        # Создаем папку если не существует
        output_path = Path(self.output_folder.get())
        try:
            output_path.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            self.safe_ui_update(messagebox.showerror, "Ошибка", f"Не удалось создать папку: {e}")
            return False

        return True

    def start_conversion(self):
        """Запуск конвертации"""
        if self.is_processing:
            return

        if not self.validate_inputs():
            return

        self.is_processing = True
        self.process_btn.configure(state="disabled")
        self.clear_btn.configure(state="disabled")
        self.progress_widget.reset()

        # Запуск в отдельном потоке
        thread = threading.Thread(target=self.convert_files)
        thread.daemon = True
        thread.start()

    def convert_files(self):
        """Основной процесс конвертации файлов"""
        try:
            output_folder = Path(self.output_folder.get())
            total_files = len(self.selected_files)

            self.safe_ui_update(self.log_widget.log, f"🚀 Начинаем конвертацию {total_files} файлов...")

            converted = 0
            errors = 0

            for i, excel_file in enumerate(self.selected_files):
                if not self.is_processing or self._is_closing:
                    break

                try:
                    file_path = Path(excel_file)
                    self.safe_ui_update(self.progress_widget.update_progress,
                                        (i + 1) / total_files,
                                        f"Конвертация: {file_path.name}")

                    self.safe_ui_update(self.log_widget.log, f"🔹 Обрабатывается: {file_path.name}")

                    # Конвертация
                    pdf_path = output_folder / f"{file_path.stem}.pdf"

                    if self.convert_excel_to_pdf(file_path, pdf_path):
                        self.safe_ui_update(self.log_widget.log, f"✅ Успешно: {pdf_path.name}")
                        converted += 1
                    else:
                        self.safe_ui_update(self.log_widget.log, f"❌ Ошибка: {file_path.name}")
                        errors += 1

                except Exception as e:
                    self.safe_ui_update(self.log_widget.log, f"❌ Ошибка при обработке {file_path.name}: {str(e)}")
                    errors += 1

            # Финальный отчет
            if not self._is_closing:
                self.safe_ui_update(self.progress_widget.update_progress, 1.0, "Конвертация завершена")
                self.safe_ui_update(self.log_widget.log, "=" * 50)
                self.safe_ui_update(self.log_widget.log, f"🎉 КОНВЕРТАЦИЯ ЗАВЕРШЕНА!")
                self.safe_ui_update(self.log_widget.log, f"✅ Успешно сконвертировано: {converted} файлов")
                self.safe_ui_update(self.log_widget.log, f"❌ Ошибок: {errors}")
                self.safe_ui_update(self.log_widget.log, f"📁 Результаты сохранены в: {output_folder}")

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

    def convert_excel_to_pdf(self, excel_path: Path, pdf_path: Path) -> bool:
        """Конвертация одного Excel файла в PDF"""
        try:
            # Чтение Excel файла
            excel_data = pd.read_excel(excel_path, sheet_name=None)

            # Создание PDF
            pdf_writer = PdfWriter()

            for sheet_name, df in excel_data.items():
                if self._is_closing:
                    return False

                # Создаем временный PDF для каждого листа
                temp_pdf = self.dataframe_to_pdf(df, sheet_name)
                if temp_pdf:
                    pdf_writer.append(temp_pdf)

            # Сохранение итогового PDF
            with open(pdf_path, 'wb') as f:
                pdf_writer.write(f)

            return True

        except Exception as e:
            self.safe_ui_update(self.log_widget.log, f"Ошибка конвертации {excel_path.name}: {e}")
            return False

    def dataframe_to_pdf(self, df, sheet_name: str):
        """Конвертация DataFrame в PDF страницу"""
        try:
            # Создаем временный файл
            temp_file = tempfile.NamedTemporaryFile(suffix='.pdf', delete=False)

            # Создаем PDF
            c = canvas.Canvas(temp_file.name, pagesize=A4)
            width, height = A4

            # Заголовок
            c.setFont("Helvetica-Bold", 16)
            c.drawString(50, height - 50, f"Лист: {sheet_name}")

            # Данные таблицы
            c.setFont("Helvetica", 10)
            y_position = height - 80

            # Заголовки столбцов
            headers = df.columns.tolist()
            for i, header in enumerate(headers):
                c.drawString(50 + i * 100, y_position, str(header)[:15])  # Обрезаем длинные заголовки

            y_position -= 20

            # Данные
            for _, row in df.iterrows():
                if y_position < 50:  # Новая страница если не хватает места
                    c.showPage()
                    y_position = height - 50
                    c.setFont("Helvetica", 10)

                for i, value in enumerate(row):
                    c.drawString(50 + i * 100, y_position, str(value)[:15])  # Обрезаем длинные значения

                y_position -= 15

            c.save()

            # Читаем временный файл и возвращаем как PdfReader
            from PyPDF2 import PdfReader
            return PdfReader(temp_file.name)

        except Exception as e:
            self.safe_ui_update(self.log_widget.log, f"Ошибка создания PDF для листа {sheet_name}: {e}")
            return None
        finally:
            # Удаляем временный файл
            try:
                if 'temp_file' in locals():
                    os.unlink(temp_file.name)
            except:
                pass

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