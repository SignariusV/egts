# ТЕХНИЧЕСКОЕ ЗАДАНИЕ
## Библиотека реализации протокола EGTS (ГОСТ 33465-2015)

**Версия документа:** 1.3
**Дата:** 28 марта 2026 г.
**Статус:** Утверждено

---

## ИЗМЕНЕНИЯ В ВЕРСИИ 1.3

| № | Изменение | Основание | Статус |
|---|-----------|-----------|--------|
| 1 | Добавлен реестр сервисов | Архитектурное улучшение | ✅ |
| 2 | Добавлен метод get_subrecord_class() | Архитектурное улучшение | ✅ |
| 3 | Добавлен SmsConcatenationManager | Опциональное улучшение | ℹ️ |

---

## ИЗМЕНЕНИЯ В ВЕРСИИ 1.2

| № | Изменение | Основание |
|---|-----------|-----------|
| 1 | Добавлены типы FLOAT и DOUBLE | ГОСТ 33465-2015, таблица 2 |
| 2 | Добавлены функции для фиксированных строк | ГОСТ 33465-2015, таблицы 19, 21, 22 |
| 3 | Добавлены команды EGTS_ECALL_REQ и EGTS_ECALL_MSD_REQ | ГОСТ 33465-2015, раздел 7.2 |
| 4 | Добавлена поддержка AL-ACK | ГОСТ 33465-2015, раздел 8 |
| 5 | Добавлена конкатенация SMS | ГОСТ 33465-2015, раздел 5.7.2.3 |
| 6 | Добавлен метод verify_authorization_code | ГОСТ 33465-2015, таблица 29 |
| 7 | Расширен список параметров УСВ | ГОСТ 33465-2015, таблица 47 |
| 8 | Добавлена валидация поля HL | ГОСТ 33465-2015, раздел 5.6.1.3 |
| 9 | Добавлена поддержка кодировок | ГОСТ 33465-2015, таблица 29 |

---

## 1. ОБЩИЕ ПОЛОЖЕНИЯ

### 1.1 Назначение документа

Настоящее техническое задание (далее — ТЗ) определяет требования к разработке библиотеки для работы с протоколом EGTS (Глобальная навигационная спутниковая система. Система экстренного реагирования при авариях) на языке Python.

Библиотека предназначена для создания и парсинга пакетов протокола EGTS в соответствии с требованиями ГОСТ 33465-2015.

### 1.2 Область применения

Библиотека используется как встраиваемый компонент (library) в проектах, требующих работы с протоколом EGTS:
- Серверы телематических платформ
- Клиентские приложения для устройств ЭРА-ГЛОНАСС
- Тестовые и отладочные инструменты

### 1.3 Термины и определения

| Термин | Определение |
|--------|-------------|
| **EGTS** | Телематический стандарт для системы экстренного реагирования при авариях |
| **ПТУ** | Протокол транспортного уровня |
| **ППУ** | Протокол уровня поддержки услуг |
| **УСВ** | Устройство/система вызова экстренных оперативных служб |
| **МНД** | Минимальный набор данных |
| **Сервис** | Элемент инфраструктуры, обеспечивающий функциональное выполнение услуги |

### 1.4 Ссылочные документы

- ГОСТ 33465-2015 — основной документ спецификации протокола
- ГОСТ 33464-2015 — требования к устройствам вызова экстренных оперативных служб

---

## 2. ОБЩИЕ ТРЕБОВАНИЯ К БИБЛИОТЕКЕ

### 2.1 Архитектура

```
┌─────────────────────────────────────────────────────────┐
│                    Прикладной уровень                    │
│  (пользовательский код, использующий библиотеку EGTS)   │
└─────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────┐
│                   Библиотека EGTS                        │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐     │
│  │   Сервисы   │  │   Записи    │  │   Пакеты    │     │
│  │  (ППУ)      │  │   (ППУ)     │  │   (ПТУ)     │     │
│  └─────────────┘  └─────────────┘  └─────────────┘     │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐     │
│  │  Константы  │  │    Типы     │  │    CRC      │     │
│  │             │  │             │  │             │     │
│  └─────────────┘  └─────────────┘  └─────────────┘     │
└─────────────────────────────────────────────────────────┘
```

### 2.2 Принципы проектирования

1. **Простота** — никаких сложных абстракций, ясные структуры данных
2. **Читаемость** — подробные комментарии, особенно со ссылками на ГОСТ
3. **Безопасность** — валидация всех входных данных
4. **Надёжность** — исчерпывающая обработка ошибок
5. **Сопровождаемость** — модульная структура, покрытие тестами

### 2.3 Требования к коду

- **Язык:** Python 3.12+
- **Стиль:** PEP 8
- **Аннотации типов:** обязательны для всех функций и методов
- **Docstring:** обязательны для всех публичных классов и функций (Google style)
- **Константы:** никаких магических чисел, все значения из ГОСТ в `constants.py`
- **Именование:** строгое соответствие обозначениям ГОСТ (EGTS_PT_APPDATA, EGTS_PC_OK, etc.)

### 2.4 Структура проекта

```
egts/
├── egts/                      # Пакет библиотеки
│   ├── __init__.py            # Публичный API
│   ├── constants.py           # Константы и перечисления
│   ├── exceptions.py          # Исключения
│   ├── types.py               # Типы данных (упаковка/распаковка)
│   ├── crc.py                 # CRC-8, CRC-16
│   ├── transport.py           # Пакет транспортного уровня
│   ├── record.py              # Запись уровня поддержки услуг
│   └── services/              # Сервисы (ППУ)
│       ├── __init__.py
│       ├── base.py            # Базовый класс сервиса
│       ├── auth.py            # EGTS_AUTH_SERVICE
│       ├── commands.py        # EGTS_COMMANDS_SERVICE
│       ├── ecall.py           # EGTS_ECALL_SERVICE
│       ├── firmware.py        # EGTS_FIRMWARE_SERVICE
│       └── teledata.py        # EGTS_TELEDATA_SERVICE
├── tests/                     # Тесты
│   ├── __init__.py
│   ├── conftest.py            # Фикстуры pytest
│   ├── test_types.py
│   ├── test_crc.py
│   ├── test_packet.py
│   ├── test_record.py
│   └── test_services/
│       ├── test_auth.py
│       ├── test_commands.py
│       ├── test_ecall.py
│       ├── test_firmware.py
│       └── test_teledata.py
├── docs/                      # Документация
│   ├── index.md
│   ├── installation.md
│   ├── quickstart.md
│   ├── types.md
│   ├── packet.md
│   ├── record.md
│   └── services/
│       ├── auth.md
│       ├── commands.md
│       ├── ecall.md
│       ├── firmware.md
│       └── teledata.md
├── examples/                  # Примеры использования
│   ├── basic_packet.py
│   ├── parse_packet.py
│   ├── auth_flow.py
│   ├── send_command.py
│   ├── send_accel_data.py
│   └── send_track_data.py
├── pyproject.toml             # Конфигурация проекта
├── README.md                  # Описание проекта
├── CHANGELOG.md               # История изменений
└── .gitignore
```

### 2.5 Зависимости

**Основные:**
- `crccheck >= 3.0` — библиотека для расчёта CRC (чистый Python)

**Разработка:**
- `pytest >= 7.0` — фреймворк для тестирования
- `pytest-cov >= 4.0` — покрытие кода
- `mypy >= 1.0` — статическая проверка типов
- `ruff >= 0.1.0` — линтер и форматировщик

---

## 3. ДЕТАЛИЗАЦИЯ ИТЕРАЦИЙ

Разработка ведётся в 5 итераций. По окончании каждой итерации библиотека имеет законченный функционал для данного этапа.

---

## ИТЕРАЦИЯ 1: БАЗОВЫЙ ФУНДАМЕНТ

**Цель:** Рабочая библиотека для создания и парсинга пакетов транспортного уровня и записей уровня поддержки услуг.

**Версия:** 0.1.0

### 1.1 Инициализация проекта

**Задачи:**

1. Создать структуру каталогов согласно разделу 2.4

2. Настроить `pyproject.toml`:
   ```toml
   [build-system]
   requires = ["setuptools>=61.0", "wheel"]
   build-backend = "setuptools.build_meta"

   [project]
   name = "egts-protocol"
   version = "0.1.0"
   description = "Библиотека для работы с протоколом EGTS (ГОСТ 33465-2015)"
   readme = "README.md"
   requires-python = ">=3.12"
   license = {text = "MIT"}
   authors = [
       {name = "Author Name", email = "author@example.com"}
   ]
   classifiers = [
       "Development Status :: 3 - Alpha",
       "Intended Audience :: Developers",
       "License :: OSI Approved :: MIT License",
       "Programming Language :: Python :: 3.12",
       "Topic :: Software Development :: Libraries",
   ]
   dependencies = [
       "crccheck>=3.0",
   ]

   [project.optional-dependencies]
   dev = [
       "pytest>=7.0",
       "pytest-cov>=4.0",
       "mypy>=1.0",
       "ruff>=0.1.0",
   ]

   [tool.pytest.ini_options]
   testpaths = ["tests"]
   python_files = "test_*.py"
   addopts = "-v --cov=egts --cov-report=term-missing"

   [tool.mypy]
   python_version = "3.12"
   strict = true
   warn_return_any = true
   warn_unused_configs = true

   [tool.ruff]
   line-length = 100
   target-version = "py312"
   ```

3. Создать `.gitignore`:
   ```
   # Byte-compiled / optimized / DLL files
   __pycache__/
   *.py[cod]
   *$py.class

   # Virtual environments
   .venv/
   venv/
   env/

   # Distribution / packaging
   dist/
   build/
   *.egg-info/
   *.egg

   # Testing
   .pytest_cache/
   .coverage
   htmlcov/

   # IDE
   .idea/
   .vscode/
   *.swp
   *.swo
   ```

4. Создать `README.md`:
   - Название: "EGTS Protocol Library"
   - Описание: "Python-библиотека для работы с протоколом EGTS (ГОСТ 33465-2015)"
   - Статус: "В разработке (Alpha)"
   - Установка: `pip install egts-protocol`
   - Быстрый пример (2-3 строки кода)
   - Ссылка на документацию

5. Создать `CHANGELOG.md`:
   - Формат: Keep a Changelog
   - Начальная версия 0.1.0

**Критерии приёмки:**
- ✅ Структура каталогов создана
- ✅ `pyproject.toml` валиден
- ✅ `pip install -e .` работает
- ✅ `pytest` запускается без тестов

---

### 1.2 Константы (`egts/constants.py`)

**Задачи:**

1. Создать файл `egts/constants.py`

2. Реализовать перечисления (IntEnum, IntFlag):

**PacketType** (таблица 4, поле PT):
```python
class PacketType(IntEnum):
    """Тип пакета протокола транспортного уровня (поле PT)."""
    EGTS_PT_RESPONSE = 0        # Подтверждение на протокол транспортного уровня
    EGTS_PT_APPDATA = 1         # Пакет, содержащий данные ППУ
    EGTS_PT_SIGNED_APPDATA = 2  # Пакет с цифровой подписью
```

**Priority** (таблица 4, поле PR, биты 3-2):
```python
class Priority(IntEnum):
    """Приоритет маршрутизации пакета."""
    HIGHEST = 0b00  # Наивысший
    HIGH = 0b01     # Высокий
    MEDIUM = 0b10   # Средний
    LOW = 0b11      # Низкий
```

**ServiceType** (таблица 16):
```python
class ServiceType(IntEnum):
    """Тип сервиса протокола уровня поддержки услуг."""
    EGTS_AUTH_SERVICE = 1       # Сервис аутентификации
    EGTS_TELEDATA_SERVICE = 2   # Сервис телематических данных
    EGTS_COMMANDS_SERVICE = 4   # Сервис команд
    EGTS_FIRMWARE_SERVICE = 9   # Сервис обновления ПО
    EGTS_ECALL_SERVICE = 10     # Сервис экстренного реагирования
```

**ResultCode** (приложение В, таблица В.1) — все 65 кодов:
```python
class ResultCode(IntEnum):
    """Коды результатов обработки пакетов и записей."""
    EGTS_PC_OK = 0                    # Успешно обработано
    EGTS_PC_IN_PROGRESS = 1           # В процессе обработки
    EGTS_PC_UNS_PROTOCOL = 128        # Неподдерживаемый протокол
    EGTS_PC_DECRYPT_ERROR = 129       # Ошибка расшифровки
    EGTS_PC_PROC_DENIED = 130         # Обработка запрещена
    EGTS_PC_INC_HEADERFORM = 131      # Неверный формат заголовка
    EGTS_PC_INC_DATAFORM = 132        # Неверный формат данных
    EGTS_PC_UNS_TYPE = 133            # Неподдерживаемый тип
    EGTS_PC_NOTEN_PARAMS = 134        # Неверный список параметров
    EGTS_PC_DBL_PROC = 135            # Повторная обработка запрещена
    EGTS_PC_PROC_SRC_DENIED = 136     # Обработка от источника запрещена
    EGTS_PC_HEADERCRC_ERROR = 137     # Ошибка контрольной суммы заголовка
    EGTS_PC_DATACRC_ERROR = 138       # Ошибка контрольной суммы данных
    EGTS_PC_INVDATALEN = 139          # Некорректная длина данных
    EGTS_PC_ROUTE_NFOUND = 140        # Маршрут не найден
    EGTS_PC_ROUTE_CLOSED = 141        # Маршрут закрыт
    EGTS_PC_ROUTE_DENIED = 142        # Маршрут запрещен
    EGTS_PC_INVADDR = 143             # Неверный адрес
    EGTS_PC_TTLEXPIRED = 144          # Превышено время жизни пакета
    EGTS_PC_NO_ACK = 145              # Нет подтверждения
    EGTS_PC_OBJ_NFOUND = 146          # Объект не найден
    EGTS_PC_EVNT_NFOUND = 147         # Событие не найдено
    EGTS_PC_SRVC_NFOUND = 148         # Сервис не найден
    EGTS_PC_SRVC_DENIED = 149         # Сервис запрещен
    EGTS_PC_SRVC_UNKN = 150           # Неизвестный тип сервиса
    EGTS_PC_AUTH_DENIED = 151         # Авторизация запрещена
    EGTS_PC_ALREADY_EXISTS = 152      # Объект уже существует
    EGTS_PC_ID_NFOUND = 153           # Идентификатор не найден
    EGTS_PC_INC_DATETIME = 154        # Неправильная дата/время
    EGTS_PC_IO_ERROR = 155            # Ошибка ввода/вывода
    EGTS_PC_NO_RES_AVAIL = 156        # Недостаточно ресурсов
    EGTS_PC_MODULE_FAULT = 157        # Внутренний сбой модуля
    EGTS_PC_MODULE_PWR_FLT = 158      # Сбой в работе цепи питания
    EGTS_PC_MODULE_PROC_FLT = 159     # Сбой в работе микроконтроллера
    EGTS_PC_MODULE_SW_FLT = 160       # Сбой в работе программы
    EGTS_PC_MODULE_FW_FLT = 161       # Сбой в работе внутреннего ПО
    EGTS_PC_MODULE_IO_FLT = 162       # Сбой в работе блока ввода/вывода
    EGTS_PC_MODULE_MEM_FLT = 163      # Сбой в работе внутренней памяти
    EGTS_PC_TEST_FAILED = 164         # Тест не пройден
```

**RecordFlags** (таблица 15, поле RFL):
```python
class RecordFlags(IntFlag):
    """Флаги записи уровня поддержки услуг."""
    SSODR = 0b00000001  # Source Service Only Destination Record
    SODR = 0b00000010   # Source Only Destination Record
    PPT = 0b00000100    # Push Pull Type
    MFE = 0b00001000    # More Fragments Expected
    EVF = 0b00010000    # Event Flag
    EOBF = 0b00100000   # End Of Block Flag
```

**AuthSubrecordType** (таблица 17):
```python
class AuthSubrecordType(IntEnum):
    """Типы подзаписей сервиса EGTS_AUTH_SERVICE."""
    EGTS_SR_RECORD_RESPONSE = 0
    EGTS_SR_TERM_IDENTITY = 1
    EGTS_SR_MODULE_DATA = 2
    EGTS_SR_VEHICLE_DATA = 3
    EGTS_SR_AUTH_PARAMS = 4
    EGTS_SR_AUTH_INFO = 5
    EGTS_SR_SERVICE_INFO = 6
    EGTS_SR_RESULT_CODE = 7
```

**CommandSubrecordType** (таблица 28):
```python
class CommandSubrecordType(IntEnum):
    """Типы подзаписей сервиса EGTS_COMMANDS_SERVICE."""
    EGTS_SR_RECORD_RESPONSE = 0
    EGTS_SR_COMMAND_DATA = 51
```

**CommandType** (таблица 29, поле CT):
```python
class CommandType(IntEnum):
    """Тип команды сервиса EGTS_COMMANDS_SERVICE."""
    CT_COMCONF = 0b0001   # Подтверждение о приеме/обработке/результате
    CT_MSGCONF = 0b0010   # Подтверждение о приеме сообщения
    CT_MSGFROM = 0b0011   # Информационное сообщение от УСВ
    CT_MSGTO = 0b0100     # Сообщение для вывода на устройство
    CT_COM = 0b0101       # Команда для выполнения
    CT_DELCOM = 0b0110    # Удаление команды из очереди
    CT_SUBREQ = 0b0111    # Дополнительный подзапрос
    CT_DELIV = 0b1000     # Подтверждение о доставке
```

**CommandConfirmType** (таблица 29, поле CCT):
```python
class CommandConfirmType(IntEnum):
    """Тип подтверждения команды."""
    CC_OK = 0b0000        # Успешное выполнение
    CC_ERROR = 0b0001     # Ошибка обработки
    CC_ILL = 0b0010       # Команда не в списке разрешенных
    CC_DEL = 0b0011       # Команда успешно удалена
    CC_NFOUND = 0b0100    # Команда для удаления не найдена
    CC_NCONF = 0b0101     # Успешное выполнение, отрицательный ответ
    CC_INPROG = 0b0110    # Команда на обработке
```

**CommandCode** (таблица 32):
```python
class CommandCode(IntEnum):
    """Коды команд автомобильной системы.
    
    ГОСТ 33465-2015, таблица 32.
    
    Примечание: Команды EGTS_ECALL_REQ и EGTS_ECALL_MSD_REQ упомянуты
    в разделе 7.2 ГОСТ, но их коды не определены в таблице 32.
    Они могут передаваться как EGTS_RAW_DATA с особым форматом.
    """
    EGTS_RAW_DATA = 0x0000
    EGTS_TEST_MODE = 0x0001
    EGTS_CONFIG_RESET = 0x0006
    EGTS_SET_AUTH_CODE = 0x0007
    EGTS_RESTART = 0x0008
    
    # Команды экстренного вызова (раздел 7.2 ГОСТ, коды не определены)
    # EGTS_ECALL_REQ = 0xFFFF  # Требуется уточнение кода
    # EGTS_ECALL_MSD_REQ = 0xFFFE  # Требуется уточнение кода
```

**ParameterCode** (таблица 34) — все параметры:
```python
class ParameterCode(IntEnum):
    """Коды параметров УСВ.
    
    ГОСТ 33465-2015, таблицы 34 и 47.
    """
    # Радио mute
    EGTS_RADIO_MUTE_DELAY = 0x0201
    EGTS_RADIO_UNMUTE_DELAY = 0x0202

    # Установки общего назначения
    EGTS_GPRS_APN = 0x0203
    EGTS_SERVER_ADDRESS = 0x0204
    EGTS_SIM_PIN = 0x0205
    EGTS_INT_MEM_TRANSMIT_INTERVAL = 0x0206
    EGTS_INT_MEM_TRANSMIT_ATTEMPTS = 0x0207

    # Режим тестирования
    EGTS_TEST_REGISTRATION_PERIOD = 0x0242
    EGTS_TEST_MODE_END_DISTANCE = 0x020A

    # Режим "Автосервис"
    EGTS_GARAGE_MODE_END_DISTANCE = 0x020B
    EGTS_GARAGE_MODE_PIN = 0x020C

    # Параметры EGTS_ECALL_SERVICE (таблица 47)
    EGTS_ECALL_TEST_NUMBER = 0x0208
    EGTS_ECALL_SIGNAL_INTERNAL = 0x020F
    EGTS_ECALL_SIGNAL_EXTERNAL = 0x0210
    EGTS_ECALL_SOS_BUTTON_TIME = 0x0213
    EGTS_ECALL_NO_AUTOMATIC_TRIGGERING = 0x0214
    EGTS_ECALL_CCFT = 0x0217
    EGTS_ECALL_INVITATION_SIGNAL_DURATION = 0x0218
    EGTS_ECALL_SEND_MSG_PERIOD = 0x0219
    EGTS_ECALL_AL_ACK_PERIOD = 0x021A
    EGTS_ECALL_MSD_MAX_TRANSMISSION_TIME = 0x021B
    EGTS_ECALL_NAD_DEREGISTRATION_TIMER = 0x021D
    EGTS_ECALL_DIAL_DURATION = 0x021E
    EGTS_ECALL_AUTO_DIAL_ATTEMPTS = 0x021F
    EGTS_ECALL_MANUAL_DIAL_ATTEMPTS = 0x0220
    EGTS_ECALL_MANUAL_CAN_CANCEL = 0x0222
    EGTS_ECALL_SMS_FALLBACK_NUMBER = 0x0223
    
    # Запись профиля ускорения при ДТП
    IGNITION_OFF_FOLLOW_UP_TIME1 = 0x0224
    IGNITION_OFF_FOLLOW_UP_TIME2 = 0x0225
    EGTS_CRASH_RECORD_TIME = 0x0251
    EGTS_CRASH_RECORD_RESOLUTION = 0x0252
    EGTS_CRASH_PRE_RECORD_TIME = 0x0253
    EGTS_CRASH_PRE_RECORD_RESOLUTION = 0x0254
    
    # Запись траектории движения при ДТП
    EGTS_TRACK_RECORD_TIME = 0x025A
    EGTS_TRACK_PRE_RECORD_TIME = 0x025B
    EGTS_TRACK_RECORD_RESOLUTION = 0x025C
    
    # Параметры транспортного средства
    EGTS_VEHICLE_VIN = 0x0311
    EGTS_VEHICLE_PROPULSION_STORAGE_TYPE = 0x0313

    # Прочие параметры
    EGTS_GNSS_POWER_OFF_TIME = 0x0301
    EGTS_GNSS_DATA_RATE = 0x0302
    EGTS_GNSS_MIN_ELEVATION = 0x0303

    # Параметры устройства
    EGTS_UNIT_ID = 0x0404
    EGTS_UNIT_IMEI = 0x0405
    EGTS_UNIT_RS485_BAUD_RATE = 0x0406
    EGTS_UNIT_RS485_STOP_BITS = 0x0407
    EGTS_UNIT_RS485_PARITY = 0x0408
    EGTS_UNIT_HOME_DISPATCHER_ID = 0x0411
    EGTS_SERVICE_AUTH_METHOD = 0x0412
    EGTS_SERVER_CHECK_IN_PERIOD = 0x0413
    EGTS_SERVER_CHECK_IN_ATTEMPTS = 0x0414
    EGTS_SERVER_PACKET_TOUT = 0x0415
    EGTS_SERVER_PACKET_RETRANSMIT_ATTEMPTS = 0x0416
    EGTS_UNIT_MIC_LEVEL = 0x0417
    EGTS_UNIT_SPK_LEVEL = 0x0418
```

**FirmwareSubrecordType** (таблица 35):
```python
class FirmwareSubrecordType(IntEnum):
    """Типы подзаписей сервиса EGTS_FIRMWARE_SERVICE."""
    EGTS_SR_RECORD_RESPONSE = 0
    EGTS_SR_SERVICE_PART_DATA = 33
    EGTS_SR_SERVICE_FULL_DATA = 34
```

**EcallSubrecordType** (таблица 40):
```python
class EcallSubrecordType(IntEnum):
    """Типы подзаписей сервиса EGTS_ECALL_SERVICE."""
    EGTS_SR_RECORD_RESPONSE = 0
    EGTS_SR_ACCEL_DATA = 20
    EGTS_SR_RAW_MSD_DATA = 40
    EGTS_SR_TRACK_DATA = 62
```

**Charset** (таблица 29, поле CHS):
```python
class Charset(IntEnum):
    """Кодировка символов в команде.
    
    ГОСТ 33465-2015, таблица 29.
    
    Примечание: Для UCS2 используется utf-16-be без BOM (GSM стандарт).
    """
    CP1251 = 0          # CP-1251 (по умолчанию)
    ASCII = 1           # IAS (CCITT T.50)/ASCII
    BINARY = 2          # Бинарные данные
    LATIN1 = 3          # Latin 1
    BINARY2 = 4         # Бинарные данные
    JIS = 5             # JIS (X 0208-1990)
    CYRILLIC = 6        # Cyrillic
    LATIN_HEBREW = 7    # Latin/Hebrew
    UCS2 = 8            # UCS2 (utf-16-be без BOM)
```

**ServiceState** (таблица 26):
```python
class ServiceState(IntEnum):
    """Состояние сервиса."""
    EGTS_SST_IN_SERVICE = 0         # В рабочем состоянии
    EGTS_SST_OUT_OF_SERVICE = 128   # Выключен
    EGTS_SST_DENIED = 129           # Запрещен
    EGTS_SST_NO_CONF = 130          # Не настроен
    EGTS_SST_TEMP_UNAVAIL = 131     # Временно не доступен
```

3. Реализовать константы:

```python
# Версии и префиксы (таблица 4)
PRV = 0x01  # Protocol Version
PRF = 0x00  # Prefix

# Временные параметры ПТУ (таблица 13)
# Примечание: Эти параметры предназначены для использования на уровне приложения,
# а не библиотеки. Библиотека не управляет соединением и повторными попытками.
TL_RESPONSE_TO = 5      # Время ожидания подтверждения, секунды
TL_RESEND_ATTEMPTS = 3  # Число попыток отправки
TL_RECONNECT_TO = 30    # Время до повторного соединения, секунды

# Временные параметры ППУ (таблица 39)
# Примечание: Этот параметр предназначен для использования на уровне приложения.
# Библиотека не отслеживает время ожидания авторизации.
EGTS_SL_NOT_AUTH_TO = 6  # Время ожидания авторизации, секунды

# Ограничения (раздел 5.6.1.2)
MAX_PACKET_SIZE = 65535      # Максимальный размер пакета
MAX_SFRD_SIZE = 65517        # Максимальный размер SFRD
MAX_SMS_PACKET_SIZE = 140    # Максимальный размер SMS (байт)
MAX_CONCAT_SMS = 255         # Максимальное число частей SMS

# Кодировки и форматы
DEFAULT_ENCODING = 'cp1251'  # Кодировка строк по умолчанию
NULL_TERMINATOR = b'\x00'    # Нулевой байт-терминатор строк
```

**Критерии приёмки:**
- ✅ Все константы из ГОСТ присутствуют
- ✅ Имена соответствуют ГОСТ
- ✅ Типизированные перечисления (IntEnum, IntFlag)
- ✅ Docstring со ссылками на разделы ГОСТ

---

### 1.3 Исключения (`egts/exceptions.py`)

**Задачи:**

1. Создать файл `egts/exceptions.py`

2. Реализовать иерархию исключений:

```python
"""
Исключения библиотеки EGTS.

Все исключения наследуются от базового EGTSError для возможности
перехвата всех ошибок библиотеки одним except.
"""


class EGTSError(Exception):
    """
    Базовое исключение библиотеки EGTS.
    
    Все специфичные исключения наследуются от этого класса.
    """
    pass


class EGTSPacketError(EGTSError):
    """
    Ошибка при создании или парсинге пакета транспортного уровня.
    
    Возникает при:
    - Некорректных полях заголовка
    - Ошибке размера пакета
    - Неверном формате данных
    """
    pass


class EGTSRecordError(EGTSError):
    """
    Ошибка при создании или парсинге записи уровня поддержки услуг.
    
    Возникает при:
    - Некорректных полях записи
    - Ошибке размера записи
    - Несоответствии флагов и полей
    """
    pass


class EGTSCRCError(EGTSError):
    """
    Ошибка контрольной суммы.
    
    Возникает при:
    - Несовпадении CRC заголовка (HCS)
    - Несовпадении CRC данных (SFRCS)
    """
    pass


class EGTSValidationError(EGTSError):
    """
    Ошибка валидации данных.
    
    Возникает при:
    - Выходе значения за допустимый диапазон
    - Несоответствии типа данных
    - Нарушении бизнес-логики протокола
    """
    pass
```

**Критерии приёмки:**
- ✅ Иерархия исключений создана
- ✅ Docstring с описанием случаев возникновения
- ✅ Наследование от EGTSError

---

### 1.4 Типы данных (`egts/types.py`)

**Задачи:**

1. Создать файл `egts/types.py`

2. Импортировать константы:
```python
from egts.constants import DEFAULT_ENCODING, NULL_TERMINATOR
```

3. Реализовать функции упаковки:

```python
def pack_boolean(value: bool) -> bytes:
    """
    Упаковка BOOLEAN (1 байт).
    
    Args:
        value: True или False
        
    Returns:
        bytes: 1 байт (0x00 или 0x01)
        
    Raises:
        EGTSValidationError: Если value не bool
        
    ГОСТ 33465-2015, таблица 2
    """
    if not isinstance(value, bool):
        raise EGTSValidationError(f"Expected bool, got {type(value)}")
    return b'\x01' if value else b'\x00'


def pack_byte(value: int) -> bytes:
    """
    Упаковка BYTE (1 байт, без знака).
    
    Args:
        value: Целое число 0..255
        
    Returns:
        bytes: 1 байт
        
    Raises:
        EGTSValidationError: Если value вне диапазона 0..255
        
    ГОСТ 33465-2015, таблица 2
    """
    if not (0 <= value <= 255):
        raise EGTSValidationError(f"BYTE value {value} out of range 0..255")
    return value.to_bytes(1, byteorder='little')


def pack_ushort(value: int) -> bytes:
    """
    Упаковка USHORT (2 байта, без знака, little-endian).
    
    Args:
        value: Целое число 0..65535
        
    Returns:
        bytes: 2 байта
        
    Raises:
        EGTSValidationError: Если value вне диапазона 0..65535
        
    ГОСТ 33465-2015, таблица 2
    """
    if not (0 <= value <= 65535):
        raise EGTSValidationError(f"USHORT value {value} out of range 0..65535")
    return value.to_bytes(2, byteorder='little')


def pack_uint(value: int) -> bytes:
    """
    Упаковка UINT (4 байта, без знака, little-endian).
    
    Args:
        value: Целое число 0..4294967295
        
    Returns:
        bytes: 4 байта
        
    Raises:
        EGTSValidationError: Если value вне диапазона 0..4294967295
        
    ГОСТ 33465-2015, таблица 2
    """
    if not (0 <= value <= 4294967295):
        raise EGTSValidationError(f"UINT value {value} out of range 0..4294967295")
    return value.to_bytes(4, byteorder='little')


def pack_ulong(value: int) -> bytes:
    """
    Упаковка ULONG (8 байт, без знака, little-endian).
    
    Args:
        value: Целое число 0..18446744073709551615
        
    Returns:
        bytes: 8 байт
        
    Raises:
        EGTSValidationError: Если value вне диапазона 0..18446744073709551615
        
    ГОСТ 33465-2015, таблица 2
    """
    if not (0 <= value <= 18446744073709551615):
        raise EGTSValidationError(f"ULONG value {value} out of range")
    return value.to_bytes(8, byteorder='little')


def pack_short(value: int) -> bytes:
    """
    Упаковка SHORT (2 байта, со знаком, little-endian).
    
    Args:
        value: Целое число -32768..32767
        
    Returns:
        bytes: 2 байта
        
    Raises:
        EGTSValidationError: Если value вне диапазона -32768..32767
        
    ГОСТ 33465-2015, таблица 2
    """
    if not (-32768 <= value <= 32767):
        raise EGTSValidationError(f"SHORT value {value} out of range -32768..32767")
    return value.to_bytes(2, byteorder='little', signed=True)


def pack_int(value: int) -> bytes:
    """
    Упаковка INT (4 байта, со знаком, little-endian).

    Args:
        value: Целое число -2147483648..2147483647

    Returns:
        bytes: 4 байта

    Raises:
        EGTSValidationError: Если value вне диапазона -2147483648..2147483647

    ГОСТ 33465-2015, таблица 2
    """
    if not (-2147483648 <= value <= 2147483647):
        raise EGTSValidationError(f"INT value {value} out of range")
    return value.to_bytes(4, byteorder='little', signed=True)


def pack_float(value: float) -> bytes:
    """
    Упаковка FLOAT (4 байта, со знаком, little-endian, IEEE 754).

    Args:
        value: Дробное число ±1,2E–38 … 3,4E+38

    Returns:
        bytes: 4 байта

    Raises:
        EGTSValidationError: Если value вне диапазона FLOAT

    ГОСТ 33465-2015, таблица 2
    """
    import struct
    try:
        return struct.pack('<f', value)  # little-endian float
    except struct.error as e:
        raise EGTSValidationError(f"FLOAT value {value} out of range: {e}")


def pack_double(value: float) -> bytes:
    """
    Упаковка DOUBLE (8 байт, со знаком, little-endian, IEEE 754).

    Args:
        value: Дробное число ±2,2E–308 … 1,7E+308

    Returns:
        bytes: 8 байт

    Raises:
        EGTSValidationError: Если value вне диапазона DOUBLE

    ГОСТ 33465-2015, таблица 2
    """
    import struct
    try:
        return struct.pack('<d', value)  # little-endian double
    except struct.error as e:
        raise EGTSValidationError(f"DOUBLE value {value} out of range: {e}")


def pack_string(value: str, encoding: str = DEFAULT_ENCODING) -> bytes:
    """
    Упаковка STRING (null-terminated строка).
    
    Args:
        value: Строка для упаковки
        encoding: Кодировка (по умолчанию CP-1251)
        
    Returns:
        bytes: Строка в кодировке + нулевой терминатор
        
    Raises:
        EGTSValidationError: Если value не str
        
    ГОСТ 33465-2015, таблица 2
    """
    if not isinstance(value, str):
        raise EGTSValidationError(f"Expected str, got {type(value)}")
    return value.encode(encoding) + NULL_TERMINATOR


def pack_binary(data: bytes) -> bytes:
    """
    Упаковка BINARY (последовательность байт).
    
    Args:
        data: Байты для упаковки
        
    Returns:
        bytes: Те же байты
        
    ГОСТ 33465-2015, таблица 2
    """
    return bytes(data)
```

4. Реализовать функции распаковки:

```python
def unpack_boolean(data: bytes, offset: int = 0) -> tuple[bool, int]:
    """
    Распаковка BOOLEAN.
    
    Args:
        data: Байты для распаковки
        offset: Смещение в данных
        
    Returns:
        tuple[bool, int]: (значение, новое смещение)
        
    Raises:
        EGTSValidationError: Если недостаточно данных
        
    ГОСТ 33465-2015, таблица 2
    """
    if len(data) < offset + 1:
        raise EGTSValidationError("Not enough data to unpack BOOLEAN")
    value = bool(data[offset])
    return value, offset + 1


def unpack_byte(data: bytes, offset: int = 0) -> tuple[int, int]:
    """
    Распаковка BYTE.
    
    Returns:
        tuple[int, int]: (значение, новое смещение)
    """
    if len(data) < offset + 1:
        raise EGTSValidationError("Not enough data to unpack BYTE")
    value = data[offset]
    return value, offset + 1


def unpack_ushort(data: bytes, offset: int = 0) -> tuple[int, int]:
    """
    Распаковка USHORT (2 байта, little-endian).
    
    Returns:
        tuple[int, int]: (значение, новое смещение)
    """
    if len(data) < offset + 2:
        raise EGTSValidationError("Not enough data to unpack USHORT")
    value = int.from_bytes(data[offset:offset+2], byteorder='little')
    return value, offset + 2


def unpack_uint(data: bytes, offset: int = 0) -> tuple[int, int]:
    """
    Распаковка UINT (4 байта, little-endian).
    
    Returns:
        tuple[int, int]: (значение, новое смещение)
    """
    if len(data) < offset + 4:
        raise EGTSValidationError("Not enough data to unpack UINT")
    value = int.from_bytes(data[offset:offset+4], byteorder='little')
    return value, offset + 4


def unpack_ulong(data: bytes, offset: int = 0) -> tuple[int, int]:
    """
    Распаковка ULONG (8 байт, little-endian).
    
    Returns:
        tuple[int, int]: (значение, новое смещение)
    """
    if len(data) < offset + 8:
        raise EGTSValidationError("Not enough data to unpack ULONG")
    value = int.from_bytes(data[offset:offset+8], byteorder='little')
    return value, offset + 8


def unpack_short(data: bytes, offset: int = 0) -> tuple[int, int]:
    """
    Распаковка SHORT (2 байта, little-endian, со знаком).
    
    Returns:
        tuple[int, int]: (значение, новое смещение)
    """
    if len(data) < offset + 2:
        raise EGTSValidationError("Not enough data to unpack SHORT")
    value = int.from_bytes(data[offset:offset+2], byteorder='little', signed=True)
    return value, offset + 2


def unpack_int(data: bytes, offset: int = 0) -> tuple[int, int]:
    """
    Распаковка INT (4 байта, little-endian, со знаком).

    Returns:
        tuple[int, int]: (значение, новое смещение)
    """
    if len(data) < offset + 4:
        raise EGTSValidationError("Not enough data to unpack INT")
    value = int.from_bytes(data[offset:offset+4], byteorder='little', signed=True)
    return value, offset + 4


def unpack_float(data: bytes, offset: int = 0) -> tuple[float, int]:
    """
    Распаковка FLOAT (4 байта, little-endian, IEEE 754).

    Args:
        data: Байты для распаковки
        offset: Смещение в данных

    Returns:
        tuple[float, int]: (значение, новое смещение)

    Raises:
        EGTSValidationError: Если недостаточно данных

    ГОСТ 33465-2015, таблица 2
    """
    import struct
    if len(data) < offset + 4:
        raise EGTSValidationError("Not enough data to unpack FLOAT")
    value = struct.unpack('<f', data[offset:offset+4])[0]
    return value, offset + 4


def unpack_double(data: bytes, offset: int = 0) -> tuple[float, int]:
    """
    Распаковка DOUBLE (8 байт, little-endian, IEEE 754).

    Args:
        data: Байты для распаковки
        offset: Смещение в данных

    Returns:
        tuple[float, int]: (значение, новое смещение)

    Raises:
        EGTSValidationError: Если недостаточно данных

    ГОСТ 33465-2015, таблица 2
    """
    import struct
    if len(data) < offset + 8:
        raise EGTSValidationError("Not enough data to unpack DOUBLE")
    value = struct.unpack('<d', data[offset:offset+8])[0]
    return value, offset + 8


def unpack_string(data: bytes, offset: int = 0,
                  encoding: str = DEFAULT_ENCODING) -> tuple[str, int]:
    """
    Распаковка STRING (null-terminated).

    Args:
        data: Байты для распаковки
        offset: Смещение в данных
        encoding: Кодировка (по умолчанию CP-1251)

    Returns:
        tuple[str, int]: (строка, новое смещение после терминатора)

    Raises:
        EGTSValidationError: Если не найден нулевой терминатор
    """
    null_pos = data.find(NULL_TERMINATOR, offset)
    if null_pos == -1:
        raise EGTSValidationError("Null terminator not found in STRING")
    value = data[offset:null_pos].decode(encoding)
    return value, null_pos + 1


def pack_fixed_string(value: str, length: int, encoding: str = DEFAULT_ENCODING) -> bytes:
    """
    Упаковка STRING фиксированной длины (без нулевого терминатора).

    Args:
        value: Строка для упаковки
        length: Фиксированная длина в байтах
        encoding: Кодировка (по умолчанию CP-1251)

    Returns:
        bytes: Строка в кодировке, дополненная нулями до length байт

    Raises:
        EGTSValidationError: Если value не str или длина превышает length

    ГОСТ 33465-2015, таблицы 19, 21, 22 (IMEI, IMSI, VIN)
    """
    if not isinstance(value, str):
        raise EGTSValidationError(f"Expected str, got {type(value)}")
    encoded = value.encode(encoding)
    if len(encoded) > length:
        raise EGTSValidationError(
            f"String '{value}' encoded length {len(encoded)} exceeds fixed length {length}"
        )
    # Дополняем нулями до фиксированной длины
    return encoded.ljust(length, b'\x00')


def unpack_fixed_string(data: bytes, offset: int, length: int,
                        encoding: str = DEFAULT_ENCODING) -> tuple[str, int]:
    """
    Распаковка STRING фиксированной длины (без нулевого терминатора).

    Args:
        data: Байты для распаковки
        offset: Смещение в данных
        length: Фиксированная длина в байтах
        encoding: Кодировка (по умолчанию CP-1251)

    Returns:
        tuple[str, int]: (строка, новое смещение)

    Raises:
        EGTSValidationError: Если недостаточно данных

    ГОСТ 33465-2015, таблицы 19, 21, 22 (IMEI, IMSI, VIN)
    """
    if len(data) < offset + length:
        raise EGTSValidationError(
            f"Not enough data to unpack fixed string of length {length}"
        )
    # Извлекаем байты и удаляем нулевые байты справа
    value = data[offset:offset+length].rstrip(b'\x00').decode(encoding)
    return value, offset + length
```

**Критерии приёмки:**
- ✅ Все функции упаковки/распаковки реализованы
- ✅ Валидация диапазонов значений
- ✅ Little-endian порядок байт
- ✅ CP-1251 кодировка для строк
- ✅ Фиксированные строки для IMEI, IMSI, VIN
- ✅ Docstring со ссылками на ГОСТ
- ✅ Аннотации типов

---

### 1.5 CRC (`egts/crc.py`)

**Задачи:**

1. Создать файл `egts/crc.py`

2. Импортировать библиотеку:
```python
import crccheck
```

3. Реализовать CRC-8 (приложение Д):

```python
def crc8(data: bytes) -> int:
    """
    Расчёт CRC-8 для заголовка пакета.
    
    Параметры алгоритма (ГОСТ 33465-2015, приложение Д):
    - Poly: 0x31 (x^8 + x^5 + x^4 + 1)
    - Init: 0xFF
    - XorOut: 0x00
    - Revert: False
    
    Args:
        data: Байты для расчёта CRC
        
    Returns:
        int: CRC-8 (1 байт)
        
    Пример:
        >>> crc8(b"123456789")
        247  # 0xF7
    """
    crc = crccheck.Crc8(
        poly=0x31,
        initvalue=0xFF,
        xorout=0x00,
        refin=False,
        refout=False
    )
    return crc.calc(data)
```

4. Реализовать CRC-16-CCITT (приложение Г):

```python
def crc16(data: bytes) -> int:
    """
    Расчёт CRC-16-CCITT для данных уровня поддержки услуг.
    
    Параметры алгоритма (ГОСТ 33465-2015, приложение Г):
    - Poly: 0x1021 (x^16 + x^12 + x^5 + 1)
    - Init: 0xFFFF
    - XorOut: 0x0000
    - Revert: False
    
    Args:
        data: Байты для расчёта CRC
        
    Returns:
        int: CRC-16 (2 байта)
        
    Пример:
        >>> crc16(b"123456789")
        10673  # 0x29B1
    """
    crc = crccheck.Crc16(
        poly=0x1021,
        initvalue=0xFFFF,
        xorout=0x0000,
        refin=False,
        refout=False
    )
    return crc.calc(data)
```

**Критерии приёмки:**
- ✅ CRC-8 с параметрами из приложения Д
- ✅ CRC-16-CCITT с параметрами из приложения Г
- ✅ Тесты на известных данных ("123456789")

---

### 1.6 Пакет транспортного уровня (`egts/transport.py`)

**Задачи:**

1. Создать файл `egts/transport.py`

2. Импортировать зависимости:
```python
from dataclasses import dataclass, field
from typing import Optional

from egts.constants import (
    PRV, PRF, MAX_PACKET_SIZE, MAX_SFRD_SIZE,
    PacketType, Priority
)
from egts.exceptions import EGTSPacketError, EGTSCRCError, EGTSValidationError
from egts.types import (
    pack_byte, pack_ushort, pack_uint,
    unpack_byte, unpack_ushort, unpack_uint
)
from egts.crc import crc8, crc16
```

3. Реализовать класс `EgtsPacket`:

```python
@dataclass
class EgtsPacket:
    """
    Пакет протокола транспортного уровня (ПТУ).
    
    Структура пакета (ГОСТ 33465-2015, раздел 5.6, таблица 3):
    ┌────────────┬──────────────┬─────────────┐
    │ Заголовок  │    SFRD      │    SFRCS    │
    │ (16 байт)  │ (0-65517 байт)│  (2 байта)  │
    └────────────┴──────────────┴─────────────┘
    
    Attributes:
        prv: Protocol Version (должен быть 0x01)
        skid: Security Key ID (идентификатор ключа шифрования)
        prf: Prefix (должен быть 0x00)
        rte: Route (флаг маршрутизации)
        ena: Encryption Algorithm (код алгоритма шифрования)
        cmp: Compressed (флаг сжатия данных)
        pr: Priority (приоритет маршрутизации)
        hl: Header Length (длина заголовка в байтах)
        he: Header Encoding (метод кодирования, зарезервировано)
        fdl: Frame Data Length (размер SFRD)
        pid: Packet Identifier (номер пакета, 0-65535)
        pt: Packet Type (тип пакета)
        pra: Peer Address (адрес отправителя, опционально)
        rca: Recipient Address (адрес получателя, опционально)
        ttl: Time To Live (время жизни пакета, опционально)
        hcs: Header Check Sum (CRC-8 заголовка)
        sfrd: Services Frame Data (данные уровня поддержки услуг)
        sfrcs: Services Frame Data Check Sum (CRC-16 SFRD)
    """
    
    # Обязательные поля заголовка
    prv: int = PRV  # Protocol Version = 0x01
    skid: int = 0   # Security Key ID
    prf: int = PRF  # Prefix = 0x00
    rte: bool = False  # Route flag
    ena: int = 0  # Encryption Algorithm
    cmp: bool = False  # Compressed flag
    pr: Priority = Priority.MEDIUM  # Priority
    hl: int = 16  # Header Length (16 без маршрутизации, 19 с маршрутизацией)
    he: int = 0  # Header Encoding (зарезервировано)
    fdl: int = 0  # Frame Data Length (вычисляется автоматически)
    pid: int = 0  # Packet Identifier
    pt: PacketType = PacketType.EGTS_PT_APPDATA  # Packet Type
    hcs: int = 0  # Header Check Sum (вычисляется автоматически)
    
    # Опциональные поля маршрутизации
    pra: Optional[int] = None  # Peer Address
    rca: Optional[int] = None  # Recipient Address
    ttl: Optional[int] = None  # Time To Live
    
    # Данные
    sfrd: bytes = b''  # Services Frame Data
    sfrcs: Optional[int] = None  # Services Frame Data Check Sum
    
    def _build_flags_byte(self) -> int:
        """
        Построение байта флагов (PRF/RTE/ENA/CMP/PR).
        
        Биты:
        - 7: PRF (Prefix) — должен быть 0
        - 6: RTE (Route)
        - 5-4: ENA (Encryption Algorithm)
        - 3: CMP (Compressed)
        - 2-1: PR (Priority)
        - 0: зарезервировано
        
        Returns:
            int: Байт флагов
        """
        flags = 0
        flags |= (self.prf & 0x01) << 7
        flags |= (int(self.rte) & 0x01) << 6
        flags |= (self.ena & 0x03) << 4
        flags |= (int(self.cmp) & 0x01) << 3
        flags |= (self.pr.value & 0x03) << 1
        return flags
    
    def _parse_flags_byte(self, flags: int) -> None:
        """
        Разбор байта флагов.
        
        Args:
            flags: Байт флагов из пакета
        """
        self.prf = (flags >> 7) & 0x01
        self.rte = bool((flags >> 6) & 0x01)
        self.ena = (flags >> 4) & 0x03
        self.cmp = bool((flags >> 3) & 0x01)
        self.pr = Priority((flags >> 1) & 0x03)
    
    def pack_header(self) -> bytes:
        """
        Упаковка заголовка пакета.

        Returns:
            bytes: Упакованный заголовок

        Raises:
            EGTSPacketError: При ошибке упаковки
        
        ГОСТ 33465-2015, таблица 3, раздел 5.6.1.3:
        - HL без маршрутизации (RTE=0) = 11 байт
        - HL с маршрутизацией (RTE=1) = 16 байт
        """
        # Вычисляем HL с учётом RTE (таблица 3 ГОСТ)
        # Без маршрутизации: PRV+SKID+FLAGS+HL+HE+FDL+PID+PT+HCS = 11 байт
        # С маршрутизацией: + PRA(2) + RCA(2) + TTL(1) = 16 байт
        if self.rte:
            self.hl = 16  # 11 + 2 (PRA) + 2 (RCA) + 1 (TTL)
        else:
            self.hl = 11

        # Вычисляем FDL
        self.fdl = len(self.sfrd)

        # Строим заголовок без HCS
        header = bytearray()
        header.extend(pack_byte(self.prv))  # PRV
        header.extend(pack_byte(self.skid))  # SKID

        # Байт флагов
        flags = self._build_flags_byte()
        header.extend(pack_byte(flags))

        header.extend(pack_byte(self.hl))  # HL
        header.extend(pack_byte(self.he))  # HE
        header.extend(pack_ushort(self.fdl))  # FDL
        header.extend(pack_ushort(self.pid))  # PID
        header.extend(pack_byte(self.pt.value))  # PT

        # Опциональные поля маршрутизации
        if self.rte:
            if self.pra is None or self.rca is None or self.ttl is None:
                raise EGTSPacketError("RTE=1 requires PRA, RCA, TTL")
            header.extend(pack_ushort(self.pra))  # PRA
            header.extend(pack_ushort(self.rca))  # RCA
            header.extend(pack_byte(self.ttl))  # TTL

        # Вычисляем HCS (CRC-8 от всех байт заголовка без HCS)
        self.hcs = crc8(header)
        header.extend(pack_byte(self.hcs))

        return bytes(header)
    
    def pack(self) -> bytes:
        """
        Упаковка полного пакета.
        
        Returns:
            bytes: Упакованный пакет
            
        Raises:
            EGTSPacketError: При ошибке упаковки
            EGTSValidationError: При валидации
            
        ГОСТ 33465-2015, раздел 5.6
        """
        # Валидация
        self.validate()
        
        # Упаковка заголовка
        header = self.pack_header()
        
        # Вычисляем SFRCS (CRC-16 от SFRD)
        if self.sfrd:
            self.sfrcs = crc16(self.sfrd)
        else:
            self.sfrcs = None
        
        # Сборка пакета
        packet = bytearray(header)
        packet.extend(self.sfrd)
        
        if self.sfrcs is not None:
            packet.extend(pack_ushort(self.sfrcs))
        
        return bytes(packet)
    
    @staticmethod
    def unpack(data: bytes) -> 'EgtsPacket':
        """
        Распаковка пакета из байтов.

        Args:
            data: Байты пакета

        Returns:
            EgtsPacket: Распакованный пакет

        Raises:
            EGTSPacketError: При ошибке распаковки
            EGTSCRCError: При ошибке контрольной суммы
            EGTSValidationError: При валидации

        ГОСТ 33465-2015, раздел 5.6, таблица 3
        
        Примечание: SFRCS обязателен при FDL > 0. При отсутствии SFRCS
        выбрасывается ошибка EGTSPacketError.
        """
        # Минимальный размер заголовка без маршрутизации = 11 байт
        if len(data) < 11:
            raise EGTSPacketError("Packet too short (minimum 11 bytes)")

        packet = EgtsPacket()
        offset = 0

        # PRV
        packet.prv, offset = unpack_byte(data, offset)

        # SKID
        packet.skid, offset = unpack_byte(data, offset)

        # Флаги
        flags, offset = unpack_byte(data, offset)
        packet._parse_flags_byte(flags)

        # HL
        packet.hl, offset = unpack_byte(data, offset)

        # HE
        packet.he, offset = unpack_byte(data, offset)

        # FDL
        packet.fdl, offset = unpack_ushort(data, offset)

        # PID
        packet.pid, offset = unpack_ushort(data, offset)

        # PT
        pt_value, offset = unpack_byte(data, offset)
        try:
            packet.pt = PacketType(pt_value)
        except ValueError:
            raise EGTSPacketError(f"Unknown packet type: {pt_value}")

        # Опциональные поля маршрутизации
        if packet.rte:
            packet.pra, offset = unpack_ushort(data, offset)
            packet.rca, offset = unpack_ushort(data, offset)
            packet.ttl, offset = unpack_byte(data, offset)

        # HCS
        hcs_received, offset = unpack_byte(data, offset)

        # Проверка HCS
        hcs_calculated = crc8(data[:offset-1])  # Без последнего байта (HCS)
        if hcs_received != hcs_calculated:
            raise EGTSCRCError(
                f"HCS mismatch: received {hcs_received}, calculated {hcs_calculated}"
            )
        packet.hcs = hcs_received

        # SFRD
        if packet.fdl > 0:
            if len(data) < offset + packet.fdl:
                raise EGTSPacketError("Not enough data for SFRD")
            packet.sfrd = data[offset:offset + packet.fdl]
            offset += packet.fdl
        else:
            packet.sfrd = b''

        # SFRCS обязателен при FDL > 0 (таблица 3, поле SFRCS)
        if packet.fdl > 0:
            if len(data) < offset + 2:
                raise EGTSPacketError(
                    f"SFRCS missing: FDL={packet.fdl}, but no SFRCS found"
                )
            sfrcs_received, _ = unpack_ushort(data, offset)
            sfrcs_calculated = crc16(packet.sfrd)
            if sfrcs_received != sfrcs_calculated:
                raise EGTSCRCError(
                    f"SFRCS mismatch: received {sfrcs_received}, calculated {sfrcs_calculated}"
                )
            packet.sfrcs = sfrcs_received

        # Финальная валидация
        packet.validate()

        return packet
    
    def validate(self) -> None:
        """
        Валидация полей пакета.

        Raises:
            EGTSValidationError: При ошибке валидации
        
        ГОСТ 33465-2015, раздел 5.6.1.3 (поле HL), таблица 3:
        - HL без маршрутизации = 11 байт
        - HL с маршрутизацией = 16 байт
        """
        # PRV должен быть 0x01
        if self.prv != PRV:
            raise EGTSValidationError(
                f"Invalid PRV: expected {PRV} (0x01), got {self.prv}"
            )

        # PRF должен быть 0x00
        if self.prf != PRF:
            raise EGTSValidationError(
                f"Invalid PRF: expected {PRF} (0x00), got {self.prf}"
            )

        # Проверка HL (Header Length) согласно таблице 3 ГОСТ
        # Без маршрутизации (RTE=0): 11 байт
        # С маршрутизацией (RTE=1): 16 байт
        expected_hl = 11 if not self.rte else 16
        if self.hl != expected_hl:
            raise EGTSValidationError(
                f"HL mismatch: expected {expected_hl}, got {self.hl}. "
                f"RTE={self.rte}"
            )

        # Проверка размера пакета
        total_size = self.hl + self.fdl
        if self.sfrcs is not None:
            total_size += 2

        if total_size > MAX_PACKET_SIZE:
            raise EGTSValidationError(
                f"Packet size {total_size} exceeds maximum {MAX_PACKET_SIZE}"
            )

        # Проверка RTE и опциональных полей
        if self.rte:
            if self.pra is None:
                raise EGTSValidationError("RTE=1 requires PRA")
            if self.rca is None:
                raise EGTSValidationError("RTE=1 requires RCA")
            if self.ttl is None:
                raise EGTSValidationError("RTE=1 requires TTL")

        # Проверка FDL
        if self.fdl > MAX_SFRD_SIZE:
            raise EGTSValidationError(
                f"SFRD size {self.fdl} exceeds maximum {MAX_SFRD_SIZE}"
            )

        # Примечание: флаги CMP (сжатие) и ENA (шифрование) не обрабатываются
        # библиотекой, так как алгоритмы не определены в данной версии протокола.
        # Данные поля копируются как есть, приложение должно само обрабатывать
        # сжатие/шифрование при необходимости.
    
    def __repr__(self) -> str:
        return (
            f"EgtsPacket(pid={self.pid}, pt={self.pt.name}, "
            f"sfrd_len={len(self.sfrd)}, rte={self.rte})"
        )
```

**Критерии приёмки:**
- ✅ Все поля заголовка согласно таблице 3
- ✅ Упаковка/распаковка заголовка
- ✅ Подсчёт HCS (CRC-8)
- ✅ Подсчёт SFRCS (CRC-16)
- ✅ Валидация полей
- ✅ Обработка RTE флага
- ✅ Docstring со ссылками на ГОСТ

---

### 1.6.1 Поддержка пакетов типа EGTS_PT_RESPONSE (тип 0)

**Задачи:**

1. Добавить класс `EgtsResponsePacket` для пакетов-ответов:

```python
from dataclasses import dataclass
from typing import List, Optional

from egts.constants import ResultCode, PacketType
from egts.record import EgtsRecord


@dataclass
class EgtsResponsePacket:
    """
    Пакет-ответ EGTS_PT_RESPONSE (тип 0).

    Структура SFRD (таблица 6 ГОСТ):
    - RPID (USHORT) — идентификатор подтверждаемого пакета
    - PR (BYTE) — код результата обработки
    - SDR (BINARY) — опциональные записи

    Attributes:
        rpid: Response Packet ID (идентификатор подтверждаемого пакета)
        pr: Processing Result (код результата)
        records: Список записей (SDR)
    """
    rpid: int  # USHORT
    pr: ResultCode  # BYTE
    records: List[EgtsRecord] = None

    def __post_init__(self):
        if self.records is None:
            self.records = []

    def pack(self) -> bytes:
        """
        Упаковка SFRD пакета-ответа.

        Returns:
            bytes: Упакованные данные SFRD

        ГОСТ 33465-2015, таблица 6
        """
        from egts.types import pack_ushort, pack_byte
        data = bytearray()

        # RPID
        data.extend(pack_ushort(self.rpid))

        # PR
        data.extend(pack_byte(self.pr.value if isinstance(self.pr, ResultCode) else self.pr))

        # Записи (SDR)
        for record in self.records:
            data.extend(record.pack())

        return bytes(data)

    @staticmethod
    def unpack(sfrd_data: bytes) -> 'EgtsResponsePacket':
        """
        Распаковка SFRD пакета-ответа.

        Args:
            sfrd_data: Данные SFRD

        Returns:
            EgtsResponsePacket: Распакованный пакет-ответ

        ГОСТ 33465-2015, таблица 6
        """
        from egts.types import unpack_ushort, unpack_byte
        from egts.record import EgtsRecord

        offset = 0

        # RPID
        rpid, offset = unpack_ushort(sfrd_data, offset)

        # PR
        pr_value, offset = unpack_byte(sfrd_data, offset)
        pr = ResultCode(pr_value)

        # Записи (SDR) — парсим пока есть данные
        records = []
        while offset < len(sfrd_data):
            record, bytes_read = EgtsRecord.unpack(sfrd_data, offset)
            records.append(record)
            offset += bytes_read

        return EgtsResponsePacket(rpid=rpid, pr=pr, records=records)
```

**Критерии приёмки:**
- ✅ Класс EgtsResponsePacket создан
- ✅ Упаковка/распаковка RPID и PR
- ✅ Поддержка списка записей SDR
- ✅ Интеграция с EgtsRecord

---

### 1.6.2 Поддержка пакетов типа EGTS_PT_SIGNED_APPDATA (тип 2)

**Задачи:**

1. Добавить класс `EgtsSignedAppdataPacket` для подписанных пакетов:

```python
from dataclasses import dataclass
from typing import List

from egts.constants import PacketType
from egts.record import EgtsRecord


@dataclass
class EgtsSignedAppdataPacket:
    """
    Подписанный пакет EGTS_PT_SIGNED_APPDATA (тип 2).

    Структура SFRD (таблица 7 ГОСТ):
    - SIGL (USHORT) — длина подписи
    - SIGD (BINARY) — данные подписи
    - SDR (BINARY) — записи

    Attributes:
        sigl: Signature Length (длина подписи)
        sigd: Signature Data (данные подписи)
        records: Список записей (SDR)
    """
    sigl: int  # USHORT
    sigd: bytes  # BINARY (0-512 байт)
    records: List[EgtsRecord] = None

    def __post_init__(self):
        if self.records is None:
            self.records = []
        # SIGL вычисляется автоматически при упаковке
        self.sigl = len(self.sigd)

    def pack(self) -> bytes:
        """
        Упаковка SFRD подписанного пакета.

        Returns:
            bytes: Упакованные данные SFRD

        ГОСТ 33465-2015, таблица 7
        """
        from egts.types import pack_ushort
        data = bytearray()

        # SIGL
        self.sigl = len(self.sigd)
        data.extend(pack_ushort(self.sigl))

        # SIGD
        data.extend(self.sigd)

        # Записи (SDR)
        for record in self.records:
            data.extend(record.pack())

        return bytes(data)

    @staticmethod
    def unpack(sfrd_data: bytes) -> 'EgtsSignedAppdataPacket':
        """
        Распаковка SFRD подписанного пакета.

        Args:
            sfrd_data: Данные SFRD

        Returns:
            EgtsSignedAppdataPacket: Распакованный подписанный пакет

        ГОСТ 33465-2015, таблица 7
        """
        from egts.types import unpack_ushort
        from egts.record import EgtsRecord

        offset = 0

        # SIGL
        sigl, offset = unpack_ushort(sfrd_data, offset)

        # SIGD
        sigd = sfrd_data[offset:offset + sigl]
        offset += sigl

        # Записи (SDR) — парсим пока есть данные
        records = []
        while offset < len(sfrd_data):
            record, bytes_read = EgtsRecord.unpack(sfrd_data, offset)
            records.append(record)
            offset += bytes_read

        return EgtsSignedAppdataPacket(sigl=sigl, sigd=sigd, records=records)
```

**Критерии приёмки:**
- ✅ Класс EgtsSignedAppdataPacket создан
- ✅ Упаковка/распаковка SIGL/SIGD
- ✅ Поддержка списка записей SDR
- ✅ Интеграция с EgtsRecord

---

### 1.7 Запись уровня поддержки услуг (`egts/record.py`)

**Задачи:**

1. Создать файл `egts/record.py`

2. Импортировать зависимости:
```python
from dataclasses import dataclass, field
from typing import Optional

from egts.constants import ServiceType, RecordFlags
from egts.exceptions import EGTSRecordError, EGTSValidationError
from egts.types import (
    pack_byte, pack_ushort, pack_uint,
    unpack_byte, unpack_ushort, unpack_uint
)
```

3. Реализовать класс `EgtsRecord`:

```python
@dataclass
class EgtsRecord:
    """
    Запись протокола уровня поддержки услуг (ППУ).
    
    Структура записи (ГОСТ 33465-2015, раздел 6.6, таблица 14):
    ┌─────────────┬──────────────┐
    │ Заголовок   │    Данные    │
    │ (9+ байт)   │ (переменный) │
    └─────────────┴──────────────┘
    
    Attributes:
        rl: Record Length (длина записи в байтах, включая RL)
        rn: Record Number (номер записи, 0-65535)
        rfl: Record Flags (флаги записи)
        oid: Object Identifier (идентификатор объекта, опционально)
        evid: Event Identifier (идентификатор события, опционально)
        tm: Time (время возникновения данных, опционально)
        sst: Source Service Type (тип сервиса-источника)
        rst: Recipient Service Type (тип сервиса-получателя)
        rd: Record Data (данные записи)
    """
    
    rl: int = 0  # Record Length (вычисляется автоматически)
    rn: int = 0  # Record Number
    rfl: RecordFlags = RecordFlags(0)  # Record Flags
    oid: Optional[int] = None  # Object Identifier
    evid: Optional[int] = None  # Event Identifier
    tm: Optional[int] = None  # Time
    sst: ServiceType = ServiceType.EGTS_AUTH_SERVICE  # Source Service Type
    rst: ServiceType = ServiceType.EGTS_AUTH_SERVICE  # Recipient Service Type
    rd: bytes = b''  # Record Data
    
    def pack(self) -> bytes:
        """
        Упаковка записи.
        
        Returns:
            bytes: Упакованная запись
            
        Raises:
            EGTSRecordError: При ошибке упаковки
            EGTSValidationError: При валидации
            
        ГОСТ 33465-2015, раздел 6.6, таблица 14
        """
        # Валидация
        self.validate()
        
        # Вычисляем RL
        # Базовый размер: RL(2) + RN(2) + RFL(1) + SST(1) + RST(1) = 7
        # + OID(4) если SODR=1
        # + EVID(4) если EVF=1
        # + TM(4) если используется
        # + RD (переменный)
        self.rl = 7  # Базовый размер без RD
        
        if RecordFlags.SODR in self.rfl:
            self.rl += 4
        if RecordFlags.EVF in self.rfl:
            self.rl += 4
        if self.tm is not None:
            self.rl += 4
        
        self.rl += len(self.rd)
        
        # Упаковка
        data = bytearray()
        data.extend(pack_ushort(self.rl))  # RL
        data.extend(pack_ushort(self.rn))  # RN
        
        # RFL
        data.extend(pack_byte(self.rfl.value))
        
        # Опциональные поля
        if RecordFlags.SODR in self.rfl:
            if self.oid is None:
                raise EGTSRecordError("SODR=1 requires OID")
            data.extend(pack_uint(self.oid))
        
        if RecordFlags.EVF in self.rfl:
            if self.evid is None:
                raise EGTSRecordError("EVF=1 requires EVID")
            data.extend(pack_uint(self.evid))
        
        if self.tm is not None:
            data.extend(pack_uint(self.tm))
        
        # SST, RST
        data.extend(pack_byte(self.sst.value))
        data.extend(pack_byte(self.rst.value))
        
        # RD
        data.extend(self.rd)
        
        return bytes(data)
    
    @staticmethod
    def unpack(data: bytes, offset: int = 0) -> tuple['EgtsRecord', int]:
        """
        Распаковка записи из байтов.
        
        Args:
            data: Байты для распаковки
            offset: Смещение в данных
            
        Returns:
            tuple[EgtsRecord, int]: (запись, новое смещение)
            
        Raises:
            EGTSRecordError: При ошибке распаковки
            EGTSValidationError: При валидации
            
        ГОСТ 33465-2015, раздел 6.6, таблица 14
        """
        if len(data) < offset + 2:
            raise EGTSRecordError("Not enough data to unpack RL")
        
        record = EgtsRecord()
        start_offset = offset
        
        # RL
        record.rl, offset = unpack_ushort(data, offset)
        
        # Проверка минимального размера
        if record.rl < 9:
            raise EGTSRecordError(f"Invalid RL: {record.rl} (minimum 9)")
        
        # RN
        record.rn, offset = unpack_ushort(data, offset)
        
        # RFL
        rfl_value, offset = unpack_byte(data, offset)
        record.rfl = RecordFlags(rfl_value)
        
        # Опциональные поля
        if RecordFlags.SODR in record.rfl:
            record.oid, offset = unpack_uint(data, offset)
        
        if RecordFlags.EVF in record.rfl:
            record.evid, offset = unpack_uint(data, offset)
        
        # TM (всегда присутствует если достаточно данных)
        # Определяем по позиции и RL
        remaining = record.rl - (offset - start_offset) - 2  # -2 для SST+RST
        if remaining >= 6:  # TM(4) + SST(1) + RST(1)
            record.tm, offset = unpack_uint(data, offset)
        
        # SST
        sst_value, offset = unpack_byte(data, offset)
        try:
            record.sst = ServiceType(sst_value)
        except ValueError:
            raise EGTSRecordError(f"Unknown SST: {sst_value}")
        
        # RST
        rst_value, offset = unpack_byte(data, offset)
        try:
            record.rst = ServiceType(rst_value)
        except ValueError:
            raise EGTSRecordError(f"Unknown RST: {rst_value}")
        
        # RD (оставшиеся байты до RL)
        rd_length = record.rl - (offset - start_offset)
        if rd_length > 0:
            if len(data) < offset + rd_length:
                raise EGTSRecordError("Not enough data for RD")
            record.rd = data[offset:offset + rd_length]
            offset += rd_length
        else:
            record.rd = b''
        
        # Валидация
        record.validate()
        
        return record, offset
    
    def validate(self) -> None:
        """
        Валидация полей записи.
        
        Raises:
            EGTSValidationError: При ошибке валидации
        """
        # Проверка RL
        if self.rl < 9:
            raise EGTSValidationError(f"Invalid RL: {self.rl} (minimum 9)")
        
        # Проверка соответствия флагов и полей
        if RecordFlags.SODR in self.rfl and self.oid is None:
            raise EGTSValidationError("SODR=1 requires OID field")
        
        if RecordFlags.EVF in self.rfl and self.evid is None:
            raise EGTSValidationError("EVF=1 requires EVID field")
        
        # Проверка SST/RST
        try:
            if isinstance(self.sst, int):
                ServiceType(self.sst)
        except ValueError:
            raise EGTSValidationError(f"Invalid SST: {self.sst}")
        
        try:
            if isinstance(self.rst, int):
                ServiceType(self.rst)
        except ValueError:
            raise EGTSValidationError(f"Invalid RST: {self.rst}")
    
    def __repr__(self) -> str:
        return (
            f"EgtsRecord(rn={self.rn}, sst={self.sst.name}, "
            f"rst={self.rst.name}, rd_len={len(self.rd)})"
        )
```

**Критерии приёмки:**
- ✅ Все поля записи согласно таблице 14
- ✅ Упаковка/распаковка записи
- ✅ Подсчёт RL
- ✅ Обработка флагов RFL
- ✅ Валидация полей
- ✅ Docstring со ссылками на ГОСТ

---

### 1.8 Тестирование итерации 1

**Задачи:**

1. `tests/conftest.py` — фикстуры:
```python
import pytest


@pytest.fixture
def sample_packet_bytes() -> bytes:
    """Пример байтов пакета из ГОСТ."""
    # TODO: Добавить реальные примеры при наличии
    return bytes.fromhex("0100001000000300010000")


@pytest.fixture
def sample_record_bytes() -> bytes:
    """Пример байтов записи из ГОСТ."""
    # TODO: Добавить реальные примеры при наличии
    return bytes.fromhex("0900000000010100")
```

2. `tests/test_types.py`:
```python
import pytest
from egts.types import (
    pack_byte, unpack_byte,
    pack_ushort, unpack_ushort,
    pack_string, unpack_string,
    pack_fixed_string, unpack_fixed_string,
    pack_float, unpack_float,
    pack_double, unpack_double
)
from egts.exceptions import EGTSValidationError


class TestPackByte:
    def test_pack_byte_min(self):
        assert pack_byte(0) == b'\x00'

    def test_pack_byte_max(self):
        assert pack_byte(255) == b'\xff'

    def test_pack_byte_out_of_range(self):
        with pytest.raises(EGTSValidationError):
            pack_byte(256)


class TestPackUshort:
    def test_pack_ushort_min(self):
        assert pack_ushort(0) == b'\x00\x00'

    def test_pack_ushort_max(self):
        assert pack_ushort(65535) == b'\xff\xff'

    def test_pack_ushort_little_endian(self):
        assert pack_ushort(0x1234) == b'\x34\x12'

    def test_pack_ushort_out_of_range(self):
        with pytest.raises(EGTSValidationError):
            pack_ushort(65536)


class TestPackString:
    def test_pack_string_ascii(self):
        assert pack_string("test") == b'test\x00'

    def test_pack_string_cyrillic(self):
        # CP-1251 кодировка
        assert pack_string("тест") == b'\xd2\xe5\xf1\xf2\x00'

    def test_pack_string_empty(self):
        assert pack_string("") == b'\x00'


class TestPackFixedString:
    def test_pack_fixed_string_imei(self):
        """Упаковка IMEI (15 байт)."""
        imei = "123456789012345"
        data = pack_fixed_string(imei, length=15)
        assert len(data) == 15
        assert data == b'123456789012345'

    def test_pack_fixed_string_imsi(self):
        """Упаковка IMSI (16 байт)."""
        imsi = "2500123456789012"
        data = pack_fixed_string(imsi, length=16)
        assert len(data) == 16

    def test_pack_fixed_string_short(self):
        """Упаковка короткой строки с дополнением."""
        data = pack_fixed_string("123", length=5)
        assert len(data) == 5
        assert data == b'123\x00\x00'

    def test_pack_fixed_string_too_long(self):
        """Ошибка при превышении длины."""
        with pytest.raises(EGTSValidationError):
            pack_fixed_string("123456", length=5)

    def test_unpack_fixed_string(self):
        """Распаковка фиксированной строки."""
        data = b'123456789012345'
        value, offset = unpack_fixed_string(data, 0, length=15)
        assert value == "123456789012345"
        assert offset == 15

    def test_unpack_fixed_string_with_padding(self):
        """Распаковка строки с нулевым дополнением."""
        data = b'123\x00\x00\x00\x00\x00'
        value, offset = unpack_fixed_string(data, 0, length=7)
        assert value == "123"
        assert offset == 7


class TestPackFloat:
    def test_pack_float_zero(self):
        data = pack_float(0.0)
        assert len(data) == 4
        assert unpack_float(data, 0)[0] == 0.0

    def test_pack_float_positive(self):
        value = 3.14159
        data = pack_float(value)
        unpacked, _ = unpack_float(data, 0)
        assert abs(unpacked - value) < 0.0001

    def test_pack_float_negative(self):
        value = -2.71828
        data = pack_float(value)
        unpacked, _ = unpack_float(data, 0)
        assert abs(unpacked - value) < 0.0001


class TestPackDouble:
    def test_pack_double_zero(self):
        data = pack_double(0.0)
        assert len(data) == 8
        assert unpack_double(data, 0)[0] == 0.0

    def test_pack_double_precision(self):
        value = 3.14159265358979
        data = pack_double(value)
        unpacked, _ = unpack_double(data, 0)
        assert abs(unpacked - value) < 1e-10
```

3. `tests/test_crc.py`:
```python
import pytest
from egts.crc import crc8, crc16


class TestCrc8:
    def test_crc8_standard(self):
        """CRC-8 на "123456789" должен быть 0xF7 (247)."""
        assert crc8(b"123456789") == 247
    
    def test_crc8_empty(self):
        """CRC-8 пустой строки."""
        assert crc8(b"") == 0


class TestCrc16:
    def test_crc16_standard(self):
        """CRC-16-CCITT на "123456789" должен быть 0x29B1 (10673)."""
        assert crc16(b"123456789") == 10673
    
    def test_crc16_empty(self):
        """CRC-16 пустой строки."""
        assert crc16(b"") == 65535  # Init value
```

4. `tests/test_packet.py`:
```python
import pytest
from egts.transport import EgtsPacket
from egts.constants import PacketType, Priority
from egts.exceptions import EGTSPacketError, EGTSCRCError, EGTSValidationError


class TestEgtsPacketPack:
    def test_pack_minimal(self):
        """Упаковка минимального пакета."""
        packet = EgtsPacket(pid=1, pt=PacketType.EGTS_PT_APPDATA)
        data = packet.pack()
        assert len(data) >= 16
        assert data[0] == 0x01  # PRV
    
    def test_pack_with_sfrd(self):
        """Упаковка пакета с данными."""
        packet = EgtsPacket(
            pid=1,
            pt=PacketType.EGTS_PT_APPDATA,
            sfrd=b'\x01\x02\x03'
        )
        data = packet.pack()
        assert len(data) >= 19  # 16 + 3 байта SFRD


class TestEgtsPacketUnpack:
    def test_unpack_minimal(self):
        """Распаковка минимального пакета."""
        data = bytes.fromhex("010000100000000001000100")
        packet = EgtsPacket.unpack(data)
        assert packet.prv == 0x01
        assert packet.pt == PacketType.EGTS_PT_APPDATA
    
    def test_unpack_roundtrip(self):
        """Упаковка -> распаковка -> совпадение."""
        original = EgtsPacket(
            pid=42,
            pt=PacketType.EGTS_PT_APPDATA,
            pr=Priority.HIGH,
            sfrd=b'\xde\xad\xbe\xef'
        )
        packed = original.pack()
        unpacked = EgtsPacket.unpack(packed)
        
        assert unpacked.pid == original.pid
        assert unpacked.pt == original.pt
        assert unpacked.sfrd == original.sfrd


class TestEgtsPacketValidate:
    def test_validate_invalid_prv(self):
        """Валидация должна отклонить неверный PRV."""
        packet = EgtsPacket(prv=0x02)
        with pytest.raises(EGTSValidationError):
            packet.pack()
```

5. `tests/test_record.py`:
```python
import pytest
from egts.record import EgtsRecord
from egts.constants import ServiceType, RecordFlags
from egts.exceptions import EGTSRecordError, EGTSValidationError


class TestEgtsRecordPack:
    def test_pack_minimal(self):
        """Упаковка минимальной записи."""
        record = EgtsRecord(
            rn=1,
            sst=ServiceType.EGTS_AUTH_SERVICE,
            rst=ServiceType.EGTS_AUTH_SERVICE
        )
        data = record.pack()
        assert len(data) >= 9


class TestEgtsRecordUnpack:
    def test_unpack_roundtrip(self):
        """Упаковка -> распаковка -> совпадение."""
        original = EgtsRecord(
            rn=1,
            sst=ServiceType.EGTS_AUTH_SERVICE,
            rst=ServiceType.EGTS_COMMANDS_SERVICE,
            rd=b'\x01\x02\x03'
        )
        packed = original.pack()
        unpacked, _ = EgtsRecord.unpack(packed)
        
        assert unpacked.rn == original.rn
        assert unpacked.sst == original.sst
        assert unpacked.rst == original.rst
        assert unpacked.rd == original.rd
```

**Критерии приёмки:**
- ✅ Все тесты проходят
- ✅ Покрытие кода >80%
- ✅ Тесты на граничные значения
- ✅ Тесты на ошибки

---

### 1.9 Документация итерации 1

**Задачи:**

1. `docs/index.md`:
```markdown
# EGTS Protocol Library

Библиотека для работы с протоколом EGTS (ГОСТ 33465-2015).

## Возможности

- ✅ Создание и парсинг пакетов транспортного уровня
- ✅ Создание и парсинг записей уровня поддержки услуг
- ✅ Все константы из ГОСТ
- ✅ Валидация данных
- ✅ Исчерпывающие ошибки

## Структура документации

- [Установка](installation.md)
- [Быстрый старт](quickstart.md)
- [Типы данных](types.md)
- [Пакеты](packet.md)
- [Записи](record.md)
```

2. `docs/installation.md`:
```markdown
# Установка

## Требования

- Python 3.12+
- pip

## Установка

```bash
pip install egts-protocol
```

## Для разработки

```bash
pip install -e ".[dev]"
```
```

3. `docs/quickstart.md`:
```markdown
# Быстрый старт

## Создание пакета

```python
from egts.transport import EgtsPacket
from egts.constants import PacketType, Priority

packet = EgtsPacket(
    pid=1,
    pt=PacketType.EGTS_PT_APPDATA,
    pr=Priority.HIGH,
    sfrd=b'\x01\x02\x03'
)

data = packet.pack()
print(f"Packet: {data.hex()}")
```

## Парсинг пакета

```python
from egts.transport import EgtsPacket

data = bytes.fromhex("0100...")
packet = EgtsPacket.unpack(data)
print(f"PID: {packet.pid}")
print(f"Type: {packet.pt}")
```
```

4. `docs/types.md`:
```markdown
# Типы данных

## Таблица типов (ГОСТ, таблица 2)

| Тип | Размер | Диапазон | Описание |
|-----|--------|----------|----------|
| BOOLEAN | 1 байт | True/False | Логический |
| BYTE | 1 байт | 0..255 | Без знака |
| USHORT | 2 байта | 0..65535 | Без знака, little-endian |
| UINT | 4 байта | 0..4294967295 | Без знака, little-endian |
| ... | ... | ... | ... |

## Примеры

### Упаковка
```python
from egts.types import pack_ushort

data = pack_ushort(1234)  # b'\xd2\x04'
```

### Распаковка
```python
from egts.types import unpack_ushort

value, offset = unpack_ushort(b'\xd2\x04', 0)  # 1234
```
```

5. `docs/packet.md`:
```markdown
# Пакет транспортного уровня

## Структура (ГОСТ, раздел 5.6)

```
┌────────────┬──────────────┬─────────────┐
│ Заголовок  │    SFRD      │    SFRCS    │
│ (16 байт)  │ (0-65517)    │  (2 байта)  │
└────────────┴──────────────┴─────────────┘
```

## Поля заголовка

| Поле | Размер | Описание |
|------|--------|----------|
| PRV | 1 байт | Version (0x01) |
| SKID | 1 байт | Security Key ID |
| ... | ... | ... |

## Контрольные суммы

- HCS: CRC-8 (приложение Д)
- SFRCS: CRC-16-CCITT (приложение Г)
```

**Критерии приёмки:**
- ✅ Все документы созданы
- ✅ Примеры кода работают
- ✅ Ссылки на разделы ГОСТ

---

### 1.10 Примеры использования итерации 1

**Задачи:**

1. `examples/basic_packet.py`:
```python
#!/usr/bin/env python3
"""
Пример создания пакета EGTS.

ГОСТ 33465-2015, раздел 5.6

Примечание: PID (Packet Identifier) должен увеличиваться на 1
при отправке каждого нового пакета. Реализуйте счётчик PID
на уровне приложения. Библиотека не управляет PID автоматически.
"""

from egts.transport import EgtsPacket
from egts.constants import PacketType, Priority


# Глобальный счётчик PID (на уровне приложения)
_packet_counter = 0


def get_next_pid() -> int:
    """Получить следующий PID (циклически 0-65535)."""
    global _packet_counter
    pid = _packet_counter
    _packet_counter = (_packet_counter + 1) % 65536
    return pid


def main():
    # Создание пакета
    packet = EgtsPacket(
        prv=0x01,           # Protocol Version
        skid=0,             # Security Key ID
        rte=False,          # Route flag
        cmp=False,          # Compressed
        pr=Priority.HIGH,   # Priority
        pid=get_next_pid(), # Packet ID (инкрементируется!)
        pt=PacketType.EGTS_PT_APPDATA,  # Packet Type
        sfrd=b'\x01\x02\x03\x04\x05'    # Данные
    )

    # Упаковка
    data = packet.pack()

    print(f"Packet size: {len(data)} bytes")
    print(f"Packet hex: {data.hex()}")
    print(f"HCS: 0x{packet.hcs:02X}")
    print(f"SFRCS: 0x{packet.sfrcs:04X}")


if __name__ == "__main__":
    main()
```

2. `examples/parse_packet.py`:
```python
#!/usr/bin/env python3
"""
Пример парсинга пакета EGTS.

ГОСТ 33465-2015, раздел 5.6
"""

from egts.transport import EgtsPacket
from egts.exceptions import EGTSPacketError, EGTSCRCError


def main():
    # Пример пакета (замените на реальные данные)
    data = bytes.fromhex("01000010000005000100010102030405")

    try:
        # Распаковка
        packet = EgtsPacket.unpack(data)

        print(f"Protocol Version: 0x{packet.prv:02X}")
        print(f"Packet ID: {packet.pid}")
        print(f"Packet Type: {packet.pt.name}")
        print(f"Priority: {packet.pr.name}")
        print(f"SFRD length: {len(packet.sfrd)} bytes")
        print(f"SFRD: {packet.sfrd.hex()}")

    except EGTSPacketError as e:
        print(f"Packet error: {e}")
    except EGTSCRCError as e:
        print(f"CRC error: {e}")


if __name__ == "__main__":
    main()
```

3. `examples/response_packet.py` — новый пример для пакетов-ответов:
```python
#!/usr/bin/env python3
"""
Пример создания и парсинга пакета-ответа EGTS_PT_RESPONSE.

ГОСТ 33465-2015, таблица 6, раздел 5.6.2.2
"""

from egts.transport import EgtsPacket, EgtsResponsePacket
from egts.constants import PacketType, ResultCode
from egts.record import EgtsRecord, RecordFlags, ServiceType


def main():
    # Создаём пакет-ответ
    response = EgtsResponsePacket(
        rpid=123,  # Подтверждаем пакет с PID=123
        pr=ResultCode.EGTS_PC_OK,  # Результат: успешно
        records=[]  # Опциональные записи
    )

    # Упаковываем SFRD
    sfrd = response.pack()

    # Создаём транспортный пакет типа EGTS_PT_RESPONSE
    packet = EgtsPacket(
        pid=124,
        pt=PacketType.EGTS_PT_RESPONSE,
        sfrd=sfrd
    )

    data = packet.pack()
    print(f"Response packet: {data.hex()}")

    # Парсинг пакета-ответа
    parsed = EgtsPacket.unpack(data)
    print(f"Parsed type: {parsed.pt.name}")
    print(f"RPID: {response.rpid}, PR: {response.pr.name}")


if __name__ == "__main__":
    main()
```

4. `examples/signed_packet.py` — новый пример для подписанных пакетов:
```python
#!/usr/bin/env python3
"""
Пример создания подписанного пакета EGTS_PT_SIGNED_APPDATA.

ГОСТ 33465-2015, таблица 7, раздел 5.6.2.3

Примечание: В данной версии протокола алгоритмы цифровой подписи
не определены. SIGD может содержать любые данные (например, хэш).
"""

from egts.transport import EgtsPacket, EgtsSignedAppdataPacket
from egts.constants import PacketType
from egts.record import EgtsRecord


def main():
    # Создаём подписанный пакет
    # В реальном проекте SIGD должен содержать цифровую подпись
    signature = b'\xAB\xCD\xEF\x12\x34'  # Пример подписи

    signed = EgtsSignedAppdataPacket(
        sigl=len(signature),
        sigd=signature,
        records=[]  # Записи с данными
    )

    # Упаковываем SFRD
    sfrd = signed.pack()

    # Создаём транспортный пакет типа EGTS_PT_SIGNED_APPDATA
    packet = EgtsPacket(
        pid=200,
        pt=PacketType.EGTS_PT_SIGNED_APPDATA,
        sfrd=sfrd
    )

    data = packet.pack()
    print(f"Signed packet: {data.hex()}")

    # Парсинг подписанного пакета
    parsed = EgtsPacket.unpack(data)
    print(f"Parsed type: {parsed.pt.name}")
    print(f"SIGL: {signed.sigl}, SIGD: {signed.sigd.hex()}")


if __name__ == "__main__":
    main()
```

**Критерии приёмки:**
- ✅ Примеры запускаются без ошибок
- ✅ Вывод понятен пользователю
- ✅ Комментарии в коде
- ✅ Примеры для всех типов пакетов (0, 1, 2)

---

### 1.11 Финализация итерации 1

**Задачи:**

1. Запустить все тесты:
```bash
pytest --cov=egts --cov-report=html
```

2. Проверить покрытие (целевое: >80%):
```bash
Coverage HTML: htmlcov/index.html
```

3. Исправить замечания:
```bash
mypy egts/
ruff check egts/
```

4. Обновить README.md:
- Добавить статус итерации 1
- Обновить пример кода

5. Обновить CHANGELOG.md:
```markdown
## [0.1.0] - 2026-03-28

### Добавлено
- Базовая структура проекта
- Константы и перечисления (все из ГОСТ)
- Типы данных (упаковка/распаковка)
- CRC-8 и CRC-16-CCITT
- Пакет транспортного уровня (EgtsPacket)
- Запись уровня поддержки услуг (EgtsRecord)
- Тесты (покрытие >80%)
- Документация (index, installation, quickstart, types, packet)
- Примеры использования

### Известные ограничения
- Сервисы не реализованы
- SMS не поддерживается
```

6. Создать тег версии:
```bash
git add .
git commit -m "Release version 0.1.0 (Iteration 1 complete)"
git tag v0.1.0
```

**Критерии завершения итерации 1:**
- ✅ Все тесты проходят
- ✅ Покрытие >80%
- ✅ Документация готова
- ✅ Примеры работают
- ✅ Тег версии создан
- ✅ Можно создавать и парсить пакеты/записи

---

## ИТЕРАЦИЯ 2: СЕРВИСЫ АВТОРИЗАЦИИ И КОМАНД

**Цель:** Полная поддержка EGTS_AUTH_SERVICE и EGTS_COMMANDS_SERVICE.

**Версия:** 0.2.0

### 2.1 Базовый класс сервиса (`egts/services/base.py`)

**Задачи:**

1. Создать файл `egts/services/base.py`

2. Реализовать абстрактный класс `EgtsService` с реестром сервисов:

```python
from abc import ABC, abstractmethod
from typing import Type, Optional, Dict, ClassVar

from egts.constants import ServiceType


# Глобальный реестр сервисов для маршрутизации записей
_service_registry: Dict[int, Type['EgtsService']] = {}


def register_service(service_type: ServiceType):
    """
    Декоратор для регистрации сервиса в реестре.
    
    Пример использования:
        @register_service(ServiceType.EGTS_AUTH_SERVICE)
        class EgtsAuthService(EgtsService):
            ...
    """
    def decorator(cls: Type['EgtsService']) -> Type['EgtsService']:
        _service_registry[service_type.value if isinstance(service_type, ServiceType) else service_type] = cls
        return cls
    return decorator


def get_service_class(service_type: int) -> Optional[Type['EgtsService']]:
    """
    Получить класс сервиса по типу из реестра.
    
    Args:
        service_type: Код типа сервиса
        
    Returns:
        Класс сервиса или None, если сервис не зарегистрирован
    """
    return _service_registry.get(service_type)


class EgtsService(ABC):
    """
    Базовый класс сервиса протокола уровня поддержки услуг.

    Все сервисы наследуются от этого класса.

    Attributes:
        SERVICE_TYPE: Тип сервиса (код из ServiceType)
    """

    SERVICE_TYPE: ServiceType
    
    # Класс-переменная для хранения типов подзаписей
    _subrecord_types: ClassVar[Dict[int, Type]] = {}

    @classmethod
    def get_subrecord_types(cls) -> Dict[int, Type]:
        """
        Получить словарь типов подзаписей сервиса.

        Returns:
            Dict[int, Type]: Словарь {код_подзаписи: класс}
        """
        return cls._subrecord_types.copy()
    
    @classmethod
    def get_subrecord_class(cls, subrecord_type: int) -> Optional[Type]:
        """
        Получить класс подзаписи по коду.
        
        Args:
            subrecord_type: Код типа подзаписи
            
        Returns:
            Класс подзаписи или None, если тип не найден
        """
        return cls._subrecord_types.get(subrecord_type)
```

3. Реализовать базовый класс для подзаписей:

```python
class EgtsSubrecord(ABC):
    """
    Базовый класс для подзаписей сервиса.
    
    Все подзаписи должны наследоваться от этого класса
    и реализовать методы pack() и unpack().
    
    Attributes:
        SUBRECORD_TYPE: Код типа подзаписи (уникален в рамках сервиса)
    """
    
    SUBRECORD_TYPE: int
    
    @abstractmethod
    def pack(self) -> bytes:
        """Упаковка подзаписи в байты."""
        pass
    
    @classmethod
    @abstractmethod
    def unpack(cls, data: bytes, offset: int = 0) -> tuple['EgtsSubrecord', int]:
        """
        Распаковка подзаписи из байтов.
        
        Args:
            data: Байты для распаковки
            offset: Смещение в данных
            
        Returns:
            tuple[EgtsSubrecord, int]: (подзапись, новое смещение)
        """
        pass
```

**Критерии приёмки:**
- ✅ Абстрактный класс создан
- ✅ Реестр сервисов реализован
- ✅ Декоратор @register_service работает
- ✅ Метод get_subrecord_class() доступен
- ✅ Базовый класс EgtsSubrecord создан

---

### 2.2 Сервис авторизации (`egts/services/auth.py`)

**Задачи:**

1. Создать файл `egts/services/auth.py`

2. Реализовать класс `EgtsAuthService`:

```python
from dataclasses import dataclass
from typing import Type

from egts.constants import ServiceType, AuthSubrecordType
from egts.services.base import EgtsService


@dataclass
class EgtsSrRecordResponse:
    """
    Подзапись EGTS_SR_RECORD_RESPONSE (таблица 18).
    
    Attributes:
        crn: Confirmed Record Number (номер подтверждаемой записи)
        rst: Record Status (статус обработки)
    """
    crn: int  # USHORT
    rst: int  # BYTE (ResultCode)
    
    SUBRECORD_TYPE = AuthSubrecordType.EGTS_SR_RECORD_RESPONSE
    
    def pack(self) -> bytes:
        """Упаковка подзаписи."""
        from egts.types import pack_ushort, pack_byte
        data = bytearray()
        data.extend(pack_ushort(self.crn))
        data.extend(pack_byte(self.rst))
        return bytes(data)
    
    @staticmethod
    def unpack(data: bytes, offset: int = 0) -> tuple['EgtsSrRecordResponse', int]:
        """Распаковка подзаписи."""
        from egts.types import unpack_ushort, unpack_byte
        crn, offset = unpack_ushort(data, offset)
        rst, offset = unpack_byte(data, offset)
        return EgtsSrRecordResponse(crn=crn, rst=rst), offset


@dataclass
class EgtsSrTermIdentity:
    """
    Подзапись EGTS_SR_TERM_IDENTITY (таблица 19).
    
    Attributes:
        tid: Terminal Identifier (уникальный идентификатор)
        hdid: Home Dispatcher Identifier (опционально)
        imei: IMEI (опционально)
        imsi: IMSI (опционально)
        lngc: Language Code (опционально)
        nid: Network Identifier (опционально)
        bs: Buffer Size (опционально)
        msisdn: MSISDN (опционально)
    """
    tid: int  # UINT
    hdid: int | None = None  # USHORT
    imei: str | None = None  # STRING
    imsi: str | None = None  # STRING
    lngc: str | None = None  # STRING
    nid: bytes | None = None  # BINARY (3 байта)
    bs: int | None = None  # USHORT
    msisdn: str | None = None  # STRING
    
    SUBRECORD_TYPE = AuthSubrecordType.EGTS_SR_TERM_IDENTITY
    
    def pack(self) -> bytes:
        """Упаковка подзаписи."""
        from egts.types import pack_uint, pack_ushort, pack_string, pack_binary, pack_byte
        data = bytearray()
        
        # Вычисляем флаги
        flags = 0
        if self.hdid is not None:
            flags |= 0x01
        if self.imei is not None:
            flags |= 0x02
        if self.imsi is not None:
            flags |= 0x04
        if self.lngc is not None:
            flags |= 0x08
        if self.nid is not None:
            flags |= 0x10
        if self.bs is not None:
            flags |= 0x20
        if self.msisdn is not None:
            flags |= 0x40
        
        data.extend(pack_uint(self.tid))
        data.extend(pack_byte(flags))
        
        if self.hdid is not None:
            data.extend(pack_ushort(self.hdid))
        if self.imei is not None:
            data.extend(pack_string(self.imei))
        if self.imsi is not None:
            data.extend(pack_string(self.imsi))
        if self.lngc is not None:
            data.extend(pack_string(self.lngc))
        if self.nid is not None:
            data.extend(pack_binary(self.nid))
        if self.bs is not None:
            data.extend(pack_ushort(self.bs))
        if self.msisdn is not None:
            data.extend(pack_string(self.msisdn))
        
        return bytes(data)


class EgtsAuthService(EgtsService):
    """
    Сервис авторизации EGTS_AUTH_SERVICE (таблица 16).
    
    Код сервиса: 1
    """
    
    SERVICE_TYPE = ServiceType.EGTS_AUTH_SERVICE
    
    def get_subrecord_types(self) -> dict[int, Type]:
        return {
            AuthSubrecordType.EGTS_SR_RECORD_RESPONSE: EgtsSrRecordResponse,
            AuthSubrecordType.EGTS_SR_TERM_IDENTITY: EgtsSrTermIdentity,
            # TODO: Добавить остальные подзаписи
        }
```

3. Реализовать остальные подзаписи:
- `EgtsSrModuleData` (таблица 21)
- `EgtsSrVehicleData` (таблица 22)
- `EgtsSrAuthParams` (таблица 23)
- `EgtsSrAuthInfo` (таблица 24)
- `EgtsSrServiceInfo` (таблица 25)
- `EgtsSrResultCode` (таблица 27)

**Критерии приёмки:**
- ✅ Все подзаписи из таблицы 17 реализованы
- ✅ Упаковка/распаковка работает
- ✅ Флаги обрабатываются корректно

---

### 2.3 Сервис команд (`egts/services/commands.py`)

**Задачи:**

1. Создать файл `egts/services/commands.py`

2. Реализовать класс `EgtsSrCommandData`:

```python
from dataclasses import dataclass
from typing import Optional

from egts.constants import CommandType, CommandConfirmType, Charset


@dataclass
class EgtsSrCommandData:
    """
    Подзапись EGTS_SR_COMMAND_DATA (таблица 29).

    Attributes:
        ct: Command Type (тип команды)
        cct: Command Confirmation Type (тип подтверждения)
        cid: Command Identifier (идентификатор команды)
        sid: Source Identifier (идентификатор отправителя)
        chs: Charset (кодировка)
        acl: Authorization Code Length
        ac: Authorization Code
        cd: Command Data (тело команды)
    """
    ct: CommandType
    cct: CommandConfirmType
    cid: int  # UINT
    sid: int  # UINT
    chs: Charset | None = None
    acl: int | None = None
    ac: bytes | None = None
    cd: bytes | None = None

    SUBRECORD_TYPE = 51  # CommandSubrecordType.EGTS_SR_COMMAND_DATA

    def pack(self) -> bytes:
        """Упаковка подзаписи."""
        from egts.types import pack_byte, pack_uint
        data = bytearray()

        # CT + CCT (1 байт)
        flags = (self.ct.value & 0x0F) | ((self.cct.value & 0x0F) << 4)
        data.extend(pack_byte(flags))

        data.extend(pack_uint(self.cid))
        data.extend(pack_uint(self.sid))

        # Флаги
        flags2 = 0
        if self.chs is not None:
            flags2 |= 0x02  # CHSFE
        if self.ac is not None:
            flags2 |= 0x04  # ACFE
        data.extend(pack_byte(flags2))

        if self.chs is not None:
            data.extend(pack_byte(self.chs.value))
        if self.acl is not None:
            data.extend(pack_byte(self.acl))
        if self.ac is not None:
            data.extend(self.ac)
        if self.cd is not None:
            data.extend(self.cd)

        return bytes(data)

    def verify_authorization_code(self, expected_code: bytes) -> bool:
        """
        Проверка кода авторизации.

        Args:
            expected_code: Ожидаемый код авторизации

        Returns:
            bool: True если код совпадает или не требуется

        ГОСТ 33465-2015, таблица 29 (поле AC)
        """
        if self.ac is None:
            return True  # Код не требуется
        return self.ac == expected_code

    def get_encoding(self) -> str:
        """
        Получить кодировку для поля CD.

        Returns:
            str: Название кодировки Python

        ГОСТ 33465-2015, таблица 29 (поле CHS)
        """
        if self.chs is None:
            return 'cp1251'  # Кодировка по умолчанию
        
        encoding_map = {
            Charset.CP1251: 'cp1251',
            Charset.ASCII: 'ascii',
            Charset.BINARY: 'latin1',  # Для бинарных данных
            Charset.LATIN1: 'latin1',
            Charset.BINARY2: 'latin1',
            Charset.JIS: 'cp932',  # JIS X 0208
            Charset.CYRILLIC: 'cp1251',  # Кириллица
            Charset.LATIN_HEBREW: 'cp1255',  # Latin/Hebrew
            Charset.UCS2: 'utf-16-be',  # UCS2 без BOM
        }
        return encoding_map.get(self.chs, 'cp1251')
```

3. Реализовать структуру команды (таблица 30):
```python
@dataclass
class EgtsCommand:
    """
    Команда автомобильной системы (таблица 30).
    
    Attributes:
        adr: Address (адрес модуля)
        sz: Size (объем памяти)
        act: Action (действие)
        ccd: Command Code (код команды)
        dt: Data (данные)
    """
    adr: int  # USHORT
    sz: int  # BYTE
    act: int  # BYTE (Action)
    ccd: int  # USHORT (CommandCode)
    dt: bytes | None = None
```

**Критерии приёмки:**
- ✅ Подзапись EGTS_SR_COMMAND_DATA реализована
- ✅ Структура команды реализована
- ✅ Все команды из таблицы 32 поддерживаются

---

### 2.4 Тесты итерации 2

**Задачи:**

1. `tests/test_services/test_auth.py`:
```python
import pytest
from egts.services.auth import EgtsSrTermIdentity, EgtsSrRecordResponse


class TestEgtsSrTermIdentity:
    def test_pack_minimal(self):
        """Упаковка с обязательными полями."""
        subrecord = EgtsSrTermIdentity(tid=12345)
        data = subrecord.pack()
        assert len(data) >= 5  # UINT + BYTE(flags)
    
    def test_pack_with_imei(self):
        """Упаковка с IMEI."""
        subrecord = EgtsSrTermIdentity(
            tid=12345,
            imei="123456789012345"
        )
        data = subrecord.pack()
        assert b'123456789012345\x00' in data
```

2. `tests/test_services/test_commands.py`:
```python
import pytest
from egts.services.commands import EgtsSrCommandData
from egts.constants import CommandType, CommandConfirmType


class TestEgtsSrCommandData:
    def test_pack_command(self):
        """Упаковка команды."""
        subrecord = EgtsSrCommandData(
            ct=CommandType.CT_COM,
            cct=CommandConfirmType.CC_OK,
            cid=1,
            sid=0
        )
        data = subrecord.pack()
        assert len(data) >= 10
```

**Критерии приёмки:**
- ✅ Тесты проходят
- ✅ Покрытие >80%

---

### 2.5 Документация итерации 2

**Задачи:**

1. `docs/services/auth.md` — сервис авторизации
2. `docs/services/commands.md` — сервис команд
3. `docs/result_codes.md` — коды результатов

**Критерии приёмки:**
- ✅ Документация создана
- ✅ Примеры кода работают

---

### 2.6 Примеры итерации 2

**Задачи:**

1. `examples/auth_flow.py` — процедура авторизации
2. `examples/send_command.py` — отправка команды

**Критерии приёмки:**
- ✅ Примеры запускаются
- ✅ Код понятен

---

### 2.7 Финализация итерации 2

**Задачи:**
1. Запустить тесты
2. Проверить покрытие
3. Обновить CHANGELOG
4. Тег v0.2.0

**Критерии завершения:**
- ✅ Сервисы авторизации и команд работают
- ✅ Все подзаписи реализованы
- ✅ Тесты проходят

---

## ИТЕРАЦИЯ 3: СЕРВИС ЭРА-ГЛОНАСС

**Цель:** Полная поддержка EGTS_ECALL_SERVICE.

**Версия:** 0.3.0

### 3.1 Сервис EGTS_ECALL (`egts/services/ecall.py`)

**Задачи:**

1. Создать файл `egts/services/ecall.py`

2. Реализовать подзаписи:

**EgtsSrAccelData** (таблица 41-42):
```python
@dataclass
class EgtsSrAccelData:
    """
    Подзапись EGTS_SR_ACCEL_DATA (профиль ускорения).
    
    Attributes:
        sa: Structures Amount (число структур)
        atm: Absolute Time (время измерений)
        ads: Accelerometer Data Structures
    """
    sa: int  # BYTE
    atm: int  # UINT
    ads: list  # list of AccelerometerDataStructure
    
    SUBRECORD_TYPE = EcallSubrecordType.EGTS_SR_ACCEL_DATA


@dataclass
class AccelerometerDataStructure:
    """
    Структура данных акселерометра (таблица 42).
    
    Attributes:
        rtm: Relative Time (приращение времени, мс)
        xaav: X Axis Acceleration Value (0.1 м/с²)
        yaav: Y Axis Acceleration Value (0.1 м/с²)
        zaav: Z Axis Acceleration Value (0.1 м/с²)
    """
    rtm: int  # USHORT
    xaav: int  # SHORT
    yaav: int  # SHORT
    zaav: int  # SHORT
```

**EgtsSrRawMsdData** (таблица 43):
```python
@dataclass
class EgtsSrRawMsdData:
    """
    Подзапись EGTS_SR_RAW_MSD_DATA (МНД в исходном виде).
    
    Attributes:
        fm: Format (формат данных)
        msd: Minimal Set of Data
    """
    fm: int  # BYTE
    msd: bytes  # BINARY
    
    SUBRECORD_TYPE = EcallSubrecordType.EGTS_SR_RAW_MSD_DATA
```

**EgtsSrTrackData** (таблица 44-45):
```python
@dataclass
class EgtsSrTrackData:
    """
    Подзапись EGTS_SR_TRACK_DATA (траектория движения).
    
    Attributes:
        sa: Structures Amount
        atm: Absolute Time
        tds: Track Data Structures
    """
    sa: int  # BYTE
    atm: int  # UINT
    tds: list  # list of TrackDataStructure
    
    SUBRECORD_TYPE = EcallSubrecordType.EGTS_SR_TRACK_DATA


@dataclass
class TrackDataStructure:
    """
    Структура точки траектории (таблица 45).
    
    Attributes:
        rtm: Relative Time (опционально)
        ln: Latitude (широта, 10^-7 градуса)
        lg: Longitude (долгота, 10^-7 градуса)
        alt: Altitude (высота, опционально)
        sp: Speed (скорость, опционально)
        az: Azimuth (азимут, опционально)
        val: Validity (валидность)
    """
    rtm: int | None = None  # USHORT
    ln: int = None  # INT
    lg: int = None  # INT
    alt: int | None = None  # SHORT
    sp: int | None = None  # SHORT
    az: int | None = None  # SHORT
    val: int = None  # BYTE
```

**Критерии приёмки:**
- ✅ Все подзаписи реализованы
- ✅ Структуры ADS и TDS работают

---

### 3.2 Параметры EGTS_ECALL

**Задачи:**

1. Добавить параметры в `egts/constants.py`:
```python
class EcallParameterCode(IntEnum):
    """Параметры EGTS_ECALL (таблица 47)."""
    EGTS_ECALL_TEST_NUMBER = 0x0208
    EGTS_ECALL_SIGNAL_INTERNAL = 0x020F
    EGTS_ECALL_SIGNAL_EXTERNAL = 0x0210
    # ... все параметры из таблицы 47
```

**Критерии приёмки:**
- ✅ Все параметры добавлены

---

### 3.3 Тесты итерации 3

**Задачи:**

1. `tests/test_services/test_ecall.py`
2. `tests/test_accel_data.py`
3. `tests/test_track_data.py`

**Критерии приёмки:**
- ✅ Тесты проходят
- ✅ Покрытие >80%

---

### 3.4 Документация итерации 3

**Задачи:**

1. `docs/services/ecall.md`
2. `docs/ecall/accel_profile.md`
3. `docs/ecall/track_data.md`

**Критерии приёмки:**
- ✅ Документация готова

---

### 3.5 Примеры итерации 3

**Задачи:**

1. `examples/send_accel_data.py`
2. `examples/send_track_data.py`

**Критерии приёмки:**
- ✅ Примеры работают

---

### 3.6 Финализация итерации 3

**Задачи:**
1. Тесты
2. Покрытие
3. CHANGELOG
4. Тег v0.3.0

**Критерии завершения:**
- ✅ EGTS_ECALL_SERVICE полностью реализован

---

## ИТЕРАЦИЯ 4: СЕРВИСЫ ПРОШИВКИ И ТЕЛЕДАННЫХ

**Цель:** Поддержка EGTS_FIRMWARE_SERVICE и EGTS_TELEDATA_SERVICE.

**Версия:** 0.4.0

### 4.1 Сервис EGTS_FIRMWARE (`egts/services/firmware.py`)

**Задачи:**

1. Создать файл `egts/services/firmware.py`

2. Реализовать подзаписи:

**EgtsSrServicePartData** (таблица 36-37):
```python
@dataclass
class EgtsSrServicePartData:
    """
    Подзапись EGTS_SR_SERVICE_PART_DATA (частичная передача).
    
    Attributes:
        id: Identity (уникальный идентификатор)
        pn: Part Number (номер части)
        epq: Expected Parts Quantity
        odh: Object Data Header
        od: Object Data
    """
    id: int  # USHORT
    pn: int  # USHORT
    epq: int  # USHORT
    odh: bytes | None = None  # BINARY
    od: bytes  # BINARY
    
    SUBRECORD_TYPE = FirmwareSubrecordType.EGTS_SR_SERVICE_PART_DATA


@dataclass
class ObjectDataHeader:
    """
    Заголовок сущности (таблица 37).
    
    Attributes:
        oa: Object Attribute
        ot: Object Type
        mt: Module Type
        cmi: Component or Module Identifier
        ver: Version
        wos: Whole Object Signature (CRC16)
        fn: File Name
    """
    oa: int  # BYTE
    ot: int  # BYTE
    mt: int  # BYTE
    cmi: int  # BYTE
    ver: int  # USHORT
    wos: int  # USHORT
    fn: str | None = None  # STRING
```

**EgtsSrServiceFullData** (таблица 38):
```python
@dataclass
class EgtsSrServiceFullData:
    """
    Подзапись EGTS_SR_SERVICE_FULL_DATA (полная передача).
    
    Attributes:
        odh: Object Data Header
        od: Object Data
    """
    odh: bytes  # BINARY
    od: bytes  # BINARY
    
    SUBRECORD_TYPE = FirmwareSubrecordType.EGTS_SR_SERVICE_FULL_DATA
```

**Критерии приёмки:**
- ✅ Подзаписи реализованы
- ✅ ODH обрабатывается

---

### 4.2 Сервис EGTS_TELEDATA (`egts/services/teledata.py`)

**Задачи:**

1. Создать файл `egts/services/teledata.py`

2. Реализовать базовую структуру:
```python
class EgtsTeledataService(EgtsService):
    """
    Сервис телематических данных EGTS_TELEDATA_SERVICE.
    
    Код сервиса: 2
    В ГОСТ детально не описано — заглушка для будущих расширений.
    """
    
    SERVICE_TYPE = ServiceType.EGTS_TELEDATA_SERVICE
    
    def get_subrecord_types(self) -> dict[int, Type]:
        return {}  # Пока пусто
```

**Критерии приёмки:**
- ✅ Базовый класс создан
- ✅ Заглушка для расширений

---

### 4.3 Тесты итерации 4

**Задачи:**

1. `tests/test_services/test_firmware.py`
2. `tests/test_services/test_teledata.py`

**Критерии приёмки:**
- ✅ Тесты проходят

---

### 4.4 Документация итерации 4

**Задачи:**

1. `docs/services/firmware.md`
2. `docs/services/teledata.md`

**Критерии приёмки:**
- ✅ Документация готова

---

### 4.5 Финализация итерации 4

**Задачи:**
1. Тесты
2. CHANGELOG
3. Тег v0.4.0

**Критерии завершения:**
- ✅ Все сервисы из ГОСТ реализованы

---

## ИТЕРАЦИЯ 5: SMS И ЗАВЕРШЕНИЕ

**Цель:** Поддержка SMS в PDU-режиме, финальная полировка.

**Версия:** 0.5.0

### 5.1 SMS PDU (`egts/sms_pdu.py`)

**Задачи:**

1. Создать файл `egts/sms_pdu.py`

2. Реализовать структуру SMS (таблица 8):
```python
@dataclass
class SmsPdu:
    """
    SMS в PDU-режиме (таблица 8).

    Attributes:
        smsc_al: SMSC Address Length
        smsc_at: SMSC Address Type
        smsc_a: SMSC Address
        tp_mti: Message Type Indicator
        tp_mr: Message Reference
        tp_da_l: Destination Address Length
        tp_da_t: Destination Address Type
        tp_da: Destination Address
        tp_pid: Protocol Identifier
        tp_dcs: Data Coding Scheme
        tp_vp: Validity Period
        tp_udl: User Data Length
        tp_ud: User Data
    """
    smsc_al: int | None = None
    smsc_at: int | None = None
    smsc_a: str | None = None
    tp_mti: int = 0b01  # SMS submit
    tp_mr: int = 0
    tp_da_l: int = 0
    tp_da_t: int = 0
    tp_da: str = ""
    tp_pid: int = 0
    tp_dcs: int = 0x04  # 8-bit
    tp_vp: int | None = None
    tp_udl: int = 0
    tp_ud: bytes = b""
```

3. Реализовать заголовок пользовательских данных для конкатенации (таблицы 11-12):
```python
@dataclass
class ConcatenatedSmsHeader:
    """
    Заголовок конкатенированного SMS (таблица 12).

    Attributes:
        csmrn: Concatenated Short Message Reference Number
        mnsm: Maximum Number of Short Messages
        sncsm: Sequence Number of Current Short Message
    """
    csmrn: int  # BYTE (0-255)
    mnsm: int  # BYTE (1-255)
    sncsm: int  # BYTE (1-255)

    IEI = 0x00  # Information Element Identifier для конкатенации
    SIZE = 3    # Размер данных информационного элемента

    def pack(self) -> bytes:
        """Упаковка заголовка конкатенации."""
        from egts.types import pack_byte
        return bytes([self.csmrn, self.mnsm, self.sncsm])

    @staticmethod
    def unpack(data: bytes, offset: int = 0) -> tuple['ConcatenatedSmsHeader', int]:
        """Распаковка заголовка конкатенации."""
        from egts.types import unpack_byte
        csmrn, offset = unpack_byte(data, offset)
        mnsm, offset = unpack_byte(data, offset)
        sncsm, offset = unpack_byte(data, offset)
        return ConcatenatedSmsHeader(csmrn, mnsm, sncsm), offset
```

4. Реализовать функции для конкатенации SMS (раздел 5.7.2.3):
```python
def split_egts_packet_to_sms(
    packet: EgtsPacket,
    max_part_size: int = 134,  # 140 - 6 (заголовок UDH)
    destination: str = ""
) -> list[SmsPdu]:
    """
    Разбиение пакета EGTS на конкатенированные SMS.

    Args:
        packet: Пакет EGTS для отправки
        max_part_size: Максимальный размер данных в одной части (по умолчанию 134 байта)
        destination: Номер получателя

    Returns:
        list[SmsPdu]: Список SMS PDU

    ГОСТ 33465-2015, раздел 5.7.2.3, таблица 11
    """
    from egts.types import pack_byte

    packet_data = packet.pack()
    num_parts = (len(packet_data) + max_part_size - 1) // max_part_size

    if num_parts > MAX_CONCAT_SMS:
        raise EGTSValidationError(
            f"Packet too large: {len(packet_data)} bytes requires {num_parts} SMS, "
            f"maximum is {MAX_CONCAT_SMS}"
        )

    sms_parts = []
    reference_number = packet.pid & 0xFF  # Используем PID как reference

    for i in range(num_parts):
        start = i * max_part_size
        end = min(start + max_part_size, len(packet_data))
        part_data = packet_data[start:end]

        # Заголовок пользовательских данных (UDH) согласно таблице 11:
        # LUDH (1 байт) = 5 (длина IEI+LIE+IED без учёта LUDH)
        # IEI (1 байт) = 0x00 (конкатенация)
        # LIE (1 байт) = 0x03 (длина IED = 3 байта)
        # IED (3 байта) = [CSMRN, MNSM, SNCSM]
        udh = bytes([
            0x05,  # LUDH = 5 (длина заголовка без этого байта)
            0x00,  # IEI = 0x00 (конкатенация)
            0x03,  # LIE = 3 (длина данных элемента)
            reference_number,  # CSMRN
            num_parts,  # MNSM
            i + 1  # SNCSM (нумерация с 1)
        ])

        tp_ud = udh + part_data

        sms = SmsPdu(
            tp_da=destination,
            tp_ud=tp_ud,
            tp_udl=len(tp_ud),
            tp_dcs=0x04,  # 8-bit
            tp_mr=i  # Message Reference для каждой части
        )
        sms_parts.append(sms)

    return sms_parts


def assemble_egts_packet_from_sms(parts: list[SmsPdu]) -> EgtsPacket:
    """
    Сборка пакета EGTS из конкатенированных SMS.

    Args:
        parts: Список SMS PDU

    Returns:
        EgtsPacket: Собранный пакет

    Raises:
        EGTSValidationError: Если SMS не конкатенированы или нарушен порядок

    ГОСТ 33465-2015, раздел 5.7.2.3, таблица 11
    """
    if not parts:
        raise EGTSValidationError("No SMS parts provided")

    # Извлекаем данные из каждой части, удаляя UDH (6 байт)
    packet_data = bytearray()
    expected_parts = None
    reference_number = None

    for i, sms in enumerate(parts):
        tp_ud = sms.tp_ud
        if len(tp_ud) < 6:
            raise EGTSValidationError(f"SMS part {i} too short for UDH (min 6 bytes)")

        # Читаем UDH согласно таблице 11:
        # [0] LUDH = 5
        # [1] IEI = 0x00
        # [2] LIE = 3
        # [3] CSMRN
        # [4] MNSM
        # [5] SNCSM
        ludh = tp_ud[0]
        ieI = tp_ud[1]
        length = tp_ud[2]

        if ludh != 5:
            raise EGTSValidationError(
                f"SMS part {i} has invalid LUDH={ludh} (expected 5)"
            )
        if ieI != 0x00:
            raise EGTSValidationError(
                f"SMS part {i} has invalid IEI={ieI} (expected 0x00)"
            )
        if length != 3:
            raise EGTSValidationError(
                f"SMS part {i} has invalid LIE={length} (expected 3)"
            )

        csmrn = tp_ud[3]
        mnsm = tp_ud[4]
        sncsm = tp_ud[5]

        if i == 0:
            reference_number = csmrn
            expected_parts = mnsm
        else:
            if csmrn != reference_number:
                raise EGTSValidationError(
                    f"SMS part {i} has mismatched reference number"
                )
            if mnsm != expected_parts:
                raise EGTSValidationError(
                    f"SMS part {i} has mismatched total parts count"
                )
            if sncsm != i + 1:
                raise EGTSValidationError(
                    f"SMS part {i} has wrong sequence number (expected {i + 1}, got {sncsm})"
                )

        # Добавляем данные без UDH (6 байт: LUDH+IEI+LIE+IED)
        packet_data.extend(tp_ud[6:])

    return EgtsPacket.unpack(bytes(packet_data))
```

5. Реализовать функции для обычного SMS (без конкатенации):
```python
def create_sms_pdu(sms: SmsPdu) -> bytes:
    """Создание SMS PDU."""
    pass


def parse_sms_pdu(data: bytes) -> SmsPdu:
    """Парсинг SMS PDU."""
    pass


def extract_egts_packet(sms: SmsPdu) -> EgtsPacket:
    """Извлечение пакета EGTS из TP_UD."""
    return EgtsPacket.unpack(sms.tp_ud)


def create_egts_sms(packet: EgtsPacket, destination: str) -> SmsPdu:
    """Создание SMS с пакетом EGTS."""
    sms = SmsPdu(
        tp_da=destination,
        tp_ud=packet.pack(),
        tp_udl=len(packet.pack()),
        tp_dcs=0x04  # 8-bit
    )
    return sms
```

**Критерии приёмки:**
- ✅ Создание SMS PDU работает
- ✅ Парсинг SMS PDU работает
- ✅ Конкатенация SMS работает
- ✅ Сборка конкатенированных SMS работает
- ✅ Интеграция с EgtsPacket

---

### 5.1.1 Менеджер конкатенации SMS (опционально)

**Задачи:**

1. Добавить класс `SmsConcatenationManager` для удобной работы с конкатенацией:

```python
class SmsConcatenationManager:
    """
    Менеджер конкатенации SMS.
    
    Предоставляет удобный интерфейс для разбиения и сборки
    конкатенированных SMS-сообщений.
    
    Пример использования:
        # Разбиение пакета на SMS
        parts = SmsConcatenationManager.split(packet, "79001234567")
        
        # Сборка пакета из SMS
        packet = SmsConcatenationManager.assemble(parts)
    """
    
    @staticmethod
    def split(
        packet: EgtsPacket,
        destination: str = "",
        max_part_size: int = 134
    ) -> List[SmsPdu]:
        """
        Разбить пакет EGTS на конкатенированные SMS.
        
        Args:
            packet: Пакет EGTS для отправки
            destination: Номер получателя
            max_part_size: Максимальный размер данных в одной части
            
        Returns:
            List[SmsPdu]: Список SMS PDU
        """
        return split_egts_packet_to_sms(
            packet, max_part_size, destination
        )
    
    @staticmethod
    def assemble(parts: List[SmsPdu]) -> EgtsPacket:
        """
        Собрать пакет EGTS из конкатенированных SMS.
        
        Args:
            parts: Список SMS PDU
            
        Returns:
            EgtsPacket: Собранный пакет
            
        Raises:
            EGTSValidationError: Если SMS не конкатенированы или нарушен порядок
        """
        return assemble_egts_packet_from_sms(parts)
    
    @staticmethod
    def create_single(packet: EgtsPacket, destination: str) -> SmsPdu:
        """
        Создать одиночное SMS без конкатенации.
        
        Args:
            packet: Пакет EGTS
            destination: Номер получателя
            
        Returns:
            SmsPdu: SMS PDU
            
        Raises:
            EGTSValidationError: Если пакет больше 140 байт
        """
        if len(packet.pack()) > 140:
            raise EGTSValidationError(
                "Packet too large for single SMS (max 140 bytes)"
            )
        return create_egts_sms(packet, destination)
```

**Критерии приёмки:**
- ✅ Класс SmsConcatenationManager создан
- ✅ Методы делегируют соответствующим функциям
- ✅ Добавлен метод create_single() для одиночных SMS

---

### 5.3 AL-ACK (подтверждение МНД через тональный модем)

**Задачи:**

1. Создать файл `egts/al_ack.py` (или добавить в `egts/services/ecall.py`)

2. Реализовать класс `AlAck` (раздел 8, таблица 48):
```python
from dataclasses import dataclass


@dataclass
class AlAck:
    """
    Сообщение AL-ACK (подтверждение МНД через тональный модем).

    Формат (1 байт):
    - Биты 7-4: Зарезервировано (0)
    - Бит 3: Зарезервировано (0)
    - Бит 2: Признак корректности (0 = OK, 1 = завершение вызова)
    - Бит 1: Версия формата (0 = текущий)

    Args:
        ack_status: True = завершение вызова (Cleardown), False = OK (Positive ACK)
        version: Версия формата (0 = текущий)

    ГОСТ 33465-2015, раздел 8, таблица 48
    """
    ack_status: bool = False  # False = Positive ACK, True = Cleardown
    version: int = 0  # 0 = текущий формат

    def pack(self) -> bytes:
        """
        Упаковка AL-ACK.

        Returns:
            bytes: 1 байт
        """
        from egts.types import pack_byte
        value = 0
        # Бит 2: признак корректности (1 = завершение вызова)
        if self.ack_status:
            value |= 0x04
        # Бит 1: версия
        if self.version:
            value |= 0x02
        # Биты 7-3 зарезервированы (0)
        return pack_byte(value)

    @staticmethod
    def unpack(data: bytes, offset: int = 0) -> tuple['AlAck', int]:
        """
        Распаковка AL-ACK.

        Args:
            data: Байты для распаковки
            offset: Смещение в данных

        Returns:
            tuple[AlAck, int]: (AL-ACK, новое смещение)

        Raises:
            EGTSValidationError: Если недостаточно данных
        """
        from egts.types import unpack_byte
        if len(data) < offset + 1:
            raise EGTSValidationError("Not enough data to unpack AL-ACK")
        
        value, offset = unpack_byte(data, offset)
        ack_status = bool(value & 0x04)  # Бит 2
        version = (value & 0x02) >> 1    # Бит 1
        
        return AlAck(ack_status=ack_status, version=version), offset


def create_al_ack(positive: bool = True) -> AlAck:
    """
    Создание AL-ACK для отправки.

    Args:
        positive: True = Positive ACK (данные корректны),
                  False = Cleardown (завершение вызова)

    Returns:
        AlAck: Сообщение AL-ACK
    """
    return AlAck(ack_status=not positive)  # ack_status=True = Cleardown
```

**Критерии приёмки:**
- ✅ Упаковка AL-ACK работает
- ✅ Распаковка AL-ACK работает
- ✅ Формат соответствует таблице 48

---

### 5.4 Интеграция с пакетом

**Задачи:**

1. Добавить методы в `EgtsPacket`:
```python
def to_sms_pdu(self, destination: str) -> SmsPdu:
    """Конвертация пакета в SMS."""
    return create_egts_sms(self, destination)


@staticmethod
def from_sms_pdu(sms: SmsPdu) -> 'EgtsPacket':
    """Создание пакета из SMS."""
    return extract_egts_packet(sms)
```

**Критерии приёмки:**
- ✅ Методы работают

---

### 5.3 Финальная полировка

**Задачи:**

1. Проверка всех исключений
2. Улучшение сообщений об ошибках
3. Оптимизация (если нужно)
4. Проверка покрытия

**Критерии приёмки:**
- ✅ Все ошибки понятны
- ✅ Производительность приемлема

---

### 5.4 Документация итерации 5

**Задачи:**

1. `docs/sms.md` — работа с SMS
2. `docs/sms_concatenation.md` — конкатенация SMS
3. `docs/al_ack.md` — сообщение AL-ACK
4. `docs/api.md` — полное API
5. `docs/changelog.md` — история версий

**Критерии приёмки:**
- ✅ Документация полная

---

### 5.5 Примеры итерации 5

**Задачи:**

1. `examples/sms_send.py`
2. `examples/sms_parse.py`
3. `examples/sms_concatenation.py` — разбивка и сборка конкатенированных SMS
4. `examples/al_ack.py` — формирование и парсинг AL-ACK

**Критерии приёмки:**
- ✅ Примеры работают

---

### 5.6 Тесты итерации 5

**Задачи:**

1. `tests/test_sms_pdu.py`:
```python
import pytest
from egts.sms_pdu import (
    SmsPdu,
    ConcatenatedSmsHeader,
    split_egts_packet_to_sms,
    assemble_egts_packet_from_sms,
    create_egts_sms
)
from egts.transport import EgtsPacket
from egts.constants import PacketType
from egts.exceptions import EGTSValidationError


class TestConcatenatedSmsHeader:
    def test_pack_header(self):
        header = ConcatenatedSmsHeader(csmrn=1, mnsm=3, sncsm=2)
        data = header.pack()
        assert len(data) == 3
        assert data == b'\x01\x03\x02'

    def test_unpack_header(self):
        data = b'\x01\x03\x02'
        header, offset = ConcatenatedSmsHeader.unpack(data, 0)
        assert header.csmrn == 1
        assert header.mnsm == 3
        assert header.sncsm == 2
        assert offset == 3


class TestSplitEgtsPacketToSms:
    def test_split_small_packet(self):
        """Маленький пакет помещается в одно SMS."""
        packet = EgtsPacket(pid=1, pt=PacketType.EGTS_PT_APPDATA, sfrd=b'\x00' * 50)
        parts = split_egts_packet_to_sms(packet, destination="79001234567")
        assert len(parts) == 1
        # Проверяем UDH: LUDH(1) + IEI(1) + LIE(1) + IED(3) = 6 байт
        assert len(parts[0].tp_ud) == 6 + 50  # UDH + данные
        assert parts[0].tp_ud[0] == 5  # LUDH
        assert parts[0].tp_ud[1] == 0  # IEI = 0x00
        assert parts[0].tp_ud[2] == 3  # LIE

    def test_split_large_packet(self):
        """Большой пакет разбивается на несколько SMS."""
        packet = EgtsPacket(pid=123, pt=PacketType.EGTS_PT_APPDATA, sfrd=b'\x00' * 500)
        parts = split_egts_packet_to_sms(packet, destination="79001234567")
        assert len(parts) > 1
        # Проверяем UDH в каждой части
        for i, part in enumerate(parts):
            assert part.tp_ud[0] == 5  # LUDH
            assert part.tp_ud[1] == 0  # IEI = 0x00
            assert part.tp_ud[2] == 3  # LIE
        # Проверяем, что все части имеют один reference
        ref_numbers = [part.tp_ud[3] for part in parts]  # CSMRN
        assert len(set(ref_numbers)) == 1
        # Проверяем последовательность
        seq_numbers = [part.tp_ud[5] for part in parts]  # SNCSM
        assert seq_numbers == list(range(1, len(parts) + 1))

    def test_split_too_large_packet(self):
        """Пакет больше максимума вызывает ошибку."""
        packet = EgtsPacket(pid=1, pt=PacketType.EGTS_PT_APPDATA, sfrd=b'\x00' * 40000)
        with pytest.raises(EGTSValidationError):
            split_egts_packet_to_sms(packet)


class TestAssembleEgtsPacketFromSms:
    def test_assemble_single_part(self):
        """Сборка из одного SMS."""
        packet = EgtsPacket(pid=1, pt=PacketType.EGTS_PT_APPDATA, sfrd=b'\x12\x34\x56')
        parts = split_egts_packet_to_sms(packet)
        assembled = assemble_egts_packet_from_sms(parts)
        assert assembled.pid == packet.pid
        assert assembled.sfrd == packet.sfrd

    def test_assemble_multi_part(self):
        """Сборка из нескольких SMS."""
        packet = EgtsPacket(pid=42, pt=PacketType.EGTS_PT_APPDATA, sfrd=b'\xAB\xCD' * 200)
        parts = split_egts_packet_to_sms(packet)
        assembled = assemble_egts_packet_from_sms(parts)
        assert assembled.pid == packet.pid
        assert assembled.sfrd == packet.sfrd

    def test_assemble_wrong_order(self):
        """Неправильный порядок частей вызывает ошибку."""
        packet = EgtsPacket(pid=1, pt=PacketType.EGTS_PT_APPDATA, sfrd=b'\x00' * 300)
        parts = split_egts_packet_to_sms(packet)
        # Меняем порядок
        parts[0], parts[1] = parts[1], parts[0]
        with pytest.raises(EGTSValidationError):
            assemble_egts_packet_from_sms(parts)

    def test_assemble_empty_parts(self):
        """Пустой список частей вызывает ошибку."""
        with pytest.raises(EGTSValidationError):
            assemble_egts_packet_from_sms([])

    def test_assemble_invalid_udh(self):
        """Неверный UDH вызывает ошибку."""
        packet = EgtsPacket(pid=1, pt=PacketType.EGTS_PT_APPDATA, sfrd=b'\x00' * 100)
        parts = split_egts_packet_to_sms(packet)
        # Повреждаем UDH
        parts[0].tp_ud = b'\x00' + parts[0].tp_ud[1:]  # LUDH = 0 вместо 5
        with pytest.raises(EGTSValidationError):
            assemble_egts_packet_from_sms(parts)
```

2. `tests/test_al_ack.py`:
```python
import pytest
from egts.al_ack import AlAck, create_al_ack


class TestAlAck:
    def test_pack_positive_ack(self):
        """Positive ACK (данные корректны)."""
        al_ack = AlAck(ack_status=False, version=0)
        data = al_ack.pack()
        assert len(data) == 1
        assert data == b'\x00'  # Все биты 0

    def test_pack_cleardown(self):
        """Cleardown (завершение вызова)."""
        al_ack = AlAck(ack_status=True, version=0)
        data = al_ack.pack()
        assert data == b'\x04'  # Бит 2 = 1

    def test_unpack(self):
        """Распаковка AL-ACK."""
        data = b'\x04'
        al_ack, offset = AlAck.unpack(data, 0)
        assert al_ack.ack_status == True
        assert al_ack.version == 0
        assert offset == 1

    def test_create_al_ack_helper(self):
        """Вспомогательная функция create_al_ack."""
        ack = create_al_ack(positive=True)
        assert ack.ack_status == False  # Positive ACK
        
        ack = create_al_ack(positive=False)
        assert ack.ack_status == True  # Cleardown
```

**Критерии приёмки:**
- ✅ Тесты проходят
- ✅ Покрытие >80%

---

### 5.7 Финализация итерации 5

**Задачи:**
1. Тесты
2. Покрытие
3. CHANGELOG
4. Тег v0.5.0

**Критерии завершения:**
- ✅ SMS поддерживается
- ✅ Документация полная
- ✅ Библиотека готова к использованию

---

## 4. ПРИЛОЖЕНИЯ

### Приложение A. Таблица соответствия итераций

| Итерация | Версия | Фокус | Результат |
|----------|--------|-------|-----------|
| 1 | 0.1.0 | Фундамент | Типы, CRC, пакет, запись |
| 2 | 0.2.0 | Auth + Commands | Авторизация, команды |
| 3 | 0.3.0 | EGTS_ECALL | Профиль ускорения, траектория |
| 4 | 0.4.0 | Firmware + Teledata | Обновление ПО, телеметрия |
| 5 | 0.5.0 | SMS + финал | SMS PDU, полная документация |

### Приложение Б. Список таблиц ГОСТ

- Таблица 2 — Типы данных
- Таблица 3 — Состав пакета ПТУ
- Таблица 4 — Параметры пакета ПТУ
- Таблица 13 — Временные параметры ПТУ
- Таблица 14 — Структура записи ППУ
- Таблица 15 — Поля записи ППУ
- Таблица 16 — Список сервисов
- Таблица 17 — Подзаписи EGTS_AUTH_SERVICE
- ...

### Приложение В. Контрольный список итерации

Для каждой итерации:
- [ ] Код реализован
- [ ] Тесты написаны
- [ ] Документация готова
- [ ] Примеры работают
- [ ] Покрытие >80%
- [ ] CHANGELOG обновлён
- [ ] Тег версии создан

---

**Конец документа**
