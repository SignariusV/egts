# Changelog

Все изменения в этом проекте будут задокументированы в этом файле.

Формат ведения changelog соответствует [Keep a Changelog](https://keepachangelog.com/ru/1.0.0/),
версионирование — [Semantic Versioning](https://semver.org/lang/ru/).

## [1.0.0] — 2026-04-04

### Добавлено

#### Итерация 1: Базовая библиотека
- `egts/constants.py` — все IntEnum/IntFlag из ГОСТ 33465-2015 (PacketType, ServiceType, ResultCode и др.)
- `egts/exceptions.py` — иерархия исключений (40+ классов: EgtsError, ProtocolError, PacketError и др.)
- `egts/types.py` — 26 функций pack/unpack для типов BYTE, USHORT, UINT, ULONG, SHORT, INT, FLOAT, DOUBLE, BOOLEAN, STRING
- `egts/crc.py` — CRC-8 (poly=0x31, init=0xFF) и CRC-16-CCITT (poly=0x1021, init=0xFFFF) с предвычисленными таблицами
- `egts/transport.py` — EgtsPacket (PT=1), EgtsResponsePacket (PT=0), EgtsSignedAppdataPacket (PT=2)
- `egts/record.py` — EgtsRecord с опциональными полями (OID, EVID, TM) и валидацией флагов RFL

#### Итерация 2: Сервисы
- `egts/services/base.py` — EgtsSubrecord, EgtsService, реестр подзаписей через @register_subrecord
- `egts/services/auth.py` — 8 подзаписей авторизации (RecordResponse, TermIdentity, ModuleData, VehicleData, AuthParams, AuthInfo, ServiceInfo, ResultCodeSubrecord)
- `egts/services/commands.py` — CommandResponse, CommandData (с флагами ACFE/CHSFE)
- `egts/services/teledata.py` — AccelDataSubrecord, TrackDataSubrecord, RawMsdDataSubrecord

#### Итерация 3: Прошивка и eCall
- `egts/services/firmware.py` — ObjectDataHeader, ServicePartData (код 33), ServiceFullData (код 34), FirmwareService
- `egts/services/ecall.py` — AccelDataSubrecord (код 20), RawMsdDataSubrecord (код 40), TrackDataSubrecord (код 62), EcallService
- `egts/constants.py` — добавлены ObjectType, ModuleType

#### Итерация 4: Подписанные пакеты, SMS, AL-ACK
- `egts/transport.py` — исправлен EgtsSignedAppdataPacket (SIGL+SIGD по Таблице 7)
- `egts/sms_pdu.py` — PhoneNumber, SmsPdu, split_egts_packet_for_sms(), combine_sms_parts_to_egts() (Таблицы 8-12)
- `egts/al_ack.py` — AlAckMessage, AlAckResult (Таблица 48)

#### Инструменты
- `scripts/extract_excel_packets.py` — извлечение 51 пакета из 5 Excel файлов
- `scripts/validate_all.py` — валидация пакетов через библиотеку (49/51 валидны)

### Протестировано
- **337 тестов** прошли успешно
- **Coverage: 97%**
- **ruff:** All checks passed
- **mypy:** Новые файлы без ошибок
- **Интеграционные тесты:** 25 тестов с реальными данными из Excel (49 валидных пакетов)

### Исправлено
- EgtsSignedAppdataPacket.unpack() — убран параметр sign_length, SIGL читается из данных
- `_unpack_fields()` сигнатура во всех сервисах — теперь `(data, offset, srl) -> int`
- ObjectDataHeader.size() — корректный размер с разделителем (9 байт без FN)
- PhoneNumber.decode() — корректная очистка trailing 'Ff'

---

## [0.1.0] — 2026-03-28

### Добавлено
- Начальная структура проекта
- Базовые конфигурационные файлы
