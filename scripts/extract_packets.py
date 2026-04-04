#!/usr/bin/env python3
"""
Скрипт для извлечения EGTS пакетов из Excel файлов.

Формат данных Excel:
- Колонка A: hex значения байтов (например '01', '0B', 'FF')
- Нужно собрать последовательность байтов и восстановить пакет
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


def is_hex_string(s: str) -> bool:
    """Проверить, является ли строка hex байтом."""
    if not isinstance(s, str):
        return False
    s = s.strip()
    return len(s) == 2 and all(c in '0123456789abcdefABCDEF' for c in s)


def extract_packet_from_sheet(ws) -> list[dict]:
    """
    Извлечь EGTS пакеты из рабочего листа.

    Читает колонку A последовательно, собирая байты.
    Новый пакет начинается когда находим PRV=0x01.

    Args:
        ws: Рабочий лист.

    Returns:
        Список извлеченных пакетов.
    """
    packets = []
    current_bytes = []
    in_packet = False
    packet_start_row = 0

    for row_idx, row in enumerate(ws.iter_rows(min_row=1, max_col=1, values_only=False), start=1):
        cell = row[0]
        value = cell.value

        if value is None:
            continue

        val_str = str(value).strip()

        # Проверяем hex байт
        if is_hex_string(val_str):
            byte_val = int(val_str, 16)

            # Начало нового пакета
            if byte_val == 0x01 and (not in_packet or len(current_bytes) > 0):
                # Если уже в пакете, сохраняем его
                if in_packet and len(current_bytes) >= 10:
                    packet_hex = bytes(current_bytes).hex()
                    packets.append({
                        "hex": packet_hex,
                        "length": len(current_bytes),
                        "sheet": ws.title,
                        "start_row": packet_start_row,
                        "end_row": row_idx - 1,
                    })

                # Начинаем новый пакет
                current_bytes = [byte_val]
                in_packet = True
                packet_start_row = row_idx
            elif in_packet:
                current_bytes.append(byte_val)

    # Сохраняем последний пакет
    if in_packet and len(current_bytes) >= 10:
        packet_hex = bytes(current_bytes).hex()
        packets.append({
            "hex": packet_hex,
            "length": len(current_bytes),
            "sheet": ws.title,
            "start_row": packet_start_row,
            "end_row": ws.max_row,
        })

    return packets


def main():
    """Главная функция."""
    print("=" * 70)
    print("Извлечение EGTS пакетов из Excel файлов")
    print("=" * 70)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    all_packets = []

    for filename in EXCEL_FILES:
        filepath = DOCS_DIR / filename
        if not filepath.exists():
            print(f"\n⚠ Файл не найден: {filepath}")
            continue

        print(f"\n{'=' * 70}")
        print(f"Файл: {filename}")
        print(f"{'=' * 70}")

        try:
            wb = openpyxl.load_workbook(str(filepath), data_only=True)

            for sheet_name in wb.sheetnames:
                ws = wb[sheet_name]
                packets = extract_packet_from_sheet(ws)

                if packets:
                    print(f"  Лист '{sheet_name}': найдено пакетов: {len(packets)}")
                    for i, pkt in enumerate(packets[:3]):  # Показываем первые 3
                        print(f"    Пакет {i+1}: len={pkt['length']}, строки {pkt['start_row']}-{pkt['end_row']}, hex={pkt['hex'][:60]}...")
                    for pkt in packets:
                        all_packets.append({
                            "source": filename,
                            "sheet": sheet_name,
                            **pkt,
                        })
                else:
                    print(f"  Лист '{sheet_name}': пакетов не найдено")

            wb.close()

        except Exception as e:
            print(f"  Ошибка: {e}")

    # Сохраняем пакеты
    packets_path = OUTPUT_DIR / "egts_packets.json"
    with open(packets_path, "w", encoding="utf-8") as f:
        json.dump(all_packets, f, indent=2, ensure_ascii=False)
    print(f"\n{'=' * 70}")
    print(f"Всего пакетов сохранено: {len(all_packets)}")
    print(f"Файл: {packets_path}")
    print(f"{'=' * 70}")

    return all_packets


if __name__ == "__main__":
    main()
