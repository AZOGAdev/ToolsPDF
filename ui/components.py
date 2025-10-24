import customtkinter as ctk
import tkinter as tk
from typing import Callable, Optional, Any, List, Union
from pathlib import Path
from config.settings import config
import os
import tkinter.filedialog as filedialog


class FolderSelector(ctk.CTkFrame):
    """Компонент выбора папки с чекбоксом рекурсивного поиска"""

    def __init__(self, master, label_text: str, variable: tk.StringVar,
                 browse_callback: Callable, recursive_var: Optional[tk.BooleanVar] = None,
                 checkbox_text: str = "", **kwargs):
        super().__init__(master, **kwargs)

        self.variable = variable
        self.browse_callback = browse_callback
        self._is_destroyed = False

        # Метка
        self.label = ctk.CTkLabel(
            self,
            text=label_text,
            font=ctk.CTkFont(family=config.FONT_FAMILY, size=config.BODY_SIZE)
        )
        self.label.pack(anchor="w", pady=(0, 5))

        # Фрейм для поля ввода и кнопки
        entry_frame = ctk.CTkFrame(self, fg_color="transparent")
        entry_frame.pack(fill="x")

        # Поле ввода
        self.entry = ctk.CTkEntry(
            entry_frame,
            textvariable=variable,
            font=ctk.CTkFont(family=config.FONT_FAMILY, size=config.BODY_SIZE - 1),
            height=40
        )
        self.entry.pack(side="left", fill="x", expand=True, padx=(0, 10))

        # Кнопка обзора
        self.browse_btn = ctk.CTkButton(
            entry_frame,
            text="Обзор",
            command=self._on_browse,
            width=100,
            height=40,
            font=ctk.CTkFont(family=config.FONT_FAMILY, size=config.BODY_SIZE)
        )
        self.browse_btn.pack(side="right")

        # Чекбокс рекурсивного поиска
        if recursive_var and checkbox_text:
            self.recursive_checkbox = ctk.CTkCheckBox(
                self,
                text=checkbox_text,
                variable=recursive_var,
                font=ctk.CTkFont(family=config.FONT_FAMILY, size=config.BODY_SIZE - 1),
                command=self._on_checkbox_change
            )
            self.recursive_checkbox.pack(anchor="w", pady=(8, 0))

    def _on_browse(self):
        """Обработчик нажатия кнопки обзора"""
        if not self._is_destroyed:
            self.browse_callback(self.variable)

    def _on_checkbox_change(self):
        """Обработчик изменения чекбокса"""
        pass

    def destroy(self):
        """Безопасное уничтожение компонента"""
        self._is_destroyed = True
        super().destroy()


class FileSelector(ctk.CTkFrame):
    """Компонент для выбора файлов"""

    def __init__(self, master, label_text: str, file_types: List[tuple],
                 variable: tk.StringVar = None, browse_callback: Callable = None,
                 multiple: bool = False, **kwargs):
        super().__init__(master, **kwargs)

        self.file_types = file_types
        self.multiple = multiple
        self.variable = variable or tk.StringVar()
        self.browse_callback = browse_callback
        self._is_destroyed = False

        # Метка
        self.label = ctk.CTkLabel(
            self,
            text=label_text,
            font=ctk.CTkFont(family=config.FONT_FAMILY, size=config.BODY_SIZE)
        )
        self.label.pack(anchor="w", pady=(0, 5))

        # Фрейм для поля ввода и кнопки
        entry_frame = ctk.CTkFrame(self, fg_color="transparent")
        entry_frame.pack(fill="x")

        # Поле ввода
        self.entry = ctk.CTkEntry(
            entry_frame,
            textvariable=self.variable,
            font=ctk.CTkFont(family=config.FONT_FAMILY, size=config.BODY_SIZE - 1),
            height=40,
            placeholder_text="Файл не выбран" if not multiple else "Файлы не выбраны"
        )
        self.entry.pack(side="left", fill="x", expand=True, padx=(0, 10))

        # Кнопка обзора
        self.browse_btn = ctk.CTkButton(
            entry_frame,
            text="Обзор",
            command=self._on_browse,
            width=100,
            height=40,
            font=ctk.CTkFont(family=config.FONT_FAMILY, size=config.BODY_SIZE)
        )
        self.browse_btn.pack(side="right")

    def _on_browse(self):
        """Обработчик нажатия кнопки обзора"""
        if self._is_destroyed:
            return

        if self.multiple:
            file_paths = filedialog.askopenfilenames(filetypes=self.file_types)
            if file_paths:
                self.variable.set("; ".join(file_paths))
                if self.browse_callback:
                    self.browse_callback(file_paths)
        else:
            file_path = filedialog.askopenfilename(filetypes=self.file_types)
            if file_path:
                self.variable.set(file_path)
                if self.browse_callback:
                    self.browse_callback(file_path)

    def get_path(self) -> Union[str, List[str]]:
        """Возвращает выбранный путь"""
        if self.multiple:
            return [path.strip() for path in self.variable.get().split(";") if path.strip()]
        return self.variable.get()

    def destroy(self):
        """Безопасное уничтожение компонента"""
        self._is_destroyed = True
        super().destroy()


class DragDropFrame(ctk.CTkFrame):
    """Упрощенный компонент drag-and-drop с fallback на клик"""

    def __init__(self, master, on_file_drop: Callable, on_folder_drop: Callable,
                 title: str = "Перетащите файлы сюда", **kwargs):
        super().__init__(master, **kwargs)

        self.on_file_drop = on_file_drop
        self.on_folder_drop = on_folder_drop
        self._is_destroyed = False

        self.configure(border_width=2, border_color="#3B8ED0", corner_radius=10)

        self.create_widgets(title)
        self.setup_click_handlers()

    def create_widgets(self, title: str):
        """Создает элементы интерфейса"""
        # Основной контейнер
        self.drop_zone = ctk.CTkFrame(self, fg_color="transparent")
        self.drop_zone.pack(fill="both", expand=True, padx=20, pady=30)

        # Иконка
        self.drop_icon = ctk.CTkLabel(
            self.drop_zone,
            text="📁",
            font=ctk.CTkFont(size=48),
            text_color="#3B8ED0"
        )
        self.drop_icon.pack(pady=(0, 15))

        # Основной текст
        self.drop_text = ctk.CTkLabel(
            self.drop_zone,
            text=title,
            font=ctk.CTkFont(family=config.FONT_FAMILY, size=config.BODY_SIZE + 2, weight="bold"),
            text_color="#2B2B2B"
        )
        self.drop_text.pack(pady=(0, 8))

        # Вторичный текст
        self.drop_subtext = ctk.CTkLabel(
            self.drop_zone,
            text="Нажмите для выбора PDF файлов или папки",
            font=ctk.CTkFont(family=config.FONT_FAMILY, size=config.BODY_SIZE - 1),
            text_color="#7B7B7B"
        )
        self.drop_subtext.pack()

    def setup_click_handlers(self):
        """Настраивает обработчики кликов"""
        # Привязываем клик для выбора файлов
        self.drop_zone.bind("<Button-1>", self.on_click)
        self.drop_icon.bind("<Button-1>", self.on_click)
        self.drop_text.bind("<Button-1>", self.on_click)
        self.drop_subtext.bind("<Button-1>", self.on_click)

    def on_click(self, event):
        """Обрабатывает клик по зоне для выбора файлов"""
        if self._is_destroyed:
            return

        # Показываем диалог выбора файлов
        file_paths = filedialog.askopenfilenames(
            title="Выберите PDF файлы",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        if file_paths:
            self.on_file_drop(file_paths)

    def destroy(self):
        """Безопасное уничтожение компонента"""
        self._is_destroyed = True
        super().destroy()


class LogWidget(ctk.CTkFrame):
    """Виджет для отображения лога выполнения"""

    def __init__(self, master, title: str = "Лог выполнения", height: int = 200, **kwargs):
        super().__init__(master, **kwargs)

        self._is_destroyed = False

        # Заголовок
        self.title_label = ctk.CTkLabel(
            self,
            text=title,
            font=ctk.CTkFont(family=config.FONT_FAMILY, size=config.BODY_SIZE + 2, weight="bold")
        )
        self.title_label.pack(anchor="w", pady=(0, 10))

        # Текстовое поле для лога
        self.text_widget = ctk.CTkTextbox(
            self,
            font=ctk.CTkFont(family="Consolas", size=12),
            height=height
        )
        self.text_widget.pack(fill="both", expand=True)

    def log(self, message: str):
        """Добавление сообщения в лог"""
        if not self._is_destroyed and self.text_widget.winfo_exists():
            try:
                self.text_widget.insert("end", f"{message}\n")
                self.text_widget.see("end")
                self.text_widget.update_idletasks()
            except (tk.TclError, Exception):
                # Виджет уже уничтожен
                pass

    def clear(self):
        """Очистка лога"""
        if not self._is_destroyed and self.text_widget.winfo_exists():
            try:
                self.text_widget.delete("1.0", "end")
            except (tk.TclError, Exception):
                pass

    def destroy(self):
        """Безопасное уничтожение виджета"""
        self._is_destroyed = True
        super().destroy()


class ProgressWidget(ctk.CTkFrame):
    """Виджет отображения прогресса"""

    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)

        self._is_destroyed = False

        self.progress_bar = ctk.CTkProgressBar(self)
        self.progress_bar.pack(fill="x", pady=(0, 10))
        self.progress_bar.set(0)

        self.status_label = ctk.CTkLabel(
            self,
            text="Готов к работе",
            font=ctk.CTkFont(family=config.FONT_FAMILY, size=config.BODY_SIZE)
        )
        self.status_label.pack()

    def update_progress(self, value: float, status: str = ""):
        """Обновление прогресса и статуса"""
        if not self._is_destroyed:
            try:
                self.progress_bar.set(value)
                if status and self.status_label.winfo_exists():
                    self.status_label.configure(text=status)
            except (tk.TclError, Exception):
                # Виджет уже уничтожен
                pass

    def reset(self):
        """Сброс прогресса"""
        if not self._is_destroyed:
            try:
                self.progress_bar.set(0)
                if self.status_label.winfo_exists():
                    self.status_label.configure(text="Готов к работе")
            except (tk.TclError, Exception):
                pass

    def destroy(self):
        """Безопасное уничтожение виджета"""
        self._is_destroyed = True
        super().destroy()


class FileInfoWidget(ctk.CTkFrame):
    """Виджет для отображения информации о выбранных файлах"""

    def __init__(self, master, title: str = "Выбранные файлы", height: int = 120, **kwargs):
        super().__init__(master, **kwargs)

        self._is_destroyed = False
        self.files = []

        # Заголовок с кнопкой очистки
        title_frame = ctk.CTkFrame(self, fg_color="transparent")
        title_frame.pack(fill="x", pady=(0, 10))

        self.title_label = ctk.CTkLabel(
            title_frame,
            text=title,
            font=ctk.CTkFont(family=config.FONT_FAMILY, size=config.BODY_SIZE + 2, weight="bold")
        )
        self.title_label.pack(side="left")

        self.clear_btn = ctk.CTkButton(
            title_frame,
            text="Очистить",
            width=80,
            height=30,
            font=ctk.CTkFont(family=config.FONT_FAMILY, size=config.BODY_SIZE - 1),
            command=self.clear_files,
            state="disabled"
        )
        self.clear_btn.pack(side="right")

        # Текстовое поле для информации о файлах
        self.text_widget = ctk.CTkTextbox(
            self,
            font=ctk.CTkFont(family=config.FONT_FAMILY, size=config.BODY_SIZE - 1),
            height=height
        )
        self.text_widget.pack(fill="both", expand=True)
        self.text_widget.insert("1.0", "Файлы не выбраны")
        self.text_widget.configure(state="disabled")

    def add_files(self, file_paths: List[str]):
        """Добавляет файлы в список"""
        if self._is_destroyed:
            return

        for file_path in file_paths:
            if file_path not in self.files:
                self.files.append(file_path)

        self.update_display()
        self.clear_btn.configure(state="normal")

    def clear_files(self):
        """Очищает список файлов"""
        if self._is_destroyed:
            return

        self.files.clear()
        self.update_display()
        self.clear_btn.configure(state="disabled")

    def update_display(self):
        """Обновляет отображение информации о файлах"""
        if self._is_destroyed:
            return

        self.text_widget.configure(state="normal")
        self.text_widget.delete("1.0", "end")

        if not self.files:
            self.text_widget.insert("1.0", "Файлы не выбраны")
        else:
            total_size = sum(os.path.getsize(f) for f in self.files)

            if len(self.files) == 1:
                file_path = self.files[0]
                file_size = os.path.getsize(file_path) / 1024 / 1024
                self.text_widget.insert(
                    "end",
                    f"Файл: {os.path.basename(file_path)}\n"
                    f"Размер: {file_size:.2f} MB\n"
                    f"Путь: {file_path}"
                )
            else:
                self.text_widget.insert(
                    "end",
                    f"Количество файлов: {len(self.files)}\n"
                    f"Общий размер: {total_size / 1024 / 1024:.2f} MB\n\n"
                    f"Файлы:\n"
                )

                for i, file_path in enumerate(self.files[:10]):  # Показываем первые 10 файлов
                    file_size = os.path.getsize(file_path) / 1024 / 1024
                    self.text_widget.insert("end", f"• {os.path.basename(file_path)} ({file_size:.2f} MB)\n")

                if len(self.files) > 10:
                    self.text_widget.insert("end", f"... и еще {len(self.files) - 10} файлов")

        self.text_widget.configure(state="disabled")

    def get_files(self) -> List[str]:
        """Возвращает список файлов"""
        return self.files.copy()

    def destroy(self):
        """Безопасное уничтожение виджета"""
        self._is_destroyed = True
        super().destroy()


class CompressionSettingsWidget(ctk.CTkFrame):
    """Виджет настроек сжатия PDF"""

    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)

        self._is_destroyed = False

        # Заголовок
        title_label = ctk.CTkLabel(
            self,
            text="Настройки сжатия",
            font=ctk.CTkFont(family=config.FONT_FAMILY, size=config.BODY_SIZE + 2, weight="bold")
        )
        title_label.pack(anchor="w", pady=(0, 15))

        # Уровень сжатия
        compression_frame = ctk.CTkFrame(self, fg_color="transparent")
        compression_frame.pack(fill="x", pady=5)

        ctk.CTkLabel(
            compression_frame,
            text="Уровень сжатия:",
            font=ctk.CTkFont(family=config.FONT_FAMILY, size=config.BODY_SIZE)
        ).pack(side="left")

        self.compression_var = ctk.StringVar(value="medium")
        compression_combo = ctk.CTkComboBox(
            compression_frame,
            values=["low", "medium", "high"],
            variable=self.compression_var,
            width=120,
            font=ctk.CTkFont(family=config.FONT_FAMILY, size=config.BODY_SIZE - 1)
        )
        compression_combo.pack(side="right")

        # Качество изображений
        quality_frame = ctk.CTkFrame(self, fg_color="transparent")
        quality_frame.pack(fill="x", pady=5)

        ctk.CTkLabel(
            quality_frame,
            text="Качество изображений:",
            font=ctk.CTkFont(family=config.FONT_FAMILY, size=config.BODY_SIZE)
        ).pack(side="left")

        self.quality_var = ctk.IntVar(value=85)
        quality_scale = ctk.CTkSlider(
            quality_frame,
            from_=50,
            to=100,
            variable=self.quality_var,
            number_of_steps=50,
            width=150
        )
        quality_scale.pack(side="left", padx=(10, 10))

        self.quality_label = ctk.CTkLabel(
            quality_frame,
            text="85%",
            font=ctk.CTkFont(family=config.FONT_FAMILY, size=config.BODY_SIZE - 1),
            width=40
        )
        self.quality_label.pack(side="left")

        # Привязываем обновление label
        quality_scale.configure(command=self.update_quality_label)

        # Чекбоксы
        self.downscale_var = ctk.BooleanVar(value=True)
        downscale_check = ctk.CTkCheckBox(
            self,
            text="Уменьшать разрешение изображений",
            variable=self.downscale_var,
            font=ctk.CTkFont(family=config.FONT_FAMILY, size=config.BODY_SIZE - 1)
        )
        downscale_check.pack(anchor="w", pady=5)

        self.remove_metadata_var = ctk.BooleanVar(value=True)
        metadata_check = ctk.CTkCheckBox(
            self,
            text="Удалять метаданные",
            variable=self.remove_metadata_var,
            font=ctk.CTkFont(family=config.FONT_FAMILY, size=config.BODY_SIZE - 1)
        )
        metadata_check.pack(anchor="w", pady=5)

    def update_quality_label(self, value):
        """Обновляет label качества изображений"""
        if not self._is_destroyed:
            self.quality_label.configure(text=f"{int(float(value))}%")

    def get_settings(self) -> dict:
        """Возвращает настройки сжатия"""
        return {
            'compression_level': self.compression_var.get(),
            'image_quality': self.quality_var.get(),
            'downscale_images': self.downscale_var.get(),
            'remove_metadata': self.remove_metadata_var.get()
        }

    def destroy(self):
        """Безопасное уничтожение виджета"""
        self._is_destroyed = True
        super().destroy()