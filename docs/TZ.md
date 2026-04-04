
# Техническое задание (ТЗ)
## Python-библиотека EGTS Protocol (ГОСТ 33465-2015)

**Версия ТЗ:** 2.0 — Полная (с описанием всего пути разработки)  
**Дата:** 4 апреля 2026 г.  
**Статус:** Утверждено  

---

# СОДЕРЖАНИЕ

1. [Общие сведения](#1-общие-сведения)
2. [Цели и задачи](#2-цели-и-задачи)
3. [Нормативные ссылки](#3-нормативные-ссылки)
4. [Термины и определения](#4-термины-и-определения)
5. [Архитектура системы](#5-архитектура-системы)
6. [Полный план разработки — пошагово](#6-полный-план-разработки--пошагово)
   - Фаза 1: Инициализация проекта
   - Фаза 2: Константы и перечисления
   - Фаза 3: Иерархия исключений
   - Фаза 4: Типы данных (упаковка/распаковка)
   - Фаза 5: CRC-8 и CRC-16-CCITT
   - Фаза 6: Пакеты транспортного уровня
   - Фаза 7: Записи уровня поддержки услуг
   - Фаза 8: Тестирование итерации 1
   - Фаза 9: Ревью и исправление багов
   - Фаза 10: Документация и примеры
   - Фаза 11: Базовый класс сервисов
   - Фаза 12: Сервис авторизации
   - Фаза 13: Сервис команд
   - Фаза 14: Сервис телематических данных
   - Фаза 15: Валидация на Excel-данных
   - Фаза 16: Исправления и полировка
7. [Требования к оставшимся итерациям](#7-требования-к-оставшимся-итерациям)
   - Итерация 3: Сервис прошивки и eCall
   - Итерация 4: Подписанные пакеты и SMS
   - Итерация 5: Релиз v1.0.0
8. [Требования к тестированию](#8-требования-к-тестированию)
9. [Требования к документации](#9-требования-к-документации)
10. [Требования к качеству кода](#10-требования-к-качеству-кода)
11. [Паттерны проектирования](#11-паттерны-проектирования)
12. [Критерии приёмки](#12-критерии-приёмки)
13. [Порядок разработки](#13-порядок-разработки)

---

# 1. ОБЩИЕ СВЕДЕНИЯ

## 1.1. Наименование проекта

**EGTS Protocol Library** — Python-библиотека для работы с протоколом EGTS (ГОСТ 33465-2015).

## 1.2. Основание для разработки

ГОСТ 33465-2015 «Глобальная навигационная спутниковая система. Система экстренного реагирования при авариях. Протокол обмена данными между устройством/системой вызова экстренных оперативных служб и инфраструктурой системы экстренного реагирования при авариях».

## 1.3. Назначение

Библиотека предназначена для **создания** и **парсинга** пакетов протокола EGTS, используемого в системах ЭРА-ГЛОНАСС (Россия), ЭРА-РБ (Беларусь), ЭВАК (Казахстан) и eCall (Европа).

## 1.4. Окружение

- **Язык:** Python 3.12+
- **ОС:** Кроссплатформенная (Windows, Linux, macOS)
- **Зависимости:** crccheck >= 1.3.1
- **Dev-зависимости:** pytest, pytest-cov, mypy, ruff

## 1.5. Структура каталогов (итоговая)

```
egts/
├── egts/
│   ├── __init__.py           # Публичный API
│   ├── constants.py           # Все IntEnum/IntFlag из ГОСТа
│   ├── exceptions.py          # Иерархия исключений (40+ классов)
│   ├── types.py               # Функции упаковки/распаковки типов
│   ├── crc.py                 # CRC-8 и CRC-16-CCITT
│   ├── transport.py           # Пакеты транспортного уровня
│   ├── record.py              # Записи уровня поддержки услуг
│   └── services/
│       ├── base.py            # Базовый класс сервиса
│       ├── auth.py            # Сервис авторизации
│       ├── commands.py        # Сервис команд
│       └── teledata.py        # Сервис телематических данных
├── tests/
│   ├── conftest.py            # Общие фикстуры
│   ├── test_constants.py
│   ├── test_exceptions.py
│   ├── test_types.py
│   ├── test_crc.py
│   ├── test_packet.py
│   ├── test_record.py
│   └── test_services/
│       ├── test_base.py
│       ├── test_auth.py
│       ├── test_commands.py
│       └── test_teledata.py
├── docs/
│   ├── gost33465.md           # Полный текст ГОСТа (источник истины)
│   ├── excel_json/            # Эталонные данные из Excel
│   └── services/              # Документация сервисов
├── examples/
│   ├── 01_basic_types.py
│   ├── 02_crc.py
│   ├── 03_transport_packet.py
│   ├── 04_service_record.py
│   ├── 05_full_auth_packet.py
│   ├── 06_response_packet.py
│   └── 07_command_gprs_apn.py
├── pyproject.toml
├── README.md
├── CHANGELOG.md
└── .gitignore
```

---

# 2. ЦЕЛИ И ЗАДАЧИ

## 2.1. Главная цель

Создать полнофункциональную, тщательно протестированную Python-библиотеку для **создания** и **парсинга** пакетов EGTS, полностью соответствующую ГОСТ 33465-2015.

## 2.2. Ключевые задачи

1. **Битовая идентичность** — создаваемые пакеты должны байт-в-байт совпадать с эталонными данными из `docs/excel_json/`
2. **Обратный парсинг** — парсинг эталонных данных должен давать те же значения полей, что указаны в JSON
3. **Полнота** — реализация всех 5 сервисов и всех типов пакетов
4. **Надёжность** — покрытие тестами ≥ 95%, все граничные случаи
5. **Документированность** — полная документация API и примеры использования

## 2.3. Ключевой критерий корректности

> **Ключевой критерий:** парсинг и создание пакетов должны совпадать с эталонными данными из `docs/excel_json/` **буквально**, байт-в-байт. Если в эталонных данных обнаружена ошибка, она должна быть строго подтверждена или опровергнута текстом ГОСТа (`docs/gost33465.md`). Расхождения допускаются только при наличии явного противоречия между Excel-данными и ГОСТом, и такие случаи должны быть задокументированы.

---

# 3. НОРМАТИВНЫЕ ССЫЛКИ

| Документ | Описание |
|----------|----------|
| ГОСТ 33465-2015 | Основной стандарт протокола EGTS |
| ГОСТ 33464-2015 | Общие технические требования УСВ |
| docs/gost33465.md | Полный текст ГОСТа в проекте |
| docs/excel_json/ | Эталонные данные из Excel-файлов |

---

# 4. ТЕРМИНЫ И ОПРЕДЕЛЕНИЯ

| Термин | Определение |
|--------|-------------|
| **УСВ** | Устройство/система вызова экстренных оперативных служб |
| **ТП** | Телематическая платформа |
| **ПТУ** | Протокол транспортного уровня |
| **ППУ** | Протокол уровня поддержки услуг |
| **SFRD** | Services Frame Data — данные уровня поддержки услуг |
| **HCS** | Header Check Sum — контрольная сумма заголовка |
| **SFRCS** | Services Frame Data Check Sum — контрольная сумма данных |
| **SDR** | Service Data Record — запись данных сервиса |
| **TID** | Terminal Identifier — идентификатор терминала |
| **МНД** | Минимальный набор данных |

---

# 5. АРХИТЕКТУРА СИСТЕМЫ

## 5.1. Уровневая архитектура

```
┌──────────────────────────────────────────────┐
│           Уровень приложений                  │
│  (сервисы: auth, commands, teledata, ...)    │
├──────────────────────────────────────────────┤
│        Уровень поддержки услуг (ППУ)          │
│  (EgtsRecord — записи с подзаписями)          │
├──────────────────────────────────────────────┤
│         Транспортный уровень (ПТУ)            │
│  (EgtsPacket, EgtsResponsePacket)             │
├──────────────────────────────────────────────┤
│         Базовый уровень                       │
│  (типы, CRC, константы, исключения)           │
└──────────────────────────────────────────────┘
```

---

# 6. ПОЛНЫЙ ПЛАН РАЗРАБОТКИ — ПОШАГОВО

> Данный раздел описывает **полный путь разработки с нуля** — каждый шаг с критериями приёмки, методом тестирования и ожидаемым результатом.

---

## Фаза 1: Инициализация проекта

**Коммит:** `feat: initialize project structure`

### Шаг 1.1. Создать структуру каталогов

**Что сделать:**
- Создать `egts/` — пакет библиотеки
- Создать `tests/` — пакет тестов
- Создать `docs/` — документация
- Создать `examples/` — примеры использования

### Шаг 1.2. Настроить pyproject.toml

**Что сделать:**
```toml
[build-system]
requires = ["setuptools>=61.0", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "egts-protocol"
version = "0.1.0"
requires-python = ">=3.12"
dependencies = ["crccheck>=1.3.1"]

[project.optional-dependencies]
dev = ["pytest>=7.0", "pytest-cov>=4.0", "mypy>=1.0", "ruff>=0.1.0"]
```

### Шаг 1.3. Создать .gitignore

**Что добавить:**
- `__pycache__/`, `*.pyc`
- `.venv/`, `venv/`
- `.pytest_cache/`, `.coverage`
- `dist/`, `build/`, `*.egg-info/`
- `.idea/`, `.vscode/`

### Шаг 1.4. Создать README.md

**Содержание:**
- Название проекта
- Краткое описание (EGTS, ГОСТ 33465-2015)
- Статус (Alpha)
- Команды установки и запуска

### Шаг 1.5. Создать CHANGELOG.md

**Содержание:**
- Формат Keep a Changelog
- Версия 0.1.0 — начальная

### Критерии приёмки Фазы 1

- [ ] `pip install -e .` выполняется без ошибок
- [ ] `pytest` запускается (даже без тестов)
- [ ] Структура каталогов создана
- [ ] `.gitignore` исключает артефакты сборки

---

## Фаза 2: Константы и перечисления

**Файл:** `egts/constants.py`  
**Коммит:** `feat: add all constants from GOST 33465-2015`

### Шаг 2.1. Определить все IntEnum из ГОСТа

**Что реализовать (строго по таблицам ГОСТа):**

| Перечисление | Таблица ГОСТ | Значения |
|--------------|--------------|----------|
| `PacketType` | Таблица 4 | `EGTS_PT_RESPONSE=0`, `EGTS_PT_APPDATA=1`, `EGTS_PT_SIGNED_APPDATA=2` |
| `Priority` | Таблица 4 | `HIGHEST=0b00`, `HIGH=0b01`, `MEDIUM=0b10`, `LOW=0b11` |
| `ServiceType` | Таблица 16 | `EGTS_AUTH_SERVICE=1`, `EGTS_TELEDATA_SERVICE=2`, `EGTS_COMMANDS_SERVICE=4`, `EGTS_FIRMWARE_SERVICE=9`, `EGTS_ECALL_SERVICE=10` |
| `ResultCode` | Приложение В | 65 кодов (0–64+) |
| `AuthSubrecordType` | Таблица 17 | 0–7 |
| `CommandSubrecordType` | Таблица 28 | `EGTS_SR_COMMAND_DATA=51`, `EGTS_SR_COMMAND_RESPONSE=52` |
| `CommandType` | Таблица 29 | `CT_COM=0x50`, `CT_CONF=0x51`, `CT_NOTIFY=0x52` |
| `CommandConfirmType` | Таблица 29 | `CONFIRMED`, `NOT_CONFIRMED` |
| `CommandCode` | Различные | `EGTS_GPRS_APN=0x0203`, `EGTS_TRACK_DATA=0x0115`, `EGTS_ACCEL_DATA=0x0114`, ... |
| `ParameterCode` | Таблицы 34, 47 | Коды параметров |
| `FirmwareSubrecordType` | Таблица 35 | `FW_UPDATE=33`, `FW_PART=34` |
| `EcallSubrecordType` | Таблица 40 | Коды подзаписей eCall |
| `Charset` | Таблица 29 | `CP1251`, `UTF8` |
| `ServiceState` | Таблица 26 | `AVAILABLE`, `UNAVAILABLE` |

### Шаг 2.2. Определить все IntFlag

| Флаги | Описание |
|-------|----------|
| `RecordFlags` | SSODR, SODR, PPT, MFE, EVF, EOBF (Таблица 15) |

### Шаг 2.3. Определить числовые константы

| Константа | Значение | Описание |
|-----------|----------|----------|
| `PRV` | 0x01 | Версия протокола |
| `PRF` | 0x00 | Префикс заголовка |
| `MAX_PACKET_SIZE` | 65535 | Максимальный размер пакета |
| `MAX_SFRD_SIZE` | 65517 | Максимальный размер SFRD |
| `MAX_SMS_PACKET_SIZE` | 140 | Максимальный размер SMS |
| `MAX_CONCAT_SMS` | 255 | Макс. частей конкатенированного SMS |
| `DEFAULT_ENCODING` | 'cp1251' | Кодировка по умолчанию |
| `TL_RESPONSE_TO` | 5 | Время ожидания подтверждения (сек) |
| `TL_RESEND_ATTEMPTS` | 3 | Число повторных попыток |
| `TL_RECONNECT_TO` | 30 | Время повторного подключения (сек) |

### Шаг 2.4. Написать тесты

**Файл:** `tests/test_constants.py`

**Что тестировать:**
- Каждое перечисление содержит все значения из ГОСТ
- Числовые значения констант соответствуют таблицам
- IntEnum наследуется корректно
- IntFlag побитовые операции работают

### Критерии приёмки Фазы 2

- [ ] Все перечисления из таблиц ГОСТа определены
- [ ] Все 65+ кодов ResultCode
- [ ] `pytest tests/test_constants.py` проходит
- [ ] Имена соответствуют ГОСТ (с префиксом EGTS_)

---

## Фаза 3: Иерархия исключений

**Файл:** `egts/exceptions.py`  
**Коммит:** `feat: add exceptions module for EGTS protocol`

### Шаг 3.1. Создать иерархию исключений

**Структура:**
```
EgtsError (базовое)
├── ProtocolError
│   ├── InvalidProtocolVersionError
│   ├── InvalidPrefixError
│   └── UnsupportedPacketTypeError
├── PacketError
│   ├── HeaderError
│   │   ├── InvalidHeaderLengthError
│   │   └── HeaderChecksumError
│   ├── DataError
│   │   ├── InvalidDataFormatError
│   │   ├── InvalidDataLengthError
│   │   └── DataChecksumError
│   └── PacketSizeError
├── RecordError
│   ├── InvalidRecordLengthError
│   └── RecordNotFoundError
├── ServiceError
│   ├── ServiceNotFoundError
│   └── UnsupportedServiceTypeError
├── SubrecordError
│   ├── SubrecordNotFoundError
│   └── InvalidSubrecordLengthError
├── ValidationError
│   ├── InvalidValueError
│   ├── MissingRequiredFieldError
│   └── OutOfRangeError
├── RoutingError
│   ├── RouteNotFoundError
│   └── TtlExpiredError
├── AuthorizationError
│   └── AuthFailedError
├── ProcessingError
│   └── ModuleFaultError
└── CryptographyError
    └── SignatureVerificationError
```

### Шаг 3.2. Каждое исключение должно содержать

- `message` — описание ошибки
- `expected` — что ожидалось
- `actual` — что получено

### Шаг 3.3. Написать тесты

**Файл:** `tests/test_exceptions.py`

**Что тестировать:**
- Иерархия наследования
- Каждое исключение можно создать с параметрами
- Ловля по базовому классу работает

### Критерии приёмки Фазы 3

- [ ] 40+ классов исключений
- [ ] Каждое имеет message, expected, actual
- [ ] `pytest tests/test_exceptions.py` проходит
- [ ] Иерархия позволяет ловить группы

---

## Фаза 4: Типы данных (упаковка/распаковка)

**Файл:** `egts/types.py`  
**Коммит:** `feat: implement primitive data types (types.py) with 100% test coverage`

### Шаг 4.1. Реализовать функции упаковки/распаковки

| Функция | Размер | Тип ГОСТ | Порядок байт |
|---------|--------|----------|--------------|
| `pack_byte()` / `unpack_byte()` | 1 | BYTE | — |
| `pack_ushort()` / `unpack_ushort()` | 2 | USHORT | little-endian |
| `pack_uint()` / `unpack_uint()` | 4 | UINT | little-endian |
| `pack_ulong()` / `unpack_ulong()` | 8 | ULONG | little-endian |
| `pack_short()` / `unpack_short()` | 2 | SHORT | little-endian |
| `pack_int()` / `unpack_int()` | 4 | INT | little-endian |
| `pack_float()` / `unpack_float()` | 4 | FLOAT | IEEE 754, little-endian |
| `pack_double()` / `unpack_double()` | 8 | DOUBLE | IEEE 754, little-endian |
| `pack_boolean()` / `unpack_boolean()` | 1 | BOOLEAN | TRUE=1, FALSE=0 |
| `pack_string()` / `unpack_string()` | переменный | STRING | CP-1251, null-терминатор |
| `pack_binary()` / `unpack_binary()` | переменный | BINARY | — |
| `pack_fixed_string()` / `unpack_fixed_string()` | фиксированный | STRING | IMEI=15, IMSI=16, VIN=17 |

### Шаг 4.2. Валидация

- `pack_ushort()` — диапазон 0..65535
- `pack_byte()` — диапазон 0..255
- `pack_string()` — кодировка CP-1251
- `pack_fixed_string()` — дополнить нулями или обрезать

### Шаг 4.3. Написать тесты

**Файл:** `tests/test_types.py`

**Что тестировать:**
- Round-trip: `unpack(pack(value)) == value`
- Граничные значения (мин, макс)
- Переполнение → исключение
- Некорректные данные → исключение
- Фиксированные строки (IMEI, IMSI, VIN)
- Null-терминатор для строк

### Критерии приёмки Фазы 4

- [ ] Все 13+ функций реализованы
- [ ] Round-trip для всех типов
- [ ] Валидация диапазонов
- [ ] Покрытие 100%
- [ ] `pytest tests/test_types.py` проходит
- [ ] Little-endian для multi-byte

---

## Фаза 5: CRC-8 и CRC-16-CCITT

**Файл:** `egts/crc.py`  
**Коммиты:** `feat: implement transport layer packets`, `test: improve CRC test coverage`, `refactor: improve CRC module`

### Шаг 5.1. Реализовать CRC-8

**Параметры (Приложение Д ГОСТ):**
- Полином: `0x31`
- Инициализация: `0xFF`
- Назначение: HCS заголовка пакета

### Шаг 5.2. Реализовать CRC-16-CCITT

**Параметры (Приложение Г ГОСТ):**
- Полином: `0x1021`
- Инициализация: `0xFFFF`
- Назначение: SFRCS данных уровня поддержки услуг

### Шаг 5.3. Предвычисленные таблицы

- `CRC8_TABLE` — 256 элементов
- `CRC16_TABLE` — 256 элементов

### Шаг 5.4. Написать тесты

**Файл:** `tests/test_crc.py`

**Что тестировать:**
- `crc8(b"123456789")` — известное значение
- `crc16(b"123456789")` — известное значение
- Пустая строка
- Большие данные
- Предвычисленные таблицы дают тот же результат
- **Эталон из Excel:** `crc8(b'\x01\x00\x00\x0B\x00\x00\x21\x1B\x00\x01') == 0x32`

### Критерии приёмки Фазы 5

- [ ] CRC-8 совпадает с приложением Д
- [ ] CRC-16-CCITT совпадает с приложением Г
- [ ] Предвычисленные таблицы работают
- [ ] Все тесты проходят
- [ ] Тест на эталоне из Excel (HCS=0x32)

---

## Фаза 6: Пакеты транспортного уровня

**Файл:** `egts/transport.py`  
**Коммит:** `feat: implement transport layer packets (transport.py) with CRC support`

### Шаг 6.1. EgtsPacket — пакет данных приложения (PT=1)

**Структура заголовка (Таблица 3 ГОСТ):**

| Поле | Тип | Размер | Обяз. | Описание |
|------|-----|--------|-------|----------|
| PRV | BYTE | 1 | M | Версия (0x01) |
| SKID | BYTE | 1 | M | ID ключа шифрования |
| PRF+RTE+ENA+CMP+PR | BYTE | 1 | M | Битовые флаги |
| HL | BYTE | 1 | M | Длина заголовка |
| HE | BYTE | 1 | M | Кодирование заголовка |
| FDL | USHORT | 2 | M | Размер SFRD |
| PID | USHORT | 2 | M | Номер пакета |
| PT | BYTE | 1 | M | Тип пакета |
| PRA | USHORT | 2 | O | Адрес отправителя (RTE=1) |
| RCA | USHORT | 2 | O | Адрес получателя (RTE=1) |
| TTL | BYTE | 1 | O | Время жизни (RTE=1) |
| HCS | BYTE | 1 | M | CRC-8 заголовка |
| SFRD | BINARY | 0..65517 | O | Данные |
| SFRCS | USHORT | 2 | O | CRC-16 данных |

### Шаг 6.2. Реализовать методы

- `pack()` → `bytes` — упаковка полного пакета
- `unpack(data)` → `EgtsPacket` — распаковка с валидацией
- `_calc_hcs()` — расчёт CRC-8 заголовка
- `_calc_sfrcs()` — расчёт CRC-16 данных
- `validate()` — проверка PRV, PRF, HL, FDL

### Шаг 6.3. EgtsResponsePacket — пакет-подтверждение (PT=0)

**Структура SFRD (Таблица 6 ГОСТ):**

| Поле | Тип | Размер | Описание |
|------|-----|--------|----------|
| RPID | USHORT | 2 | ID подтверждаемого пакета |
| PR | BYTE | 1 | Код результата |
| SDR 1..n | BINARY | var | Записи (опционально) |

### Шаг 6.4. Валидация

- `PRV == 0x01` → иначе `InvalidProtocolVersionError`
- `PRF == 0x00` → иначе `InvalidPrefixError`
- `FDL <= 65517` → иначе `PacketTooLargeError` (DoS-защита)
- HCS совпадает → иначе `HeaderChecksumError`
- SFRCS совпадает → иначе `DataChecksumError`

### Шаг 6.5. Написать тесты

**Файл:** `tests/test_packet.py`

**Что тестировать:**
- Создание пакета с PT=1
- Round-trip: pack → unpack → pack
- HCS рассчитывается корректно
- SFRCS рассчитывается корректно
- Валидация всех полей
- RTE=1 (PRA, RCA, TTL)
- Пустой SFRD (FDL=0)
- EgtsResponsePacket pack/unpack

### Критерии приёмки Фазы 6

- [ ] EgtsPacket.pack() создаёт корректные байты
- [ ] EgtsPacket.unpack() парсит корректно
- [ ] HCS = crc8(заголовок до HCS)
- [ ] SFRCS = crc16(SFRD) при FDL > 0
- [ ] Валидация выбрасывает правильные исключения
- [ ] DoS-защита: FDL <= 65517
- [ ] EgtsResponsePacket работает
- [ ] Все тесты проходят

---

## Фаза 7: Записи уровня поддержки услуг

**Файл:** `egts/record.py`  
**Коммит:** `feat: implement service layer record (record.py) per GOST 33465-2015`

### Шаг 7.1. EgtsRecord — запись уровня поддержки услуг

**Структура (Таблица 14 ГОСТ):**

| Поле | Тип | Размер | Обяз. | Описание |
|------|-----|--------|-------|----------|
| RL | USHORT | 2 | M | Длина записи (включая RL) |
| RN | USHORT | 2 | M | Номер записи |
| RFL | BYTE | 1 | M | Флаги записи |
| OID | UINT | 4 | O | ID объекта (SODR=1) |
| EVID | UINT | 4 | O | ID события (EVF=1) |
| TM | UINT | 4 | O | Время (бит 2 RFL=1) |
| SST | BYTE | 1 | M | Тип сервиса-отправителя |
| RST | BYTE | 1 | M | Тип сервиса-получателя |
| RD | BINARY | 3..65498 | M | Данные (подзаписи) |

### Шаг 7.2. Флаги RFL

| Бит | Название | Описание |
|-----|----------|----------|
| 0 | SSODR | Направлена строго на сервис RST |
| 1 | SODR | Наличие OID |
| 2 | PPT | Push/Pull Type |
| 3 | MFE | More Fragments Expected |
| 4 | EVF | Наличие EVID |
| 5 | EOBF | End Of Block Flag |

### Шаг 7.3. Реализовать методы

- `pack()` → `bytes` — с автоматическим расчётом RL
- `unpack(data)` → `EgtsRecord` — с учётом флагов RFL
- `validate()` — RL >= 7, соответствие флагов и полей

### Шаг 7.4. Написать тесты

**Файл:** `tests/test_record.py`

**Что тестировать:**
- Создание записи без опциональных полей
- Создание записи с OID, EVID, TM
- RL автоматически рассчитывается
- Round-trip: pack → unpack → pack
- Валидация RL < 7 → исключение
- Несоответствие флагов и полей → исключение

### Критерии приёмки Фазы 7

- [ ] Все поля записи согласно Таблице 14
- [ ] RL = сумма всех полей
- [ ] Опциональные поля при соответствующих флагах
- [ ] Round-trip работает
- [ ] Валидация RL >= 7
- [ ] Все тесты проходят

---

## Фаза 8: Тестирование итерации 1

**Коммит:** `test: complete iteration 1 testing with 97% coverage`

### Шаг 8.1. Увеличить покрытие тестов

**Что сделать:**
- Добавить тесты на граничные значения для всех модулей
- Добавить параметризованные тесты (pytest.mark.parametrize)
- Добавить тесты на все ветви кода

### Шаг 8.2. Интеграционные тесты

- Полный цикл: создание пакета → сериализация → парсинг
- EgtsPacket + EgtsRecord вместе
- EgtsResponsePacket + EgtsRecord вместе

### Критерии приёмки Фазы 8

- [ ] Покрытие ≥ 97%
- [ ] 463+ тестов
- [ ] Все модули покрыты
- [ ] Интеграционные тесты проходят

---

## Фаза 9: Ревью и исправление багов

**Коммиты:** `fix: critical bug fixes per code review feedback`

### Шаг 9.1. Провести ревью кода агентом

**Команда:** `/review`

### Шаг 9.2. Исправить найденные проблемы

Типичные проблемы:
- Дублирование валидации
- Некорректные边界 проверки
- Отсутствие защиты от бесконечных циклов
- Неоптимальная структура кода

### Критерии приёмки Фазы 9

- [ ] Все замечания ревью исправлены
- [ ] Код проходит `mypy egts` без ошибок
- [ ] Код проходит `ruff check egts` без предупреждений

---

## Фаза 10: Документация и примеры

**Коммиты:** `docs: add Iteration 1 implementation report`, `feat: add demo example`, `docs: update CHANGELOG.md`

### Шаг 10.1. Отчёт об итерации

**Файлы:**
- `docs/ITERATION_1_REPORT.md`
- `docs/TEST_REPORT_ITERATION_1.md`

### Шаг 10.2. Примеры использования

**Файлы:**
- `examples/01_basic_types.py` — типы данных
- `examples/02_crc.py` — CRC-8 и CRC-16
- `examples/03_transport_packet.py` — пакеты транспортного уровня
- `examples/04_service_record.py` — записи уровня поддержки услуг
- `examples/05_full_auth_packet.py` — полный пакет авторизации
- `examples/06_response_packet.py` — пакеты-ответы
- `examples/07_command_gprs_apn.py` — команда конфигурирования

### Шаг 10.3. CHANGELOG

- Обновить `CHANGELOG.md` с результатами итерации 1

### Критерии приёмки Фазы 10

- [ ] Все примеры запускаются без ошибок
- [ ] Отчёты написаны
- [ ] CHANGELOG обновлён

---

## Фаза 11: Базовый класс сервисов

**Файл:** `egts/services/base.py`  
**Коммит:** `feat(services/base): добавить валидацию и улучшения в базовый класс сервиса`

### Шаг 11.1. EgtsSubrecord — абстрактный базовый класс подзаписи

**Методы:**
- `pack()` → `bytes` — упаковка с заголовком SRT+SRL
- `unpack(data)` → `EgtsSubrecord` — распаковка
- `_pack_fields()` → `bytes` — абстрактный, переопределяется
- `_unpack_fields(data)` → `dict` — абстрактный, переопределяется
- `__repr__()` — строковое представление

### Шаг 11.2. EgtsService — абстрактный базовый класс сервиса

**Методы:**
- `SERVICE_TYPE: ServiceType` — абстрактное свойство
- `create_record(subrecords)` → `EgtsRecord` — создание записи из подзаписей
- `parse_record(record)` → `list[EgtsSubrecord]` — разбор записи на подзаписи
- `get_subrecord_class(subrecord_type)` → `Type` — получение класса из реестра

### Шаг 11.3. Реестр подзаписей

```python
_SUBRECORD_REGISTRY: Dict[ServiceType, Dict[int, Type]] = {}

def register_subrecord(service_type: ServiceType, subrecord_type: int):
    """Декоратор для автоматической регистрации."""
    ...
```

Автоматическая регистрация через `__init_subclass__()`.

### Шаг 11.4. Валидация

- SST и RST совпадают с SERVICE_TYPE сервиса
- RL записи корректно рассчитывается
- Подзаписи зарегистрированы

### Шаг 11.5. Написать тесты

**Файл:** `tests/test_services/test_base.py`

**Что тестировать:**
- EgtsSubrecord.pack/unpack
- EgtsService.create_record
- EgtsService.parse_record
- Реестр: register_subrecord, get_subrecord_class
- Дубликаты → ошибка

### Критерии приёмки Фазы 11

- [ ] Базовые классы работают
- [ ] Реестр автоматически регистрирует
- [ ] Валидация SST/RST
- [ ] Тесты проходят

---

## Фаза 12: Сервис авторизации

**Файл:** `egts/services/auth.py`  
**Коммиты:** `feat(services): добавить сервисы авторизации и команд`, `fix(auth): VehicleData pack/unpack согласно ГОСТ`

### Шаг 12.1. Реализовать все 8 подзаписей

| Класс | Тип | Таблица ГОСТ | Поля |
|-------|-----|--------------|------|
| `RecordResponse` | 0 | Таблица 18 | CRN, RST |
| `TermIdentity` | 1 | Таблица 19 | TID, Flags, HDID, IMEI, IMSI, LNGC, NID, BS, MSISDN |
| `ModuleData` | 2 | Таблица 21 | MT, VID, FWV, SWV, MD, ST, SRN, DSCR |
| `VehicleData` | 3 | Таблица 22 | VIN, VHT |
| `AuthParams` | 4 | Таблица 23 | ACL, AC |
| `AuthInfo` | 5 | Таблица 24 | AI |
| `ServiceInfo` | 6 | Таблица 25 | ST, SS, SRVP |
| `ResultCodeSubrecord` | 7 | — | ResultCode |

### Шаг 12.2. TermIdentity — битовые флаги

| Бит | Поле |
|-----|------|
| 0 | MSISDN |
| 1 | Buffer Size |
| 2 | Network ID |
| 3 | SSRA |
| 4 | Language Code |
| 5 | IMSI |
| 6 | IMEI |
| 7 | Home Dispatcher ID |

### Шаг 12.3. AuthService

- `create_auth_request(imei, imsi, ...)` → `EgtsPacket`
- `create_auth_response(crn, result_code, ...)` → `EgtsPacket`
- `parse_record(record)` → `list[EgtsSubrecord]`

### Шаг 12.4. Валидация

- IMEI = 15 цифр
- IMSI = 16 цифр
- VIN = 17 символов
- MT ∈ допустимые значения

### Шаг 12.5. Написать тесты

**Файл:** `tests/test_services/test_auth.py`

**Что тестировать:**
- Pack/unpack каждой подзаписи
- Флаги TermIdentity
- AuthService.create_auth_request
- AuthService.parse_record
- Валидация IMEI, IMSI, VIN

### Критерии приёмки Фазы 12

- [ ] Все 8 подзаписей pack/unpack
- [ ] Флаги TermIdentity корректны
- [ ] AuthService создаёт пакеты
- [ ] parse_record разбирает подзаписи
- [ ] Валидация полей работает
- [ ] Тесты проходят

---

## Фаза 13: Сервис команд

**Файл:** `egts/services/commands.py`  
**Коммиты:** `feat(services): добавить сервисы авторизации и команд`, `refactor(commands): переименовать поля CommandData для соответствия ГОСТ`, `fix(commands): добавить SRT/SRL заголовок`, `fix(commands): исправить unpack() для CT_COMCONF`, `fix(commands): исправить CommandData.unpack() и тесты сервисов`

### Шаг 13.1. CommandData (тип 51)

**Структура (Таблицы 29-30 ГОСТ):**

| Поле | Тип | Размер | Описание |
|------|-----|--------|----------|
| CT | BYTE | 1 | Тип команды (0x50=COM, 0x51=CONF, 0x52=NOTIFY) |
| CID | UINT | 4 | Идентификатор команды |
| SID | UINT | 4 | Идентификатор отправителя |
| Flags | BYTE | 1 | ACFE, CHSFE |
| ADR | USHORT | 2 | Адрес модуля |
| ACT+SZ | BYTE | 1 | Действие + размер авторизации |
| CCD | USHORT | 2 | Код команды |
| AuthorizationCode | BINARY | var | Код авторизации (опц.) |
| Charset | BYTE | 1 | Кодировка (опц.) |
| CommandData | BINARY | var | Данные команды |

### Шаг 13.2. Заголовок SRT+SRL

Каждая подзапись начинается с:
- SRT (BYTE) — тип подзаписи (51)
- SRL (USHORT) — длина данных подзаписи

### Шаг 13.3. parse_record()

Корректно читает SRT+SRL заголовок каждой подзаписи.

### Шаг 13.4. Написать тесты

**Файл:** `tests/test_services/test_commands.py`

**Что тестировать:**
- Pack/unpack CommandData
- SRT/SRL заголовок
- Флаги ACFE, CHSFE
- Различные CT (COM, CONF, NOTIFY)
- Пустой DT (данные команды)
- parse_record() корректно читает

### Критерии приёмки Фазы 13

- [ ] CommandData pack/unpack
- [ ] SRT/SRL заголовок корректен
- [ ] Флаги ACFE/CHSFE работают
- [ ] parse_record() корректен
- [ ] Тесты проходят

---

## Фаза 14: Сервис телематических данных

**Файл:** `egts/services/teledata.py`  
**Коммит:** (в рамках итерации 2)

### Шаг 14.1. AccelPoint — точка профиля ускорения

| Поле | Тип | Размер | Описание |
|------|-----|--------|----------|
| RTM | UINT | 4 | Время (секунды с 01.01.2010) |
| X | SHORT | 2 | Ускорение X (м/с² × 100) |
| Y | SHORT | 2 | Ускорение Y (м/с² × 100) |
| Z | SHORT | 2 | Ускорение Z (м/с² × 100) |

### Шаг 14.2. AccelDataSubrecord (тип 20)

| Поле | Тип | Размер | Описание |
|------|-----|--------|----------|
| PointsCount | BYTE | 1 | Количество точек |
| Points | ARRAY | var | Массив AccelPoint |

### Шаг 14.3. TrackPoint — точка траектории

| Поле | Тип | Размер | Описание |
|------|-----|--------|----------|
| LAT | INT | 4 | Широта (×10⁷) |
| LON | INT | 4 | Долгота (×10⁷) |
| ALT | SHORT | 2 | Высота (м) |
| SPEED | USHORT | 2 | Скорость (км/ч × 10) |
| AZIMUTH | USHORT | 2 | Азимут (° × 100) |
| RTM | UINT | 4 | Время |

### Шаг 14.4. TrackDataSubrecord (тип 62)

| Поле | Тип | Размер | Описание |
|------|-----|--------|----------|
| PointsCount | BYTE | 1 | Количество точек |
| Points | ARRAY | var | Массив TrackPoint |

### Шаг 14.5. RawMsdDataSubrecord (тип 40)

| Поле | Тип | Размер | Описание |
|------|-----|--------|----------|
| MSD | BINARY | var | Сырые данные MSD eCall |

### Шаг 14.6. TeledataService

- `SERVICE_TYPE = ServiceType.EGTS_TELEDATA_SERVICE`
- `create_record(subrecords)` → `EgtsRecord`
- `parse_record(record)` → `list[EgtsSubrecord]`

### Шаг 14.7. Написать тесты

**Файл:** `tests/test_services/test_teledata.py`

**Что тестировать:**
- AccelPoint pack/unpack
- TrackPoint pack/unpack
- AccelDataSubrecord pack/unpack
- TrackDataSubrecord pack/unpack
- RawMsdDataSubrecord pack/unpack
- TeledataService.create_record / parse_record

### Критерии приёмки Фазы 14

- [ ] Все 3 подзаписи pack/unpack
- [ ] TeledataService работает
- [ ] Тесты проходят

---

## Фаза 15: Валидация на Excel-данных

**Коммиты:** `feat(tests): добавить проверку всех 34 примеров EGTS_AUTH_SERVICE из Excel`

### Шаг 15.1. Загрузить эталонные данные

**Файлы:** `docs/excel_json/*.json`

| Файл | Примеров | Что проверяет |
|------|----------|---------------|
| `1. Состав команд для конфигурирования (OK).json` | Команда APN | CommandData pack/unpack, HCS=0x32 |
| `2. Передача траектории движения (ОК).json` | Команда TRACK_DATA | HCS=0x56, SFRCS=0xBEDC |
| `3. Передача профиля ускорения (ОК).json` | Команда ACCEL_DATA | HCS=0xB5, SFRCS=0x6CEB |
| `4. Передача обновлённого ПО (OK).json` | Команда FW_UPDATE | Команда обновления |
| `5. Передача настроек для УСВ (OK).json` | 34 примера | TermIdentity, полный пакет авторизации, HCS=0x9D |

### Шаг 15.2. Написать сквозные тесты

```python
@pytest.mark.parametrize("example", load_excel_examples("auth"))
def test_auth_service_excel_roundtrip(example):
    """Round-trip на каждом примере Excel для авторизации."""
    hex_data = bytes.fromhex(example["full_hex"])
    packet = EgtsPacket.unpack(hex_data)
    rebuilt = packet.pack()
    assert rebuilt == hex_data  # БУКВАЛЬНО
```

### Шаг 15.3. Проверить HCS/SFRCS для каждого примера

- HCS = crc8(заголовок до HCS)
- SFRCS = crc16(SFRD)

### Критерии приёмки Фазы 15

- [ ] 34 примера авторизации проходят round-trip
- [ ] HCS совпадает для всех примеров
- [ ] SFRCS совпадает для всех примеров
- [ ] Все поля после парсинга соответствуют JSON

---

## Фаза 16: Исправления и полировка

**Коммиты:** `fix(services): исправить parse_record() для чтения SRT+SRL заголовка`, `fix: исправить ruff warnings`, `fix(examples): обновить эталонные данные`, `refactor(examples): систематизировать примеры`, `chore(examples): удалить все примеры`

### Шаг 16.1. Исправить parse_record()

- Корректное чтение SRT+SRL заголовка подзаписи
- SRL рассчитывается из реальных данных

### Шаг 16.2. Исправить CommandData.unpack()

- Пустой DT (данные команды) обрабатывается корректно
- Флаги ACFE/CHSFE корректно читаются

### Шаг 16.3. Исправить VehicleData

- VHT = BYTE (не UINT) согласно Таблице 22 ГОСТа

### Шаг 16.4. Исправить ruff warnings

- Все предупреждения линтера устранены

### Шаг 16.5. Систематизировать примеры

- Примеры обновлены с корректными эталонными данными
- Структура примеров стандартизирована

### Критерии приёмки Фазы 16

- [ ] parse_record() корректно читает все подзаписи
- [ ] Все ruff warnings устранены
- [ ] VehicleData VHT = BYTE
- [ ] Команды с пустым DT работают
- [ ] Примеры обновлены

---

# 7. ТРЕБОВАНИЯ К ОСТАВШИМСЯ ИТЕРАЦИЯМ

> Итерации 1–2 реализованы. Ниже — план оставшихся итераций.

---

## Итерация 3: Сервис прошивки и eCall

**Версия:** 0.3.0

### Шаг 17.1. Сервис обновления прошивки (EGTS_FIRMWARE_SERVICE, тип 9)

**Файл:** `egts/services/firmware.py` — **НОВЫЙ**

**Подзаписи:**

| Тип | Название | Таблица | Поля |
|-----|----------|---------|------|
| 33 | EGTS_SR_FW_UPDATE | Таблица 33 | FWType, FWVersion, FWSize, FWChecksum, FWData |
| 34 | EGTS_SR_FW_PART | Таблица 34 | PartNumber, TotalParts, PartSize, PartData |

**Критерии приёмки:**
- [ ] FW_UPDATE pack/unpack
- [ ] FW_PART pack/unpack с валидацией PartNumber < TotalParts
- [ ] Round-trip на `docs/excel_json/4. Передача обновлённого ПО (OK).json`
- [ ] Тесты: `tests/test_services/test_firmware.py`

### Шаг 17.2. Сервис eCall (EGTS_ECALL_SERVICE, тип 10)

**Файл:** `egts/services/ecall.py` — **НОВЫЙ**

**Подзаписи:**

| Тип | Название | Описание |
|-----|----------|----------|
| 100 | EGTS_SR_MSD_DATA | Минимальный набор данных |
| 101 | EGTS_SR_ECALL_CONFIG | Конфигурация eCall |

**MSD структура (Раздел 7 ГОСТ):**
- Флаг типа вызова (авто/ручной)
- VIN (17 символов)
- Координаты (широта, долгота)
- Направление движения
- Количество пассажиров
- Время срабатывания

**Критерии приёмки:**
- [ ] MSD pack/unpack согласно разделу 7
- [ ] Поддержка автоматического и ручного вызова
- [ ] Валидация всех полей MSD
- [ ] Тесты: `tests/test_services/test_ecall.py`

### Итоговые критерии Итерации 3

- [ ] 2 новых сервиса
- [ ] 4 новых подзаписи
- [ ] Покрытие ≥ 95%
- [ ] Все тесты проходят
- [ ] mypy + ruff без ошибок

---

## Итерация 4: Подписанные пакеты и SMS

**Версия:** 0.4.0

### Шаг 18.1. Подписанные пакеты (EGTS_PT_SIGNED_APPDATA, PT=2)

**Файл:** `egts/transport.py` — **ДОРАБОТКА**

**Структура SFRD (Таблица 7 ГОСТ):**

| Поле | Тип | Размер | Описание |
|------|-----|--------|----------|
| SIGL | USHORT | 2 | Длина подписи |
| SIGD | BINARY | 0-512 | Данные подписи |
| SDR 1..n | BINARY | var | Записи |

**Критерии приёмки:**
- [ ] EgtsSignedAppdataPacket: pack/unpack
- [ ] SIGL <= 512
- [ ] SFRCS для всего SFRD
- [ ] Тесты: `tests/test_signed_packet.py`

### Шаг 18.2. SMS-транспорт

**Файл:** `egts/sms_transport.py` — **НОВЫЙ**

**Функциональность (Раздел 5.7 ГОСТ):**
- `pack_sms_pdu()` — упаковка в SMS PDU
- `unpack_sms_pdu()` — извлечение из SMS PDU
- `concatenate_sms()` — сборка конкатенированного SMS
- `split_for_sms()` — разбиение на части

**Ограничения:**
- Максимум 1360 байт (10 × 134)
- 8-битная кодировка
- Без авторизации и подтверждений

**Критерии приёмки:**
- [ ] PDU-режим корректен (Таблица 8 ГОСТ)
- [ ] Конкатенация работает
- [ ] Ограничение 1360 байт
- [ ] Тесты: `tests/test_sms_transport.py`

### Итоговые критерии Итерации 4

- [ ] PT=2 работает
- [ ] SMS-транспорт работает
- [ ] Покрытие ≥ 95%
- [ ] Все тесты проходят

---

## Итерация 5: Релиз v1.0.0

**Версия:** 1.0.0

### Шаг 19.1. Финальная документация

- [ ] `docs/index.md` — обзор библиотеки
- [ ] `docs/quickstart.md` — быстрый старт
- [ ] `docs/services/firmware.md` — документация сервиса прошивки
- [ ] `docs/services/ecall.md` — документация сервиса eCall
- [ ] Все docstrings в Google Style
- [ ] Doctest проходит

### Шаг 19.2. Финальная проверка качества

- [ ] `pytest --cov=egts --cov-fail-under=95` — ≥ 95%
- [ ] `mypy egts` — 0 ошибок
- [ ] `ruff check egts` — 0 предупреждений
- [ ] Все примеры запускаются

### Шаг 19.3. Чек-лист релиза

- [ ] Все 5 сервисов реализованы
- [ ] Все типы пакетов (PT=0,1,2) работают
- [ ] SMS-транспорт работает
- [ ] Все примеры из Excel проходят round-trip
- [ ] Документация полная
- [ ] CHANGELOG обновлён
- [ ] Версия = "1.0.0"

---

# 8. ТРЕБОВАНИЯ К ТЕСТИРОВАНИЮ

## 8.1. Методология: TDD (Test-Driven Development)

### Принцип

1. **Сначала тест** — пишется тест, который падает (красный)
2. **Затем реализация** — минимальный код для прохождения (зелёный)
3. **Рефакторинг** — улучшение кода при проходящих тестах

## 8.2. Типы тестов

| Тип | Описание | Пример |
|-----|----------|--------|
| Модульные | Отдельные функции/классы | `test_crc8_known_value()` |
| Интеграционные | Взаимодействие компонентов | `test_packet_with_record_roundtrip()` |
| Golden Master | На эталонных Excel-данных | `test_auth_excel_roundtrip(example)` |
| Граничные | Мин/макс значения | `test_ushort_overflow()` |
| Ошибки | Невалидные данные | `test_invalid_prv_raises_error()` |

## 8.3. Цели по покрытию

| Метрика | Минимум | Цель |
|---------|---------|------|
| Общее покрытие | 95% | 98% |
| Покрытие ветвей | 90% | 95% |

## 8.4. Обязательные тестовые сценарии

| Сценарий | Ожидаемое исключение |
|----------|----------------------|
| PRV != 0x01 | InvalidProtocolVersionError |
| PRF != 0x00 | InvalidPrefixError |
| HCS не совпадает | HeaderChecksumError |
| SFRCS не совпадает | DataChecksumError |
| FDL > 65517 | PacketTooLargeError |
| RL < 7 | InvalidRecordLengthError |
| IMEI != 15 символов | InvalidIMEIError |
| VIN != 17 символов | InvalidVINError |

---

# 9. ТРЕБОВАНИЯ К ДОКУМЕНТАЦИИ

## 9.1. API документация

Каждый публичный класс и функция — docstring в Google Style:

```python
class EgtsPacket:
    """Пакет транспортного уровня протокола EGTS.
    
    Реализует создание и парсинг пакетов согласно таблице 3 ГОСТ 33465-2015.
    
    Attributes:
        pid: Идентификатор пакета (0-65535)
        pt: Тип пакета (PacketType)
        data: Данные SFRD (байты)
    
    Example:
        >>> packet = EgtsPacket(pid=1, pt=PacketType.EGTS_PT_APPDATA)
        >>> data = packet.pack()
        >>> parsed = EgtsPacket.unpack(data)
    """
```

## 9.2. Документация сервисов

| Файл | Статус |
|------|--------|
| `docs/services/auth.md` | ✅ |
| `docs/services/commands.md` | ✅ |
| `docs/services/teledata.md` | ✅ |
| `docs/services/firmware.md` | ⬜ Итерация 3 |
| `docs/services/ecall.md` | ⬜ Итерация 3 |

## 9.3. Пользовательская документация

| Файл | Статус |
|------|--------|
| `docs/index.md` | ⬜ Итерация 5 |
| `docs/quickstart.md` | ⬜ Итерация 5 |

---

# 10. ТРЕБОВАНИЯ К КАЧЕСТВУ КОДА

## 10.1. Статическая типизация

- Все функции с аннотациями типов
- `mypy egts` — 0 ошибок
- Использовать `typing.Protocol` для интерфейсов

## 10.2. Линтинг

- `ruff check egts` — 0 предупреждений
- Максимальная длина строки: 100 символов

## 10.3. Стиль кода

| Элемент | Стиль | Пример |
|---------|-------|--------|
| Классы | PascalCase | `EgtsPacket`, `TermIdentity` |
| Функции | snake_case | `pack_ushort()`, `create_record()` |
| Константы | UPPER_SNAKE_CASE | `MAX_PACKET_SIZE` |
| Приватные | `_leading_underscore` | `_pack_fields()` |

## 10.4. Коммиты

Формат: Conventional Commits

```
<type>(<scope>): <description>
```

Типы: `feat`, `fix`, `test`, `docs`, `refactor`

Примеры:
```
feat(firmware): реализовать подзапись EGTS_SR_FW_UPDATE
fix(commands): исправить unpack() для CT_COMCONF с пустым DT
test(auth): добавить проверку всех 34 примеров из Excel
docs(services): добавить документацию сервиса команд
```

---

# 11. ПАТТЕРНЫ ПРОЕКТИРОВАНИЯ

## 11.1. Factory Method + Registry

```python
@register_subrecord(ServiceType.EGTS_AUTH_SERVICE, 1)
class TermIdentity(EgtsSubrecord):
    @classmethod
    def create(cls, imei: str, imsi: str, ...) -> "TermIdentity":
        """Фабричный метод."""
        ...
```

## 11.2. Strategy

```python
class EgtsService(Protocol):
    SERVICE_TYPE: ServiceType
    def create_record(self, subrecords: list[EgtsSubrecord]) -> EgtsRecord: ...
    def parse_record(self, record: EgtsRecord) -> list[EgtsSubrecord]: ...
```

## 11.3. Template Method

```python
class EgtsSubrecord(ABC):
    def pack(self) -> bytes:
        """Шаблон: SRT + SRL + данные."""
        data = self._pack_fields()
        srt = pack_byte(self.SRT)
        srl = pack_ushort(len(data))
        return srt + srl + data
    
    @abstractmethod
    def _pack_fields(self) -> bytes: ...
```

## 11.4. Builder

```python
class EgtsPacketBuilder:
    def with_header(self, pid: int, pt: PacketType) -> Self: ...
    def with_data(self, records: list[EgtsRecord]) -> Self: ...
    def build(self) -> EgtsPacket: ...
```

## 11.5. Specification (Validation)

```python
class IMEISpecification:
    def is_satisfied_by(self, value: str) -> bool:
        return len(value) == 15 and value.isdigit()
```

---

# 12. КРИТЕРИИ ПРИЁМКИ

## 12.1. Функциональные

| № | Критерий | Метод проверки |
|---|----------|----------------|
| Ф1 | Pack даёт байты, идентичные Excel-эталонам | `packet.pack() == bytes.fromhex(expected_hex)` |
| Ф2 | Unpack даёт те же значения полей | Сравнение каждого поля после `EgtsPacket.unpack(data)` |
| Ф3 | Round-trip: pack → unpack → pack идентичен | `packet.pack() == EgtsPacket.unpack(packet.pack()).pack()` |
| Ф4 | Все 5 сервисов работают | Тесты на каждый сервис |
| Ф5 | Все PT=0,1,2 поддерживаются | Тесты на каждый тип |
| Ф6 | CRC-8 и CRC-16 корректны | Сверка со всеми Excel-примерами |
| Ф7 | Валидация выбрасывает правильные исключения | Тесты на невалидные данные |

## 12.2. Нефункциональные

| № | Критерий | Метод проверки |
|---|----------|----------------|
| НФ1 | Покрытие ≥ 95% | `pytest --cov=egts --cov-fail-under=95` |
| НФ2 | mypy без ошибок | `mypy egts` |
| НФ3 | ruff без предупреждений | `ruff check egts` |
| НФ4 | API документировано | Проверка docstrings |
| НФ5 | Примеры работают | `python examples/*.py` |

## 12.3. По эталонным данным

| Файл Excel | Ключевые проверки |
|------------|-------------------|
| 1. Команды конфигурирования | HCS=0x32, команда APN="internet" |
| 2. Траектория движения | HCS=0x56, SFRCS=0xBEDC |
| 3. Профиль ускорения | HCS=0xB5, SFRCS=0x6CEB |
| 4. Обновление ПО | Команда FW_UPDATE |
| 5. Настройки УСВ | TermIdentity, IMEI=860803066448313, HCS=0x9D, RFL=0x80 |

## 12.4. Процедура приёмки

1. **Автоматическая:**
   ```bash
   pytest --cov=egts --cov-fail-under=95 -v
   mypy egts
   ruff check egts
   ```

2. **Ручная:**
   - Все примеры запускаются
   - Документация актуальна

3. **Ревью:**
   - Код проверен через `/review`
   - Замечания исправлены

---

# 13. ПОРЯДОК РАЗРАБОТКИ

## 13.1. Для каждого нового элемента

### Шаг 1: Анализ
1. Изучить таблицу ГОСТа в `docs/gost33465.md`
2. Найти примеры в `docs/excel_json/`
3. Определить все поля, типы, размеры

### Шаг 2: Тесты (TDD — красный)
1. Написать тест парсинга эталонных данных
2. Написать тест создания
3. Написать тест round-trip
4. Написать тесты валидации
5. Убедиться: тесты падают ❌

### Шаг 3: Реализация (TDD — зелёный)
1. Минимальный код для прохождения тестов
2. Обработка ошибок
3. Убедиться: тесты проходят ✅

### Шаг 4: Рефакторинг
1. Улучшить структуру
2. Добавить docstrings
3. Убедиться: тесты проходят ✅

### Шаг 5: Валидация
1. `mypy egts` — 0 ошибок
2. `ruff check egts` — 0 предупреждений
3. Покрытие проверено

### Шаг 6: Коммит
```bash
git commit -m "feat(<сервис>): реализовать <элемент>"
```

## 13.2. Разрешение расхождений Excel ↔ ГОСТ

1. Найти соответствующую таблицу в ГОСТе
2. Если ГОСТ подтверждает Excel → использовать Excel
3. Если ГОСТ противоречит Excel → задокументировать в `docs/KNOWN_DISCREPANCIES.md`
4. Если ГОСТ не определяет → использовать наиболее распространённую интерпретацию

---

# ПРИЛОЖЕНИЕ A: Полная таблица подзаписей

| Сервис | Код | Тип | Название | Файл | Статус |
|--------|-----|-----|----------|------|--------|
| AUTH | 1 | 0 | EGTS_SR_RECORD_RESPONSE | auth.py | ✅ |
| AUTH | 1 | 1 | EGTS_SR_TERM_IDENTITY | auth.py | ✅ |
| AUTH | 1 | 2 | EGTS_SR_MODULE_DATA | auth.py | ✅ |
| AUTH | 1 | 3 | EGTS_SR_VEHICLE_DATA | auth.py | ✅ |
| AUTH | 1 | 4 | EGTS_SR_AUTH_PARAMS | auth.py | ✅ |
| AUTH | 1 | 5 | EGTS_SR_AUTH_INFO | auth.py | ✅ |
| AUTH | 1 | 6 | EGTS_SR_SERVICE_INFO | auth.py | ✅ |
| AUTH | 1 | 7 | EGTS_SR_RESULT_CODE | auth.py | ✅ |
| COMMANDS | 4 | 51 | EGTS_SR_COMMAND_DATA | commands.py | ✅ |
| COMMANDS | 4 | 52 | EGTS_SR_COMMAND_RESPONSE | commands.py | ⬜ |
| TELEDATA | 2 | 20 | EGTS_SR_ACCEL_DATA | teledata.py | ✅ |
| TELEDATA | 2 | 40 | EGTS_SR_RAW_MSD_DATA | teledata.py | ✅ |
| TELEDATA | 2 | 62 | EGTS_SR_TRACK_DATA | teledata.py | ✅ |
| FIRMWARE | 9 | 33 | EGTS_SR_FW_UPDATE | **НОВЫЙ** | ⬜ |
| FIRMWARE | 9 | 34 | EGTS_SR_FW_PART | **НОВЫЙ** | ⬜ |
| ECALL | 10 | 100 | EGTS_SR_MSD_DATA | **НОВЫЙ** | ⬜ |
| ECALL | 10 | 101 | EGTS_SR_ECALL_CONFIG | **НОВЫЙ** | ⬜ |

---

# ПРИЛОЖЕНИЕ Б: Карта коммитов

| № | Фаза | Коммит | Файлы |
|---|------|--------|-------|
| 1 | Инициализация | `feat: initialize project structure` | pyproject.toml, README, .gitignore |
| 2 | Константы | `feat: add all constants from GOST 33465-2015` | constants.py |
| 3 | Исключения | `feat: add exceptions module for EGTS protocol` | exceptions.py |
| 4 | Типы данных | `feat: implement primitive data types (types.py) with 100% test coverage` | types.py |
| 5 | CRC | `feat: implement transport layer packets` + `test: improve CRC` + `refactor: improve CRC module` | crc.py |
| 6 | Транспорт | `feat: implement transport layer packets (transport.py) with CRC support` | transport.py |
| 7 | Записи | `feat: implement service layer record (record.py) per GOST 33465-2015` | record.py |
| 8 | Тесты | `test: complete iteration 1 testing with 97% coverage` | tests/* |
| 9 | Ревью | `fix: critical bug fixes per code review feedback` | multiple |
| 10 | Документация | `docs: add Iteration 1 implementation report` + `feat: add demo example` + `docs: update CHANGELOG.md` | docs/*, examples/* |
| 11 | Base сервисов | `feat(services/base): добавить валидацию и улучшения` | services/base.py |
| 12 | Авторизация | `feat(services): добавить сервисы авторизации и команд` + `fix(auth): VehicleData pack/unpack согласно ГОСТ` | services/auth.py |
| 13 | Команды | `feat(services): ...` + `refactor(commands): ...` + `fix(commands): ...` (5 коммитов) | services/commands.py |
| 14 | Телематика | (в рамках итерации 2) | services/teledata.py |
| 15 | Excel валидация | `feat(tests): добавить проверку всех 34 примеров` | tests/test_services/test_auth.py |
| 16 | Полировка | `fix(services): ...` + `fix: ...` + `refactor(examples): ...` (7 коммитов) | multiple |

---

# ПРИЛОЖЕНИЕ В: Чек-лист релиза v1.0.0

- [ ] Все 5 сервисов реализованы и протестированы
- [ ] Все типы пакетов (PT=0,1,2) поддерживаются
- [ ] SMS-транспорт работает
- [ ] Покрытие ≥ 95%
- [ ] mypy + ruff без ошибок
- [ ] Все примеры из Excel проходят round-trip
- [ ] Документация полная
- [ ] Примеры для каждого сервиса
- [ ] CHANGELOG обновлён
- [ ] Версия = "1.0.0"

---

**Конец документа**