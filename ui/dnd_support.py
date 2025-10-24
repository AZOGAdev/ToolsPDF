import tkinter as tk
from tkinter import ttk
import os
from typing import Callable, List
import customtkinter as ctk


class DNDHandler:
    """Обработчик drag-and-drop событий для Tkinter"""

    @staticmethod
    def enable_dnd(widget, on_drop_callback: Callable):
        """Включает поддержку drag-and-drop для виджета"""
        try:
            # Регистрируем виджет как цель для drop
            widget.drop_target_register('DND_Files')
            widget.dnd_bind('<<Drop>>', lambda e: on_drop_callback(e.data))

            # Биндим события для визуальной обратной связи
            widget.bind('<Enter>', lambda e: DNDHandler._on_drag_enter(widget))
            widget.bind('<Leave>', lambda e: DNDHandler._on_drag_leave(widget))
            return True
        except Exception:
            # Если DND не поддерживается, возвращаем False
            return False

    @staticmethod
    def _on_drag_enter(widget):
        """Обработчик входа в зону перетаскивания"""
        try:
            if hasattr(widget, 'configure'):
                widget.configure(border_color="#1F6AA5", border_width=3)
        except Exception:
            pass

    @staticmethod
    def _on_drag_leave(widget):
        """Обработчик выхода из зоны перетаскивания"""
        try:
            if hasattr(widget, 'configure'):
                widget.configure(border_color="#3B8ED0", border_width=2)
        except Exception:
            pass

    @staticmethod
    def process_dropped_data(data: str) -> List[str]:
        """Обрабатывает данные из drop события"""
        try:
            # Обрабатываем данные drop (может быть строка с путями)
            files = []
            if data:
                # Убираем фигурные скобки и разделяем пути
                clean_data = data.strip('{}')
                # Разделяем пути (могут быть разделены пробелами)
                potential_files = clean_data.split()

                for path in potential_files:
                    if os.path.exists(path):
                        files.append(path)

            return files
        except Exception:
            return []


class SimpleDragDropFrame(ctk.CTkFrame):
    """Упрощенная версия фрейма с drag-and-drop"""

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
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="#2B2B2B"
        )
        self.drop_text.pack(pady=(0, 8))

        # Вторичный текст
        self.drop_subtext = ctk.CTkLabel(
            self.drop_zone,
            text="Нажмите для выбора PDF файлов или папки",
            font=ctk.CTkFont(size=14),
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

        # Спрашиваем пользователя, что он хочет выбрать
        import tkinter.filedialog as filedialog
        from tkinter import messagebox

        choice = messagebox.askquestion(
            "Выбор файлов",
            "Что вы хотите выбрать?",
            detail="Да - выбрать файлы\nНет - выбрать папку",
            icon="question"
        )

        if choice == 'yes':
            # Выбор файлов
            file_paths = filedialog.askopenfilenames(
                title="Выберите PDF файлы",
                filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
            )
            if file_paths:
                self.on_file_drop(file_paths)
        else:
            # Выбор папки
            folder_path = filedialog.askdirectory(
                title="Выберите папку с PDF файлами"
            )
            if folder_path:
                self.on_folder_drop(folder_path)

    def destroy(self):
        """Безопасное уничтожение компонента"""
        self._is_destroyed = True
        super().destroy()