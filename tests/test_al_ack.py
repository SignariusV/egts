"""Тесты для AL-ACK модуля."""

import pytest

from egts.al_ack import AlAckMessage, AlAckResult


class TestAlAckMessage:
    """Тесты для AL-ACK."""

    def test_pack_positive(self):
        """Упаковка Positive ACK."""
        msg = AlAckMessage(result=AlAckResult.POSITIVE_ACK)
        packed = msg.pack()
        assert len(packed) == 1
        assert (packed[0] & 0x02) == 0  # Бит 2 = 0

    def test_pack_cleardown(self):
        """Упаковка Cleardown."""
        msg = AlAckMessage(result=AlAckResult.CLEARDOWN)
        packed = msg.pack()
        assert len(packed) == 1
        assert (packed[0] & 0x02) != 0  # Бит 2 = 1

    def test_unpack_positive(self):
        """Распаковка Positive ACK."""
        msg = AlAckMessage(result=AlAckResult.POSITIVE_ACK, version=0)
        packed = msg.pack()
        unpacked = AlAckMessage.unpack(packed)
        assert unpacked.result == AlAckResult.POSITIVE_ACK
        assert unpacked.version == 0

    def test_unpack_cleardown(self):
        """Распаковка Cleardown."""
        msg = AlAckMessage(result=AlAckResult.CLEARDOWN, version=0)
        packed = msg.pack()
        unpacked = AlAckMessage.unpack(packed)
        assert unpacked.result == AlAckResult.CLEARDOWN

    def test_roundtrip(self):
        """Round-trup Positive ACK."""
        original = AlAckMessage(result=AlAckResult.POSITIVE_ACK, version=0)
        packed = original.pack()
        unpacked = AlAckMessage.unpack(packed)
        assert unpacked.result == original.result
        assert unpacked.version == original.version

    def test_roundtrip_cleardown(self):
        """Round-trip Cleardown."""
        original = AlAckMessage(result=AlAckResult.CLEARDOWN, version=0)
        packed = original.pack()
        unpacked = AlAckMessage.unpack(packed)
        assert unpacked.result == original.result

    def test_not_enough_data(self):
        """Ошибка при недостатке данных."""
        with pytest.raises(ValueError):
            AlAckMessage.unpack(b"")

    def test_reserved_bits_zero(self):
        """Зарезервированные биты = 0."""
        msg = AlAckMessage(result=AlAckResult.POSITIVE_ACK)
        packed = msg.pack()
        # Биты 3-4 должны быть 0
        assert (packed[0] & 0x0C) == 0
