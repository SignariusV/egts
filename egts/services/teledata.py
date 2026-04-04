"""
Сервис телематических данных протокола EGTS (ГОСТ 33465-2015).

Модуль содержит подзаписи сервиса телематических данных:
- AccelPoint / AccelDataSubrecord (тип 20) — профиль ускорения
- TrackPoint / TrackDataSubrecord (тип 62) — траектория движения
- RawMsdDataSubrecord (тип 40) — сырые данные MSD eCall

А также класс TeledataService для создания и разбора записей.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List

from egts.constants import ServiceType, EcallSubrecordType
from egts.types import (
    pack_byte,
    unpack_byte,
    pack_ushort,
    unpack_ushort,
    pack_uint,
    unpack_uint,
    pack_int,
    unpack_int,
    pack_short,
    unpack_short,
)
from egts.services.base import EgtsSubrecord, EgtsService, register_subrecord


# =============================================================================
# Подзаписи профиля ускорения
# =============================================================================


@dataclass
class AccelPoint:
    """
    Точка профиля ускорения.

    Attributes:
        rtm: Время (секунды с 01.01.2010).
        x: Ускорение X (м/с² × 100).
        y: Ускорение Y (м/с² × 100).
        z: Ускорение Z (м/с² × 100).
    """

    rtm: int = 0
    x: int = 0
    y: int = 0
    z: int = 0

    def pack(self) -> bytes:
        """Упаковать точку профиля ускорения."""
        data = pack_uint(self.rtm)
        data += pack_short(self.x)
        data += pack_short(self.y)
        data += pack_short(self.z)
        return data

    @classmethod
    def unpack(cls, data: bytes, offset: int = 0) -> tuple[AccelPoint, int]:
        """Распаковать точку профиля ускорения."""
        rtm = unpack_uint(data, offset)
        offset += 4
        x = unpack_short(data, offset)
        offset += 2
        y = unpack_short(data, offset)
        offset += 2
        z = unpack_short(data, offset)
        offset += 2
        return cls(rtm=rtm, x=x, y=y, z=z), offset


@dataclass
@register_subrecord(ServiceType.EGTS_TELEDATA_SERVICE, EcallSubrecordType.EGTS_SR_ACCEL_DATA)
class AccelDataSubrecord(EgtsSubrecord):
    """
    Подзапись профиля ускорения (Таблица 40, тип 20).

    Attributes:
        points: Список точек профиля ускорения.
    """

    points: List[AccelPoint] = None

    def __post_init__(self):
        if self.points is None:
            self.points = []

    def _pack_fields(self) -> bytes:
        data = pack_byte(len(self.points))
        for point in self.points:
            data += point.pack()
        return data

    def _unpack_fields(self, data: bytes, offset: int, length: int) -> int:
        points_count = unpack_byte(data, offset)
        offset += 1
        self.points = []
        for _ in range(points_count):
            point, offset = AccelPoint.unpack(data, offset)
            self.points.append(point)
        return offset


# =============================================================================
# Подзаписи траектории движения
# =============================================================================


@dataclass
class TrackPoint:
    """
    Точка траектории движения.

    Attributes:
        lat: Широта (×10⁷).
        lon: Долгота (×10⁷).
        alt: Высота (м).
        speed: Скорость (км/ч × 10).
        azimuth: Азимут (° × 100).
        rtm: Время (секунды с 01.01.2010).
    """

    lat: int = 0
    lon: int = 0
    alt: int = 0
    speed: int = 0
    azimuth: int = 0
    rtm: int = 0

    def pack(self) -> bytes:
        """Упаковать точку траектории."""
        data = pack_int(self.lat)
        data += pack_int(self.lon)
        data += pack_short(self.alt)
        data += pack_ushort(self.speed)
        data += pack_ushort(self.azimuth)
        data += pack_uint(self.rtm)
        return data

    @classmethod
    def unpack(cls, data: bytes, offset: int = 0) -> tuple[TrackPoint, int]:
        """Распаковать точку траектории."""
        lat = unpack_int(data, offset)
        offset += 4
        lon = unpack_int(data, offset)
        offset += 4
        alt = unpack_short(data, offset)
        offset += 2
        speed = unpack_ushort(data, offset)
        offset += 2
        azimuth = unpack_ushort(data, offset)
        offset += 2
        rtm = unpack_uint(data, offset)
        offset += 4
        return cls(lat=lat, lon=lon, alt=alt, speed=speed, azimuth=azimuth, rtm=rtm), offset


@dataclass
@register_subrecord(ServiceType.EGTS_TELEDATA_SERVICE, EcallSubrecordType.EGTS_SR_TRACK_DATA)
class TrackDataSubrecord(EgtsSubrecord):
    """
    Подзапись траектории движения (Таблица 40, тип 62).

    Attributes:
        points: Список точек траектории.
    """

    points: List[TrackPoint] = None

    def __post_init__(self):
        if self.points is None:
            self.points = []

    def _pack_fields(self) -> bytes:
        data = pack_byte(len(self.points))
        for point in self.points:
            data += point.pack()
        return data

    def _unpack_fields(self, data: bytes, offset: int, length: int) -> int:
        points_count = unpack_byte(data, offset)
        offset += 1
        self.points = []
        for _ in range(points_count):
            point, offset = TrackPoint.unpack(data, offset)
            self.points.append(point)
        return offset


# =============================================================================
# Подзаписи сырых данных MSD
# =============================================================================


@dataclass
@register_subrecord(ServiceType.EGTS_TELEDATA_SERVICE, EcallSubrecordType.EGTS_SR_RAW_MSD_DATA)
class RawMsdDataSubrecord(EgtsSubrecord):
    """
    Подзапись сырых данных MSD eCall (Таблица 40, тип 40).

    Attributes:
        msd: Сырые данные MSD.
    """

    msd: bytes = b""

    def _pack_fields(self) -> bytes:
        return self.msd

    def _unpack_fields(self, data: bytes, offset: int, length: int) -> int:
        self.msd = data[offset:offset + length]
        return offset + length


# =============================================================================
# Сервис телематических данных
# =============================================================================


class TeledataService(EgtsService):
    """
    Сервис телематических данных (EGTS_TELEDATA_SERVICE).

    ГОСТ 33465-2015.
    """

    @property
    def SERVICE_TYPE(self) -> ServiceType:
        return ServiceType.EGTS_TELEDATA_SERVICE
