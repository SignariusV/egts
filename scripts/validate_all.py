#!/usr/bin/env python3
"""Валидация всех извлечённых пакетов."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from egts.transport import EgtsPacket
from egts.exceptions import EgtsError

with open('docs/excel_data/egts_packets.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

print(f"Всего пакетов: {data['total_packets']}")
print("=" * 80)

valid = 0
invalid = 0

for i, pkt in enumerate(data['packets']):
    try:
        raw = bytes.fromhex(pkt['hex'])
        packet = EgtsPacket.unpack(raw)
        valid += 1
        
        # Показываем первые 3
        if i < 3:
            print(f"✓ [{i+1}] {pkt['sheet']:40s} PT={packet.pt}, PID={packet.pid}, FDL={packet.fdl}, SFRD={len(packet.sfrd)}")
        
    except EgtsError as e:
        invalid += 1
        print(f"✗ [{i+1}] {pkt['sheet']:40s} {e}")
    except Exception as e:
        invalid += 1
        print(f"✗ [{i+1}] {pkt['sheet']:40s} {type(e).__name__}: {e}")

print("=" * 80)
print(f"Валидных: {valid}, Невалидных: {invalid}")
