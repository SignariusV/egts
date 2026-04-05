"""
Сервис экстренного реагирования (EGTS_ECALL_SERVICE).

ГОСТ 33465-2015, раздел 7, таблицы 40-45.

Подзаписи:
- EGTS_SR_ACCEL_DATA (код 20) — профиль ускорения
- EGTS_SR_RAW_MSD_DATA (код 40) — минимальный набор данных
- EGTS_SR_TRACK_DATA (код 62) — траектория движения
- EGTS_SR_RECORD_RESPONSE (код 0) — подтверждение
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional

from ..constants import ServiceType, EcallSubrecordType
from ..exceptions import NotEnoughDataError, InvalidValueError
from ..types import (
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
from .base import EgtsSubrecord, EgtsService, register_subrecord


@dataclass
class AccelDataStructure:
    """
    Структура данных показаний акселерометра (ADS).
    
    ГОСТ 33465-2015, таблица 42.
    """
    rtm: int = 0       # Relative Time (мс)
    xaav: int = 0      # X Axis Acceleration (0.1 м/с²)
    yaav: int = 0      # Y Axis Acceleration (0.1 м/с²)
    zaav: int = 0      # Z Axis Acceleration (0.1 м/с²)

    def pack(self) -> bytes:
        """Упаковать структуру."""
        result = b""
        result += pack_ushort(self.rtm)
        result += pack_short(self.xaav)
        result += pack_short(self.yaav)
        result += pack_short(self.zaav)
        return result

    @classmethod
    def unpack(cls, data: bytes) -> AccelDataStructure:
        """Распаковать структуру (8 байт)."""
        if len(data) < 8:
            raise ValueError(f"Not enough data for AccelDataStructure: {len(data)} < 8")
        
        return cls(
            rtm=unpack_ushort(data, 0),
            xaav=unpack_short(data, 2),
            yaav=unpack_short(data, 4),
            zaav=unpack_short(data, 6),
        )


@dataclass
class TrackDataStructure:
    """
    Структура данных точки траектории движения (TDS).

    ГОСТ 33465-2015, таблица 45.

    Attributes:
        rtm: Приращение ко времени (мс), опционально (SA>1).
        ln: Широта (INT, 10⁻⁷ градусов).
        lg: Долгота (INT, 10⁻⁷ градусов).
        alt: Высота над уровнем моря (м), опционально.
        sp: Скорость (0.1 км/ч), опционально.
        az: Азимут (градусы 0..360), опционально.
        val: Битовое поле валидности (обязательное):
            0x01 — координаты валидны,
            0x02 — высота валидна,
            0x04 — скорость валидна,
            0x08 — азимут валиден.
    """
    rtm: Optional[int] = None   # Relative Time (мс), опционально (SA>1)
    ln: int = 0                 # Latitude (INT, 10⁻⁷ градусов)
    lg: int = 0                 # Longitude (INT, 10⁻⁷ градусов)
    alt: Optional[int] = None   # Altitude (м), опционально
    sp: Optional[int] = None    # Speed (0.1 км/ч), опционально
    az: Optional[int] = None    # Azimuth (градусы), опционально
    val: int = 0                # Validity (BYTE, обязательное)

    def pack(self, has_rtm: bool = False, has_alt: bool = False,
             has_sp: bool = False, has_az: bool = False) -> bytes:
        """
        Упаковать структуру.

        Args:
            has_rtm: Включать ли RTM (2 байта).
            has_alt: Включать ли ALT (2 байта).
            has_sp: Включать ли SP (2 байта).
            has_az: Включать ли AZ (2 байта).
        """
        result = b""
        if has_rtm and self.rtm is not None:
            result += pack_ushort(self.rtm)
        result += pack_int(self.ln)
        result += pack_int(self.lg)
        if has_alt and self.alt is not None:
            result += pack_short(self.alt)
        if has_sp and self.sp is not None:
            result += pack_short(self.sp)
        if has_az and self.az is not None:
            result += pack_short(self.az)
        result += pack_byte(self.val)
        return result

    @classmethod
    def unpack(
        cls, data: bytes, has_rtm: bool = False, has_alt: bool = False,
        has_sp: bool = False, has_az: bool = False
    ) -> TrackDataStructure:
        """
        Распаковать структуру.

        Args:
            data: Байты данных.
            has_rtm: Есть ли RTM в данных.
            has_alt: Есть ли ALT в данных.
            has_sp: Есть ли SP в данных.
            has_az: Есть ли AZ в данных.
        """
        offset = 0
        rtm = None
        alt = None
        sp = None
        az = None

        if has_rtm:
            if len(data) < offset + 2:
                raise ValueError("Not enough data for RTM")
            rtm = unpack_ushort(data, offset)
            offset += 2

        if len(data) < offset + 8:
            raise ValueError("Not enough data for LN/LG")
        ln = unpack_int(data, offset)
        offset += 4
        lg = unpack_int(data, offset)
        offset += 4

        if has_alt:
            if len(data) < offset + 2:
                raise ValueError("Not enough data for ALT")
            alt = unpack_short(data, offset)
            offset += 2

        if has_sp:
            if len(data) < offset + 2:
                raise ValueError("Not enough data for SP")
            sp = unpack_short(data, offset)
            offset += 2

        if has_az:
            if len(data) < offset + 2:
                raise ValueError("Not enough data for AZ")
            az = unpack_short(data, offset)
            offset += 2

        # Val — обязательное
        if len(data) < offset + 1:
            raise ValueError("Not enough data for VAL")
        val = unpack_byte(data, offset)
        offset += 1

        return cls(rtm=rtm, ln=ln, lg=lg, alt=alt, sp=sp, az=az, val=val)


@register_subrecord(ServiceType.EGTS_ECALL_SERVICE, EcallSubrecordType.EGTS_SR_ACCEL_DATA)
@dataclass
class AccelDataSubrecord(EgtsSubrecord):
    """
    Подзапись EGTS_SR_ACCEL_DATA.
    
    Передача профиля ускорения УСВ.
    ГОСТ 33465-2015, таблица 41.
    """
    sa: int = 0  # Structures Amount
    atm: int = 0  # Absolute Time (секунды с 00:00:00 01.01.2010 UTC)
    ads: List[AccelDataStructure] = field(default_factory=list)

    def _pack_fields(self) -> bytes:
        # Валидация: SA >= 1 (хотя бы одна структура)
        if self.sa < 1:
            raise InvalidValueError("sa", self.sa, "SA должен быть >= 1")

        result = b""
        result += pack_byte(self.sa)
        result += pack_uint(self.atm)
        for ads_item in self.ads:
            result += ads_item.pack()
        return result

    def _unpack_fields(self, data: bytes, offset: int, srl: int) -> int:
        self.sa = unpack_byte(data, offset)
        offset += 1
        
        self.atm = unpack_uint(data, offset)
        offset += 4
        
        # Распаковываем SA структур по 8 байт
        self.ads = []
        for _ in range(self.sa):
            if len(data) < offset + 8:
                raise NotEnoughDataError(offset + 8, len(data))
            ads_item = AccelDataStructure.unpack(data[offset:])
            self.ads.append(ads_item)
            offset += 8
        
        return offset


@register_subrecord(ServiceType.EGTS_ECALL_SERVICE, EcallSubrecordType.EGTS_SR_RAW_MSD_DATA)
@dataclass
class RawMsdDataSubrecord(EgtsSubrecord):
    """
    Подзапись EGTS_SR_RAW_MSD_DATA.
    
    Передача МНД (Minimal Set of Data) на телематическую платформу.
    ГОСТ 33465-2015, таблица 43.
    """
    fm: int = 0  # Format (0=unknown, 1=GOST 33464)
    msd: bytes = b""  # Minimal Set of Data (0..116 байт)

    def _pack_fields(self) -> bytes:
        result = b""
        result += pack_byte(self.fm)
        result += self.msd
        return result

    def _unpack_fields(self, data: bytes, offset: int, srl: int) -> int:
        data_start = offset

        self.fm = unpack_byte(data, offset)
        offset += 1

        # MSD — ограничен SRL (1 байт FM уже прочитан)
        msd_end = data_start + srl
        msd_max_len = min(msd_end - offset, 116)
        self.msd = data[offset:offset + max(0, msd_max_len)]

        return msd_end


@register_subrecord(ServiceType.EGTS_ECALL_SERVICE, EcallSubrecordType.EGTS_SR_TRACK_DATA)
@dataclass
class TrackDataSubrecord(EgtsSubrecord):
    """
    Подзапись EGTS_SR_TRACK_DATA.

    Передача данных о траектории движения транспортного средства.
    ГОСТ 33465-2015, таблица 44.
    """
    sa: int = 0  # Structures Amount
    atm: int = 0  # Absolute Time (секунды с 00:00:00 01.01.2010 UTC)
    tds: List[TrackDataStructure] = field(default_factory=list)

    def _pack_fields(self) -> bytes:
        # Валидация: SA >= 1 (хотя бы одна структура TDS)
        if self.sa < 1:
            raise InvalidValueError("sa", self.sa, "SA должен быть >= 1")

        result = b""
        result += pack_byte(self.sa)
        result += pack_uint(self.atm)

        # Определяем наличие опциональных полей из первой структуры
        if self.tds:
            first = self.tds[0]
            has_rtm = first.rtm is not None
            has_alt = first.alt is not None
            has_sp = first.sp is not None
            has_az = first.az is not None
        else:
            has_rtm = has_alt = has_sp = has_az = False

        for tds_item in self.tds:
            result += tds_item.pack(
                has_rtm=has_rtm, has_alt=has_alt,
                has_sp=has_sp, has_az=has_az,
            )
        return result

    def _unpack_fields(self, data: bytes, offset: int, srl: int) -> int:
        data_start = offset

        self.sa = unpack_byte(data, offset)
        offset += 1

        self.atm = unpack_uint(data, offset)
        offset += 4

        # Определяем размер одной TDS из SRL
        # SRL = 5 (SA+ATM) + SA * tds_size
        remaining_srl = srl - (offset - data_start)
        if self.sa > 0:
            tds_size = remaining_srl // self.sa
        else:
            tds_size = 0

        # Определяем наличие полей по размеру TDS
        # Минимум: LN(4) + LG(4) + Val(1) = 9
        # + RTM(2) = 11
        # + Alt(2) = 13
        # + Sp(2) = 15
        # + Az(2) = 17
        has_rtm = False
        has_alt = False
        has_sp = False
        has_az = False

        if tds_size >= 17:
            has_rtm = True
            has_alt = True
            has_sp = True
            has_az = True
        elif tds_size >= 15:
            has_rtm = True
            has_alt = True
            has_sp = True
        elif tds_size >= 13:
            has_rtm = True
            has_alt = True
        elif tds_size >= 11:
            has_rtm = True
        # 9 = только LN, LG, Val

        # Распаковываем SA структур
        self.tds = []
        for _ in range(self.sa):
            if len(data) < offset + tds_size:
                raise NotEnoughDataError(offset + tds_size, len(data))
            tds_item = TrackDataStructure.unpack(
                data[offset:offset + tds_size],
                has_rtm=has_rtm,
                has_alt=has_alt,
                has_sp=has_sp,
                has_az=has_az,
            )
            self.tds.append(tds_item)
            offset += tds_size

        return offset


class EcallService(EgtsService):
    """Сервис экстренного вызова (EGTS_ECALL_SERVICE)."""
    SERVICE_TYPE = ServiceType.EGTS_ECALL_SERVICE
