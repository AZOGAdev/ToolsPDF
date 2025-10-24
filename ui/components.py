import customtkinter as ctk
import tkinter as tk
from typing import Callable, Optional, Any
from pathlib import Path
from config.settings import config


class FolderSelector(ctk.CTkFrame):
    """Компонент выбора папки с чекбоксом рекурсивного поиска"""

    def __init__(self, master, label_text: str, variable: tk.StringVar,
                 browse_callback: Callable, recursive_var: Optional[tk.BooleanVar] = None,
                 checkbox_text: str = "", **kwargs):
        super().__init__(master, **kwargs)

        self.variable = variable
        self.browse_callback = browse_callback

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
        self.browse_callback(self.variable)

    def _on_checkbox_change(self):
        """Обработчик изменения чекбокса"""
        pass


class LogWidget(ctk.CTkFrame):
    """Виджет для отображения лога выполнения"""

    def __init__(self, master, title: str = "Лог выполнения", height: int = 200, **kwargs):
        super().__init__(master, **kwargs)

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
        self.text_widget.insert("end", f"{message}\n")
        self.text_widget.see("end")
        self.text_widget.update_idletasks()

    def clear(self):
        """Очистка лога"""
        self.text_widget.delete("1.0", "end")


class ProgressWidget(ctk.CTkFrame):
    """Виджет отображения прогресса"""

    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)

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
        self.progress_bar.set(value)
        if status:
            self.status_label.configure(text=status)

    def reset(self):
        """Сброс прогресса"""
        self.progress_bar.set(0)
        self.status_label.configure(text="Готов к работе")