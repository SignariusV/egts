"""Тесты для подписанных пакетов (EgtsSignedAppdataPacket)."""

import pytest

from egts.transport import EgtsSignedAppdataPacket, EgtsPacket
from egts.constants import PacketType
from egts.exceptions import UnsupportedPacketTypeError, NotEnoughDataError


class TestEgtsSignedAppdataPacket:
    """Тесты для пакета с цифровой подписью."""

    def test_pack_basic(self):
        """Базовая упаковка."""
        packet = EgtsSignedAppdataPacket(
            sign=b'\xDE\xAD\xBE\xEF',
            records=b'\x00\x01\x02\x03',
        )
        packed = packet.pack()
        
        # Проверяем что пакет создался
        assert len(packed) > 0
        
        # Распаковываем
        unpacked = EgtsSignedAppdataPacket.unpack(packed)
        assert unpacked.sign == packet.sign
        assert unpacked.records == packet.records

    def test_pack_empty_sign(self):
        """Упаковка с пустой подписью."""
        packet = EgtsSignedAppdataPacket(
            sign=b"",
            records=b'\x10\x20\x30',
        )
        packed = packet.pack()
        unpacked = EgtsSignedAppdataPacket.unpack(packed)
        assert unpacked.sign == b""
        assert unpacked.records == packet.records

    def test_pack_large_sign(self):
        """Упаковка с большой подписью (512 байт)."""
        sign = bytes(range(256)) * 2  # 512 байт
        packet = EgtsSignedAppdataPacket(
            sign=sign,
            records=b'\x01',
        )
        packed = packet.pack()
        unpacked = EgtsSignedAppdataPacket.unpack(packed)
        assert unpacked.sign == sign

    def test_roundtrip(self):
        """Round-trip упаковка/распаковка."""
        original = EgtsSignedAppdataPacket(
            sign=b'\xAA\xBB\xCC\xDD\xEE\xFF',
            records=b'\x01\x00\x0A\x00\x10\x00\x40\x04\x04\x33',
        )
        packed = original.pack()
        unpacked = EgtsSignedAppdataPacket.unpack(packed)
        assert unpacked.sign == original.sign
        assert unpacked.records == original.records

    def test_unpack_wrong_pt(self):
        """Ошибка при неверном типе пакета."""
        # Создаём пакет типа PT=1 (APPDATA)
        packet = EgtsPacket(
            pt=PacketType.EGTS_PT_APPDATA,
            sfrd=b'\x00\x04\xDE\xAD\xBE\xEF\x01\x02',
        )
        packed = packet.pack()
        
        with pytest.raises(UnsupportedPacketTypeError):
            EgtsSignedAppdataPacket.unpack(packed)

    def test_unpack_not_enough_data(self):
        """Ошибка при недостатке данных (нет SIGL)."""
        packet = EgtsSignedAppdataPacket(sign=b'\x01\x02')
        packed = packet.pack()
        
        # Обрезаем до 3 байт (меньше чем SIGL)
        with pytest.raises(NotEnoughDataError):
            EgtsSignedAppdataPacket.unpack(packed[:3])

    def test_sigl_included_in_packed(self):
        """SIGL правильно включён в упакованные данные."""
        sign = b'\x01\x02\x03\x04'
        packet = EgtsSignedAppdataPacket(
            sign=sign,
            records=b'\xAA\xBB',
        )
        packed = packet.pack()
        
        # Распаковываем EgtsPacket чтобы проверить SFRD
        egts_packet = EgtsPacket.unpack(packed)
        
        # SFRD = SIGL(2) + SIGD(4) + records(2) = 8 байт
        assert len(egts_packet.sfrd) == 8
        # Первые 2 байта = SIGL
        sigl = int.from_bytes(egts_packet.sfrd[0:2], 'little')
        assert sigl == 4
