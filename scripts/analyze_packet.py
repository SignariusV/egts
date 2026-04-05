#!/usr/bin/env python3
"""Анализ структуры EGTS пакета из Excel."""

from egts.crc import crc8, crc16

# Первый пакет из Excel
hex_data = '0100000b0021001b0001321a002a00400404331700500000000000000000000000020302696e7465726e65740d'
data = bytes.fromhex(hex_data)

print(f'Всего байт: {len(data)}')
print()

# Парсим заголовок по ГОСТ Таблица 3
print('=== ЗАГОЛОВОК ===')
print(f'Byte 0:  PRV  = 0x{data[0]:02x} = {data[0]}')
print(f'Byte 1:  SKID = 0x{data[1]:02x} = {data[1]}')

prf_byte = data[2]
print(f'Byte 2:  PRF+RTE+ENA+CMP+PR = 0x{prf_byte:02x}')
print(f'         PRF = {(prf_byte >> 5) & 0x07}')
print(f'         RTE = {(prf_byte >> 4) & 1}')
print(f'         ENA = {(prf_byte >> 2) & 0x03}')
print(f'         CMP = {(prf_byte >> 1) & 1}')
print(f'         PR  = {prf_byte & 0x03}')

print(f'Byte 3:  HL   = 0x{data[3]:02x} = {data[3]}')
print(f'Byte 4:  HE   = 0x{data[4]:02x} = {data[4]}')

fdl = int.from_bytes(data[5:7], 'little')
print(f'Byte 5-6: FDL  = 0x{data[5]:02x}{data[6]:02x} = {fdl}')

pid = int.from_bytes(data[7:9], 'little')
print(f'Byte 7-8: PID  = 0x{data[7]:02x}{data[8]:02x} = {pid}')

print(f'Byte 9:  PT   = 0x{data[9]:02x} = {data[9]}')

rte = bool((prf_byte >> 4) & 1)
if rte:
    pra = int.from_bytes(data[10:12], 'little')
    rca = int.from_bytes(data[12:14], 'little')
    ttl = data[14]
    print(f'Byte 10-11: PRA = {pra}')
    print(f'Byte 12-13: RCA = {rca}')
    print(f'Byte 14: TTL = {ttl}')
    hcs_idx = 15
else:
    hcs_idx = 10

print(f'Byte {hcs_idx}:  HCS  = 0x{data[hcs_idx]:02x} = {data[hcs_idx]}')

# Проверяем HCS
header_before_hcs = data[:hcs_idx]
calc_hcs = crc8(header_before_hcs)
print(f'  Расчётный HCS = 0x{calc_hcs:02x}')
print(f'  Совпадает: {calc_hcs == data[hcs_idx]}')

print()
print('=== ДАННЫЕ ПОСЛЕ ЗАГОЛОВКА ===')
sfrd_start = hcs_idx + 1
remaining = len(data) - sfrd_start
print(f'Начало SFRD: байт {sfrd_start}')
print(f'Осталось байт: {remaining}')
print(f'FDL из заголовка: {fdl}')
print(f'Разница: {remaining - fdl}')
print()

# Показываем SFRD
sfrd = data[sfrd_start:]
print(f'SFRD hex ({len(sfrd)} байт):')
for i in range(0, min(len(sfrd), 40), 16):
    hex_part = ' '.join(f'{b:02x}' for b in sfrd[i:i+16])
    ascii_part = ''.join(chr(b) if 32 <= b < 127 else '.' for b in sfrd[i:i+16])
    print(f'  {i:4d}: {hex_part:<48s} {ascii_part}')

print()
print(f'ПРОВЕРКА:')
print(f'  Если SFRCS=0: SFRD={remaining} байт, FDL должно быть {remaining}')
print(f'  Если SFRCS=2: SFRD={remaining-2} байт, FDL должно быть {remaining-2}')
print(f'  Реальный FDL: {fdl}')
print()

# Пытаемся распарсить SFRD как запись
if len(sfrd) >= 2:
    rl = int.from_bytes(sfrd[0:2], 'little')
    print(f'=== ПОПЫТКА ПАРСИНГА SFRD КАК ЗАПИСИ ===')
    print(f'  RL (байты 0-1) = {rl}')
    if rl <= len(sfrd):
        rn = int.from_bytes(sfrd[2:4], 'little')
        rfl = sfrd[4]
        sst = sfrd[-2] if rl == len(sfrd) else sfrd[rl-2]
        rst = sfrd[-1] if rl == len(sfrd) else sfrd[rl-1]
        print(f'  RN = {rn}')
        print(f'  RFL = 0x{rfl:02x} = {rfl:08b}')
        
        # Проверяем флаги
        ssodr = rfl & 1
        sodr = (rfl >> 1) & 1
        ppt = (rfl >> 2) & 1
        mfe = (rfl >> 3) & 1
        evf = (rfl >> 4) & 1
        eobf = (rfl >> 5) & 1
        print(f'    SSODR={ssodr}, SODR={sodr}, PPT={ppt}, MFE={mfe}, EVF={evf}, EOBF={eobf}')
