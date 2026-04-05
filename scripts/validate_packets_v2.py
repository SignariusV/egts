#!/usr/bin/env python3
"""
Скрипт для валидации извлечённых EGTS пакетов.

Для каждого пакета:
1. Пытается распарсить как EgtsPacket
2. Проверяет структуру (PRV, PRF, HCS, SFRCS)
3. Если успешно - пытается распарсить EgtsRecord
4. Сохраняет детальный отчёт с ошибками
"""

import json
import sys
from pathlib import Path

# Добавляем корень проекта в путь
sys.path.insert(0, str(Path(__file__).parent.parent))

from egts.transport import EgtsPacket
from egts.exceptions import (
    EgtsError,
    HeaderChecksumError,
    DataChecksumError,
    InvalidProtocolVersionError,
    InvalidPrefixError,
    UnsupportedPacketTypeError,
    InvalidDataLengthError,
)

INPUT_FILE = Path(__file__).parent.parent / "docs" / "excel_data" / "egts_packets.json"
OUTPUT_FILE = Path(__file__).parent.parent / "docs" / "excel_data" / "validation_results_v2.json"


def validate_packet(pkt_data: dict) -> dict:
    """
    Валидировать один EGTS пакет.
    
    Args:
        pkt_data: Словарь с данными пакета из Excel
        
    Returns:
        Результат валидации
    """
    result = {
        "source_file": pkt_data["source_file"],
        "sheet_name": pkt_data["sheet_name"],
        "packet_index": pkt_data["packet_index"],
        "hex": pkt_data["hex"],
        "length": pkt_data["length"],
        "valid": False,
        "errors": [],
        "parsed": None,
    }
    
    try:
        # Преобразуем hex в байты
        packet_bytes = bytes.fromhex(pkt_data["hex"])
        
        # Проверяем длину
        if len(packet_bytes) < 10:
            result["errors"].append(f"Пакет слишком короткий: {len(packet_bytes)} байт (минимум 10)")
            return result
        
        # Пытаемся распарсить
        packet = EgtsPacket.unpack(packet_bytes)
        
        # Если успешно - сохраняем информацию
        result["valid"] = True
        result["parsed"] = {
            "PRV": packet.prv,
            "SKID": packet.skid,
            "PRF": packet.prf,
            "RTE": packet.rte,
            "ENA": packet.ena,
            "CMP": packet.cmp,
            "PR": packet.pr,
            "HL": packet.hl,
            "HE": packet.he,
            "FDL": packet.fdl,
            "PID": packet.pid,
            "PT": packet.pt,
            "HCS": packet.hcs,
            "has_sfrd": packet.fdl > 0,
            "has_sfrcs": packet.fdl > 0,
        }
        
        # Если есть SFRD, пытаемся распарсить запись
        if packet.fdl > 0 and packet.sfdd:
            from egts.record import EgtsRecord
            
            try:
                record = EgtsRecord.unpack(packet.sfdd)
                result["parsed"]["record"] = {
                    "RL": record.rl,
                    "RN": record.rn,
                    "RFL": record.rfl,
                    "SST": record.sst,
                    "RST": record.rst,
                    "has_oid": record.has_oid(),
                    "has_evid": record.has_evid(),
                    "has_tm": record.has_tm(),
                }
            except Exception as e:
                result["parsed"]["record_error"] = str(e)
        
    except HeaderChecksumError as e:
        result["errors"].append(f"Ошибка HCS: {e}")
    except DataChecksumError as e:
        result["errors"].append(f"Ошибка SFRCS: {e}")
    except InvalidProtocolVersionError as e:
        result["errors"].append(f"Неверная версия протокола: {e}")
    except InvalidPrefixError as e:
        result["errors"].append(f"Неверный префикс: {e}")
    except UnsupportedPacketTypeError as e:
        result["errors"].append(f"Неподдерживаемый тип пакета: {e}")
    except InvalidDataLengthError as e:
        result["errors"].append(f"Неверная длина данных: {e}")
    except EgtsError as e:
        result["errors"].append(f"EGTS ошибка: {e}")
    except Exception as e:
        result["errors"].append(f"Неизвестная ошибка: {type(e).__name__}: {e}")
    
    return result


def main():
    """Главная функция."""
    print("=" * 80)
    print("ВАЛИДАЦИЯ EGTS ПАКЕТОВ ИЗ EXCEL")
    print("=" * 80)
    
    # Загружаем пакеты
    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    packets = data["packets"]
    print(f"\nЗагружено пакетов: {len(packets)}")
    
    # Валидируем каждый пакет
    results = []
    valid_count = 0
    error_count = 0
    error_types = {}
    
    for i, pkt_data in enumerate(packets):
        if (i + 1) % 10 == 0 or i == 0:
            print(f"\nВалидация пакета {i+1}/{len(packets)}...")
        
        result = validate_packet(pkt_data)
        results.append(result)
        
        if result["valid"]:
            valid_count += 1
            print(f"  ✓ {result['sheet_name']}: VALID")
        else:
            error_count += 1
            error_msg = result["errors"][0] if result["errors"] else "Unknown"
            # Группируем по типу ошибки
            error_type = error_msg.split(":")[0]
            error_types[error_type] = error_types.get(error_type, 0) + 1
            print(f"  ✗ {result['sheet_name']}: {error_msg[:60]}")
    
    # Статистика
    print(f"\n{'=' * 80}")
    print("РЕЗУЛЬТАТЫ ВАЛИДАЦИИ:")
    print(f"{'=' * 80}")
    print(f"  Всего пакетов: {len(packets)}")
    print(f"  Валидных: {valid_count}")
    print(f"  С ошибками: {error_count}")
    
    if error_types:
        print(f"\nТипы ошибок:")
        for error_type, count in sorted(error_types.items(), key=lambda x: x[1], reverse=True):
            print(f"  {error_type}: {count}")
    
    # Сохраняем результаты
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump({
            "total": len(packets),
            "valid": valid_count,
            "invalid": error_count,
            "error_types": error_types,
            "results": results,
        }, f, indent=2, ensure_ascii=False)
    
    print(f"\nРезультаты сохранены в: {OUTPUT_FILE}")
    print(f"{'=' * 80}")
    
    # Показываем примеры валидных пакетов
    valid_packets = [r for r in results if r["valid"]]
    if valid_packets:
        print(f"\nПримеры валидных пакетов (первые 3):")
        for r in valid_packets[:3]:
            print(f"\n  {r['sheet_name']} ({r['source_file']})")
            print(f"    Hex: {r['hex'][:80]}...")
            if r.get("parsed"):
                p = r["parsed"]
                print(f"    PT={p.get('PT')}, PID={p.get('PID')}, FDL={p.get('FDL')}")
                if p.get("record"):
                    rec = p["record"]
                    print(f"    Record: SST={rec['SST']}, RST={rec['RST']}, RN={rec['RN']}")
    
    # Показываем примеры ошибок
    invalid_packets = [r for r in results if not r["valid"]]
    if invalid_packets:
        print(f"\nПримеры пакетов с ошибками (первые 3):")
        for r in invalid_packets[:3]:
            print(f"\n  {r['sheet_name']} ({r['source_file']})")
            print(f"    Hex: {r['hex'][:80]}...")
            print(f"    Ошибки: {r['errors']}")
    
    return results


if __name__ == "__main__":
    main()
