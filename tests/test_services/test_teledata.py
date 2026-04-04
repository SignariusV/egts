"""Тесты для сервиса телематических данных."""

import pytest

from egts.services.teledata import (
    TeledataService,
    AccelPoint,
    AccelDataSubrecord,
    TrackPoint,
    TrackDataSubrecord,
    RawMsdDataSubrecord,
)
from egts.constants import ServiceType


class TestAccelPoint:
    """Тесты AccelPoint."""

    def test_pack_unpack(self):
        """Тест round-trip."""
        point = AccelPoint(rtm=1609459200, x=100, y=-50, z=980)
        packed = point.pack()
        unpacked, _ = AccelPoint.unpack(packed)
        assert unpacked.rtm == 1609459200
        assert unpacked.x == 100
        assert unpacked.y == -50
        assert unpacked.z == 980


class TestAccelDataSubrecord:
    """Тесты AccelDataSubrecord."""

    def test_pack_unpack_single_point(self):
        """Тест с одной точкой."""
        sr = AccelDataSubrecord(points=[
            AccelPoint(rtm=1609459200, x=100, y=-50, z=980),
        ])
        packed = sr.pack()
        unpacked, _ = AccelDataSubrecord.unpack(packed)
        assert len(unpacked.points) == 1
        assert unpacked.points[0].rtm == 1609459200
        assert unpacked.points[0].x == 100

    def test_pack_unpack_multiple_points(self):
        """Тест с несколькими точками."""
        sr = AccelDataSubrecord(points=[
            AccelPoint(rtm=1609459200, x=100, y=0, z=980),
            AccelPoint(rtm=1609459201, x=150, y=-10, z=985),
            AccelPoint(rtm=1609459202, x=200, y=-20, z=990),
        ])
        packed = sr.pack()
        unpacked, _ = AccelDataSubrecord.unpack(packed)
        assert len(unpacked.points) == 3
        assert unpacked.points[1].rtm == 1609459201
        assert unpacked.points[2].y == -20


class TestTrackPoint:
    """Тесты TrackPoint."""

    def test_pack_unpack(self):
        """Тест round-trip."""
        point = TrackPoint(
            lat=55751244,  # Москва
            lon=37618423,
            alt=150,
            speed=600,  # 60.0 км/ч
            azimuth=4500,  # 45.00°
            rtm=1609459200,
        )
        packed = point.pack()
        unpacked, _ = TrackPoint.unpack(packed)
        assert unpacked.lat == 55751244
        assert unpacked.lon == 37618423
        assert unpacked.alt == 150
        assert unpacked.speed == 600
        assert unpacked.azimuth == 4500
        assert unpacked.rtm == 1609459200


class TestTrackDataSubrecord:
    """Тесты TrackDataSubrecord."""

    def test_pack_unpack_single_point(self):
        """Тест с одной точкой."""
        sr = TrackDataSubrecord(points=[
            TrackPoint(lat=55751244, lon=37618423, alt=150, speed=600, azimuth=4500, rtm=1609459200),
        ])
        packed = sr.pack()
        unpacked, _ = TrackDataSubrecord.unpack(packed)
        assert len(unpacked.points) == 1
        assert unpacked.points[0].lat == 55751244

    def test_pack_unpack_multiple_points(self):
        """Тест с несколькими точками."""
        sr = TrackDataSubrecord(points=[
            TrackPoint(lat=55751244, lon=37618423, alt=150, speed=600, azimuth=4500, rtm=1609459200),
            TrackPoint(lat=55751300, lon=37618500, alt=155, speed=650, azimuth=4600, rtm=1609459210),
        ])
        packed = sr.pack()
        unpacked, _ = TrackDataSubrecord.unpack(packed)
        assert len(unpacked.points) == 2
        assert unpacked.points[0].lon == 37618423
        assert unpacked.points[1].lon == 37618500


class TestRawMsdDataSubrecord:
    """Тесты RawMsdDataSubrecord."""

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

    def test_create_record(self):
        """Тест создания записи."""
        service = TeledataService()
        sr = AccelDataSubrecord(points=[
            AccelPoint(rtm=1609459200, x=100, y=0, z=980),
        ])
        record = service.create_record([sr], rn=1)
        assert record.sst == ServiceType.EGTS_TELEDATA_SERVICE
        assert record.rst == ServiceType.EGTS_TELEDATA_SERVICE

    def test_parse_record(self):
        """Тест разбора записи."""
        service = TeledataService()
        sr = AccelDataSubrecord(points=[
            AccelPoint(rtm=1609459200, x=100, y=-50, z=980),
        ])
        record = service.create_record([sr], rn=1)
        parsed = service.parse_record(record)
        assert len(parsed) == 1
        assert isinstance(parsed[0], AccelDataSubrecord)
        assert len(parsed[0].points) == 1
