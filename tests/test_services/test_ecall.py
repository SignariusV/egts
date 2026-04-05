"""Тесты для сервиса экстренного вызова (EGTS_ECALL_SERVICE)."""

import pytest

from egts.constants import ServiceType, EcallSubrecordType
from egts.services.ecall import (
    AccelDataStructure,
    TrackDataStructure,
    AccelDataSubrecord,
    RawMsdDataSubrecord,
    TrackDataSubrecord,
    EcallService,
)
from egts.services.base import get_subrecord_class


class TestAccelDataStructure:
    """Тесты для структуры данных акселерометра."""

    def test_pack(self):
        """Упаковка структуры."""
        ads = AccelDataStructure(rtm=100, xaav=50, yaav=-30, zaav=98)
        packed = ads.pack()
        assert len(packed) == 8
        assert packed[0:2] == b'\x64\x00'  # RTM=100

    def test_roundtrip(self):
        """Round-trip."""
        original = AccelDataStructure(rtm=250, xaav=123, yaav=-456, zaav=789)
        packed = original.pack()
        unpacked = AccelDataStructure.unpack(packed)
        assert unpacked.rtm == original.rtm
        assert unpacked.xaav == original.xaav
        assert unpacked.yaav == original.yaav
        assert unpacked.zaav == original.zaav


class TestAccelDataSubrecord:
    """Тесты для EGTS_SR_ACCEL_DATA."""

    def test_pack_single(self):
        """Упаковка с одной точкой."""
        subrecord = AccelDataSubrecord(
            sa=1,
            atm=1000,
            ads=[AccelDataStructure(rtm=0, xaav=10, yaav=20, zaav=98)],
        )
        packed = subrecord.pack()
        assert len(packed) > 0
        assert packed[0] == EcallSubrecordType.EGTS_SR_ACCEL_DATA

    def test_roundtrip(self):
        """Round-trip."""
        original = AccelDataSubrecord(
            sa=2,
            atm=1617206400,
            ads=[
                AccelDataStructure(rtm=0, xaav=10, yaav=20, zaav=98),
                AccelDataStructure(rtm=100, xaav=15, yaav=25, zaav=100),
            ],
        )
        packed = original.pack()
        unpacked, _ = AccelDataSubrecord.unpack(packed)
        assert unpacked.sa == original.sa
        assert unpacked.atm == original.atm
        assert len(unpacked.ads) == len(original.ads)
        assert unpacked.ads[0].rtm == original.ads[0].rtm
        assert unpacked.ads[1].xaav == original.ads[1].xaav


class TestTrackDataStructure:
    """Тесты для структуры точки траектории."""

    def test_pack_with_all_fields(self):
        """Упаковка со всеми полями."""
        tds = TrackDataStructure(
            rtm=500,
            ln=55755826,
            lg=37617300,
            alt=150,
            sp=600,  # 60.0 км/ч
            az=4500,  # 45.00°
            val=0x0F,
        )
        # RTM(2) + LN(4) + LG(4) + Alt(2) + Sp(2) + Az(2) + Val(1) = 17
        packed = tds.pack(has_rtm=True, has_alt=True, has_sp=True, has_az=True)
        assert len(packed) == 17

    def test_pack_minimal(self):
        """Упаковка только обязательных полей (LN, LG, Val)."""
        tds = TrackDataStructure(
            ln=55755826,
            lg=37617300,
            val=0x01,
        )
        # LN(4) + LG(4) + Val(1) = 9
        packed = tds.pack()
        assert len(packed) == 9

    def test_roundtrip_full(self):
        """Round-trip со всеми полями."""
        original = TrackDataStructure(
            rtm=1000,
            ln=55755826,
            lg=37617300,
            alt=200,
            sp=800,
            az=9000,
            val=0x0F,
        )
        packed = original.pack(has_rtm=True, has_alt=True, has_sp=True, has_az=True)
        unpacked = TrackDataStructure.unpack(
            packed, has_rtm=True, has_alt=True, has_sp=True, has_az=True
        )
        assert unpacked.rtm == original.rtm
        assert unpacked.ln == original.ln
        assert unpacked.lg == original.lg
        assert unpacked.alt == original.alt
        assert unpacked.sp == original.sp
        assert unpacked.az == original.az
        assert unpacked.val == original.val


class TestTrackDataSubrecord:
    """Тесты для EGTS_SR_TRACK_DATA."""

    def test_pack_minimal(self):
        """Упаковка траектории с минимальными данными."""
        subrecord = TrackDataSubrecord(
            sa=2,
            atm=1617206400,
            tds=[
                TrackDataStructure(ln=55755826, lg=37617300, val=0x01),
                TrackDataStructure(ln=55755900, lg=37617400, val=0x01),
            ],
        )
        packed = subrecord.pack()
        assert len(packed) > 0
        assert packed[0] == EcallSubrecordType.EGTS_SR_TRACK_DATA

    def test_roundtrip_full(self):
        """Round-trip со всеми полями."""
        original = TrackDataSubrecord(
            sa=2,
            atm=1617206400,
            tds=[
                TrackDataStructure(
                    rtm=0, ln=55755826, lg=37617300,
                    alt=150, sp=600, az=4500, val=0x0F,
                ),
                TrackDataStructure(
                    rtm=1000, ln=55755900, lg=37617400,
                    alt=155, sp=650, az=4600, val=0x0F,
                ),
            ],
        )
        packed = original.pack()
        unpacked, _ = TrackDataSubrecord.unpack(packed)
        assert unpacked.sa == original.sa
        assert len(unpacked.tds) == 2
        assert unpacked.tds[0].ln == 55755826
        assert unpacked.tds[0].val == 0x0F
        assert unpacked.tds[1].sp == 650


class TestRawMsdDataSubrecord:
    """Тесты для EGTS_SR_RAW_MSD_DATA."""

    def test_pack(self):
        """Упаковка MSD."""
        subrecord = RawMsdDataSubrecord(
            fm=1,  # GOST 33464
            msd=b'\x01\x02\x03\x04\x05',
        )
        packed = subrecord.pack()
        assert len(packed) > 0
        assert packed[0:2] == b'\x28\x00'  # SRT=40
        assert packed[4] == 1  # FM

    def test_roundtrip(self):
        """Round-trip."""
        original = RawMsdDataSubrecord(
            fm=1,
            msd=b'\xDE\xAD\xBE\xEF',
        )
        packed = original.pack()
        unpacked, _ = RawMsdDataSubrecord.unpack(packed)
        assert unpacked.fm == original.fm
        assert unpacked.msd == original.msd


class TestEcallService:
    """Тесты для EcallService."""

    def test_service_type(self):
        """Проверка типа сервиса."""
        assert EcallService.SERVICE_TYPE == ServiceType.EGTS_ECALL_SERVICE

    def test_subrecord_registration(self):
        """Проверка регистрации подзаписей."""
        cls1 = get_subrecord_class(
            ServiceType.EGTS_ECALL_SERVICE,
            EcallSubrecordType.EGTS_SR_ACCEL_DATA,
        )
        assert cls1 == AccelDataSubrecord

        cls2 = get_subrecord_class(
            ServiceType.EGTS_ECALL_SERVICE,
            EcallSubrecordType.EGTS_SR_RAW_MSD_DATA,
        )
        assert cls2 == RawMsdDataSubrecord

        cls3 = get_subrecord_class(
            ServiceType.EGTS_ECALL_SERVICE,
            EcallSubrecordType.EGTS_SR_TRACK_DATA,
        )
        assert cls3 == TrackDataSubrecord
