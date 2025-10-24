import os
import io
import logging
from pathlib import Path
from typing import Dict, List, Union, Optional
import threading
from PyPDF2 import PdfReader, PdfWriter
from PIL import Image

# Правильный импорт PyMuPDF
try:
    import pymupdf as fitz
except ImportError:
    # Fallback для старых версий
    try:
        import fitz
    except ImportError:
        raise ImportError(
            "Требуется установить PyMuPDF. Выполните: pip install PyMuPDF"
        )

from utils.logger import LogMixin

logger = logging.getLogger(__name__)


class PDFCompressor(LogMixin):
    """Класс для сжатия PDF с использованием PyMuPDF (оптимизация изображений)"""

    def __init__(self):
        super().__init__()
        self.compression_levels = {
            'low': 0.9,  # Минимальное сжатие
            'medium': 0.7,  # Баланс качества и размера
            'high': 0.5,  # Максимальное сжатие
        }

    def compress_pdf(self, input_path: Path, output_path: Path,
                     compression_level: str = 'medium', image_quality: int = 85,
                     downscale_images: bool = True) -> Dict[str, Union[bool, int, float, str]]:
        """
        Сжимает PDF файл с сохранением качества используя PyMuPDF
        """
        try:
            self.log_info(f"Сжатие PDF: {input_path.name}")

            if not input_path.exists():
                raise FileNotFoundError(f"Файл не найден: {input_path}")

            # Создаем директорию если не существует
            output_path.parent.mkdir(parents=True, exist_ok=True)

            # Открываем исходный PDF
            doc = fitz.open(str(input_path))
            output_doc = fitz.open()

            compression_factor = self.compression_levels.get(compression_level, 0.7)

            for page_num in range(len(doc)):
                page = doc[page_num]
                output_page = output_doc.new_page(width=page.rect.width, height=page.rect.height)

                # Копируем текст и векторную графику
                output_page.show_pdf_page(output_page.rect, doc, page_num)

                # Обрабатываем изображения
                image_list = page.get_images()
                for img_index, img in enumerate(image_list):
                    self._process_image(doc, page, img, output_page, image_quality,
                                        downscale_images, compression_factor)

            # Сохраняем с оптимизацией
            output_doc.save(str(output_path), garbage=4, deflate=True, clean=True)

            doc.close()
            output_doc.close()

            # Сравниваем размеры
            original_size = input_path.stat().st_size
            compressed_size = output_path.stat().st_size
            compression_ratio = (1 - compressed_size / original_size) * 100

            result = {
                'success': True,
                'original_size': original_size,
                'compressed_size': compressed_size,
                'compression_ratio': compression_ratio,
                'output_path': str(output_path),
                'message': f'Сжатие успешно: {compression_ratio:.1f}%'
            }

            self.log_info(
                f"PDF сжат: {original_size / 1024 / 1024:.2f}MB -> "
                f"{compressed_size / 1024 / 1024:.2f}MB ({compression_ratio:.1f}%)"
            )

            return result

        except Exception as e:
            error_msg = f"Ошибка сжатия {input_path.name}: {e}"
            self.log_error(error_msg)
            return {
                'success': False,
                'error': error_msg,
                'original_size': 0,
                'compressed_size': 0,
                'compression_ratio': 0
            }

    def _process_image(self, doc, page, img, output_page, image_quality,
                       downscale_images, compression_factor):
        """Обрабатывает и оптимизирует изображения в PDF"""
        try:
            xref = img[0]
            pix = fitz.Pixmap(doc, xref)

            if pix.n - pix.alpha < 4:  # Не CMYK
                img_data = pix.tobytes("jpeg", image_quality)

                if downscale_images:
                    with Image.open(io.BytesIO(img_data)) as pil_img:
                        new_width = int(pil_img.width * compression_factor)
                        new_height = int(pil_img.height * compression_factor)

                        if new_width < pil_img.width and new_height < pil_img.height:
                            pil_img = pil_img.resize((new_width, new_height), Image.Resampling.LANCZOS)

                            optimized_data = io.BytesIO()
                            pil_img.save(optimized_data, format='JPEG',
                                         quality=image_quality, optimize=True)
                            img_data = optimized_data.getvalue()

                # Заменяем изображение в PDF
                rect = page.get_image_bbox(img)
                output_page.insert_image(rect, stream=img_data)

            pix = None

        except Exception as e:
            self.log_warning(f"Не удалось обработать изображение: {str(e)}")

    def batch_compress(self, input_folder: Path, output_folder: Path,
                       compression_level: str = 'medium', image_quality: int = 85,
                       downscale_images: bool = True) -> List[Dict]:
        """Пакетное сжатие PDF файлов в папке"""
        results = []

        if not input_folder.exists():
            self.log_error(f"Папка не найдена: {input_folder}")
            return results

        # Создаем выходную папку
        output_folder.mkdir(parents=True, exist_ok=True)

        # Обрабатываем все PDF файлы в папке
        for pdf_file in input_folder.glob("*.pdf"):
            output_path = output_folder / f"compressed_{pdf_file.name}"

            result = self.compress_pdf(pdf_file, output_path, compression_level,
                                       image_quality, downscale_images)
            result['filename'] = pdf_file.name
            results.append(result)

        return results


class PDFProcessor(LogMixin):
    """Класс для операций с PDF файлами используя PyPDF2"""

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


class PDFCompressionManager(LogMixin):
    """Менеджер для управления процессом сжатия PDF"""

    def __init__(self):
        super().__init__()
        self.compressor = PDFCompressor()
        self.current_tasks = {}

    def compress_single_pdf(self, input_path: Path, output_path: Path,
                            compression_level: str = 'medium', image_quality: int = 85,
                            downscale_images: bool = True) -> Dict:
        """Сжатие одиночного PDF файла"""
        task_id = f"compress_{input_path.name}_{id(input_path)}"
        self.current_tasks[task_id] = {'status': 'processing'}

        try:
            result = self.compressor.compress_pdf(input_path, output_path, compression_level,
                                                  image_quality, downscale_images)
            self.current_tasks[task_id] = result
            return result
        except Exception as e:
            error_result = {
                'success': False,
                'error': str(e),
                'task_id': task_id
            }
            self.current_tasks[task_id] = error_result
            return error_result

    def compress_multiple_pdfs(self, file_list: List[Path], output_dir: Path,
                               compression_level: str = 'medium', image_quality: int = 85,
                               downscale_images: bool = True) -> List[Dict]:
        """Сжатие нескольких PDF файлов"""
        results = []

        for input_path in file_list:
            output_path = output_dir / f"compressed_{input_path.name}"
            result = self.compress_single_pdf(input_path, output_path, compression_level,
                                              image_quality, downscale_images)
            results.append(result)

        return results

    def get_compression_stats(self, results: List[Dict]) -> Dict[str, float]:
        """Получение статистики по сжатию"""
        successful = [r for r in results if r.get('success', False)]

        if not successful:
            return {}

        total_original = sum(r.get('original_size', 0) for r in successful)
        total_compressed = sum(r.get('compressed_size', 0) for r in successful)
        total_saved = total_original - total_compressed

        return {
            'total_files': len(successful),
            'total_original_size_mb': total_original / 1024 / 1024,
            'total_compressed_size_mb': total_compressed / 1024 / 1024,
            'average_compression_ratio': (1 - total_compressed / total_original) * 100,
            'total_saved_mb': total_saved / 1024 / 1024,
            'total_saved_bytes': total_saved
        }

    def get_task_status(self, task_id: str) -> Dict:
        """Получение статуса задачи"""
        return self.current_tasks.get(task_id, {'status': 'not_found'})

    def cancel_task(self, task_id: str) -> bool:
        """Отмена задачи"""
        if task_id in self.current_tasks:
            self.current_tasks[task_id] = {'status': 'cancelled'}
            return True
        return False