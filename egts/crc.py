"""
Реализация CRC-8 и CRC-16-CCITT для протокола EGTS (ГОСТ 33465-2015).

Модуль содержит функции расчёта контрольных сумм:
- CRC-8 для заголовка транспортного уровня (приложение Д ГОСТ)
- CRC-16-CCITT для данных уровня поддержки услуг (приложение Г ГОСТ)

Обе функции используют предвычисленные таблицы для оптимизации.
"""

# =============================================================================
# CRC-8 (Приложение Д ГОСТ 33465-2015)
# Полином: 0x31, Инициализация: 0xFF
# =============================================================================

_CRC8_POLYNOMIAL = 0x31
_CRC8_INIT = 0xFF
_CRC8_TABLE = []


def _generate_crc8_table():
    """Сгенерировать предвычисленную таблицу CRC-8."""
    table = []
    for i in range(256):
        crc = i
        for _ in range(8):
            if crc & 0x80:
                crc = (crc << 1) ^ _CRC8_POLYNOMIAL
            else:
                crc = crc << 1
            crc &= 0xFF
        table.append(crc)
    return table


_CRC8_TABLE = _generate_crc8_table()


def crc8(data: bytes) -> int:
    """
    Рассчитать CRC-8 для данных.

    Алгоритм согласно приложению Д ГОСТ 33465-2015:
    - Полином: 0x31
    - Инициализация: 0xFF
    - Без инверсии на выходе

    Args:
        data: Байтовые данные.

    Returns:
        Значение CRC-8 (0..255).
    """
    crc = _CRC8_INIT
    for byte in data:
        crc = _CRC8_TABLE[(crc ^ byte) & 0xFF]
    return crc


# =============================================================================
# CRC-16-CCITT (Приложение Г ГОСТ 33465-2015)
# Полином: 0x1021, Инициализация: 0xFFFF
# =============================================================================

_CRC16_POLYNOMIAL = 0x1021
_CRC16_INIT = 0xFFFF
_CRC16_TABLE = []


def _generate_crc16_table():
    """Сгенерировать предвычисленную таблицу CRC-16-CCITT."""
    table = []
    for i in range(256):
        crc = i << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = (crc << 1) ^ _CRC16_POLYNOMIAL
            else:
                crc = crc << 1
            crc &= 0xFFFF
        table.append(crc)
    return table


_CRC16_TABLE = _generate_crc16_table()


def crc16(data: bytes) -> int:
    """
    Рассчитать CRC-16-CCITT для данных.

    Алгоритм согласно приложению Г ГОСТ 33465-2015:
    - Полином: 0x1021
    - Инициализация: 0xFFFF
    - Без инверсии на выходе

    Args:
        data: Байтовые данные.

    Returns:
        Значение CRC-16 (0..65535).
    """
    crc = _CRC16_INIT
    for byte in data:
        crc = ((crc << 8) & 0xFFFF) ^ _CRC16_TABLE[((crc >> 8) ^ byte) & 0xFF]
    return crc
