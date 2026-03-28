# EGTS Protocol Library

Python-библиотека для работы с протоколом EGTS (ГОСТ 33465-2015).

## Статус

⚠️ **В разработке (Alpha)** — версия 0.1.0

## Установка

```bash
pip install egts-protocol
```

## Быстрый старт

```python
from egts import EgtsPacket, PacketType

# Создание пакета транспортного уровня
packet = EgtsPacket(
    pt=PacketType.EGTS_PT_APPDATA,
    pid=1
)
data = packet.pack()
```

## Документация

[Полная документация](docs/index.md)

## Лицензия

MIT
