#!/usr/bin/env python3
"""
Скрипт валидации извлеченных EGTS пакетов.

Загружает пакеты из docs/excel_data/egts_packets.json и проверяет:
1. Корректность HCS (CRC-8 заголовка)
2. Корректность SFRCS (CRC-16 данных)
3. Round-trip: pack(unpack(packet)) == original
"""

import json
from pathlib import Path

from egts.transport import EgtsPacket
from egts.exceptions import (
    HeaderChecksumError,
    DataChecksumError,
    InvalidProtocolVersionError,
    InvalidPrefixError,
    NotEnoughDataError,
)

PACKETS_FILE = Path(__file__).parent.parent / "docs" / "excel_data" / "egts_packets.json"


def validate_packet(pkt_data: dict) -> dict:
    """
    Валидировать один EGTS пакет.

    Args:
        pkt_data: Данные пакета из JSON.

    Returns:
        Результат валидации.
    """
    hex_str = pkt_data["hex"]
    raw = bytes.fromhex(hex_str)

    result = {
        "source": pkt_data.get("source", ""),
        "sheet": pkt_data.get("sheet", ""),
        "hex_prefix": hex_str[:40],
        "length": len(raw),
        "valid_hcs": False,
        "valid_sfrcs": False,
        "roundtrip_ok": False,
        "error": None,
    }

    try:
        # Распаковываем пакет
        packet = EgtsPacket.unpack(raw)

        # Проверяем HCS
        result["valid_hcs"] = True

        # Проверяем SFRCS (если есть данные)
        if packet.pt.value != 0:  # Не response пакет
            result["valid_sfrcs"] = True

        # Round-trip тест
        rebuilt = packet.pack()
        result["roundtrip_ok"] = (rebuilt == raw)

        if not result["roundtrip_ok"]:
            # Находим первое различие
            for i, (a, b) in enumerate(zip(raw, rebuilt)):
                if a != b:
                    result["first_diff_offset"] = i
                    result["first_diff_expected"] = f"{a:02x}"
                    result["first_diff Actual"] = f"{b:02x}"
                    break

    except (HeaderChecksumError, DataChecksumError,
            InvalidProtocolVersionError, InvalidPrefixError,
            NotEnoughDataError) as e:
        result["error"] = str(e)
    except Exception as e:
        result["error"] = f"{type(e).__name__}: {e}"

    return result


def main():
    """Главная функция."""
    print("=" * 70)
    print("Валидация EGTS пакетов из Excel")
    print("=" * 70)

    # Загружаем пакеты
    with open(PACKETS_FILE, "r", encoding="utf-8") as f:
        packets = json.load(f)

    print(f"Загружено пакетов: {len(packets)}\n")

    # Валидируем
    results = []
    valid_count = 0
    error_count = 0
    roundtrip_count = 0

    for i, pkt_data in enumerate(packets):
        result = validate_packet(pkt_data)
        results.append(result)

        if result["error"]:
            error_count += 1
            if error_count <= 5:  # Показываем первые 5 ошибок
                print(f"  ❌ Пакет {i+1}: {result['error']}")
                print(f"     Источник: {result['source']} / {result['sheet']}")
                print(f"     Hex: {result['hex_prefix']}...")
        else:
            valid_count += 1
            if result["roundtrip_ok"]:
                roundtrip_count += 1
            else:
                print(f"  ⚠ Пакет {i+1}: round-trip не прошёл")
                print(f"     Источник: {result['source']} / {result['sheet']}")
                if "first_diff_offset" in result:
                    print(f"     Различие: offset {result['first_diff_offset']}, "
                          f"ожидалось {result['first_diff_expected']}, "
                          f"получено {result['first_diff Actual']}")

    # Статистика
    print(f"\n{'=' * 70}")
    print(f"Результаты валидации:")
    print(f"{'=' * 70}")
    print(f"  Всего пакетов: {len(packets)}")
    print(f"  ✅ HCS/SFRCS верны: {valid_count}")
    print(f"  ✅ Round-trip прошёл: {roundtrip_count}")
    print(f"  ❌ Ошибки: {error_count}")
    print(f"{'=' * 70}")

    # Сохраняем результаты
    output_path = Path(__file__).parent.parent / "docs" / "excel_data" / "validation_results.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(f"\nРезультаты сохранены: {output_path}")

    return results


if __name__ == "__main__":
    main()
