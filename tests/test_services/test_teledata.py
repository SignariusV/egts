"""Тесты для сервиса телематических данных."""

import pytest

from egts.services.teledata import TeledataService
from egts.services.ecall import (
    AccelDataStructure,
    AccelDataSubrecord,
    TrackDataStructure,
    TrackDataSubrecord,
    RawMsdDataSubrecord,
)
from egts.constants import ServiceType


class TestAccelDataSubrecordEcall:
    """Тесты AccelDataSubrecord (из ecall)."""

    def test_pack_unpack_single_point(self):
        """Тест с одной точкой."""
        sr = AccelDataSubrecord(
            sa=1,
            atm=1609459200,
            ads=[AccelDataStructure(rtm=100, xaav=100, yaav=-50, zaav=980)],
        )
        packed = sr.pack()
        unpacked, _ = AccelDataSubrecord.unpack(packed)
        assert len(unpacked.ads) == 1
        assert unpacked.ads[0].xaav == 100
        assert unpacked.ads[0].yaav == -50

    def test_pack_unpack_multiple_points(self):
        """Тест с несколькими точками."""
        sr = AccelDataSubrecord(
            sa=3,
            atm=1609459200,
            ads=[
                AccelDataStructure(rtm=100, xaav=100, yaav=0, zaav=980),
                AccelDataStructure(rtm=200, xaav=150, yaav=-10, zaav=985),
                AccelDataStructure(rtm=300, xaav=200, yaav=-20, zaav=990),
            ],
        )
        packed = sr.pack()
        unpacked, _ = AccelDataSubrecord.unpack(packed)
        assert len(unpacked.ads) == 3
        assert unpacked.ads[1].rtm == 200
        assert unpacked.ads[2].yaav == -20


class TestTrackDataSubrecordEcall:
    """Тесты TrackDataSubrecord (из ecall)."""

    def test_pack_unpack_single_point_minimal(self):
        """Тест с одной точкой (минимальная структура: LN, LG, Val)."""
        sr = TrackDataSubrecord(
            sa=1,
            atm=1609459200,
            tds=[TrackDataStructure(ln=55751244, lg=37618423, val=0x01)],
        )
        packed = sr.pack()
        unpacked, _ = TrackDataSubrecord.unpack(packed)
        assert len(unpacked.tds) == 1
        assert unpacked.tds[0].ln == 55751244
        assert unpacked.tds[0].lg == 37618423
        assert unpacked.tds[0].val == 0x01

    def test_pack_unpack_with_all_fields(self):
        """Тест со всеми полями."""
        sr = TrackDataSubrecord(
            sa=2,
            atm=1609459200,
            tds=[
                TrackDataStructure(
                    rtm=0, ln=55751244, lg=37618423,
                    alt=150, sp=600, az=4500, val=0x0F,
                ),
                TrackDataStructure(
                    rtm=1000, ln=55751300, lg=37618500,
                    alt=155, sp=650, az=4600, val=0x0F,
                ),
            ],
        )
        packed = sr.pack()
        unpacked, _ = TrackDataSubrecord.unpack(packed)
        assert len(unpacked.tds) == 2
        assert unpacked.tds[0].ln == 55751244
        assert unpacked.tds[1].lg == 37618500
        assert unpacked.tds[0].val == 0x0F


class TestRawMsdDataSubrecordEcall:
    """Тесты RawMsdDataSubrecord (из ecall)."""

    def test_pack_unpack(self):
        """Тест round-trip."""
        sr = RawMsdDataSubrecord(msd=b"\x01\x02\x03\x04\x05\x06\x07\x08")
        packed = sr.pack()
        unpacked, _ = RawMsdDataSubrecord.unpack(packed)
        assert unpacked.msd == b"\x01\x02\x03\x04\x05\x06\x07\x08"


class TestTeledataService:
    """Тесты TeledataService."""

    def test_service_type(self):
        """Тест типа сервиса."""
        service = TeledataService()
        assert service.SERVICE_TYPE == ServiceType.EGTS_TELEDATA_SERVICE
