from PyPDF2 import PdfReader, PdfWriter
from pathlib import Path
from typing import Optional
import threading
from utils.logger import LogMixin


class PDFProcessor(LogMixin):
    """Класс для операций с PDF файлами"""

    def __init__(self):
        super().__init__()
        self._lock = threading.Lock()

    def replace_first_page(self, title_path: Path, report_path: Path,
                           output_path: Path) -> bool:
        """Замена первой страницы в PDF документе"""
        try:
            with self._lock:
                self.log_info(f"Замена титула: {title_path.name}")

                # Чтение файлов
                title_reader = PdfReader(str(title_path))
                report_reader = PdfReader(str(report_path))

                # Валидация
                if len(title_reader.pages) != 1:
                    self.log_error(f"Титул должен содержать 1 страницу: {title_path.name}")
                    return False

                if len(report_reader.pages) < 2:
                    self.log_error(f"Отчет должен содержать минимум 2 страницы: {report_path.name}")
                    return False

                # Создание нового PDF
                writer = PdfWriter()

                # Добавляем новый титул
                writer.add_page(title_reader.pages[0])

                # Добавляем остальные страницы отчета
                for page in report_reader.pages[1:]:
                    writer.add_page(page)

                # Сохранение
                output_path.parent.mkdir(parents=True, exist_ok=True)

                with open(output_path, 'wb') as f_out:
                    writer.write(f_out)

                self.log_info(f"Успешно создан: {output_path.name}")
                return True

        except Exception as e:
            self.log_error(f"Ошибка замены страницы {title_path.name}: {e}")
            return False

    def merge_pdfs(self, first_pdf: Path, second_pdf: Path,
                   output_path: Path) -> bool:
        """Объединение двух PDF файлов"""
        try:
            with self._lock:
                self.log_info(f"Объединение: {first_pdf.name} + {second_pdf.name}")

                # Чтение файлов
                first_reader = PdfReader(str(first_pdf))
                second_reader = PdfReader(str(second_pdf))

                writer = PdfWriter()

                # Добавляем страницы из первого PDF
                for page in first_reader.pages:
                    writer.add_page(page)

                # Добавляем страницы из второго PDF
                for page in second_reader.pages:
                    writer.add_page(page)

                # Сохранение
                output_path.parent.mkdir(parents=True, exist_ok=True)

                with open(output_path, 'wb') as f_out:
                    writer.write(f_out)

                self.log_info(f"Успешно объединен: {output_path.name}")
                return True

        except Exception as e:
            self.log_error(f"Ошибка объединения {first_pdf.name}: {e}")
            return False

    def get_page_count(self, pdf_path: Path) -> Optional[int]:
        """Получение количества страниц в PDF"""
        try:
            with PdfReader(str(pdf_path)) as reader:
                return len(reader.pages)
        except Exception as e:
            self.log_error(f"Ошибка чтения {pdf_path.name}: {e}")
            return None