#!/usr/bin/env python3
"""
Улучшенный скрипт для извлечения EGTS пакетов из Excel файлов.

Особенности:
- Каждый лист = один пример пакета
- Колонка A = hex байта
- Колонка B = описание поля
- Скрипт собирает ВСЕ байты из колонки A последовательно
- Определяет границы пакетов по описаниям в колонке B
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


def is_hex_byte(value) -> bool:
    """Проверить, является ли значение hex байтом (00-FF)."""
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


def extract_packets_from_sheet_detailed(ws) -> list[dict]:
    """
    Детальное извлечение пакетов с сохранением структуры.
    
    Каждый лист может содержать:
    - Один большой пакет (наиболее часто)
    - Несколько пакетов (разделены пустыми строками или заголовками)
    
    Returns:
        Список пакетов с метаданными.
    """
    packets = []
    current_packet_bytes = []
    current_packet_info = {
        "fields": [],
        "start_row": 0,
        "description": ""
    }
    in_packet = False
    
    # Определяем максимальную строку
    max_row = ws.max_row
    
    print(f"    Лист: '{ws.title}', строк: {max_row}")
    
    for row_idx in range(1, max_row + 1):
        # Читаем колонку A (байт) и B (описание)
        cell_a = ws.cell(row=row_idx, column=1)
        cell_b = ws.cell(row=row_idx, column=2)
        
        value_a = cell_a.value
        desc_b = str(cell_b.value).strip() if cell_b.value else ""
        
        # Проверяем, является ли A hex байтом
        if is_hex_byte(value_a):
            byte_val = int(str(value_a).strip(), 16)
            
            # Начало нового пакета?
            # Новый пакет начинается когда:
            # 1. Первый байт 0x01 (PRV)
            # 2. Или мы уже в пакете и видим второй 0x01 после завершения предыдущего
            if byte_val == 0x01 and not in_packet:
                # Начинаем новый пакет
                in_packet = True
                current_packet_bytes = [byte_val]
                current_packet_info["start_row"] = row_idx
                current_packet_info["fields"].append({
                    "row": row_idx,
                    "byte": byte_val,
                    "description": desc_b
                })
            elif in_packet:
                # Добавляем байт к текущему пакету
                current_packet_bytes.append(byte_val)
                current_packet_info["fields"].append({
                    "row": row_idx,
                    "byte": byte_val,
                    "description": desc_b
                })
                
                # Проверяем конец пакета по описанию
                if any(keyword in desc_b.lower() for keyword in [
                    'конец пакета', 'end of packet', 'sfrcs', 'crc данных',
                    'контрольная сумма данных'
                ]):
                    # Завершаем пакет
                    if len(current_packet_bytes) >= 10:  # Минимальный размер
                        packet_hex = bytes(current_packet_bytes).hex()
                        packets.append({
                            "hex": packet_hex,
                            "length": len(current_packet_bytes),
                            "sheet": ws.title,
                            "start_row": current_packet_info["start_row"],
                            "end_row": row_idx,
                            "fields": current_packet_info["fields"].copy(),
                            "description": current_packet_info.get("description", "")
                        })
                    
                    # Сбрасываем
                    current_packet_bytes = []
                    current_packet_info = {
                        "fields": [],
                        "start_row": 0,
                        "description": ""
                    }
                    in_packet = False
        else:
            # Не hex байт - возможно заголовок или описание
            if in_packet and len(current_packet_bytes) > 0:
                # Возможно пакет завершился
                # Сохраняем если достаточно большой
                if len(current_packet_bytes) >= 10:
                    packet_hex = bytes(current_packet_bytes).hex()
                    packets.append({
                        "hex": packet_hex,
                        "length": len(current_packet_bytes),
                        "sheet": ws.title,
                        "start_row": current_packet_info["start_row"],
                        "end_row": row_idx - 1,
                        "fields": current_packet_info["fields"].copy(),
                        "description": current_packet_info.get("description", "")
                    })
                
                current_packet_bytes = []
                current_packet_info = {
                    "fields": [],
                    "start_row": 0,
                    "description": ""
                }
                in_packet = False
            
            # Сохраняем описание если есть
            if desc_b and "описание" in desc_b.lower():
                current_packet_info["description"] = desc_b
    
    # Если пакет не завершился - сохраняем
    if in_packet and len(current_packet_bytes) >= 10:
        packet_hex = bytes(current_packet_bytes).hex()
        packets.append({
            "hex": packet_hex,
            "length": len(current_packet_bytes),
            "sheet": ws.title,
            "start_row": current_packet_info["start_row"],
            "end_row": max_row,
            "fields": current_packet_info["fields"].copy(),
            "description": current_packet_info.get("description", "")
        })
    
    return packets


def extract_simple_packets(ws) -> list[dict]:
    """
    Простое извлечение: просто собираем ВСЕ байты из колонки A.
    Пытаемся найти ВСЕ пакеты по маркеру PRV=0x01.
    """
    packets = []
    all_bytes = []
    
    # Собираем все hex байты
    for row_idx in range(1, ws.max_row + 1):
        cell_a = ws.cell(row=row_idx, column=1)
        if is_hex_byte(cell_a.value):
            byte_val = int(str(cell_a.value).strip(), 16)
            all_bytes.append((row_idx, byte_val))
    
    if not all_bytes:
        return packets
    
    # Ищем пакеты по маркеру 0x01
    packet_starts = []
    for i, (row, byte_val) in enumerate(all_bytes):
        if byte_val == 0x01:
            # Проверяем, не является ли это частью другого пакета
            # (если предыдущий байт был 0x01 или пакет только начался)
            if i == 0 or all_bytes[i-1][1] == 0x01:
                packet_starts.append(i)
    
    if not packet_starts:
        # Если не нашли маркеры, считаем все данные одним пакетом
        if len(all_bytes) >= 10:
            packet_bytes = [b for _, b in all_bytes]
            packets.append({
                "hex": bytes(packet_bytes).hex(),
                "length": len(packet_bytes),
                "sheet": ws.title,
                "start_row": all_bytes[0][0],
                "end_row": all_bytes[-1][0],
            })
        return packets
    
    # Извлекаем пакеты
    for start_idx in packet_starts:
        start_row = all_bytes[start_idx][0]
        
        # Определяем конец пакета
        if start_idx + 1 < len(packet_starts):
            # Следующий пакет начинается
            end_idx = packet_starts[start_idx + 1]
            packet_bytes = [b for _, b in all_bytes[start_idx:end_idx]]
            end_row = all_bytes[end_idx - 1][0]
        else:
            # Последний пакет - до конца данных
            packet_bytes = [b for _, b in all_bytes[start_idx:]]
            end_row = all_bytes[-1][0]
        
        if len(packet_bytes) >= 10:
            packets.append({
                "hex": bytes(packet_bytes).hex(),
                "length": len(packet_bytes),
                "sheet": ws.title,
                "start_row": start_row,
                "end_row": end_row,
            })
    
    return packets


def main():
    """Главная функция."""
    print("=" * 80)
    print("ИЗВЛЕЧЕНИЕ EGTS ПАКЕТОВ ИЗ EXCEL ФАЙЛОВ (УЛУЧШЕННЫЙ)")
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
                
                # Пробуем оба метода
                packets_detailed = extract_packets_from_sheet_detailed(ws)
                
                if not packets_detailed:
                    # Если детальный метод не сработал, используем простой
                    packets_detailed = extract_simple_packets(ws)
                
                if packets_detailed:
                    sheets_with_packets += 1
                    print(f"  ✓ Найдено пакетов: {len(packets_detailed)}")
                    
                    for i, pkt in enumerate(packets_detailed):
                        print(f"    Пакет {i+1}: len={pkt['length']}, строки {pkt['start_row']}-{pkt['end_row']}")
                        print(f"      Hex: {pkt['hex'][:80]}...")
                        
                        all_packets.append({
                            "source_file": filename,
                            "sheet_name": sheet_name,
                            "packet_index": i,
                            **pkt
                        })
                else:
                    print(f"  ✗ Пакетов не найдено")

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
