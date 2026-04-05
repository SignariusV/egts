#!/usr/bin/env python3
"""Анализ нескольких пакетов из Excel для понимания структуры."""

import json

# Загружаем пакеты
with open('docs/excel_data/egts_packets.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

print("Анализ первых 10 пакетов:")
print("=" * 80)

for i, pkt_info in enumerate(data['packets'][:10]):
    hex_data = pkt_info['hex']
    raw = bytes.fromhex(hex_data)
    
    print(f"\nПакет {i+1}: {pkt_info['sheet_name']}")
    print(f"  Всего байт: {len(raw)}")
    
    # Парсим заголовок
    prv = raw[0]
    skid = raw[1]
    prf_byte = raw[2]
    hl = raw[3]
    he = raw[4]
    fdl = int.from_bytes(raw[5:7], 'little')
    pid = int.from_bytes(raw[7:9], 'little')
    pt = raw[9]
    
    rte = bool((prf_byte >> 4) & 1)
    header_size = hl  # HL включает HCS
    
    print(f"  HL={hl}, FDL={fdl}, PID={pid}, PT={pt}, RTE={rte}")
    
    # Сколько байт должно быть по FDL
    expected_total = header_size + fdl
    actual_remaining = len(raw) - header_size
    
    print(f"  Ожидаемо всего: {expected_total} (HL={header_size} + FDL={fdl})")
    print(f"  Реально всего: {len(raw)}")
    print(f"  После заголовка: {actual_remaining} байт")
    print(f"  Разница: {len(raw) - expected_total} байт")
    
    # Проверяем последние байты
    if len(raw) >= header_size:
        last_bytes = raw[header_size:]
        print(f"  Последние 4 байта: {last_bytes[-4:].hex(' ')}")
