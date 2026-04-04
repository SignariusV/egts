"""Тесты для модуля types."""

import pytest
import struct

from egts.types import (
    pack_byte,
    unpack_byte,
    pack_ushort,
    unpack_ushort,
    pack_uint,
    unpack_uint,
    pack_ulong,
    unpack_ulong,
    pack_short,
    unpack_short,
    pack_int,
    unpack_int,
    pack_float,
    unpack_float,
    pack_double,
    unpack_double,
    pack_boolean,
    unpack_boolean,
    pack_string,
    unpack_string,
    pack_fixed_string,
    unpack_fixed_string,
    pack_binary,
    unpack_binary,
)
from egts.exceptions import OutOfRangeError, InvalidStringLengthError


class TestByte:
    """Тесты BYTE (1 байт, 0..255)."""

    def test_pack_unpack_min(self):
        """Тест минимального значения."""
        assert unpack_byte(pack_byte(0)) == 0

    def test_pack_unpack_max(self):
        """Тест максимального значения."""
        assert unpack_byte(pack_byte(255)) == 255

    def test_pack_unpack_middle(self):
        """Тест среднего значения."""
        assert unpack_byte(pack_byte(128)) == 128

    def test_pack_overflow(self):
        """Тест переполнения (больше максимума)."""
        with pytest.raises(OutOfRangeError):
            pack_byte(256)

    def test_pack_underflow(self):
        """Тест переполнения (меньше минимума)."""
        with pytest.raises(OutOfRangeError):
            pack_byte(-1)


class TestUShort:
    """Тесты USHORT (2 байта, 0..65535)."""

    def test_pack_unpack_min(self):
        """Тест минимального значения."""
        assert unpack_ushort(pack_ushort(0)) == 0

    def test_pack_unpack_max(self):
        """Тест максимального значения."""
        assert unpack_ushort(pack_ushort(65535)) == 65535

    def test_pack_unpack_middle(self):
        """Тест среднего значения."""
        assert unpack_ushort(pack_ushort(30000)) == 30000

    def test_little_endian(self):
        """Тест порядка байт (little-endian)."""
        data = pack_ushort(0x0102)
        assert data == b"\x02\x01"

    def test_pack_overflow(self):
        """Тест переполнения."""
        with pytest.raises(OutOfRangeError):
            pack_ushort(65536)


class TestUInt:
    """Тесты UINT (4 байта, 0..4294967295)."""

    def test_pack_unpack_min(self):
        """Тест минимального значения."""
        assert unpack_uint(pack_uint(0)) == 0

    def test_pack_unpack_max(self):
        """Тест максимального значения."""
        assert unpack_uint(pack_uint(4294967295)) == 4294967295

    def test_little_endian(self):
        """Тест порядка байт (little-endian)."""
        data = pack_uint(0x01020304)
        assert data == b"\x04\x03\x02\x01"

    def test_pack_overflow(self):
        """Тест переполнения."""
        with pytest.raises(OutOfRangeError):
            pack_uint(4294967296)


class TestULong:
    """Тесты ULONG (8 байт)."""

    def test_pack_unpack_min(self):
        """Тест минимального значения."""
        assert unpack_ulong(pack_ulong(0)) == 0

    def test_pack_unpack_max(self):
        """Тест максимального значения."""
        assert unpack_ulong(pack_ulong(18446744073709551615)) == 18446744073709551615

    def test_little_endian(self):
        """Тест порядка байт (little-endian)."""
        data = pack_ulong(0x0102030405060708)
        assert data == b"\x08\x07\x06\x05\x04\x03\x02\x01"


class TestShort:
    """Тесты SHORT (2 байта, -32768..+32767)."""

    def test_pack_unpack_min(self):
        """Тест минимального значения."""
        assert unpack_short(pack_short(-32768)) == -32768

    def test_pack_unpack_max(self):
        """Тест максимального значения."""
        assert unpack_short(pack_short(32767)) == 32767

    def test_pack_unpack_zero(self):
        """Тест нуля."""
        assert unpack_short(pack_short(0)) == 0

    def test_pack_unpack_negative(self):
        """Тест отрицательного значения."""
        assert unpack_short(pack_short(-1234)) == -1234

    def test_pack_overflow(self):
        """Тест переполнения."""
        with pytest.raises(OutOfRangeError):
            pack_short(32768)

    def test_pack_underflow(self):
        """Тест переполнения (ниже минимума)."""
        with pytest.raises(OutOfRangeError):
            pack_short(-32769)


class TestInt:
    """Тесты INT (4 байта, -2147483648..+2147483647)."""

    def test_pack_unpack_min(self):
        """Тест минимального значения."""
        assert unpack_int(pack_int(-2147483648)) == -2147483648

    def test_pack_unpack_max(self):
        """Тест максимального значения."""
        assert unpack_int(pack_int(2147483647)) == 2147483647

    def test_pack_unpack_zero(self):
        """Тест нуля."""
        assert unpack_int(pack_int(0)) == 0

    def test_pack_overflow(self):
        """Тест переполнения."""
        with pytest.raises(OutOfRangeError):
            pack_int(2147483648)


class TestFloat:
    """Тесты FLOAT (4 байта, IEEE 754)."""

    def test_pack_unpack_simple(self):
        """Тест простого значения."""
        result = unpack_float(pack_float(3.14))
        assert abs(result - 3.14) < 0.0001

    def test_pack_unpack_zero(self):
        """Тест нуля."""
        assert unpack_float(pack_float(0.0)) == 0.0

    def test_pack_unpack_negative(self):
        """Тест отрицательного значения."""
        result = unpack_float(pack_float(-123.456))
        assert abs(result - (-123.456)) < 0.0001

    def test_little_endian(self):
        """Тест порядка байт (little-endian)."""
        data = pack_float(1.0)
        assert data == struct.pack("<f", 1.0)


class TestDouble:
    """Тесты DOUBLE (8 байт, IEEE 754)."""

    def test_pack_unpack_simple(self):
        """Тест простого значения."""
        result = unpack_double(pack_double(3.14159265358979))
        assert abs(result - 3.14159265358979) < 1e-12

    def test_pack_unpack_zero(self):
        """Тест нуля."""
        assert unpack_double(pack_double(0.0)) == 0.0


class TestBoolean:
    """Тесты BOOLEAN."""

    def test_pack_unpack_true(self):
        """Тест True."""
        assert unpack_boolean(pack_boolean(True)) is True

    def test_pack_unpack_false(self):
        """Тест False."""
        assert unpack_boolean(pack_boolean(False)) is False

    def test_pack_true_is_1(self):
        """Тест что True = 0x01."""
        assert pack_boolean(True) == b"\x01"

    def test_pack_false_is_0(self):
        """Тест что False = 0x00."""
        assert pack_boolean(False) == b"\x00"


class TestString:
    """Тесты STRING."""

    def test_pack_unpack_simple(self):
        """Тест простой строки."""
        assert unpack_string(pack_string("hello")) == "hello"

    def test_pack_unpack_cyrillic(self):
        """Тест кириллической строки (CP-1251)."""
        text = "Привет"
        assert unpack_string(pack_string(text)) == text

    def test_pack_null_terminator(self):
        """Тест наличия null-терминатора."""
        data = pack_string("test")
        assert data.endswith(b"\x00")

    def test_unpack_null_terminator(self):
        """Тест распаковки до null-терминатора."""
        data = b"test\x00extra"
        assert unpack_string(data) == "test"

    def test_pack_unpack_empty(self):
        """Тест пустой строки."""
        assert unpack_string(pack_string("")) == ""


class TestFixedString:
    """Тесты STRING фиксированной длины."""

    def test_pack_unpack_imei(self):
        """Тест IMEI (15 символов)."""
        imei = "123456789012345"
        packed = pack_fixed_string(imei, 15)
        assert len(packed) == 15
        assert unpack_fixed_string(packed, 0, 15) == imei

    def test_pack_unpack_vin(self):
        """Тест VIN (17 символов)."""
        vin = "WVWZZZ3CZWE123456"
        packed = pack_fixed_string(vin, 17)
        assert len(packed) == 17
        assert unpack_fixed_string(packed, 0, 17) == vin

    def test_pack_pads_with_zeros(self):
        """Тест дополнения нулями."""
        data = pack_fixed_string("ABC", 10)
        assert len(data) == 10
        assert data == b"ABC\x00\x00\x00\x00\x00\x00\x00"

    def test_pack_too_long(self):
        """Тест слишком длинной строки."""
        with pytest.raises(InvalidStringLengthError):
            pack_fixed_string("1234567890123456", 15)

    def test_unpack_strips_zeros(self):
        """Тест обрезки нулевых байтов."""
        data = b"ABC\x00\x00\x00\x00\x00\x00\x00"
        assert unpack_fixed_string(data, 0, 10) == "ABC"


class TestBinary:
    """Тесты BINARY."""

    def test_pack_unpack_simple(self):
        """Тест простых данных."""
        data = b"\x01\x02\x03\x04"
        assert unpack_binary(pack_binary(data)) == data

    def test_pack_unpack_empty(self):
        """Тест пустых данных."""
        assert unpack_binary(pack_binary(b"")) == b""

    def test_unpack_with_length(self):
        """Тест распаковки с указанием длины."""
        data = b"\x01\x02\x03\x04\x05"
        result = unpack_binary(data, 0, 3)
        assert result == b"\x01\x02\x03"


class TestRoundTrip:
    """Интеграционные тесты round-trip."""

    def test_byte_roundtrip(self):
        """Тест round-trip для BYTE."""
        for val in [0, 1, 127, 128, 255]:
            assert unpack_byte(pack_byte(val)) == val

    def test_ushort_roundtrip(self):
        """Тест round-trip для USHORT."""
        for val in [0, 1, 255, 256, 65535]:
            assert unpack_ushort(pack_ushort(val)) == val

    def test_uint_roundtrip(self):
        """Тест round-trip для UINT."""
        for val in [0, 1, 65535, 65536, 4294967295]:
            assert unpack_uint(pack_uint(val)) == val
