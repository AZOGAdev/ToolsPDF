import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox, filedialog
import os
import threading
from pathlib import Path
from core.base_app import BaseApp
from core.pdf_processor import PDFCompressionManager
from ui.components import DragDropFrame, FileInfoWidget, CompressionSettingsWidget


class PDFCompressorApp(BaseApp):
    """Главное окно приложения для сжатия PDF"""

    def __init__(self, mode_selector):
        super().__init__(mode_selector)
        self.setup_window()
        self.compression_manager = PDFCompressionManager()
        self.is_processing = False
        self.create_widgets()

    def setup_window(self):
        """Настройка окна приложения"""
        self.root = ctk.CTkToplevel()
        self.root.title("Сжатие PDF")
        self.root.geometry("800x700")
        self.root.resizable(True, True)

        # Центрируем окно относительно родителя
        if self.mode_selector and hasattr(self.mode_selector, 'root'):
            self.center_window_relative_to_parent()
        else:
            self.center_window(self.root)

        # Обработчик закрытия окна
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        # Создаем основной фрейм
        self.frame = ctk.CTkFrame(self.root)
        self.frame.pack(fill="both", expand=True, padx=20, pady=20)

    def center_window_relative_to_parent(self):
        """Центрирует окно относительно родительского"""
        if not self.mode_selector or not hasattr(self.mode_selector, 'root'):
            self.center_window(self.root)
            return

        self.root.update_idletasks()
        parent_x = self.mode_selector.root.winfo_x()
        parent_y = self.mode_selector.root.winfo_y()
        parent_width = self.mode_selector.root.winfo_width()
        parent_height = self.mode_selector.root.winfo_height()

        width = self.root.winfo_width()
        height = self.root.winfo_height()

        x = parent_x + (parent_width - width) // 2
        y = parent_y + (parent_height - height) // 2

        self.root.geometry(f"+{x}+{y}")

    def on_close(self):
        """Обработчик закрытия окна"""
        self.stop_processing()
        if self.mode_selector:
            self.mode_selector.show_selector()
        if self.root:
            self.root.destroy()

    def create_widgets(self):
        """Создает все элементы интерфейса"""
        # Заголовок
        title_label = ctk.CTkLabel(
            self.frame,
            text="Сжатие PDF файлов",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title_label.pack(pady=15)

        # Описание
        desc_label = ctk.CTkLabel(
            self.frame,
            text="Уменьшение размера PDF файлов без потери качества\nОптимизация изображений и удаление метаданных",
            justify="center"
        )
        desc_label.pack(pady=5)

        # Кнопки выбора
        selection_frame = ctk.CTkFrame(self.frame, fg_color="transparent")
        selection_frame.pack(fill="x", padx=20, pady=10)

        # Кнопка выбора файлов
        self.file_button = ctk.CTkButton(
            selection_frame,
            text="Выбрать PDF файлы",
            command=self.select_files,
            height=40
        )
        self.file_button.pack(side="left", padx=(0, 10))

        # Кнопка выбора папки
        self.folder_button = ctk.CTkButton(
            selection_frame,
            text="Выбрать папку с PDF",
            command=self.select_folder,
            height=40
        )
        self.folder_button.pack(side="left")

        # Drag & Drop зона (упрощенная)
        self.drag_drop_frame = DragDropFrame(
            self.frame,
            on_file_drop=self.on_files_dropped,
            on_folder_drop=self.on_folder_dropped,
            title="Или нажмите здесь для выбора файлов"
        )
        self.drag_drop_frame.pack(fill="both", expand=True, padx=20, pady=10)

        # Информация о выбранных файлах
        self.file_info_widget = FileInfoWidget(
            self.frame,
            title="Выбранные файлы",
            height=120
        )
        self.file_info_widget.pack(fill="x", padx=20, pady=5)

        # Настройки сжатия
        self.settings_widget = CompressionSettingsWidget(self.frame)
        self.settings_widget.pack(fill="x", padx=20, pady=10)

        # Панель управления
        control_frame = ctk.CTkFrame(self.frame, fg_color="transparent")
        control_frame.pack(fill="x", padx=20, pady=10)

        # Кнопка выбора выходной папки
        self.output_button = ctk.CTkButton(
            control_frame,
            text="Выбрать папку для сохранения",
            command=self.select_output_folder
        )
        self.output_button.pack(side="left", padx=(0, 10))

        # Информация о выходной папке
        self.output_label = ctk.CTkLabel(
            control_frame,
            text="Папка: автоматически создана рядом с исходными файлами"
        )
        self.output_label.pack(side="left", fill="x", expand=True)

        # Кнопки выполнения и отмены
        button_frame = ctk.CTkFrame(self.frame, fg_color="transparent")
        button_frame.pack(pady=10)

        self.compress_button = ctk.CTkButton(
            button_frame,
            text="Сжать PDF",
            command=self.start_compression,
            state="disabled"
        )
        self.compress_button.pack(side="left", padx=5)

        self.cancel_button = ctk.CTkButton(
            button_frame,
            text="Отменить",
            command=self.cancel_compression,
            state="disabled",
            fg_color="gray"
        )
        self.cancel_button.pack(side="left", padx=5)

        # Прогресс бар
        self.progress_frame = ctk.CTkFrame(self.frame, fg_color="transparent")
        self.progress_label = ctk.CTkLabel(self.progress_frame, text="")
        self.progress_label.pack()
        self.progress_bar = ctk.CTkProgressBar(self.progress_frame)
        self.progress_bar.pack(fill="x", pady=5)
        self.progress_bar.set(0)

        # Результаты
        self.result_frame = ctk.CTkFrame(self.frame)
        self.result_text = ctk.CTkTextbox(self.result_frame, height=200)
        self.result_text.pack(fill="both", expand=True, padx=10, pady=10)
        self.result_text.configure(state="disabled")

    def select_files(self):
        """Выбор файлов через диалог"""
        file_paths = filedialog.askopenfilenames(
            title="Выберите PDF файлы",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        if file_paths:
            self.on_files_dropped(file_paths)

    def select_folder(self):
        """Выбор папки через диалог"""
        folder_path = filedialog.askdirectory(
            title="Выберите папку с PDF файлами"
        )
        if folder_path:
            self.on_folder_dropped(folder_path)

    def on_files_dropped(self, file_paths):
        """Обрабатывает перетаскивание файлов"""
        self.file_info_widget.add_files(file_paths)
        self.update_compress_button_state()

    def on_folder_dropped(self, folder_path):
        """Обрабатывает перетаскивание папки"""
        pdf_files = []
        for filename in os.listdir(folder_path):
            if filename.lower().endswith('.pdf'):
                full_path = os.path.join(folder_path, filename)
                pdf_files.append(full_path)

        if pdf_files:
            self.file_info_widget.add_files(pdf_files)
            self.update_compress_button_state()
        else:
            messagebox.showwarning("Предупреждение", "В выбранной папке не найдено PDF файлов")

    def update_compress_button_state(self):
        """Обновляет состояние кнопки сжатия"""
        files = self.file_info_widget.get_files()
        if files and not self.is_processing:
            self.compress_button.configure(state="normal")
        else:
            self.compress_button.configure(state="disabled")

    def select_output_folder(self):
        """Позволяет пользователю выбрать папку для сохранения"""
        folder_path = filedialog.askdirectory(title="Выберите папку для сохранения сжатых файлов")
        if folder_path:
            self.custom_output_path = folder_path
            self.output_label.configure(text=f"Папка: {folder_path}")

    def start_compression(self):
        """Запускает процесс сжатия в отдельном потоке"""
        files = self.file_info_widget.get_files()
        if not files:
            messagebox.showerror("Ошибка", "Сначала выберите файлы для сжатия")
            return

        # Определяем выходную папку
        if hasattr(self, 'custom_output_path'):
            output_dir = Path(self.custom_output_path)
        else:
            # Автоматически создаем папку рядом с первым файлом
            first_file_dir = Path(files[0]).parent
            output_dir = first_file_dir / "compressed_pdf"

        # Получаем настройки
        settings = self.settings_widget.get_settings()

        # Показываем прогресс
        self.is_processing = True
        self.compress_button.configure(state="disabled")
        self.cancel_button.configure(state="normal")
        self.output_button.configure(state="disabled")

        # Показываем прогресс бар
        self.progress_frame.pack(fill="x", padx=20, pady=10)
        self.progress_label.configure(text="Подготовка к сжатию...")
        self.progress_bar.set(0)

        # Скрываем результаты предыдущего запуска
        self.result_frame.pack_forget()

        # Запускаем в отдельном потоке
        thread = threading.Thread(
            target=self.compress_files,
            args=(files, output_dir, settings)
        )
        thread.daemon = True
        thread.start()

    def compress_files(self, files, output_dir, settings):
        """Выполняет сжатие PDF файлов используя менеджер"""
        try:
            file_paths = [Path(f) for f in files]

            # Обновляем прогресс
            self.safe_ui_update(lambda: self.progress_label.configure(text="Начало сжатия..."))

            # Выполняем сжатие
            results = self.compression_manager.compress_multiple_pdfs(
                file_list=file_paths,
                output_dir=output_dir,
                compression_level=settings['compression_level'],
                image_quality=settings['image_quality'],
                downscale_images=settings['downscale_images']
            )

            # Обновляем UI с результатами
            self.safe_ui_update(lambda: self.show_results(results, output_dir))

        except Exception as e:
            self.safe_ui_update(lambda: messagebox.showerror("Ошибка", f"Ошибка сжатия: {str(e)}"))
        finally:
            self.safe_ui_update(self.compression_complete)

    def show_results(self, results, output_dir):
        """Показывает результаты сжатия"""
        stats = self.compression_manager.get_compression_stats(results)

        self.result_text.configure(state="normal")
        self.result_text.delete("1.0", "end")

        successful = [r for r in results if r.get('success', False)]
        failed = [r for r in results if not r.get('success', False)]

        self.result_text.insert("end", "=== РЕЗУЛЬТАТЫ СЖАТИЯ ===\n\n")

        if stats:
            self.result_text.insert(
                "end",
                f"✓ Успешно обработано: {len(successful)} из {len(results)} файлов\n"
                f"📊 Общее сжатие: {stats['total_original_size_mb']:.2f}MB → "
                f"{stats['total_compressed_size_mb']:.2f}MB\n"
                f"💾 Экономия: {stats['total_saved_mb']:.2f}MB "
                f"({stats['average_compression_ratio']:.1f}%)\n\n"
            )

        if successful:
            self.result_text.insert("end", "Успешно сжатые файлы:\n")
            for result in successful:
                original_mb = result.get('original_size', 0) / 1024 / 1024
                compressed_mb = result.get('compressed_size', 0) / 1024 / 1024
                ratio = result.get('compression_ratio', 0)

                self.result_text.insert(
                    "end",
                    f"  ✓ {result.get('filename', 'Unknown')}: {original_mb:.2f}MB → {compressed_mb:.2f}MB ({ratio:.1f}%)\n"
                )

        if failed:
            self.result_text.insert("end", f"\nФайлы с ошибками:\n")
            for result in failed:
                self.result_text.insert(
                    "end",
                    f"  ✗ {result.get('filename', 'Unknown')}: {result.get('error', 'Unknown error')}\n"
                )

        self.result_text.insert("end", f"\n📁 Файлы сохранены в: {output_dir}")
        self.result_text.configure(state="disabled")

        # Показываем frame с результатами
        self.result_frame.pack(fill="both", expand=True, padx=20, pady=10)

        # Показываем диалог успеха
        if successful:
            self.safe_ui_update(lambda: messagebox.showinfo(
                "Успех",
                f"Сжатие завершено!\n\n"
                f"Успешно: {len(successful)} файлов\n"
                f"Ошибки: {len(failed)} файлов\n"
                f"Общая экономия: {stats.get('average_compression_ratio', 0):.1f}%"
            ))

    def cancel_compression(self):
        """Отменяет процесс сжатия"""
        if messagebox.askyesno("Отмена", "Вы уверены, что хотите отменить сжатие?"):
            self.compression_complete()
            messagebox.showinfo("Отменено", "Сжатие отменено")

    def compression_complete(self):
        """Завершает процесс сжатия"""
        self.is_processing = False
        self.progress_frame.pack_forget()
        self.compress_button.configure(state="normal")
        self.cancel_button.configure(state="disabled")
        self.output_button.configure(state="normal")
        self.update_compress_button_state()