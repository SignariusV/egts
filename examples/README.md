# Примеры использования EGTS Protocol Library

Примеры создания, разбора и транспорта пакетов протокола EGTS (ГОСТ 33465-2015).

## Структура

| Файл | Описание |
|------|----------|
| [`basic_usage.py`](basic_usage.py) | Базовое создание и парсинг транспортного пакета |
| [`parse_real_packets.py`](parse_real_packets.py) | Разбор 51 пакета из эталонного набора Excel-файлов |
| [`create_service_records.py`](create_service_records.py) | Создание подзаписей всех сервисов |
| [`sms_transport.py`](sms_transport.py) | EGTS-over-SMS: разбиение, сборка, PDU-кодирование |

## Запуск

```bash
# Из корня проекта
python examples/basic_usage.py
python examples/parse_real_packets.py
python examples/create_service_records.py
python examples/sms_transport.py
```

## Эталонный набор данных

Пакеты извлечены из 5 Excel-файлов ГОСТ 33465-2015:

| Файл | Пакетов | Типы сервисов |
|------|---------|---------------|
| `1. Состав команд для конфигурирования.xlsx` | 12 | GPRS APN, CT_COMCONF, SERVER_ADDRESS, UNIT_ID, TERM_IDENTITY, VEHICLE_DATA |
| `2. Передача траектории движения.xlsx` | 12 | TRACK_DATA, TERM_IDENTITY, VEHICLE_DATA |
| `3. Передача профиля ускорения.xlsx` | 11 | ACCEL_DATA, TERM_IDENTITY, VEHICLE_DATA |
| `4. Передача обновлённого ПО.xlsx` | 310 | SERVICE_PART_DATA (фрагменты прошивки) |
| `5. Передача настроек для УСВ.xlsx` | 11 | COMMAND_DATA, TERM_IDENTITY, VEHICLE_DATA |

Извлечённые данные: `docs/packet_examples.json` (51 компактный пакет с исправленными CRC).

## Быстрый старт

### Создание пакета

```python
from egts import EgtsPacket, EgtsRecord, ServiceType, PacketType
from egts.services import TeledataService
from egts.services.ecall import TrackDataSubrecord, TrackDataStructure

# Подзапись — данные траектории
track = TrackDataSubrecord(
    sa=1,
    atm=1617206400,
    tds=[TrackDataStructure(ln=55755826, lg=37617300, val=0x01)],
)

# Сервисная запись
service = TeledataService()
record = service.create_record([track], rn=1)

# Транспортный пакет
packet = EgtsPacket(
    header_length=11, pid=1, pt=PacketType.PT_AP, records=[record],
)

# Упаковка
packed = packet.pack()
print(packed.hex())
```

### Разбор пакета из эталонного набора

```python
from egts import EgtsPacket

hex_data = "0100000B0019001100015612002000400404330F00500000000000000000000000011501DCBE"
raw = bytes.fromhex(hex_data)

packet, _ = EgtsPacket.unpack(raw)
print(f"PT: {packet.pt}, PID: {packet.pid}")

for rec in packet.records:
    print(f"  Запись: RN={rec.rn}, SST={rec.sst}")
    for sr in rec.subrecords:
        print(f"    {type(sr).__name__}")
```

### EGTS over SMS

```python
from egts import split_egts_packet_for_sms, combine_sms_parts_to_egts

# Разбиение
parts = split_egts_packet_for_sms(packed)
print(f"SMS-частей: {len(parts)}")

# Сборка
combined = combine_sms_parts_to_egts(parts)
assert combined == packed
```
