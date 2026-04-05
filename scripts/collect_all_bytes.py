#!/usr/bin/env python3
"""Собираем ВСЕ байты из Excel."""

import openpyxl

filepath = 'docs/1. Состав команд для конфигурирования (OK).xlsx'
wb = openpyxl.load_workbook(filepath, data_only=True)
ws = wb[wb.sheetnames[0]]

print(f'Лист: {ws.title}')
print(f'Всего строк: {ws.max_row}')
print()

# Собираем ВСЕ значения из колонки A
hex_bytes = []
for row in range(1, ws.max_row + 1):
    cell = ws.cell(row=row, column=1)
    val = cell.value
    
    if val is not None:
        s = str(val).strip()
        # Проверяем что это 2-символьный hex
        if len(s) == 2:
            try:
                byte_val = int(s, 16)
                desc = ws.cell(row=row, column=2).value
                hex_bytes.append({
                    'row': row,
                    'byte': byte_val,
                    'hex': s,
                    'desc': str(desc) if desc else ''
                })
            except ValueError:
                pass

print(f'Найдено байт: {len(hex_bytes)}')
print()

# Показываем первые 15
print('Первые 15 байт:')
for item in hex_bytes[:15]:
    print(f"  Row {item['row']:3d}: 0x{item['byte']:02x} ({item['hex']}) - {item['desc']}")

print()
print('Последние 10 байт:')
for item in hex_bytes[-10:]:
    print(f"  Row {item['row']:3d}: 0x{item['byte']:02x} ({item['hex']}) - {item['desc']}")

# Полный пакет
full_bytes = bytes([item['byte'] for item in hex_bytes])
print(f'\nПолный пакет: {len(full_bytes)} байт')
print(f'Hex: {full_bytes.hex()}')

# Теперь проверяем структуру
from egts.crc import crc8

print('\n=== ЗАГОЛОВОК ===')
print(f'PRV = 0x{full_bytes[0]:02x}')
print(f'SKID = 0x{full_bytes[1]:02x}')
prf_byte = full_bytes[2]
print(f'PRF/RTE/ENA/CMP/PR = 0x{prf_byte:02x}')
print(f'  PRF = {(prf_byte >> 5) & 7}')
print(f'  RTE = {(prf_byte >> 4) & 1}')
print(f'  PR  = {prf_byte & 3}')

hl = full_bytes[3]
print(f'HL = {hl}')

he = full_bytes[4]
print(f'HE = {he}')

fdl = int.from_bytes(full_bytes[5:7], 'little')
print(f'FDL = {fdl}')

pid = int.from_bytes(full_bytes[7:9], 'little')
print(f'PID = {pid}')

pt = full_bytes[9]
print(f'PT = {pt}')

# HCS
hcs_idx = 10  # RTE=0
hcs = full_bytes[hcs_idx]
print(f'HCS = 0x{hcs:02x}')

# Проверяем HCS
calc_hcs = crc8(full_bytes[:hcs_idx])
print(f'Расчётный HCS = 0x{calc_hcs:02x}')
print(f'Совпадает: {hcs == calc_hcs}')

# SFRD
sfrd_start = hcs_idx + 1
sfrd = full_bytes[sfrd_start:]
print(f'\n=== ПОСЛЕ ЗАГОЛОВКА ===')
print(f'Осталось байт: {len(sfrd)}')
print(f'FDL = {fdl}')
print(f'Разница: {len(sfrd) - fdl}')

wb.close()
