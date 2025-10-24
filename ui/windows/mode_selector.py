import customtkinter as ctk
from core.base_app import BaseApp
from config.settings import config
from ui.windows.title_replacer import TitleReplacerApp
from ui.windows.zepb_merger import ZEPBMergerApp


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
        self.root.geometry(f"{config.WINDOW_WIDTH}x{config.WINDOW_HEIGHT}")
        self.root.resizable(False, False)
        self.center_window(self.root)
        # Обработчик закрытия главного окна
        self.root.protocol("WM_DELETE_WINDOW", self.on_close_main)

    def setup_ui(self):
        """Настройка пользовательского интерфейса"""
        main_frame = ctk.CTkFrame(self.root, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=40, pady=40)

        # Заголовок
        title_label = ctk.CTkLabel(
            main_frame,
            text=config.APP_NAME,
            font=ctk.CTkFont(
                family=config.FONT_FAMILY,
                size=config.TITLE_SIZE,
                weight="bold"
            )
        )
        title_label.pack(pady=(20, 10))

        subtitle_label = ctk.CTkLabel(
            main_frame,
            text="Выберите режим работы",
            font=ctk.CTkFont(
                family=config.FONT_FAMILY,
                size=config.SUBTITLE_SIZE
            )
        )
        subtitle_label.pack(pady=(0, 40))

        # Контейнер для режимов
        modes_container = ctk.CTkFrame(main_frame, fg_color="transparent")
        modes_container.pack(fill="both", expand=True, pady=20)

        # Режим 1 - Замена титульных листов
        self.create_mode_frame(
            modes_container,
            "🔀 Замена титульных листов",
            "• Заменяет первую страницу в PDF документах\n• Использует новые титульные листы из указанной папки\n• Сохраняет структуру исходных документов",
            config.PRIMARY_COLOR,
            self.open_title_replacer
        )

        # Режим 2 - Объединение ЗЭПБ
        self.create_mode_frame(
            modes_container,
            "📄 Объединение ЗЭПБ и уведомлений",
            "• Объединяет уведомления с ЗЭПБ документами\n• Автоматически сопоставляет по кодам и номерам\n• Сохраняет правильный порядок страниц",
            config.SUCCESS_COLOR,
            self.open_zepb_merger
        )

        # Кнопка выхода
        exit_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        exit_frame.pack(fill="x", pady=30)

        exit_btn = ctk.CTkButton(
            exit_frame,
            text="Выход",
            command=self.on_close_main,
            fg_color=config.ERROR_COLOR,
            hover_color="#C04B48",
            height=45,
            width=150,
            font=ctk.CTkFont(family=config.FONT_FAMILY, size=config.BODY_SIZE),
            corner_radius=10
        )
        exit_btn.pack()

    def create_mode_frame(self, parent, title, description, color, command):
        """Создание фрейма для режима работы"""
        frame = ctk.CTkFrame(
            parent,
            corner_radius=20,
            border_width=2,
            border_color=color
        )
        frame.pack(fill="x", pady=8, padx=50)

        content = ctk.CTkFrame(frame, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=25, pady=15)

        # Заголовок режима
        title_label = ctk.CTkLabel(
            content,
            text=title,
            font=ctk.CTkFont(
                family=config.FONT_FAMILY,
                size=22,
                weight="bold"
            )
        )
        title_label.pack(anchor="w", pady=(0, 10))

        # Описание
        desc_label = ctk.CTkLabel(
            content,
            text=description,
            font=ctk.CTkFont(family=config.FONT_FAMILY, size=14),
            justify="left"
        )
        desc_label.pack(anchor="w", pady=(0, 20))

        # Кнопка выбора
        btn = ctk.CTkButton(
            content,
            text="Выбрать этот режим",
            command=command,
            height=45,
            font=ctk.CTkFont(
                family=config.FONT_FAMILY,
                size=15,
                weight="bold"
            ),
            corner_radius=10,
            fg_color=color,
            hover_color=self.darken_color(color)
        )
        btn.pack(fill="x", pady=(10, 0))

    def darken_color(self, color: str) -> str:
        """Затемнение цвета для hover эффекта"""
        return color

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