#!/usr/bin/env python3
"""
Скрипт для парсинга Excel файлов с эталонными данными EGTS.

Извлекает данные из 5 Excel файлов:
1. Состав команд для конфигурирования (OK).xlsx
2. Передача траектории движения (ОК).xlsx
3. Передача профиля ускорения (ОК).xlsx
4. Передача обновлённого ПО (OK).xlsx
5. Передача настроек для УСВ (OK).xlsx

Результат сохраняется в docs/excel_data/ в формате JSON.
"""

import json
import os
import re
import sys
from pathlib import Path

try:
    import openpyxl
except ImportError:
    print("Установите openpyxl: pip install openpyxl")
    sys.exit(1)

# Путь к директории docs
DOCS_DIR = Path(__file__).parent.parent / "docs"
OUTPUT_DIR = Path(__file__).parent.parent / "docs" / "excel_data"

# Список Excel файлов
EXCEL_FILES = [
    "1. Состав команд для конфигурирования (OK).xlsx",
    "2. Передача траектории движения (ОК).xlsx",
    "3. Передача профиля ускорения (ОК).xlsx",
    "4. Передача обновлённого ПО (OK).xlsx",
    "5. Передача настроек для УСВ (OK).xlsx",
]


def find_hex_data(cell_value: str) -> list[str]:
    """
    Найти все hex-данные в ячейке.

    Args:
        cell_value: Значение ячейки.

    Returns:
        Список hex-строк.
    """
    if not cell_value or not isinstance(cell_value, str):
        return []

    # Ищем последовательности hex символов (минимум 4 символа)
    hex_pattern = r'([0-9a-fA-F]{4,})'
    matches = re.findall(hex_pattern, cell_value)
    return [m for m in matches if len(m) >= 4]


def parse_worksheet(ws) -> list[dict]:
    """
    Распарсить рабочий лист Excel.

    Args:
        ws: Рабочий лист openpyxl.

    Returns:
        Список записей с данными.
    """
    records = []

    for row_idx, row in enumerate(ws.iter_rows(min_row=1, values_only=False), start=1):
        record = {"row": row_idx}
        has_data = False

        for col_idx, cell in enumerate(row, start=1):
            col_name = ws.cell(row=1, column=col_idx).value if row_idx > 1 else f"Col{col_idx}"
            if col_name is None:
                col_name = f"Col{col_idx}"

            cell_value = cell.value
            if cell_value is not None:
                record[str(col_name)] = str(cell_value)
                has_data = True

                # Ищем hex-данные
                hex_data = find_hex_data(str(cell_value))
                if hex_data:
                    record[f"hex_data_{col_idx}"] = hex_data

        if has_data:
            records.append(record)

    return records


def parse_excel_file(filepath: Path) -> dict:
    """
    Распарсить Excel файл.

    Args:
        filepath: Путь к файлу.

    Returns:
        Словарь с данными по листам.
    """
    print(f"Парсинг: {filepath.name}")

    wb = openpyxl.load_workbook(str(filepath), data_only=True)
    result = {
        "filename": filepath.name,
        "sheets": {},
    }

    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        records = parse_worksheet(ws)
        result["sheets"][sheet_name] = {
            "title": ws.title,
            "max_row": ws.max_row,
            "max_column": ws.max_column,
            "records": records,
        }
        print(f"  Лист '{sheet_name}': {ws.max_row} строк, {ws.max_column} колонок")

    wb.close()
    return result


def extract_egts_packets(data: dict) -> list[dict]:
    """
    Извлечь пакеты EGTS из распарсенных данных.

    Args:
        data: Данные из Excel.

    Returns:
        Список пакетов EGTS.
    """
    packets = []

    for sheet_name, sheet_data in data.get("sheets", {}).items():
        for record in sheet_data.get("records", []):
            # Ищем поля с hex-данными
            for key, value in record.items():
                if key.startswith("hex_data_"):
                    for hex_str in value:
                        # Пробуем распознать как EGTS пакет
                        try:
                            raw_bytes = bytes.fromhex(hex_str)
                            if len(raw_bytes) >= 10:  # Минимальный размер заголовка
                                packet_info = {
                                    "sheet": sheet_name,
                                    "row": record.get("row", 0),
                                    "hex": hex_str,
                                    "length": len(raw_bytes),
                                    "raw": raw_bytes.hex(),
                                }
                                # Пробуем распознать PRV
                                if raw_bytes[0] == 0x01:
                                    packet_info["prv"] = 1
                                    packet_info["skid"] = raw_bytes[1]
                                    packet_info["pt"] = raw_bytes[8] if len(raw_bytes) > 8 else None
                                packets.append(packet_info)
                        except ValueError:
                            continue

    return packets


def main():
    """Главная функция."""
    print("=" * 60)
    print("Парсинг Excel файлов с эталонными данными EGTS")
    print("=" * 60)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    all_data = {}
    all_packets = []

    for filename in EXCEL_FILES:
        filepath = DOCS_DIR / filename
        if not filepath.exists():
            print(f"⚠ Файл не найден: {filepath}")
            continue

        try:
            data = parse_excel_file(filepath)
            all_data[filename] = data

            # Извлекаем пакеты
            packets = extract_egts_packets(data)
            all_packets.extend(packets)
            print(f"  Найдено пакетов: {len(packets)}\n")

        except Exception as e:
            print(f"  Ошибка: {e}\n")

    # Сохраняем все данные
    all_data_path = OUTPUT_DIR / "all_excel_data.json"
    with open(all_data_path, "w", encoding="utf-8") as f:
        json.dump(all_data, f, indent=2, ensure_ascii=False)
    print(f"\nВсе данные сохранены: {all_data_path}")

    # Сохраняем только пакеты
    packets_path = OUTPUT_DIR / "egts_packets.json"
    with open(packets_path, "w", encoding="utf-8") as f:
        json.dump(all_packets, f, indent=2, ensure_ascii=False)
    print(f"Пакеты сохранены: {packets_path}")

    # Статистика
    print(f"\n{'=' * 60}")
    print(f"Итого файлов: {len(all_data)}")
    print(f"Итого пакетов EGTS: {len(all_packets)}")
    print(f"{'=' * 60}")

    # Выводим информацию о первых пакетах
    if all_packets:
        print("\nПервые 5 пакетов:")
        for i, pkt in enumerate(all_packets[:5]):
            print(f"  {i+1}. len={pkt['length']}, hex={pkt['hex'][:40]}...")

    return all_data, all_packets


if __name__ == "__main__":
    main()
