# План реализации EGTS-библиотеки

**Протокол:** EGTS (ГОСТ 33465-2015)  
**Версия плана:** 1.0  
**Дата:** 28 марта 2026 г.

---

## 📋 Общая информация

### Цель проекта
Разработка библиотеки для работы с протоколом EGTS (ГОСТ 33465-2015) на Python 3.12+

### Принципы разработки
| Принцип | Описание |
|---------|----------|
| **TDD** | Сначала тест → потом реализация → рефакторинг |
| **Коммит после каждого пункта** | Атомарные изменения с понятным сообщением |
| **Ревью агентом** | Проверка кода через `/review` перед коммитом |
| **Валидация** | mypy + ruff + pytest --cov > 80% |

---

## 🗓️ Итерации разработки

| Итерация | Версия | Описание | Срок |
|----------|--------|----------|------|
| **1** | 0.1.0 | Базовый фундамент: типы, CRC, пакеты, записи | — |
| **2** | 0.2.0 | Сервисы: авторизация, команды | — |
| **3** | 0.3.0 | Сервисы: телематика, eCall | — |
| **4** | 0.4.0 | Сервисы: прошивка, SMS, AL-ACK | — |
| **5** | 1.0.0 | Завершение: документация, примеры | — |

---

## 📝 Детальный план итерации 1

**Цель:** Рабочая библиотека для создания и парсинга пакетов транспортного уровня и записей уровня поддержки услуг.

**Версия:** 0.1.0

---

### 1.1 Инициализация проекта

**Статус:** ⬜ Ожидает

**Задачи:**
- [ ] Создать структуру каталогов
- [ ] Настроить `pyproject.toml`
- [ ] Создать `.gitignore`
- [ ] Создать `README.md`
- [ ] Создать `CHANGELOG.md`

**Критерии приёмки:**
- ✅ `pip install -e .` работает
- ✅ `pytest` запускается без тестов

**Коммит:** `feat: initialize project structure`

---

### 1.2 Константы (`egts/constants.py`)

**Статус:** ⬜ Ожидает

**Задачи:**
- [ ] PacketType (таблица 4)
- [ ] Priority (таблица 4)
- [ ] ServiceType (таблица 16)
- [ ] ResultCode (приложение В, 65 кодов)
- [ ] RecordFlags (таблица 15)
- [ ] AuthSubrecordType (таблица 17)
- [ ] CommandSubrecordType (таблица 28)
- [ ] CommandType (таблица 29)
- [ ] CommandConfirmType (таблица 29)
- [ ] CommandCode (таблица 32)
- [ ] ParameterCode (таблицы 34 и 47)
- [ ] FirmwareSubrecordType (таблица 35)
- [ ] EcallSubrecordType (таблица 40)
- [ ] Charset (таблица 29)
- [ ] ServiceState (таблица 26)
- [ ] Константы: PRV, PRF, MAX_*, TL_*

**Критерии приёмки:**
- ✅ Все константы из ГОСТ присутствуют
- ✅ Имена соответствуют ГОСТ
- ✅ Типизированные перечисления (IntEnum, IntFlag)
- ✅ Docstring со ссылками на разделы ГОСТ

**Коммит:** `feat: add all constants from GOST 33465-2015`

---

### 1.3 Исключения (`egts/exceptions.py`)

**Статус:** ⬜ Ожидает

**Задачи:**
- [ ] EGTSError (базовое)
- [ ] EGTSPacketError
- [ ] EGTSRecordError
- [ ] EGTSCRCError
- [ ] EGTSValidationError

**Критерии приёмки:**
- ✅ Иерархия исключений создана
- ✅ Docstring с описанием случаев возникновения
- ✅ Наследование от EGTSError

**Коммит:** `feat: add exception hierarchy`

---

### 1.4 Типы данных (`egts/types.py`)

**Статус:** ⬜ Ожидает

**Задачи:**
- [ ] pack_byte / unpack_byte
- [ ] pack_ushort / unpack_ushort
- [ ] pack_uint / unpack_uint
- [ ] pack_ulong / unpack_ulong
- [ ] pack_short / unpack_short
- [ ] pack_int / unpack_int
- [ ] pack_float / unpack_float
- [ ] pack_double / unpack_double
- [ ] pack_string / unpack_string
- [ ] pack_fixed_string / unpack_fixed_string
- [ ] pack_boolean / unpack_boolean
- [ ] pack_binary

**Критерии приёмки:**
- ✅ Все функции упаковки/распаковки реализованы
- ✅ Валидация диапазонов значений
- ✅ Little-endian порядок байт
- ✅ CP-1251 кодировка для строк
- ✅ Фиксированные строки для IMEI, IMSI, VIN
- ✅ Docstring со ссылками на ГОСТ
- ✅ Аннотации типов

**Коммит:** `feat: implement primitive types pack/unpack`

---

### 1.5 CRC (`egts/crc.py`)

**Статус:** ⬜ Ожидает

**Задачи:**
- [ ] crc8 (приложение Д: poly=0x31, init=0xFF)
- [ ] crc16 (приложение Г: poly=0x1021, init=0xFFFF)

**Критерии приёмки:**
- ✅ CRC-8 с параметрами из приложения Д
- ✅ CRC-16-CCITT с параметрами из приложения Г
- ✅ Тесты на известных данных ("123456789")

**Коммит:** `feat: implement CRC-8 and CRC-16-CCITT`

---

### 1.6 Пакет транспортного уровня (`egts/transport.py`)

**Статус:** ⬜ Ожидает

**Задачи:**
- [ ] Класс EgtsPacket (dataclass)
- [ ] Все поля заголовка (таблица 3)
- [ ] _build_flags_byte / _parse_flags_byte
- [ ] pack_header (HL=11/16 в зависимости от RTE)
- [ ] pack (упаковка полного пакета)
- [ ] unpack (распаковка с валидацией HCS/SFRCS)
- [ ] validate (PRV, PRF, HL, RTE, FDL)
- [ ] SFRCS обязателен при FDL > 0

**Критерии приёмки:**
- ✅ Все поля заголовка согласно таблице 3
- ✅ Упаковка/распаковка заголовка
- ✅ Подсчёт HCS (CRC-8)
- ✅ Подсчёт SFRCS (CRC-16)
- ✅ Валидация полей
- ✅ Обработка RTE флага
- ✅ Docstring со ссылками на ГОСТ

**Коммит:** `feat: implement EgtsPacket transport layer`

---

### 1.6.1 Пакеты-ответы (`egts/transport.py`)

**Статус:** ⬜ Ожидает

**Задачи:**
- [ ] Класс EgtsResponsePacket
- [ ] pack (RPID + PR + SDR)
- [ ] unpack (парсинг RPID, PR, записей)

**Критерии приёмки:**
- ✅ Класс EgtsResponsePacket создан
- ✅ Упаковка/распаковка RPID и PR
- ✅ Поддержка списка записей SDR
- ✅ Интеграция с EgtsRecord

**Коммит:** `feat: add EgtsResponsePacket for type 0 packets`

---

### 1.6.2 Подписанные пакеты (`egts/transport.py`)

**Статус:** ⬜ Ожидает

**Задачи:**
- [ ] Класс EgtsSignedAppdataPacket
- [ ] pack (SIGL + SIGD + SDR)
- [ ] unpack (парсинг SIGL, SIGD, записей)

**Критерии приёмки:**
- ✅ Класс EgtsSignedAppdataPacket создан
- ✅ Упаковка/распаковка SIGL/SIGD
- ✅ Поддержка списка записей SDR
- ✅ Интеграция с EgtsRecord

**Коммит:** `feat: add EgtsSignedAppdataPacket for type 2 packets`

---

### 1.7 Запись уровня поддержки услуг (`egts/record.py`)

**Статус:** ⬜ Ожидает

**Задачи:**
- [ ] Класс EgtsRecord (dataclass)
- [ ] Все поля (таблица 14)
- [ ] pack (автоматический расчёт RL)
- [ ] unpack (парсинг с учётом флагов)
- [ ] validate (RL >= 9, SODR→OID, EVF→EVID)

**Критерии приёмки:**
- ✅ Все поля записи согласно таблице 14
- ✅ Упаковка/распаковка записи
- ✅ Подсчёт RL
- ✅ Обработка флагов RFL
- ✅ Валидация полей
- ✅ Docstring со ссылками на ГОСТ

**Коммит:** `feat: implement EgtsRecord service layer`

---

### 1.8 Тестирование итерации 1

**Статус:** ⬜ Ожидает

**Задачи:**
- [ ] tests/test_constants.py
- [ ] tests/test_exceptions.py
- [ ] tests/test_types.py
- [ ] tests/test_crc.py
- [ ] tests/test_packet.py
- [ ] tests/test_response_packet.py
- [ ] tests/test_signed_packet.py
- [ ] tests/test_record.py
- [ ] tests/conftest.py

**Критерии приёмки:**
- ✅ Все тесты проходят
- ✅ Покрытие кода > 80%
- ✅ Тесты на граничные значения
- ✅ Тесты на ошибки

**Коммит:** `test: add comprehensive test suite for iteration 1`

---

### 1.9 Документация итерации 1

**Статус:** ⬜ Ожидает

**Задачи:**
- [ ] docs/index.md
- [ ] docs/installation.md
- [ ] docs/quickstart.md
- [ ] docs/types.md
- [ ] docs/packet.md
- [ ] docs/record.md

**Критерии приёмки:**
- ✅ Документация доступна
- ✅ Примеры кода работают
- ✅ Ссылки на ГОСТ указаны

**Коммит:** `docs: add documentation for iteration 1`

---

### Финальная проверка

**Статус:** ⬜ Ожидает

**Задачи:**
- [ ] `mypy egts/` — без ошибок
- [ ] `ruff check egts/` — без замечаний
- [ ] `pytest --cov=egts` — покрытие > 80%
- [ ] `pip install -e .` — установка работает
- [ ] Примеры работают

**Коммит:** `ci: add final validation and CI checks`

---

## 📊 Сводная таблица выполнения

| № | Задача | Файлы | Тесты | Статус | Коммит |
|---|--------|-------|-------|--------|--------|
| 1 | Инициализация | pyproject.toml, README, .gitignore | — | ⬜ | — |
| 2 | Константы | constants.py | test_constants.py | ⬜ | — |
| 3 | Исключения | exceptions.py | test_exceptions.py | ⬜ | — |
| 4 | Типы | types.py | test_types.py | ⬜ | — |
| 5 | CRC | crc.py | test_crc.py | ⬜ | — |
| 6 | Пакет | transport.py | test_packet.py | ⬜ | — |
| 7 | Ответы | transport.py | test_response_packet.py | ⬜ | — |
| 8 | Подпись | transport.py | test_signed_packet.py | ⬜ | — |
| 9 | Запись | record.py | test_record.py | ⬜ | — |
| 10 | Тесты | tests/* | — | ⬜ | — |
| 11 | Документация | docs/* | — | ⬜ | — |
| 12 | Финал | mypy, ruff, pytest | — | ⬜ | — |

---

## 🔄 Рабочий процесс

Для каждого пункта плана:

```
1. Прочитать задачу из плана
2. Написать тесты (TDD)
3. Запустить тесты (должны упасть ❌)
4. Реализовать функциональность
5. Запустить тесты (должны пройти ✅)
6. Запустить mypy + ruff
7. Вызвать ревью агент: /review <файлы>
8. Исправить замечания
9. Закоммитить: git commit -m "<сообщение>"
10. Отметить в плане (⬜ → ✅)
```

---

## 📎 Приложения

### A. Структура проекта
```
egts/
├── egts/                      # Пакет библиотеки
│   ├── __init__.py            # Публичный API
│   ├── constants.py           # Константы и перечисления
│   ├── exceptions.py          # Исключения
│   ├── types.py               # Типы данных
│   ├── crc.py                 # CRC-8, CRC-16
│   ├── transport.py           # Пакет транспортного уровня
│   ├── record.py              # Запись уровня поддержки услуг
│   └── services/              # Сервисы (ППУ)
│       ├── __init__.py
│       ├── base.py            # Базовый класс сервиса
│       ├── auth.py            # Сервис авторизации
│       ├── commands.py        # Сервис команд
│       ├── ecall.py           # Сервис eCall
│       ├── firmware.py        # Сервис прошивки
│       └── teledata.py        # Сервис телематических данных
├── tests/                     # Тесты
│   ├── __init__.py
│   ├── conftest.py            # Фикстуры
│   ├── test_constants.py
│   ├── test_exceptions.py
│   ├── test_types.py
│   ├── test_crc.py
│   ├── test_packet.py
│   ├── test_response_packet.py
│   ├── test_signed_packet.py
│   └── test_record.py
├── docs/                      # Документация
│   ├── index.md
│   ├── installation.md
│   ├── quickstart.md
│   ├── types.md
│   ├── packet.md
│   └── record.md
├── examples/                  # Примеры
│   ├── basic_packet.py
│   └── parse_packet.py
├── pyproject.toml
├── README.md
├── CHANGELOG.md
└── .gitignore
```

### B. Зависимости

**Основные:**
- `crccheck >= 3.0`

**Разработка:**
- `pytest >= 7.0`
- `pytest-cov >= 4.0`
- `mypy >= 1.0`
- `ruff >= 0.1.0`

### C. Ссылки на документы

- [Техническое задание](technical_specification.md)
- [ГОСТ 33465-2015](gost33465.md)

---

**Документ создан:** 28 марта 2026 г.  
**Последнее обновление:** 28 марта 2026 г.
