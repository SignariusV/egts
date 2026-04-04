"""Тесты для модуля record."""

import pytest

from egts.record import EgtsRecord
from egts.constants import RecordFlags
from egts.exceptions import (
    InvalidRecordLengthError,
    RecordFlagsMismatchError,
    NotEnoughDataError,
)


class TestEgtsRecord:
    """Тесты EgtsRecord."""

    def test_create_minimal_record(self):
        """Тест создания минимальной записи."""
        record = EgtsRecord(
            rn=1,
            rfl=RecordFlags(0),
            sst=1,
            rst=2,
            rd=b"\x01\x02\x03",
        )
        assert record.rn == 1
        assert record.sst == 1
        assert record.rst == 2
        assert record.rd == b"\x01\x02\x03"
        assert record.oid is None
        assert record.evid is None
        assert record.tm is None

    def test_pack_unpack_minimal(self):
        """Тест round-trip минимальной записи."""
        original = EgtsRecord(
            rn=1,
            rfl=RecordFlags(0),
            sst=1,
            rst=2,
            rd=b"\x01\x02\x03",
        )
        packed = original.pack()
        unpacked, _ = EgtsRecord.unpack(packed)

        assert unpacked.rn == original.rn
        assert unpacked.rfl == original.rfl
        assert unpacked.sst == original.sst
        assert unpacked.rst == original.rst
        assert unpacked.rd == original.rd

    def test_pack_unpack_with_oid(self):
        """Тест round-trip записи с OID."""
        original = EgtsRecord(
            rn=2,
            rfl=RecordFlags.SODR,
            sst=1,
            rst=2,
            oid=12345,
            rd=b"\x04\x05",
        )
        packed = original.pack()
        unpacked, _ = EgtsRecord.unpack(packed)

        assert unpacked.oid == 12345
        assert RecordFlags.SODR in unpacked.rfl

    def test_pack_unpack_with_evid(self):
        """Тест round-trip записи с EVID."""
        original = EgtsRecord(
            rn=3,
            rfl=RecordFlags.EVF,
            sst=1,
            rst=2,
            evid=99999,
            rd=b"\x06",
        )
        packed = original.pack()
        unpacked, _ = EgtsRecord.unpack(packed)

        assert unpacked.evid == 99999
        assert RecordFlags.EVF in unpacked.rfl

    def test_pack_unpack_with_tm(self):
        """Тест round-trip записи с TM."""
        original = EgtsRecord(
            rn=4,
            rfl=RecordFlags.PPT,
            sst=1,
            rst=2,
            tm=1609459200,  # 2021-01-01 00:00:00
            rd=b"\x07\x08",
        )
        packed = original.pack()
        unpacked, _ = EgtsRecord.unpack(packed)

        assert unpacked.tm == 1609459200
        assert RecordFlags.PPT in unpacked.rfl

    def test_pack_unpack_with_all_optional_fields(self):
        """Тест round-trip записи со всеми опциональными полями."""
        original = EgtsRecord(
            rn=5,
            rfl=RecordFlags.SODR | RecordFlags.EVF | RecordFlags.PPT,
            sst=1,
            rst=2,
            oid=111,
            evid=222,
            tm=333,
            rd=b"\x09\x0A\x0B",
        )
        packed = original.pack()
        unpacked, _ = EgtsRecord.unpack(packed)

        assert unpacked.oid == 111
        assert unpacked.evid == 222
        assert unpacked.tm == 333
        assert RecordFlags.SODR in unpacked.rfl
        assert RecordFlags.EVF in unpacked.rfl
        assert RecordFlags.PPT in unpacked.rfl

    def test_record_length_calculated_correctly(self):
        """Тест корректного расчёта длины записи."""
        record = EgtsRecord(
            rn=1,
            rfl=RecordFlags(0),
            sst=1,
            rst=2,
            rd=b"\x01\x02",
        )
        packed = record.pack()
        # Первые 2 байта — RL
        rl = (packed[0] | (packed[1] << 8))
        assert rl == len(packed)

    def test_record_length_with_oid(self):
        """Тест длины записи с OID."""
        record = EgtsRecord(
            rn=1,
            rfl=RecordFlags.SODR,
            sst=1,
            rst=2,
            oid=12345,
            rd=b"\x01",
        )
        packed = record.pack()
        rl = (packed[0] | (packed[1] << 8))
        # RL + RN + RFL + OID + SST + RST + RD = 2 + 2 + 1 + 4 + 1 + 1 + 1 = 12
        assert rl == 12

    def test_unpack_not_enough_data(self):
        """Тест распаковки с недостаточным количеством данных."""
        with pytest.raises(NotEnoughDataError):
            EgtsRecord.unpack(b"\x01")

    def test_unpack_invalid_record_length(self):
        """Тест распаковки с неверной длиной записи."""
        # RL = 3 (меньше минимального 7)
        data = b"\x03\x00" + b"\x00" * 5
        with pytest.raises(InvalidRecordLengthError):
            EgtsRecord.unpack(data)

    def test_pack_flags_mismatch_oid(self):
        """Тест несоответствия флагов: SODR установлен, но OID=None."""
        record = EgtsRecord(
            rn=1,
            rfl=RecordFlags.SODR,
            sst=1,
            rst=2,
            oid=None,
            rd=b"\x01",
        )
        with pytest.raises(RecordFlagsMismatchError):
            record.pack()

    def test_pack_flags_mismatch_evid(self):
        """Тест несоответствия флагов: EVF установлен, но EVID=None."""
        record = EgtsRecord(
            rn=1,
            rfl=RecordFlags.EVF,
            sst=1,
            rst=2,
            evid=None,
            rd=b"\x01",
        )
        with pytest.raises(RecordFlagsMismatchError):
            record.pack()

    def test_pack_flags_mismatch_tm(self):
        """Тест несоответствия флагов: PPT установлен, но TM=None."""
        record = EgtsRecord(
            rn=1,
            rfl=RecordFlags.PPT,
            sst=1,
            rst=2,
            tm=None,
            rd=b"\x01",
        )
        with pytest.raises(RecordFlagsMismatchError):
            record.pack()

    def test_length_property(self):
        """Тест свойства length."""
        record = EgtsRecord(
            rn=1,
            rfl=RecordFlags.SODR | RecordFlags.EVF,
            sst=1,
            rst=2,
            oid=100,
            evid=200,
            rd=b"\x01\x02\x03",
        )
        # RL(2) + RN(2) + RFL(1) + OID(4) + EVID(4) + SST(1) + RST(1) + RD(3) = 18
        assert record.length == 18

    def test_multiple_records_in_sequence(self):
        """Тест нескольких записей подряд."""
        records = [
            EgtsRecord(rn=1, rfl=RecordFlags(0), sst=1, rst=2, rd=b"\x01"),
            EgtsRecord(rn=2, rfl=RecordFlags(0), sst=1, rst=2, rd=b"\x02"),
            EgtsRecord(rn=3, rfl=RecordFlags(0), sst=1, rst=2, rd=b"\x03"),
        ]
        
        # Упаковываем все записи
        packed = b"".join(r.pack() for r in records)
        
        # Распаковываем
        offset = 0
        for i, original in enumerate(records):
            unpacked, offset = EgtsRecord.unpack(packed, offset)
            assert unpacked.rn == original.rn
            assert unpacked.rd == original.rd


class TestRecordFlags:
    """Тесты флагов записи."""

    def test_ssodr_flag(self):
        """Тест флага SSODR."""
        record = EgtsRecord(
            rn=1,
            rfl=RecordFlags.SSODR,
            sst=1,
            rst=2,
            rd=b"\x01",
        )
        assert RecordFlags.SSODR in record.rfl

    def test_combined_flags(self):
        """Тест комбинации флагов."""
        rfl = RecordFlags.SSODR | RecordFlags.SODR | RecordFlags.EVF
        record = EgtsRecord(
            rn=1,
            rfl=rfl,
            sst=1,
            rst=2,
            oid=100,
            evid=200,
            rd=b"\x01",
        )
        assert RecordFlags.SSODR in record.rfl
        assert RecordFlags.SODR in record.rfl
        assert RecordFlags.EVF in record.rfl

    def test_eobf_flag(self):
        """Тест флага EOBF."""
        record = EgtsRecord(
            rn=1,
            rfl=RecordFlags.EOBF,
            sst=1,
            rst=2,
            rd=b"\x01",
        )
        assert RecordFlags.EOBF in record.rfl


class TestRecordEdgeCases:
    """Тесты граничных случаев для записей."""

    def test_empty_rd(self):
        """Тест записи с пустыми RD."""
        record = EgtsRecord(
            rn=1,
            rfl=RecordFlags(0),
            sst=1,
            rst=2,
            rd=b"",
        )
        packed = record.pack()
        unpacked, _ = EgtsRecord.unpack(packed)
        assert unpacked.rd == b""

    def test_large_oid(self):
        """Тест большого OID."""
        record = EgtsRecord(
            rn=1,
            rfl=RecordFlags.SODR,
            sst=1,
            rst=2,
            oid=4294967295,
            rd=b"\x01",
        )
        packed = record.pack()
        unpacked, _ = EgtsRecord.unpack(packed)
        assert unpacked.oid == 4294967295

    def test_binary_rd(self):
        """Тест бинарных данных в RD."""
        rd = bytes(range(256))
        record = EgtsRecord(
            rn=1,
            rfl=RecordFlags(0),
            sst=1,
            rst=2,
            rd=rd,
        )
        packed = record.pack()
        unpacked, _ = EgtsRecord.unpack(packed)
        assert unpacked.rd == rd
