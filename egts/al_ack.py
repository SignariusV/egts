"""
AL-ACK — подтверждение корректности MSD.

ГОСТ 33465-2015, раздел 8, таблица 48.

Сообщение AL-ACK направляется системой экстренного реагирования в сторону УСВ
и содержит подтверждение корректности минимального набора данных,
принятого с использованием тонального модема.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum


class AlAckResult(IntEnum):
    """
    Результат AL-ACK.
    
    Таблица 48, бит 2.
    """
    POSITIVE_ACK = 0x00  # Данные корректны
    CLEARDOWN = 0x01     # Завершение вызова


@dataclass
class AlAckMessage:
    """
    Сообщение AL-ACK.
    
    ГОСТ 33465-2015, таблица 48.
    
    Структура (4 бита):
    - Бит 4: Зарезервировано (0)
    - Бит 3: Зарезервировано (0)
    - Бит 2: Признак корректности (0=Positive ACK, 1=Cleardown)
    - Бит 1: Версия формата (0=текущий, 1=зарезервировано)
    """
    result: AlAckResult = AlAckResult.POSITIVE_ACK
    version: int = 0  # 0 = текущий формат

    def pack(self) -> bytes:
        """
        Упаковать AL-ACK в байты.
        
        Returns:
            1 байт с закодированным AL-ACK.
        """
        return bytes([
            (self.version & 0x01) |
            ((self.result & 0x01) << 1) |
            0x00  # Биты 3-4 зарезервированы
        ])

    @classmethod
    def unpack(cls, data: bytes) -> AlAckMessage:
        """
        Распаковать AL-ACK из байтов.
        
        Args:
            data: 1 байт данных.
            
        Returns:
            Распакованное сообщение AL-ACK.
        """
        if len(data) < 1:
            raise ValueError(f"Not enough data for AL-ACK: {len(data)} < 1")
        
        byte_val = data[0]
        version = byte_val & 0x01
        result = AlAckResult((byte_val >> 1) & 0x01)
        
        return cls(result=result, version=version)
