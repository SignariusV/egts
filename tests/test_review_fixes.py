"""
Тесты на исправленные Critical-проблемы из code review.
"""

import pytest

from egts.services.firmware import ServicePartData, ServiceFullData, ObjectDataHeader
from egts.services.ecall import AccelDataSubrecord, RawMsdDataSubrecord, TrackDataSubrecord
from egts.exceptions import NotEnoughDataError, InvalidValueError
from egts.sms_pdu import PhoneNumber


class TestFirmwareReturnOffset:
    """Тесты на корректный return offset (Critical #1)."""

    def test_service_part_data_returns_correct_offset(self):
        """ServicePartData._unpack_fields возвращает абсолютное смещение."""
        # PN > 1 — ODH не парсится, только ID/PN/EPQ + OD
        data = (
            b"\x01\x00"  # ID=1
            b"\x02\x00"  # PN=2 (не первая часть, без ODH)
            b"\x03\x00"  # EPQ=3
            b"\x0A\x0B\x0C\x0D\x0E\x0F"  # Object Data (6 байт)
        )
        # SRL = ID(2) + PN(2) + EPQ(2) + OD(6) = 12
        srl = 12

        subrecord = ServicePartData()
        new_offset = subrecord._unpack_fields(data, 0, srl)

        assert new_offset == srl  # 12
        assert subrecord.od == b"\x0A\x0B\x0C\x0D\x0E\x0F"

    def test_service_full_data_returns_correct_offset(self):
        """ServiceFullData._unpack_fields возвращает абсолютное смещение."""
        odh = ObjectDataHeader(
            oa=1, ot=1, mt=1, cmi=0, ver=0x0100, wos=0xABCD, fn=None
        )
        odh_packed = odh.pack()  # 9 байт (без FN)

        od_data = b"\xDE\xAD\xBE\xEF"
        data = odh_packed + od_data

        subrecord = ServiceFullData()
        new_offset = subrecord._unpack_fields(data, 0, len(data))

        assert new_offset == len(data)
        assert subrecord.od == od_data


class TestBoundedDataRead:
    """Тесты на bounded data[offset:] по SRL (Critical #2)."""

    def test_service_part_data_bounded_od(self):
        """ServicePartData OD ограничен SRL, не читает дальше."""
        od_data = b"\xAA\xBB\xCC"
        trailing = b"\xFF\xFF\xFF"  # «следующая подзапись»

        # Данные подзаписи (без SRT+SRL — они уже прочитаны базовым классом)
        data = (
            b"\x01\x00"  # ID=1
            b"\x02\x00"  # PN=2 (без ODH)
            b"\x01\x00"  # EPQ=1
            + od_data
            + trailing
        )
        # SRL = ID(2) + PN(2) + EPQ(2) + OD(3) = 9 (НЕ включает trailing)
        srl = 9

        subrecord = ServicePartData()
        # offset=0 — начало данных подзаписи
        subrecord._unpack_fields(data, 0, srl)

        assert subrecord.od == od_data
        assert subrecord.od != trailing

    def test_raw_msd_bounded_by_srl(self):
        """RawMsdDataSubrecord MSD ограничен SRL."""
        msd = b"\x01\x02\x03\x04\x05"
        trailing = b"\xFF\xFF"

        data = b"\x01" + msd + trailing  # FM=1 + MSD + trailing
        srl = 1 + len(msd)  # 6

        subrecord = RawMsdDataSubrecord()
        subrecord._unpack_fields(data, 0, srl)

        assert subrecord.msd == msd


class TestAccelDataNotEnoughDataError:
    """Тесты на NotEnoughDataError вместо silent break (Suggestion #5)."""

    def test_accel_data_raises_on_truncation(self):
        """AccelDataSubrecord бросает NotEnoughDataError при обрезанных данных."""
        # SA=2, но данных только на 1 структуру (8 байт вместо 16)
        data = (
            b"\x02"  # SA=2
            b"\x00\x00\x00\x00"  # ATM=0
            b"\x01\x00\x02\x00\x03\x00\x04\x00"  # 1 структура (8 байт)
            # второй структуры нет!
        )

        subrecord = AccelDataSubrecord()
        with pytest.raises(NotEnoughDataError):
            subrecord._unpack_fields(data, 0, len(data))


class TestPhoneNumberValidation:
    """Тесты на валидацию PhoneNumber (Suggestion #4)."""

    def test_invalid_phone_raises(self):
        """PhoneNumber.encode бросает InvalidValueError для невалидных символов."""
        pn = PhoneNumber(number="xyz")  # 'x', 'y', 'z' — не hex
        with pytest.raises(InvalidValueError):
            pn.encode()

    def test_valid_phone_still_works(self):
        """Валидный номер по-прежнему работает."""
        pn = PhoneNumber(number="+79001234567")
        encoded = pn.encode()
        assert len(encoded) > 1  # TON/NPI + digits
