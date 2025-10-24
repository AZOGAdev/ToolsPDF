from pathlib import Path
import re
from typing import Dict, List, Optional, Set
from config.settings import config
from utils.logger import LogMixin


class FileProcessor(LogMixin):
    """Класс для работы с файлами и их анализа"""

    def __init__(self):
        super().__init__()
        self._processed_cache: Set[str] = set()

    def find_pdf_files(self, folder: Path, recursive: bool = True) -> List[Path]:
        """Поиск PDF файлов в директории"""
        try:
            if not folder.exists():
                self.log_error(f"Директория не существует: {folder}")
                return []

            pattern = "**/*.pdf" if recursive else "*.pdf"
            pdf_files = list(folder.glob(pattern))
            self.log_info(f"Найдено {len(pdf_files)} PDF файлов в {folder}")
            return pdf_files

        except Exception as e:
            self.log_error(f"Ошибка поиска файлов в {folder}: {e}")
            return []

    def extract_notification_code(self, filename: str) -> Optional[str]:
        """Извлечение кода уведомления из имени файла"""
        prefixes = ["СК", "УА", "СППК", "СПД", "РВС", "ПУ", "П", "ГЗУ"]
        pattern = r"(" + "|".join(prefixes) + r")-\d+(\.\d+)?"
        match = re.search(pattern, filename, re.IGNORECASE)

        if match:
            return match.group(0).upper()

        # Поиск числового кода
        match = re.search(r"\b\d{3,}\b", filename)
        return match.group(0) if match else None

    def extract_zepb_number(self, filename: str) -> Optional[str]:
        """Извлечение номера ЗЭПБ из имени файла"""
        pattern = r"з.?э.?п.?б[^\d]*(\d+)"
        match = re.search(pattern, filename, re.IGNORECASE)
        return match.group(1) if match else None

    def is_already_processed(self, filename: str) -> bool:
        """Проверка, был ли файл уже обработан"""
        filename_lower = filename.lower()
        patterns = [
            r"\(с увед\)", r"\(с уведомл\)", r"с увед",
            r"\(with notification\)", r"объединен", r"processed"
        ]
        return any(re.search(pattern, filename_lower) for pattern in patterns)

    def build_file_dict(self, root_folder: Path, recursive: bool = True,
                        file_type: str = "zepb") -> Dict[str, Path]:
        """Построение словаря файлов для быстрого поиска"""
        file_dict = {}

        try:
            pdf_files = self.find_pdf_files(root_folder, recursive)

            for pdf_file in pdf_files:
                filename = pdf_file.name

                # Пропускаем уже обработанные файлы
                if self.is_already_processed(filename):
                    self.log_info(f"Пропущен обработанный файл: {filename}")
                    continue

                # Извлекаем ключ в зависимости от типа
                if file_type == "zepb":
                    key = self.extract_zepb_number(filename)
                else:  # notification
                    key = self.extract_notification_code(filename)

                if key and key not in file_dict:
                    file_dict[key] = pdf_file

            self.log_info(f"Построен словарь {file_type}: {len(file_dict)} записей")

        except Exception as e:
            self.log_error(f"Ошибка построения словаря {file_type}: {e}")

        return file_dict

    def _remove_pattern(self, text: str, pattern: str) -> str:
        """Удаление паттерна из текста"""
        return re.sub(pattern, '', text, flags=re.IGNORECASE).strip()