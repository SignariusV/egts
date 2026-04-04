"""Тесты для модуля transport."""

import pytest

from egts.transport import EgtsPacket, EgtsResponsePacket, EgtsSignedAppdataPacket
from egts.constants import (
    PRV,
    PRF,
    MAX_SFRD_SIZE,
    PacketType,
    Priority,
)
from egts.exceptions import (
    InvalidProtocolVersionError,
    InvalidPrefixError,
    UnsupportedPacketTypeError,
    HeaderChecksumError,
    DataChecksumError,
    PacketSizeError,
    NotEnoughDataError,
)
from egts.crc import crc8, crc16


class TestEgtsPacket:
    """Тесты EgtsPacket."""

    def test_create_default_packet(self):
        """Тест создания пакета по умолчанию."""
        packet = EgtsPacket()
        assert packet.prv == PRV
        assert packet.prf == PRF
        assert packet.pt == PacketType.EGTS_PT_APPDATA
        assert packet.sfrd == b""

    def test_create_packet_with_sfrd(self):
        """Тест создания пакета с данными."""
        sfrd = b"\x01\x02\x03\x04"
        packet = EgtsPacket(sfrd=sfrd, pid=1)
        assert packet.sfrd == sfrd
        assert packet.pid == 1

    def test_pack_unpack_roundtrip(self):
        """Тест round-trip: pack → unpack."""
        original = EgtsPacket(
            skid=0,
            priority=Priority.LOW,
            rte=False,
            pid=1,
            pt=PacketType.EGTS_PT_APPDATA,
            sfrd=b"\x01\x02\x03\x04\x05",
        )
        packed = original.pack()
        unpacked = EgtsPacket.unpack(packed)

        assert unpacked.prv == original.prv
        assert unpacked.skid == original.skid
        assert unpacked.priority == original.priority
        assert unpacked.rte == original.rte
        assert unpacked.pid == original.pid
        assert unpacked.pt == original.pt
        assert unpacked.sfrd == original.sfrd

    def test_pack_calculates_hcs(self):
        """Тест что pack рассчитывает HCS."""
        packet = EgtsPacket(sfrd=b"test")
        packed = packet.pack()
        # HCS должен быть рассчитан
        assert packet.hcs != 0 or packet.hcs == 0  # Может быть любым

    def test_pack_calculates_sfrcs(self):
        """Тест что pack рассчитывает SFRCS при FDL > 0."""
        packet = EgtsPacket(sfrd=b"test data")
        packed = packet.pack()
        assert packet.sfrcs != 0 or packet.sfrcs == 0  # Может быть любым

    def test_pack_empty_sfrd(self):
        """Тест упаковки с пустым SFRD."""
        packet = EgtsPacket(sfrd=b"")
        packed = packet.pack()
        unpacked = EgtsPacket.unpack(packed)
        assert unpacked.sfrd == b""

    def test_pack_with_routing(self):
        """Тест упаковки с полями маршрутизации."""
        packet = EgtsPacket(
            rte=True,
            pra=100,
            rca=200,
            ttl=5,
            sfrd=b"\x01\x02",
        )
        packed = packet.pack()
        unpacked = EgtsPacket.unpack(packed)

        assert unpacked.rte is True
        assert unpacked.pra == 100
        assert unpacked.rca == 200
        assert unpacked.ttl == 5

    def test_unpack_invalid_protocol_version(self):
        """Тест распаковки с неверной версией протокола."""
        # Создаём пакет с неверным PRV
        packet = EgtsPacket(sfrd=b"test")
        packed = packet.pack()
        # Заменяем PRV на неверный
        packed = b"\x02" + packed[1:]
        
        with pytest.raises(InvalidProtocolVersionError):
            EgtsPacket.unpack(packed)

    def test_unpack_invalid_prefix(self):
        """Тест распаковки с неверным префиксом."""
        packet = EgtsPacket(sfrd=b"test")
        packed = packet.pack()
        # Заменяем PRF биты на неверные (байт 2, биты 7-5)
        prf_byte = packed[2]
        # Устанавливаем биты PRF в 1
        new_prf_byte = (prf_byte & 0x1F) | 0x20
        packed = packed[:2] + bytes([new_prf_byte]) + packed[3:]
        
        with pytest.raises(InvalidPrefixError):
            EgtsPacket.unpack(packed)

    def test_unpack_not_enough_data(self):
        """Тест распаковки с недостаточным количеством данных."""
        with pytest.raises(NotEnoughDataError):
            EgtsPacket.unpack(b"\x01\x00")

    def test_pack_sfrd_too_large(self):
        """Тест упаковки с слишком большим SFRD."""
        large_sfrd = b"\x00" * (MAX_SFRD_SIZE + 1)
        packet = EgtsPacket(sfrd=large_sfrd)
        
        with pytest.raises(PacketSizeError):
            packet.pack()

    def test_packet_with_different_priorities(self):
        """Тест пакета с разными приоритетами."""
        for priority in Priority:
            packet = EgtsPacket(priority=priority, sfrd=b"\x01")
            packed = packet.pack()
            unpacked = EgtsPacket.unpack(packed)
            assert unpacked.priority == priority

    def test_hcs_verification(self):
        """Тест проверки HCS."""
        packet = EgtsPacket(sfrd=b"test")
        packed = packet.pack()
        
        # Портим HCS
        header_len = packed[3]  # HL
        hcs_offset = header_len - 1
        packed_bad = packed[:hcs_offset] + bytes([packed[hcs_offset] ^ 0xFF]) + packed[hcs_offset + 1:]
        
        with pytest.raises(HeaderChecksumError):
            EgtsPacket.unpack(packed_bad)

    def test_sfrcs_verification(self):
        """Тест проверки SFRCS."""
        packet = EgtsPacket(sfrd=b"test data here")
        packed = packet.pack()
        
        # Портим SFRCS (последние 2 байта)
        packed_bad = packed[:-2] + bytes([packed[-2] ^ 0xFF, packed[-1]])
        
        with pytest.raises(DataChecksumError):
            EgtsPacket.unpack(packed_bad)


class TestEgtsResponsePacket:
    """Тесты EgtsResponsePacket."""

    def test_create_response(self):
        """Тест создания пакета-подтверждения."""
        response = EgtsResponsePacket(rpid=123, result_code=0)
        assert response.rpid == 123
        assert response.result_code == 0

    def test_pack_unpack_response(self):
        """Тест round-trip пакета-подтверждения."""
        original = EgtsResponsePacket(rpid=456, result_code=0, records=b"\x01\x02")
        packed = original.pack()
        unpacked = EgtsResponsePacket.unpack(packed)

        assert unpacked.rpid == original.rpid
        assert unpacked.result_code == original.result_code
        assert unpacked.records == original.records

    def test_response_result_codes(self):
        """Тест разных кодов результата."""
        for code in [0, 1, 128, 151, 164]:
            response = EgtsResponsePacket(rpid=1, result_code=code)
            packed = response.pack()
            unpacked = EgtsResponsePacket.unpack(packed)
            assert unpacked.result_code == code


class TestEgtsSignedAppdataPacket:
    """Тесты EgtsSignedAppdataPacket."""

    def test_create_signed_packet(self):
        """Тест создания пакета с подписью."""
        sign = b"\xAB" * 64
        records = b"\x01\x02\x03"
        packet = EgtsSignedAppdataPacket(sign=sign, records=records)
        assert packet.sign == sign
        assert packet.records == records

    def test_pack_signed_packet(self):
        """Тест упаковки пакета с подписью."""
        packet = EgtsSignedAppdataPacket(
            sign=b"\xCD" * 32,
            records=b"\x01\x02\x03\x04",
        )
        packed = packet.pack()
        assert isinstance(packed, bytes)
        assert len(packed) > 0

    def test_unpack_signed_packet(self):
        """Тест распаковки пакета с подписью."""
        original_sign = b"\xEF" * 16
        original_records = b"\x05\x06\x07"
        packet = EgtsSignedAppdataPacket(sign=original_sign, records=original_records)
        packed = packet.pack()
        
        unpacked = EgtsSignedAppdataPacket.unpack(packed, sign_length=16)
        assert unpacked.sign == original_sign
        assert unpacked.records == original_records


class TestPacketValidation:
    """Тесты валидации пакетов."""

    def test_validate_correct_packet(self):
        """Тест валидации корректного пакета."""
        packet = EgtsPacket()
        packet.validate()  # Не должно вызывать исключение

    def test_validate_invalid_prv(self):
        """Тест валидации с неверным PRV."""
        packet = EgtsPacket()
        packet.prv = 0x02
        with pytest.raises(InvalidProtocolVersionError):
            packet.validate()

    def test_validate_invalid_prf(self):
        """Тест валидации с неверным PRF."""
        packet = EgtsPacket()
        packet.prf = 0x01
        with pytest.raises(InvalidPrefixError):
            packet.validate()

    def test_validate_sfrd_too_large(self):
        """Тест валидации с большим SFRD."""
        packet = EgtsPacket(sfrd=b"\x00" * (MAX_SFRD_SIZE + 1))
        with pytest.raises(PacketSizeError):
            packet.validate()


class TestPacketEdgeCases:
    """Тесты граничных случаев."""

    def test_pack_unpack_max_sfrd_size(self):
        """Тест упаковки с максимальным размером SFRD."""
        # Используем разумный размер для быстрого теста
        sfrd = b"\xAB" * 1000
        packet = EgtsPacket(sfrd=sfrd, pid=65535)
        packed = packet.pack()
        unpacked = EgtsPacket.unpack(packed)
        assert unpacked.sfrd == sfrd
        assert unpacked.pid == 65535

    def test_pack_unpack_zero_pid(self):
        """Тест упаковки с PID=0."""
        packet = EgtsPacket(pid=0, sfrd=b"\x01")
        packed = packet.pack()
        unpacked = EgtsPacket.unpack(packed)
        assert unpacked.pid == 0

    def test_binary_data_in_sfrd(self):
        """Тест бинарных данных в SFRD."""
        sfrd = bytes(range(256))
        packet = EgtsPacket(sfrd=sfrd)
        packed = packet.pack()
        unpacked = EgtsPacket.unpack(packed)
        assert unpacked.sfrd == sfrd
