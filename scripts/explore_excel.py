#!/usr/bin/env python3
"""Исследует структуру первого Excel файла."""

import openpyxl
from pathlib import Path

DOCS_DIR = Path(__file__).parent.parent / "docs"
filepath = DOCS_DIR / "1. Состав команд для конфигурирования (OK).xlsx"

wb = openpyxl.load_workbook(str(filepath), data_only=True)
ws = wb.sheetnames[0]
print(f"Первый лист: {ws}")

ws = wb[ws]
print(f"Размеры: {ws.max_row} строк × {ws.max_column} колонок")

# Показываем первые 5 строк
print("\nПервые 5 строк:")
for row_idx, row in enumerate(ws.iter_rows(min_row=1, max_row=5, values_only=False), start=1):
    values = []
    for cell in row:
        if cell.value is not None:
            values.append(f"{cell.coordinate}={cell.value!r}")
    if values:
        print(f"  Строка {row_idx}: {', '.join(values[:10])}")

wb.close()
