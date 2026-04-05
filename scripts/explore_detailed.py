#!/usr/bin/env python3
"""Детальное исследование структуры Excel файла."""

import openpyxl

filepath = 'docs/1. Состав команд для конфигурирования (OK).xlsx'
wb = openpyxl.load_workbook(filepath, data_only=True)

# Берём первый лист
ws = wb[wb.sheetnames[0]]
print(f"Лист: {ws.title}")
print(f"Строк: {ws.max_row}, Колонок: {ws.max_column}")
print()

# Покажем все строки с описанием
print("СТРУКТУРА ПАКЕТА:")
print("=" * 120)

for row in range(1, ws.max_row + 1):
    # Читаем все колонки
    cells = {}
    for col in range(1, ws.max_column + 1):
        val = ws.cell(row=row, column=col).value
        if val is not None:
            cells[col] = str(val).strip()
    
    # Форматируем вывод
    hex_byte = cells.get(1, '')
    field_name = cells.get(2, '')
    field_type = cells.get(3, '')
    description = cells.get(4, '')
    
    if hex_byte or field_name:
        print(f"Row {row:3d}: [{hex_byte:>2s}] {field_name:30s} {field_type:10s} {description}")

wb.close()
