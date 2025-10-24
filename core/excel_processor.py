import pandas as pd
from pathlib import Path
from typing import List, Dict, Optional
from reportlab.lib.pagesizes import A4, A3, letter
from reportlab.pdfgen import canvas
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib import colors
import tempfile
import os


class ExcelProcessor:
    """Продвинутый процессор для Excel файлов"""

    def __init__(self):
        self.supported_formats = ['.xlsx', '.xls', '.xlsm']

    def read_excel_file(self, file_path: Path) -> Dict[str, pd.DataFrame]:
        """Чтение Excel файла со всеми листами"""
        try:
            return pd.read_excel(file_path, sheet_name=None)
        except Exception as e:
            raise Exception(f"Ошибка чтения файла {file_path.name}: {str(e)}")

    def create_pdf_from_dataframes(self, dataframes: Dict[str, pd.DataFrame],
                                   output_path: Path,
                                   page_size: str = 'A4') -> bool:
        """Создание PDF из нескольких DataFrame"""
        try:
            doc = SimpleDocTemplate(
                str(output_path),
                pagesize=A4 if page_size == 'A4' else letter,
                rightMargin=72,
                leftMargin=72,
                topMargin=72,
                bottomMargin=18
            )

            elements = []
            styles = getSampleStyleSheet()

            for sheet_name, df in dataframes.items():
                # Добавляем заголовок листа
                title_style = ParagraphStyle(
                    'CustomTitle',
                    parent=styles['Heading1'],
                    fontSize=14,
                    spaceAfter=30
                )
                title = Paragraph(f"Лист: {sheet_name}", title_style)
                elements.append(title)

                # Создаем таблицу из DataFrame
                if not df.empty:
                    # Конвертируем DataFrame в список для ReportLab
                    table_data = [df.columns.tolist()] + df.values.tolist()

                    # Создаем таблицу
                    table = Table(table_data, repeatRows=1)
                    table.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                        ('FONTSIZE', (0, 0), (-1, 0), 10),
                        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                        ('FONTSIZE', (0, 1), (-1, -1), 8),
                        ('GRID', (0, 0), (-1, -1), 1, colors.black)
                    ]))

                    elements.append(table)
                    elements.append(Paragraph("<br/><br/>", styles["Normal"]))

            # Собираем документ
            doc.build(elements)
            return True

        except Exception as e:
            print(f"Ошибка создания PDF: {e}")
            return False

    def validate_excel_file(self, file_path: Path) -> Dict[str, any]:
        """Валидация Excel файла"""
        result = {
            'is_valid': True,
            'errors': [],
            'warnings': [],
            'info': {}
        }

        try:
            # Проверка расширения
            if file_path.suffix.lower() not in self.supported_formats:
                result['is_valid'] = False
                result['errors'].append(f"Неподдерживаемый формат: {file_path.suffix}")
                return result

            # Проверка размера файла
            file_size = file_path.stat().st_size / (1024 * 1024)  # MB
            if file_size > 50:  # 50MB лимит
                result['warnings'].append(f"Большой файл: {file_size:.1f}MB")

            # Попытка чтения
            data = self.read_excel_file(file_path)
            result['info']['sheets_count'] = len(data)
            result['info']['sheets_names'] = list(data.keys())

            # Проверка на пустые листы
            empty_sheets = [name for name, df in data.items() if df.empty]
            if empty_sheets:
                result['warnings'].append(f"Пустые листы: {', '.join(empty_sheets)}")

        except Exception as e:
            result['is_valid'] = False
            result['errors'].append(f"Ошибка валидации: {str(e)}")

        return result