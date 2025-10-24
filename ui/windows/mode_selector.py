import customtkinter as ctk
from tkinter import messagebox

from core.base_app import BaseApp
from config.settings import config
from ui.windows.title_replacer import TitleReplacerApp
from ui.windows.zepb_merger import ZEPBMergerApp
from ui.windows.excel_to_pdf import ExcelToPDFConverter
from ui.windows.unloading_app import UnloadingApp
from ui.windows.pdf_compressor import PDFCompressorApp


class ModeSelectorApp(BaseApp):
    """Главное окно выбора режима работы"""

    def __init__(self):
        super().__init__()
        self.root = ctk.CTk()
        self.setup_window()
        self.setup_ui()

        # Список открытых окон
        self.open_windows = []

    def setup_window(self):
        """Настройка главного окна"""
        self.root.title(config.APP_NAME)
        self.root.geometry("1400x900")
        self.root.resizable(False, False)
        self.center_window(self.root)
        # Обработчик закрытия главного окна
        self.root.protocol("WM_DELETE_WINDOW", self.on_close_main)

    def setup_ui(self):
        """Настройка пользовательского интерфейса"""
        # Устанавливаем красивую цветовую тему
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        # Основной контейнер с прокруткой
        main_container = ctk.CTkFrame(self.root, fg_color="transparent")
        main_container.pack(fill="both", expand=True)

        # Создаем Frame с прокруткой (убираем несуществующий параметр)
        self.scrollable_frame = ctk.CTkScrollableFrame(
            main_container,
            fg_color="transparent"
        )
        self.scrollable_frame.pack(fill="both", expand=True, padx=0, pady=0)

        # Содержимое с увеличенными паддингами
        content_frame = ctk.CTkFrame(self.scrollable_frame, fg_color="transparent")
        content_frame.pack(fill="both", expand=True, padx=50, pady=40)

        # Заголовок приложения
        header_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 40))

        title_label = ctk.CTkLabel(
            header_frame,
            text=config.APP_NAME,
            font=ctk.CTkFont(
                family="Segoe UI",
                size=36,
                weight="bold"
            ),
            text_color="#2C3E50"
        )
        title_label.pack(pady=(0, 10))

        subtitle_label = ctk.CTkLabel(
            header_frame,
            text="Выберите режим работы",
            font=ctk.CTkFont(
                family="Segoe UI",
                size=20
            ),
            text_color="#7F8C8D"
        )
        subtitle_label.pack()

        # Контейнер для карточек режимов
        self.setup_modes_cards(content_frame)

        # Кнопка выхода
        exit_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        exit_frame.pack(fill="x", pady=(50, 0))

        exit_btn = ctk.CTkButton(
            exit_frame,
            text="Выход",
            command=self.on_close_main,
            fg_color="#E74C3C",
            hover_color="#C0392B",
            height=50,
            width=140,
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
            corner_radius=12,
            border_width=0
        )
        exit_btn.pack()

    def setup_modes_cards(self, parent):
        """Создание современных карточек режимов"""
        # Основной контейнер для карточек
        cards_container = ctk.CTkFrame(parent, fg_color="transparent")
        cards_container.pack(fill="both", expand=True)

        # Данные о режимах
        modes_data = [
            {
                "title": "Замена титульных листов",
                "description": "Заменяет первую страницу в PDF документах. Использует новые титульные листы из указанной папки.",
                "color": "#3498DB",
                "hover_color": "#2980B9",
                "icon": "🔄",
                "command": self.open_title_replacer,
                "enabled": True,
                "status": "Доступно"
            },
            {
                "title": "Выгрузка по графикам",
                "description": "Загрузка данных из графиков обследования. Фильтрация по статусу выгрузки. Автоматический поиск в структуре папок.",
                "color": "#E67E22",
                "hover_color": "#D35400",
                "icon": "📋",
                "command": self.open_unloading_app,
                "enabled": False,
                "status": "В разработке"
            },
            {
                "title": "Сжатие PDF",
                "description": "Уменьшение размера PDF файлов без потери качества. Оптимизация изображений и шрифтов.",
                "color": "#1ABC9C",
                "hover_color": "#16A085",
                "icon": "📦",
                "command": self.open_pdf_compressor,
                "enabled": True,
                "status": "Доступно"
            },
            {
                "title": "Объединение ЗЭПБ",
                "description": "Объединяет уведомления с ЗЭПБ документами. Автоматически сопоставляет по кодам и номерам.",
                "color": "#27AE60",
                "hover_color": "#229954",
                "icon": "📑",
                "command": self.open_zepb_merger,
                "enabled": True,
                "status": "Доступно"
            },
            {
                "title": "Конвертация Excel в PDF",
                "description": "Конвертирует Excel файлы в PDF формат. Поддержка .xlsx, .xls, .xlsm. Drag & Drop для быстрой загрузки.",
                "color": "#9B59B6",
                "hover_color": "#8E44AD",
                "icon": "📊",
                "command": self.open_excel_converter,
                "enabled": False,
                "status": "В разработке"
            },
            {
                "title": "Подписание PDF",
                "description": "Добавление электронной подписи в PDF документы. Поддержка графической подписи и текстовых штампов.",
                "color": "#F39C12",
                "hover_color": "#E67E22",
                "icon": "✍️",
                "command": self.open_pdf_signer,
                "enabled": False,
                "status": "В разработке"
            }
        ]

        # Создаем карточки в ряд с переносом
        row_frame = None
        for i, mode in enumerate(modes_data):
            if i % 2 == 0:
                row_frame = ctk.CTkFrame(cards_container, fg_color="transparent")
                row_frame.pack(fill="x", pady=15)

            self.create_modern_card(row_frame, mode, i % 2)

    def create_modern_card(self, parent, mode_data, col):
        """Создание современной карточки режима"""
        card_frame = ctk.CTkFrame(
            parent,
            corner_radius=20,
            border_width=3,  # Цветная обводка вместо верхней полосы
            border_color=mode_data["color"],
            fg_color="white",
            height=260,  # Оптимальная высота для кнопок
            width=600
        )
        card_frame.pack(side="left", fill="both", expand=True, padx=15, pady=10)
        card_frame.pack_propagate(False)

        # Внутренний контент
        content_frame = ctk.CTkFrame(card_frame, fg_color="transparent")
        content_frame.pack(fill="both", expand=True, padx=25, pady=25)

        # Верхняя строка с иконкой и статусом
        top_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        top_frame.pack(fill="x", pady=(0, 20))

        # Иконка
        icon_label = ctk.CTkLabel(
            top_frame,
            text=mode_data["icon"],
            font=ctk.CTkFont(size=32),
            text_color=mode_data["color"]
        )
        icon_label.pack(side="left")

        # Статус
        status_color = "#27AE60" if mode_data["enabled"] else "#95A5A6"
        status_label = ctk.CTkLabel(
            top_frame,
            text=mode_data["status"],
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            text_color=status_color
        )
        status_label.pack(side="right")

        # Заголовок
        title_label = ctk.CTkLabel(
            content_frame,
            text=mode_data["title"],
            font=ctk.CTkFont(
                family="Segoe UI",
                size=22,
                weight="bold"
            ),
            text_color="#2C3E50",
            anchor="w",
            justify="left"
        )
        title_label.pack(anchor="w", fill="x", pady=(0, 15))

        # Описание
        desc_label = ctk.CTkLabel(
            content_frame,
            text=mode_data["description"],
            font=ctk.CTkFont(
                family="Segoe UI",
                size=15
            ),
            text_color="#7F8C8D",
            wraplength=500,
            anchor="w",
            justify="left"
        )
        desc_label.pack(anchor="w", fill="x", pady=(0, 25))

        # Большая кнопка
        if mode_data["enabled"]:
            btn = ctk.CTkButton(
                content_frame,
                text="Выбрать режим",
                command=mode_data["command"],
                height=55,  # Увеличил высоту кнопки
                font=ctk.CTkFont(
                    family="Segoe UI",
                    size=16,  # Увеличил размер шрифта
                    weight="bold"
                ),
                corner_radius=12,
                fg_color=mode_data["color"],
                hover_color=mode_data["hover_color"],
                border_width=0
            )
            btn.pack(fill="x", pady=(10, 0))
        else:
            btn = ctk.CTkButton(
                content_frame,
                text="Скоро будет",
                height=55,  # Увеличил высоту кнопки
                font=ctk.CTkFont(
                    family="Segoe UI",
                    size=16  # Увеличил размер шрифта
                ),
                corner_radius=12,
                fg_color="#ECF0F1",
                hover_color="#ECF0F1",
                text_color="#95A5A6",
                state="disabled",
                border_width=0
            )
            btn.pack(fill="x", pady=(10, 0))

    def open_title_replacer(self):
        """Открытие окна замены титульных листов"""
        self.root.withdraw()
        app = TitleReplacerApp(self)
        self.open_windows.append(app)
        app.run()

    def open_zepb_merger(self):
        """Открытие окна объединения ЗЭПБ"""
        self.root.withdraw()
        app = ZEPBMergerApp(self)
        self.open_windows.append(app)
        app.run()

    def open_excel_converter(self):
        """Открытие окна конвертации Excel в PDF"""
        self.root.withdraw()
        app = ExcelToPDFConverter(self)
        self.open_windows.append(app)
        app.run()

    def open_unloading_app(self):
        """Открытие окна выгрузки по графикам"""
        self.root.withdraw()
        app = UnloadingApp(self)
        self.open_windows.append(app)
        app.run()

    def open_pdf_compressor(self):
        """Открытие окна сжатия PDF"""
        try:
            self.root.withdraw()
            app = PDFCompressorApp(self)  # Передаем только self (mode_selector)
            self.open_windows.append(app)
            # Не вызываем app.run() - окно запускается автоматически как Toplevel
        except Exception as e:
            self.log_error(f"Ошибка при открытии окна сжатия PDF: {e}")
            messagebox.showerror("Ошибка", f"Не удалось открыть окно сжатия PDF: {str(e)}")
            self.root.deiconify()

    def open_pdf_signer(self):
        """Открытие окна подписания PDF"""
        messagebox.showinfo("Информация", "Режим подписания PDF находится в разработке")

    def show_selector(self):
        """Показать главное окно"""
        self.root.deiconify()

    def on_close_main(self):
        """Полное закрытие приложения"""
        self.log_info("Закрытие приложения")

        # Останавливаем все процессы
        self.is_processing = False

        # Закрываем все дочерние окна
        for window in self.open_windows:
            try:
                if hasattr(window, 'is_processing'):
                    window.is_processing = False
                if hasattr(window, 'root') and window.root.winfo_exists():
                    window.root.destroy()
            except Exception as e:
                self.log_error(f"Ошибка при закрытии окна: {e}")

        # Закрываем главное окно
        self.root.quit()
        self.root.destroy()

    def run(self):
        """Запуск приложения"""
        self.log_info("Запуск приложения")
        self.root.mainloop()