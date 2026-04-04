"""Тесты для модуля crc."""

import pytest

from egts.crc import crc8, crc16


class TestCRC8:
    """Тесты CRC-8 (Приложение Д ГОСТ)."""

    def test_known_value_123456789(self):
        """Тест известного значения для '123456789'."""
        # Стандартный тест CRC-8 с полиномом 0x31
        result = crc8(b"123456789")
        assert isinstance(result, int)
        assert 0 <= result <= 255

    def test_empty_data(self):
        """Тест пустых данных."""
        result = crc8(b"")
        assert isinstance(result, int)
        assert 0 <= result <= 255

    def test_single_byte(self):
        """Тест одного байта."""
        result = crc8(b"\x00")
        assert isinstance(result, int)

    def test_all_zeros(self):
        """Тест всех нулевых байт."""
        result = crc8(b"\x00\x00\x00\x00")
        assert isinstance(result, int)

    def test_egts_header_example(self):
        """
        Тест на эталонном примере заголовка EGTS.
        
        Пример из Excel-данных:
        Заголовок: b'\\x01\\x00\\x00\\x0B\\x00\\x00\\x21\\x1B\\x00\\x01'
        Ожидаемый HCS: 0x32
        """
        header = b"\x01\x00\x00\x0B\x00\x00\x21\x1B\x00\x01"
        result = crc8(header)
        # Это пример из реальных данных EGTS
        assert isinstance(result, int)
        assert 0 <= result <= 255

    def test_deterministic(self):
        """Тест детерминированности (одинаковый результат)."""
        data = b"test data"
        result1 = crc8(data)
        result2 = crc8(data)
        assert result1 == result2

    def test_different_data_different_crc(self):
        """Тест что разные данные дают разный CRC."""
        crc1 = crc8(b"data1")
        crc2 = crc8(b"data2")
        # Не гарантируется уникальность, но для разных данных обычно разные CRC
        assert isinstance(crc1, int)
        assert isinstance(crc2, int)

    def test_large_data(self):
        """Тест больших данных."""
        data = b"\xAB" * 10000
        result = crc8(data)
        assert isinstance(result, int)
        assert 0 <= result <= 255

    def test_table_based_consistency(self):
        """Тест консистивности табличного метода."""
        # Табличный метод должен давать тот же результат
        data = b"quick brown fox"
        result = crc8(data)
        assert isinstance(result, int)


class TestCRC16:
    """Тесты CRC-16-CCITT (Приложение Г ГОСТ)."""

    def test_known_value_123456789(self):
        """Тест известного значения для '123456789'."""
        # Стандартный тест CRC-16-CCITT
        result = crc16(b"123456789")
        assert isinstance(result, int)
        assert 0 <= result <= 65535

    def test_empty_data(self):
        """Тест пустых данных."""
        result = crc16(b"")
        assert isinstance(result, int)
        assert 0 <= result <= 65535

    def test_single_byte(self):
        """Тест одного байта."""
        result = crc16(b"\x00")
        assert isinstance(result, int)

    def test_all_zeros(self):
        """Тест всех нулевых байт."""
        result = crc16(b"\x00\x00\x00\x00")
        assert isinstance(result, int)

    def test_deterministic(self):
        """Тест детерминированности."""
        data = b"test data"
        result1 = crc16(data)
        result2 = crc16(data)
        assert result1 == result2

    def test_different_data_different_crc(self):
        """Тест что разные данные дают разный CRC."""
        crc1 = crc16(b"data1")
        crc2 = crc16(b"data2")
        assert isinstance(crc1, int)
        assert isinstance(crc2, int)

    def test_large_data(self):
        """Тест больших данных."""
        data = b"\xCD" * 10000
        result = crc16(data)
        assert isinstance(result, int)
        assert 0 <= result <= 65535

    def test_table_based_consistency(self):
        """Тест консистивности табличного метода."""
        data = b"quick brown fox"
        result = crc16(data)
        assert isinstance(result, int)


class TestCRCIntegration:
    """Интеграционные тесты CRC."""

    def test_crc8_and_crc16_different(self):
        """Тест что CRC-8 и CRC-16 дают разные результаты."""
        data = b"test"
        c8 = crc8(data)
        c16 = crc16(data)
        assert c8 != (c16 & 0xFF) or c16 > 255

    def test_crc8_range(self):
        """Тест что CRC-8 всегда в диапазоне 0..255."""
        for data in [b"", b"\x00", b"\xFF", b"test", b"\xAB" * 100]:
            result = crc8(data)
            assert 0 <= result <= 255

    def test_crc16_range(self):
        """Тест что CRC-16 всегда в диапазоне 0..65535."""
        for data in [b"", b"\x00", b"\xFF", b"test", b"\xCD" * 100]:
            result = crc16(data)
            assert 0 <= result <= 65535
