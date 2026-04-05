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
        # XAAV=50 (SHORT, little-endian)
        # YAAV=-30 (SHORT, little-endian)
        # ZAAV=98 (SHORT, little-endian)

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
        # SA(1) + ATM(4) + ADS(8) = 13 байт + заголовок подзаписи
        assert packed[0] == EcallSubrecordType.EGTS_SR_ACCEL_DATA

    def test_roundtrip(self):
        """Round-trip."""
        original = AccelDataSubrecord(
            sa=2,
            atm=1617206400,  # 2021-01-01 00:00:00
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
            ln=55755826,  # 55.755826° (Moscow)
            lg=37617300,  # 37.617300°
            alt=150,
        )
        packed = tds.pack(has_rtm=True, has_alt=True)
        assert len(packed) == 12  # 2 + 4 + 4 + 2

    def test_pack_without_optional(self):
        """Упаковка без опциональных полей."""
        tds = TrackDataStructure(
            ln=55755826,
            lg=37617300,
        )
        packed = tds.pack(has_rtm=False, has_alt=False)
        assert len(packed) == 8  # только LN + LG

    def test_roundtrip_full(self):
        """Round-trip со всеми полями."""
        original = TrackDataStructure(
            rtm=1000,
            ln=55755826,
            lg=37617300,
            alt=200,
        )
        packed = original.pack(has_rtm=True, has_alt=True)
        unpacked = TrackDataStructure.unpack(packed, has_rtm=True, has_alt=True)
        assert unpacked.rtm == original.rtm
        assert unpacked.ln == original.ln
        assert unpacked.lg == original.lg
        assert unpacked.alt == original.alt


class TestTrackDataSubrecord:
    """Тесты для EGTS_SR_TRACK_DATA."""

    def test_pack(self):
        """Упаковка траектории."""
        subrecord = TrackDataSubrecord(
            sa=2,
            atm=1617206400,
            tds=[
                TrackDataStructure(rtm=0, ln=55755826, lg=37617300, alt=150),
                TrackDataStructure(rtm=1000, ln=55755900, lg=37617400, alt=155),
            ],
            has_rtm=True,
            has_alt=True,
        )
        packed = subrecord.pack()
        assert len(packed) > 0
        assert packed[0] == EcallSubrecordType.EGTS_SR_TRACK_DATA

    def test_roundtrip(self):
        """Round-trip."""
        original = TrackDataSubrecord(
            sa=3,
            atm=1617206400,
            tds=[
                TrackDataStructure(rtm=0, ln=55755826, lg=37617300),
                TrackDataStructure(rtm=500, ln=55755850, lg=37617350),
                TrackDataStructure(rtm=1000, ln=55755900, lg=37617400),
            ],
            has_rtm=True,
            has_alt=True,  # FIX: использовать 12-байтные TDS
        )
        packed = original.pack()
        unpacked, _ = TrackDataSubrecord.unpack(packed)
        assert unpacked.sa == original.sa
        assert len(unpacked.tds) == len(original.tds)
        assert unpacked.tds[0].ln == original.tds[0].ln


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
        # SRT(2) + SRL(2) + FM(1) + MSD(5) = 10
        assert packed[0:2] == b'\x28\x00'  # SRT=40 (EGTS_SR_RAW_MSD_DATA)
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
