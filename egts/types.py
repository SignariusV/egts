"""
Функции упаковки и распаковки типов данных протокола EGTS (ГОСТ 33465-2015).

Модуль содержит функции для сериализации и десериализации примитивных типов
данных, определённых в таблице 2 ГОСТ 33465-2015.

Все многобайтовые типы используют порядок байт little-endian.
"""

import struct
from typing import Tuple

from .constants import DEFAULT_ENCODING
from .exceptions import (
    InvalidValueError,
    InvalidStringLengthError,
    OutOfRangeError,
)


# =============================================================================
# Целочисленные типы без знака
# =============================================================================


def pack_byte(value: int) -> bytes:
    """
    Упаковать BYTE (1 байт, 0..255).

    Args:
        value: Целое число без знака.

    Returns:
        Упакованный байт.

    Raises:
        OutOfRangeError: Если значение вне диапазона 0..255.
    """
    if not (0 <= value <= 255):
        raise OutOfRangeError("BYTE", value, 0, 255)
    return struct.pack("B", value)


def unpack_byte(data: bytes, offset: int = 0) -> int:
    """
    Распаковать BYTE.

    Args:
        data: Байтовые данные.
        offset: Смещение в данных.

    Returns:
        Распакованное значение.

    Raises:
        IndexError: Если недостаточно данных.
    """
    return struct.unpack_from("B", data, offset)[0]


def pack_ushort(value: int) -> bytes:
    """
    Упаковать USHORT (2 байта, 0..65535, little-endian).

    Args:
        value: Целое число без знака.

    Returns:
        Упакованные 2 байта.

    Raises:
        OutOfRangeError: Если значение вне диапазона 0..65535.
    """
    if not (0 <= value <= 65535):
        raise OutOfRangeError("USHORT", value, 0, 65535)
    return struct.pack("<H", value)


def unpack_ushort(data: bytes, offset: int = 0) -> int:
    """
    Распаковать USHORT.

    Args:
        data: Байтовые данные.
        offset: Смещение в данных.

    Returns:
        Распакованное значение.

    Raises:
        IndexError: Если недостаточно данных.
    """
    return struct.unpack_from("<H", data, offset)[0]


def pack_uint(value: int) -> bytes:
    """
    Упаковать UINT (4 байта, 0..4294967295, little-endian).

    Args:
        value: Целое число без знака.

    Returns:
        Упакованные 4 байта.

    Raises:
        OutOfRangeError: Если значение вне диапазона 0..4294967295.
    """
    if not (0 <= value <= 4294967295):
        raise OutOfRangeError("UINT", value, 0, 4294967295)
    return struct.pack("<I", value)


def unpack_uint(data: bytes, offset: int = 0) -> int:
    """
    Распаковать UINT.

    Args:
        data: Байтовые данные.
        offset: Смещение в данных.

    Returns:
        Распакованное значение.

    Raises:
        IndexError: Если недостаточно данных.
    """
    return struct.unpack_from("<I", data, offset)[0]


def pack_ulong(value: int) -> bytes:
    """
    Упаковать ULONG (8 байт, little-endian).

    Args:
        value: Целое число без знака.

    Returns:
        Упакованные 8 байт.

    Raises:
        OutOfRangeError: Если значение вне диапазона 0..2^64-1.
    """
    if not (0 <= value <= 18446744073709551615):
        raise OutOfRangeError("ULONG", value, 0, 18446744073709551615)
    return struct.pack("<Q", value)


def unpack_ulong(data: bytes, offset: int = 0) -> int:
    """
    Распаковать ULONG.

    Args:
        data: Байтовые данные.
        offset: Смещение в данных.

    Returns:
        Распакованное значение.

    Raises:
        IndexError: Если недостаточно данных.
    """
    return struct.unpack_from("<Q", data, offset)[0]


# =============================================================================
# Целочисленные типы со знаком
# =============================================================================


def pack_short(value: int) -> bytes:
    """
    Упаковать SHORT (2 байта, -32768..+32767, little-endian).

    Args:
        value: Целое число со знаком.

    Returns:
        Упакованные 2 байта.

    Raises:
        OutOfRangeError: Если значение вне диапазона.
    """
    if not (-32768 <= value <= 32767):
        raise OutOfRangeError("SHORT", value, -32768, 32767)
    return struct.pack("<h", value)


def unpack_short(data: bytes, offset: int = 0) -> int:
    """
    Распаковать SHORT.

    Args:
        data: Байтовые данные.
        offset: Смещение в данных.

    Returns:
        Распакованное значение.

    Raises:
        IndexError: Если недостаточно данных.
    """
    return struct.unpack_from("<h", data, offset)[0]


def pack_int(value: int) -> bytes:
    """
    Упаковать INT (4 байта, -2147483648..+2147483647, little-endian).

    Args:
        value: Целое число со знаком.

    Returns:
        Упакованные 4 байта.

    Raises:
        OutOfRangeError: Если значение вне диапазона.
    """
    if not (-2147483648 <= value <= 2147483647):
        raise OutOfRangeError("INT", value, -2147483648, 2147483647)
    return struct.pack("<i", value)


def unpack_int(data: bytes, offset: int = 0) -> int:
    """
    Распаковать INT.

    Args:
        data: Байтовые данные.
        offset: Смещение в данных.

    Returns:
        Распакованное значение.

    Raises:
        IndexError: Если недостаточно данных.
    """
    return struct.unpack_from("<i", data, offset)[0]


# =============================================================================
# Типы с плавающей точкой
# =============================================================================


def pack_float(value: float) -> bytes:
    """
    Упаковать FLOAT (4 байта, IEEE 754, little-endian).

    Args:
        value: Число с плавающей точкой.

    Returns:
        Упакованные 4 байта.
    """
    return struct.pack("<f", value)


def unpack_float(data: bytes, offset: int = 0) -> float:
    """
    Распаковать FLOAT.

    Args:
        data: Байтовые данные.
        offset: Смещение в данных.

    Returns:
        Распакованное значение.

    Raises:
        IndexError: Если недостаточно данных.
    """
    return struct.unpack_from("<f", data, offset)[0]


def pack_double(value: float) -> bytes:
    """
    Упаковать DOUBLE (8 байт, IEEE 754, little-endian).

    Args:
        value: Число с плавающей точкой.

    Returns:
        Упакованные 8 байт.
    """
    return struct.pack("<d", value)


def unpack_double(data: bytes, offset: int = 0) -> float:
    """
    Распаковать DOUBLE.

    Args:
        data: Байтовые данные.
        offset: Смещение в данных.

    Returns:
        Распакованное значение.

    Raises:
        IndexError: Если недостаточно данных.
    """
    return struct.unpack_from("<d", data, offset)[0]


# =============================================================================
# Логический тип
# =============================================================================


def pack_boolean(value: bool) -> bytes:
    """
    Упаковать BOOLEAN (1 байт, TRUE=1, FALSE=0).

    Args:
        value: Логическое значение.

    Returns:
        Упакованный байт.
    """
    return struct.pack("B", 1 if value else 0)


def unpack_boolean(data: bytes, offset: int = 0) -> bool:
    """
    Распаковать BOOLEAN.

    Args:
        data: Байтовые данные.
        offset: Смещение в данных.

    Returns:
        Распакованное логическое значение.

    Raises:
        IndexError: Если недостаточно данных.
    """
    return struct.unpack_from("B", data, offset)[0] != 0


# =============================================================================
# Строковые типы
# =============================================================================


def pack_string(value: str, encoding: str = DEFAULT_ENCODING) -> bytes:
    """
    Упаковать STRING (переменная длина, null-терминатор).

    Args:
        value: Строка.
        encoding: Кодировка строки (по умолчанию CP-1251).

    Returns:
        Упакованная строка с null-терминатором.
    """
    return value.encode(encoding) + b"\x00"


def unpack_string(
    data: bytes, offset: int = 0, encoding: str = DEFAULT_ENCODING
) -> str:
    """
    Распаковать STRING (до null-терминатора).

    Args:
        data: Байтовые данные.
        offset: Смещение в данных.
        encoding: Кодировка строки.

    Returns:
        Распакованная строка.

    Raises:
        IndexError: Если недостаточно данных или null-терминатор не найден.
    """
    end = data.index(b"\x00", offset)
    return data[offset:end].decode(encoding)


def pack_fixed_string(
    value: str, length: int, encoding: str = DEFAULT_ENCODING
) -> bytes:
    """
    Упаковать STRING фиксированной длины (дополнить нулями или обрезать).

    Args:
        value: Строка.
        length: Фиксированная длина в байтах.
        encoding: Кодировка строки.

    Returns:
        Упакованная строка фиксированной длины.

    Raises:
        InvalidStringLengthError: Если encoded строка длиннее `length`.
    """
    encoded = value.encode(encoding)
    if len(encoded) > length:
        raise InvalidStringLengthError("value", value, length)
    return encoded.ljust(length, b"\x00")


def unpack_fixed_string(
    data: bytes, offset: int, length: int, encoding: str = DEFAULT_ENCODING
) -> str:
    """
    Распаковать STRING фиксированной длины (обрезать нулевые байты).

    Args:
        data: Байтовые данные.
        offset: Смещение в данных.
        length: Фиксированная длина в байтах.
        encoding: Кодировка строки.

    Returns:
        Распакованная строка.

    Raises:
        IndexError: Если недостаточно данных.
    """
    raw = data[offset : offset + length]
    return raw.rstrip(b"\x00").decode(encoding)


# =============================================================================
# Бинарные данные
# =============================================================================


def pack_binary(value: bytes) -> bytes:
    """
    Упаковать BINARY (возвращает как есть).

    Args:
        value: Байтовые данные.

    Returns:
        Байты без изменений.
    """
    return bytes(value)


def unpack_binary(data: bytes, offset: int = 0, length: int = -1) -> bytes:
    """
    Распаковать BINARY.

    Args:
        data: Байтовые данные.
        offset: Смещение в данных.
        length: Длина данных (-1 = до конца).

    Returns:
        Распакованные байты.
    """
    if length < 0:
        return data[offset:]
    return data[offset : offset + length]


# =============================================================================
# Утилиты
# =============================================================================


def pack_array(
    values: list, pack_func, delimiter: bytes = b""
) -> bytes:
    """
    Упаковать массив значений.

    Args:
        values: Список значений.
        pack_func: Функция упаковки одного значения.
        delimiter: Разделитель между элементами.

    Returns:
        Упакованный массив.
    """
    return delimiter.join(pack_func(v) for v in values)


def unpack_array(
    data: bytes,
    offset: int,
    count: int,
    unpack_func,
    element_size: int = 0,
) -> Tuple[list, int]:
    """
    Распаковать массив значений.

    Args:
        data: Байтовые данные.
        offset: Смещение в данных.
        count: Количество элементов.
        unpack_func: Функция распаковки одного значения.
        element_size: Размер одного элемента (0 для переменных).

    Returns:
        Кортеж (список значений, новое смещение).
    """
    result = []
    current_offset = offset
    for _ in range(count):
        value = unpack_func(data, current_offset)
        result.append(value)
        if element_size > 0:
            current_offset += element_size
        else:
            # Для строк ищем null-терминатор
            current_offset = data.index(b"\x00", current_offset) + 1
    return result, current_offset
