"""Тесты для SMS PDU модуля."""

import pytest

from egts.sms_pdu import (
    SmsPdu,
    PhoneNumber,
    split_egts_packet_for_sms,
    combine_sms_parts_to_egts,
    AddressTON,
    AddressNPI,
)


class TestPhoneNumber:
    """Тесты для номера телефона."""

    def test_encode_international(self):
        """Кодирование международного номера."""
        pn = PhoneNumber(number="+79161234567")
        encoded = pn.encode()
        assert len(encoded) > 1
        # Первый байт — тип адреса (TON=INTERNATIONAL)
        assert (encoded[0] >> 4) & 0x07 == AddressTON.INTERNATIONAL

    def test_decode_international(self):
        """Раскодирование международного номера."""
        pn = PhoneNumber(number="+79161234567")
        encoded = pn.encode()
        decoded, consumed = PhoneNumber.decode(encoded, len(encoded))
        assert decoded.number == "+79161234567"
        assert decoded.ton == AddressTON.INTERNATIONAL

    def test_encode_national(self):
        """Кодирование национального номера."""
        pn = PhoneNumber(number="9161234567", ton=AddressTON.NATIONAL)
        encoded = pn.encode()
        assert (encoded[0] >> 4) & 0x07 == AddressTON.NATIONAL

    def test_roundtrip_odd_length(self):
        """Round-trip номера нечётной длины."""
        pn = PhoneNumber(number="+123456789")
        encoded = pn.encode()
        decoded, _ = PhoneNumber.decode(encoded, len(encoded))
        assert decoded.number == "+123456789"


class TestSmsPdu:
    """Тесты для SMS PDU."""

    def test_pack_basic(self):
        """Базовая упаковка SMS PDU."""
        pdu = SmsPdu(
            tp_mr=1,
            destination=PhoneNumber(number="+79161234567"),
            tp_ud=b'\x01\x02\x03\x04',
        )
        packed = pdu.pack()
        assert len(packed) > 0

    def test_roundtrip(self):
        """Round-trip SMS PDU."""
        original = SmsPdu(
            tp_mr=42,
            destination=PhoneNumber(number="+79161234567"),
            tp_pid=0x00,
            tp_dcs=0x04,
            tp_ud=b'\xDE\xAD\xBE\xEF',
        )
        packed = original.pack()
        unpacked = SmsPdu.unpack(packed)
        assert unpacked.tp_mr == original.tp_mr
        assert unpacked.tp_pid == original.tp_pid
        assert unpacked.tp_dcs == original.tp_dcs
        assert unpacked.tp_ud == original.tp_ud

    def test_pack_with_smSC(self):
        """Упаковка с указанием SMSC."""
        pdu = SmsPdu(
            smsc=PhoneNumber(number="+79037001000"),
            tp_mr=5,
            destination=PhoneNumber(number="+79161234567"),
            tp_ud=b'\xAA\xBB',
        )
        packed = pdu.pack()
        unpacked = SmsPdu.unpack(packed)
        assert unpacked.smsc is not None
        assert unpacked.smsc.number == "+79037001000"

    def test_pack_with_validity_period(self):
        """Упаковка с периодом действия."""
        pdu = SmsPdu(
            tp_mr=10,
            destination=PhoneNumber(number="+79161234567"),
            tp_vp=168,  # 1 неделя
            tp_ud=b'\x01',
        )
        packed = pdu.pack()
        unpacked = SmsPdu.unpack(packed)
        assert unpacked.tp_vp == 168

    def test_pack_egts_data(self):
        """Упаковка EGTS данных в SMS."""
        egts_data = bytes([
            0x01, 0x00, 0x00, 0x0B, 0x00, 0x10, 0x00, 0x01,
            0x00, 0x00, 0x32, 0x0A, 0x00
        ])
        pdu = SmsPdu(
            tp_mr=1,
            destination=PhoneNumber(number="+79161234567"),
            tp_ud=egts_data,
        )
        packed = pdu.pack()
        unpacked = SmsPdu.unpack(packed)
        assert unpacked.tp_ud == egts_data


class TestSplitCombine:
    """Тесты для разбиения/сборки EGTS пакетов."""

    def test_split_small_packet(self):
        """Разбиение маленького пакета (1 SMS)."""
        packet = bytes(range(50))
        parts = split_egts_packet_for_sms(packet)
        assert len(parts) == 1
        assert parts[0].tp_ud == packet

    def test_combine_single(self):
        """Сборка из одной части."""
        packet = bytes([0x01, 0x02, 0x03, 0x04, 0x05])
        parts = split_egts_packet_for_sms(packet)
        combined = combine_sms_parts_to_egts(parts)
        assert combined == packet

    def test_split_large_packet(self):
        """Разбиение большого пакета."""
        packet = bytes(range(256)) * 10  # 2560 байт
        parts = split_egts_packet_for_sms(packet, max_pdu_size=1360)
        assert len(parts) == 2
        assert parts[0].tp_mr == 0
        assert parts[1].tp_mr == 1

    def test_combine_multiple(self):
        """Сборка из нескольких частей."""
        packet = bytes(range(100)) * 20  # 2000 байт
        parts = split_egts_packet_for_sms(packet, max_pdu_size=500)
        combined = combine_sms_parts_to_egts(parts)
        assert combined == packet

    def test_roundtrip(self):
        """Round-trip разбиение/сборка."""
        original = bytes([
            0x01, 0x00, 0x00, 0x0B, 0x00,
            0x10, 0x00, 0x01, 0x00, 0x00,
            0x32, 0x1A, 0x00, 0x2A, 0x00,
        ])
        parts = split_egts_packet_for_sms(original)
        combined = combine_sms_parts_to_egts(parts)
        assert combined == original
