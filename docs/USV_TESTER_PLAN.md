# План: Консольный EGTS-тестер УСВ

## Структура файлов
```
egts_tester/
├── __init__.py        # Экспорт основных классов
├── server.py          # asyncio TCP-сервер (слушает host:port)
├── handler.py         # Обработка входящих пакетов + авто-ответы
└── cli.py             # Интерактивное меню отправки пакетов

run_tester.py          # Точка входа: argparse(host, port, log-file)
```

---

## 1. Сервер (`egts_tester/server.py`)

- `asyncio.start_server` — слушает настраиваемые host:port
- Принимает **1 подключение** УСВ
- При получении данных — передаёт в `handler.py`
- Ответы от handler — пишет обратно в сокет
- Логирование: консоль + файл (с временными метками)

### Технические детали
- Асинхронное чтение из сокета: накапливаем буфер, ищем границы пакетов
- Запись ответов через `writer.write()` + `writer.drain()`
- При разрыве соединения — сообщение в лог, ожидание нового подключения
- Все логи дублируются: `logging.StreamHandler` (консоль) + `logging.FileHandler` (файл)

---

## 2. Обработчик (`egts_tester/handler.py`)

### Приём пакетов
1. Парсит через `EgtsPacket.unpack(data)`
2. Определяет тип пакета (PT):
   - `EGTS_PT_RESPONSE` — ответ от УСВ на команду сервера
   - `EGTS_PT_APPDATA` — данные от УСВ (авторизация, телеметрия, ACK)
   - `EGTS_PT_SIGNED_APPDATA` — подписанные данные (пока обработка та же)
3. Разбирает SFRD через `EgtsRecord.unpack()`
4. Определяет сервис (SST/RST):
   - **1 (Auth)** — авторизация терминала
   - **2 (Teledata)** — телематические данные
   - **4 (Commands)** — ответ на команду / ACK
5. Разбирает подзаписи через `AuthService.parse_record()`, `CommandsService.parse_record()` и т.д.
6. Выводит структурированную информацию:
   - PID, PT, RN, SST, RST
   - Типы подзаписей и их поля
   - Временная метка получения

### Авто-ответы (без проверки данных)

| Входящий пакет от УСВ | Авто-ответ сервера | Содержимое |
|-----------------------|-------------------|------------|
| Auth (сервис 1, TermIdentity/AuthParams) | `RecordResponse` | `crn=RN, rst=1, result_code=0` |
| Данные (сервис 1, 2, 4, 9, 10) | `RecordResponse` | `crn=RN, rst=SST, result_code=0` |

Формирование ответа:
```python
from egts.services.auth import RecordResponse, ResultCodeSubrecord
from egts.services import AuthService

service = AuthService()
response_subrecord = RecordResponse(crn=received_rn, rst=1)
result = ResultCodeSubrecord(result_code=0)  # EGTS_PC_OK
record = service.create_record([response_subrecord, result], rn=next_rn)
sfrd = record.pack()
```

---

## 3. CLI (`egts_tester/cli.py`) — `cmd.Cmd`

Интерактивное меню в отдельном потоке, пока сервер работает.

### Команды

| Команда | Описание |
|---------|----------|
| `send auth` | Отправить авторизацию (TermIdentity + AuthParams) |
| `send accel` | Запросить профиль ускорения (ADR=0x1401) |
| `send track` | Запросить траекторию (ADR=0x1501) |
| `send apn` | Установить APN (ADR=0x0203) |
| `send server_addr` | Установить адрес сервера (ADR=0x0402) |
| `send unit_id` | Установить ID устройства (ADR=0x0404) |
| `send phone` | Установить номер телефона (ADR=0x0D02) |
| `send firmware <file>` | Отправить обновление ПО (сервис 9) |
| `send response` | Отправить Response вручную |
| `status` | Показать статус подключения |
| `quit` | Выход |

### Типы пакетов для отправки (сервер → УСВ)

На основе анализа реальных Excel-файлов (эталонные данные):

#### 1. Команды конфигурирования (сервис 4 — CommandsService)
Формируются через `CommandData` с `CT=CT_COM`, тело команды (CD) содержит:
- ADR (код параметра, 2 байта)
- SZ+ACT (1 байт): ACT=1 — запрос, ACT=2 — установка
- CCD (код подкоманды, 2 байта)
- DT (данные, опционально)

**Конкретные команды из эталонных данных:**

| ADR | Параметр | ACT | DT | Описание |
|-----|----------|-----|-----|----------|
| `0x1401` | Запрос акселерометра | 1 (запрос) | — | Запросить профиль ускорения |
| `0x1501` | Запрос траектории | 1 (запрос) | — | Запросить траекторию движения |
| `0x0203` | GPRS_APN | 2 (установка) | `"internet"` | Установить APN |
| `0x0402` | SERVER_ADDRESS | 2 (установка) | `"200.20.2.171:9090"` | Установить адрес сервера |
| `0x0404` | UNIT_ID | 2 (установка) | `0x00000001` | Установить ID устройства |
| `0x0D02` | Номер телефона | 2 (установка) | `"+79418100000"` | Установить номер телефона |

#### 2. Обновление ПО (сервис 9 — FirmwareService)
Отправляется через `ServicePartData` (SRT=0x21) — фрагменты бинарных данных:
- `EGTS_SR_SERVICE_PART_DATA` — часть прошивки (ZIP)
- Данные делятся на фрагменты (файл 1: 51KB, файл 2: 29KB)
- Сервис 9, SST=0x09

#### 3. Подтверждения записей (сервисы 1, 10, 9)
- `EGTS_PT_RESPONSE` с `RecordResponse` (crn=RN, rst=сервис)
- Автоматические на входящие пакеты от УСВ

#### 4. Код результата авторизации (сервис 1)
- `ResultCodeSubrecord` с кодом `EGTS_PC_OK`
- Отправляется при авторизации терминала

Формат команды для отправки:
```python
from egts.services.commands import CommandData
from egts.constants import CommandType
from egts.services import CommandsService
from egts.types import pack_ushort, pack_byte

# Формируем тело команды (CD) — таблица 30 ГОСТ
# ADR (2) + SZ+ACT (1) + CCD (2) + DT (опц.)
adr = 0x1401  # Запрос акселерометра
act = 1       # Запрос
ccd = 0x0001
command_data = pack_ushort(adr)
command_data += pack_byte(0 << 4 | act)  # SZ=0, ACT=1
command_data += pack_ushort(ccd)

# Создаём CommandData
cmd = CommandData(
    ct=CommandType.CT_COM,
    cct=0,
    cid=1,
    sid=1,
    command_data=command_data,
)

# Формируем запись
service = CommandsService()
record = service.create_record([cmd], rn=next_rn)
sfrd = record.pack()
```

### Вывод распарсенных пакетов (структурированный)

```
========================================
Входящий пакет (2024-04-05 12:34:56)
========================================
  PID        : 1
  PT         : EGTS_PT_APPDATA (1)
  Длина SFRD : 87 байт

  Запись #1:
    RN  : 1
    SST : 1 (AuthService)
    RST : 1 (AuthService)
    Подзаписи:
      [1] TermIdentity
          TID : 12345678
          IMEI: 860803066448313
          IMSI: 250077001715643
      [2] AuthParams
          FV  : 1
          SV  : 1
          MD  : 1

  >>> Авто-ответ: RecordResponse (RN=1, Result=OK)
========================================
```

---

## 4. Точка входа (`run_tester.py`)

```
python run_tester.py --host 0.0.0.0 --port 5001 --log egts_test.log
```

### Логика запуска
1. Парсит аргументы (argparse):
   - `--host` (по умолчанию `0.0.0.0`)
   - `--port` (по умолчанию `5001`)
   - `--log` (опционально, путь к файлу лога)
2. Настраивает логирование:
   - Формат: `[YYYY-MM-DD HH:MM:SS] LEVEL: message`
   - Консоль + файл (если указан)
3. Запускает asyncio TCP-сервер
4. CLI запускается в отдельном потоке (`threading.Thread`)
5. При `Ctrl+C` — корректное завершение

---

## 5. Использование библиотеки `egts/`

Все компоненты берутся из существующей библиотеки:

| Компонент | Модуль |
|-----------|--------|
| `EgtsPacket`, `EgtsResponsePacket` | `egts.transport` |
| `EgtsRecord` | `egts.record` |
| `AuthService`, `RecordResponse`, `TermIdentity`, `AuthParams`, `ResultCodeSubrecord` | `egts.services.auth` |
| `CommandsService`, `CommandData`, `CommandResponse` | `egts.services.commands` |
| `TeledataService` | `egts.services.teledata` |
| `PacketType`, `ServiceType`, `ResultCode`, `CommandCode`, `CommandType` | `egts.constants` |
| CRC-8, CRC-16 | `egts.crc` |

---

## 6. Принципы

- **Строго по ГОСТ 33465-2015** (docs/gost33465.md)
- Все многобайтовые типы — **little-endian**
- Строки — **CP-1251** с null-терминатором
- **CRC-8** заголовка, **CRC-16** данных SFRD
- Без проверки авторизации — принимается любой UNM/UPSW
- Все ошибки логируются, не падают молча
- Тип-аннотации, PEP 8, Google-style docstrings
