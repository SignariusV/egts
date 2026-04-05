#!/usr/bin/env python3
"""
ПРАВИЛЬНЫЙ парсер EGTS пакетов из Excel файлов.

Каждый лист = один полный пакет.
Колонка A = hex байт (каждая строка).
Собираем ВСЕ 2-символьные hex значения из колонки A последовательно.
"""

import json
import sys
from pathlib import Path

try:
    import openpyxl
except ImportError:
    print("Установите openpyxl: pip install openpyxl")
    sys.exit(1)

DOCS_DIR = Path(__file__).parent.parent / "docs"
OUTPUT_DIR = Path(__file__).parent.parent / "docs" / "excel_data"

EXCEL_FILES = [
    "1. Состав команд для конфигурирования (OK).xlsx",
    "2. Передача траектории движения (ОК).xlsx",
    "3. Передача профиля ускорения (ОК).xlsx",
    "4. Передача обновлённого ПО (OK).xlsx",
    "5. Передача настроек для УСВ (OK).xlsx",
]


def is_valid_hex_byte(value) -> bool:
    """Проверить, является ли значение 2-символьным hex."""
    if value is None:
        return False
    s = str(value).strip()
    if len(s) != 2:
        return False
    try:
        val = int(s, 16)
        return 0 <= val <= 255
    except ValueError:
        return False


def extract_packet_from_sheet(ws) -> dict | None:
    """
    Извлечь ОДИН пакет из рабочего листа.
    
    Каждый лист содержит ОДИН полный пакет.
    Собираем ВСЕ валидные hex байты из колонки A последовательно.
    
    Returns:
        Словарь с данными пакета или None.
    """
    sheet_name = ws.title
    packet_bytes = []
    packet_fields = []
    
    # Собираем ВСЕ hex байты из колонки A
    for row_idx in range(1, ws.max_row + 1):
        cell_a = ws.cell(row=row_idx, column=1)
        cell_b = ws.cell(row=row_idx, column=2)
        
        value_a = cell_a.value
        desc_b = str(cell_b.value).strip() if cell_b.value else ""
        
        if is_valid_hex_byte(value_a):
            byte_val = int(str(value_a).strip(), 16)
            packet_bytes.append(byte_val)
            packet_fields.append({
                "row": row_idx,
                "byte": byte_val,
                "hex": str(value_a).strip(),
                "description": desc_b
            })
    
    if len(packet_bytes) < 10:
        return None
    
    # Полный hex пакета
    full_hex = bytes(packet_bytes).hex()
    
    return {
        "hex": full_hex,
        "length": len(packet_bytes),
        "sheet": sheet_name,
        "start_row": 1,
        "end_row": ws.max_row,
        "fields": packet_fields,
    }


def main():
    """Главная функция."""
    print("=" * 80)
    print("ИЗВЛЕЧЕНИЕ EGTS ПАКЕТОВ ИЗ EXCEL (ПРАВИЛЬНЫЙ ПАРСЕР)")
    print("=" * 80)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    all_packets = []
    total_sheets = 0
    sheets_with_packets = 0

    for filename in EXCEL_FILES:
        filepath = DOCS_DIR / filename
        if not filepath.exists():
            print(f"\n⚠ Файл не найден: {filepath}")
            continue

        print(f"\n{'=' * 80}")
        print(f"ФАЙЛ: {filename}")
        print(f"{'=' * 80}")

        try:
            wb = openpyxl.load_workbook(str(filepath), data_only=True)

            for sheet_name in wb.sheetnames:
                ws = wb[sheet_name]
                total_sheets += 1
                
                # Извлекаем пакет
                pkt_data = extract_packet_from_sheet(ws)
                
                if pkt_data:
                    sheets_with_packets += 1
                    print(f"  ✓ Лист '{sheet_name}': {pkt_data['length']} байт")
                    
                    # Добавляем метаданные
                    pkt_data["source_file"] = filename
                    all_packets.append(pkt_data)
                else:
                    print(f"  ✗ Лист '{sheet_name}': пакет не найден или слишком короткий")

            wb.close()

        except Exception as e:
            print(f"  ✗ Ошибка: {e}")
            import traceback
            traceback.print_exc()

    # Сохраняем пакеты
    packets_path = OUTPUT_DIR / "egts_packets.json"
    with open(packets_path, "w", encoding="utf-8") as f:
        json.dump({
            "total_packets": len(all_packets),
            "total_sheets": total_sheets,
            "sheets_with_packets": sheets_with_packets,
            "packets": all_packets
        }, f, indent=2, ensure_ascii=False)
    
    print(f"\n{'=' * 80}")
    print(f"ИТОГО:")
    print(f"  Листов обработано: {total_sheets}")
    print(f"  Листов с пакетами: {sheets_with_packets}")
    print(f"  Всего пакетов: {len(all_packets)}")
    print(f"  Сохранено в: {packets_path}")
    print(f"{'=' * 80}")

    return all_packets


if __name__ == "__main__":
    main()
