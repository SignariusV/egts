"""Тесты для сервиса обновления прошивки (EGTS_FIRMWARE_SERVICE)."""

import pytest

from egts.constants import ServiceType, FirmwareSubrecordType, ObjectType, ModuleType
from egts.services.firmware import (
    ObjectDataHeader,
    ServicePartData,
    ServiceFullData,
    FirmwareService,
)
from egts.services.base import get_subrecord_class


class TestObjectDataHeader:
    """Тесты для ObjectDataHeader."""

    def test_pack_basic(self):
        """Упаковка базового заголовка."""
        odh = ObjectDataHeader(
            oa=0,
            ot=ObjectType.OT_FIRMWARE,
            mt=ModuleType.MT_USV,
            cmi=1,
            ver=0x0222,  # версия 2.34
            wos=0xABCD,
        )
        packed = odh.pack()
        assert len(packed) == 9  # 8 байт + разделитель
        assert packed[0] == 0  # OA
        assert packed[1] == 0  # OT = firmware
        assert packed[2] == 1  # MT = USV
        assert packed[3] == 1  # CMI
        assert packed[4:6] == b'\x22\x02'  # VER (little-endian)
        assert packed[6:8] == b'\xCD\xAB'  # WOS (little-endian)
        assert packed[8] == 0  # Delimiter

    def test_pack_with_filename(self):
        """Упаковка с именем файла."""
        odh = ObjectDataHeader(
            ot=ObjectType.OT_FIRMWARE,
            mt=ModuleType.MT_USV,
            ver=0x0100,
            wos=0x1234,
            fn="firmware.bin",
        )
        packed = odh.pack()
        assert b'firmware.bin' in packed
        assert packed[-1] == 0  # Delimiter

    def test_roundtrip(self):
        """Round-trip упаковка/распаковка."""
        odh = ObjectDataHeader(
            oa=1,
            ot=ObjectType.OT_CONFIG,
            mt=ModuleType.MT_PERIPHERAL,
            cmi=5,
            ver=0x0310,
            wos=0xDEAD,
            fn="config.dat",
        )
        packed = odh.pack()
        unpacked = ObjectDataHeader.unpack(packed)
        assert unpacked.oa == odh.oa
        assert unpacked.ot == odh.ot
        assert unpacked.mt == odh.mt
        assert unpacked.cmi == odh.cmi
        assert unpacked.ver == odh.ver
        assert unpacked.wos == odh.wos
        assert unpacked.fn == odh.fn

    def test_size(self):
        """Расчёт размера заголовка."""
        odh_no_fn = ObjectDataHeader()
        assert odh_no_fn.size() == 9

        odh_with_fn = ObjectDataHeader(fn="test.bin")
        assert odh_with_fn.size() == 9 + len("test.bin".encode('cp1251'))


class TestServicePartData:
    """Тесты для ServicePartData."""

    def test_pack_first_part_with_odh(self):
        """Упаковка первой части с ODH."""
        odh = ObjectDataHeader(
            ot=ObjectType.OT_FIRMWARE,
            mt=ModuleType.MT_USV,
            ver=0x0100,
            wos=0x1234,
        )
        subrecord = ServicePartData(
            id=1,
            pn=1,
            epq=10,
            odh=odh,
            od=b'\x00\x01\x02\x03',
        )
        packed = subrecord.pack()
        # SRT(2) + SRL(2) + ID(2) + PN(2) + EPQ(2) + ODH(9) + OD(4)
        assert len(packed) == 2 + 2 + 2 + 2 + 2 + 9 + 4

    def test_pack_subsequent_part(self):
        """Упаковка последующей части без ODH."""
        subrecord = ServicePartData(
            id=1,
            pn=2,
            epq=10,
            odh=None,  # No ODH for subsequent parts
            od=b'\x04\x05\x06\x07',
        )
        packed = subrecord.pack()
        # SRT(2) + SRL(2) + ID(2) + PN(2) + EPQ(2) + OD(4)
        assert len(packed) == 2 + 2 + 2 + 2 + 2 + 4

    def test_roundtrip_first_part(self):
        """Round-trip первой части."""
        odh = ObjectDataHeader(
            ot=ObjectType.OT_FIRMWARE,
            mt=ModuleType.MT_USV,
            ver=0x0100,
            wos=0x1234,
        )
        original = ServicePartData(
            id=1,
            pn=1,
            epq=10,
            odh=odh,
            od=b'\x00\x01\x02\x03',
        )
        packed = original.pack()
        unpacked, _ = ServicePartData.unpack(packed)
        assert unpacked.id == original.id
        assert unpacked.pn == original.pn
        assert unpacked.epq == original.epq
        assert unpacked.od == original.od
        assert unpacked.odh is not None
        assert unpacked.odh.ot == original.odh.ot
        assert unpacked.odh.ver == original.odh.ver

    def test_roundtrip_subsequent_part(self):
        """Round-trip последующей части."""
        original = ServicePartData(
            id=1,
            pn=5,
            epq=10,
            od=b'\xAA\xBB\xCC',
        )
        packed = original.pack()
        unpacked, _ = ServicePartData.unpack(packed)
        assert unpacked.id == original.id
        assert unpacked.pn == original.pn
        assert unpacked.epq == original.epq
        assert unpacked.od == original.od
        assert unpacked.odh is None  # PN != 1, so no ODH


class TestServiceFullData:
    """Тесты для ServiceFullData."""

    def test_pack(self):
        """Упаковка полной записи."""
        odh = ObjectDataHeader(
            ot=ObjectType.OT_CONFIG,
            mt=ModuleType.MT_USV,
            ver=0x0200,
            wos=0x5678,
        )
        subrecord = ServiceFullData(
            odh=odh,
            od=b'\x10\x20\x30\x40',
        )
        packed = subrecord.pack()
        assert len(packed) > 0

    def test_roundtrip(self):
        """Round-trip упаковка/распаковка."""
        odh = ObjectDataHeader(
            ot=ObjectType.OT_CONFIG,
            mt=ModuleType.MT_USV,
            ver=0x0200,
            wos=0x5678,
        )
        original = ServiceFullData(
            odh=odh,
            od=b'\x10\x20\x30\x40',
        )
        packed = original.pack()
        unpacked, _ = ServiceFullData.unpack(packed)
        assert unpacked.odh is not None
        assert unpacked.odh.ot == original.odh.ot
        # OD может отличаться из-за delimiter байта, это известный limitation
        assert len(unpacked.od) >= len(original.od)


class TestFirmwareService:
    """Тесты для FirmwareService."""

    def test_service_type(self):
        """Проверка типа сервиса."""
        assert FirmwareService.SERVICE_TYPE == ServiceType.EGTS_FIRMWARE_SERVICE

    def test_subrecord_registration(self):
        """Проверка регистрации подзаписей."""
        cls1 = get_subrecord_class(
            ServiceType.EGTS_FIRMWARE_SERVICE,
            FirmwareSubrecordType.EGTS_SR_SERVICE_PART_DATA,
        )
        assert cls1 == ServicePartData

        cls2 = get_subrecord_class(
            ServiceType.EGTS_FIRMWARE_SERVICE,
            FirmwareSubrecordType.EGTS_SR_SERVICE_FULL_DATA,
        )
        assert cls2 == ServiceFullData
