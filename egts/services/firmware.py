"""
Сервис обновления прошивки (EGTS_FIRMWARE_SERVICE).

ГОСТ 33465-2015, раздел 6.7.4, таблицы 35-38.

Подзаписи:
- EGTS_SR_SERVICE_PART_DATA (код 33) — передача данных частями
- EGTS_SR_SERVICE_FULL_DATA (код 34) — передача данных целиком
- EGTS_SR_RECORD_RESPONSE (код 0) — подтверждение
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from ..constants import ServiceType, FirmwareSubrecordType, ObjectType, ModuleType
from ..exceptions import InvalidValueError
from ..types import (
    pack_byte,
    unpack_byte,
    pack_ushort,
    unpack_ushort,
    pack_string,
)
from .base import EgtsSubrecord, EgtsService, register_subrecord


@dataclass
class ObjectDataHeader:
    """
    Заголовок передаваемой сущности (ODH).
    
    ГОСТ 33465-2015, таблица 37.
    """
    oa: int = 0  # Object Attribute
    ot: ObjectType = ObjectType.OT_FIRMWARE  # Object Type
    mt: ModuleType = ModuleType.MT_USV  # Module Type
    cmi: int = 0  # Component or Module Identifier
    ver: int = 0  # Version (major.minor)
    wos: int = 0  # Whole Object Signature (CRC16)
    fn: Optional[str] = None  # File Name (optional)

    def pack(self) -> bytes:
        """Упаковать заголовок."""
        # Валидация: старший бит OT и MT зарезервирован (должен быть 0)
        if self.ot & 0x80:
            raise InvalidValueError("ot", self.ot, "старший бит OT зарезервирован (должен быть 0)")
        if self.mt & 0x80:
            raise InvalidValueError("mt", self.mt, "старший бит MT зарезервирован (должен быть 0)")

        result = b""
        result += pack_byte(self.oa)
        result += pack_byte(self.ot)
        result += pack_byte(self.mt)
        result += pack_byte(self.cmi)
        result += pack_ushort(self.ver)
        result += pack_ushort(self.wos)

        # File Name (опционально) — pack_string уже добавляет null-терминатор
        if self.fn:
            result += pack_string(self.fn)
        else:
            # Разделитель обязателен даже если FN отсутствует
            result += pack_byte(0x00)

        return result

    @classmethod
    def unpack(cls, data: bytes) -> ObjectDataHeader:
        """Распаковать заголовок."""
        offset = 0
        
        oa = unpack_byte(data, offset)
        offset += 1
        
        ot = ObjectType(unpack_byte(data, offset))
        offset += 1
        
        mt = ModuleType(unpack_byte(data, offset))
        offset += 1
        
        cmi = unpack_byte(data, offset)
        offset += 1
        
        ver = unpack_ushort(data, offset)
        offset += 2
        
        wos = unpack_ushort(data, offset)
        offset += 2
        
        # File Name (до разделителя 0x00)
        fn = None
        fn_end = data.find(b'\x00', offset)
        if fn_end > offset:
            fn = data[offset:fn_end].decode('cp1251')
            offset = fn_end
        
        # Пропускаем разделитель
        offset += 1
        
        return cls(
            oa=oa,
            ot=ot,
            mt=mt,
            cmi=cmi,
            ver=ver,
            wos=wos,
            fn=fn,
        )

    def size(self) -> int:
        """Размер заголовка в байтах."""
        size = 9  # OA + OT + MT + CMI + VER + WOS + Delimiter
        if self.fn:
            size += len(self.fn.encode('cp1251'))
        return size


@register_subrecord(ServiceType.EGTS_FIRMWARE_SERVICE, FirmwareSubrecordType.EGTS_SR_SERVICE_PART_DATA)
@dataclass
class ServicePartData(EgtsSubrecord):
    """
    Подзапись EGTS_SR_SERVICE_PART_DATA.
    
    Передача данных, разбиваемых на части.
    ГОСТ 33465-2015, таблица 36.
    """
    id: int = 0  # Identity
    pn: int = 0  # Part Number
    epq: int = 0  # Expected Parts Quantity
    odh: Optional[ObjectDataHeader] = None  # Object Data Header (только для первой части)
    od: bytes = b""  # Object Data

    def _pack_fields(self) -> bytes:
        # Валидация: PN <= EPQ
        if self.pn > self.epq:
            raise InvalidValueError(
                "pn", self.pn, f"PN ({self.pn}) не должен превышать EPQ ({self.epq})"
            )

        result = b""
        result += pack_ushort(self.id)
        result += pack_ushort(self.pn)
        result += pack_ushort(self.epq)
        
        # ODH передаётся только для первой части (PN=1)
        if self.pn == 1 and self.odh:
            result += self.odh.pack()
        
        result += self.od
        return result

    def _unpack_fields(self, data: bytes, offset: int, srl: int) -> int:
        data_start = offset

        self.id = unpack_ushort(data, offset)
        offset += 2

        self.pn = unpack_ushort(data, offset)
        offset += 2

        self.epq = unpack_ushort(data, offset)
        offset += 2

        # ODH только для первой части
        if self.pn == 1:
            try:
                self.odh = ObjectDataHeader.unpack(data[offset:])
                offset += self.odh.size()
            except (ValueError, IndexError):
                self.odh = None

        # Object Data — ограничен SRL
        od_end = data_start + srl
        self.od = data[offset:od_end]

        return od_end


@register_subrecord(ServiceType.EGTS_FIRMWARE_SERVICE, FirmwareSubrecordType.EGTS_SR_SERVICE_FULL_DATA)
@dataclass
class ServiceFullData(EgtsSubrecord):
    """
    Подзапись EGTS_SR_SERVICE_FULL_DATA.
    
    Передача данных целиком (без разбиения на части).
    ГОСТ 33465-2015, таблица 38.
    """
    odh: Optional[ObjectDataHeader] = None  # Object Data Header (обязательный)
    od: bytes = b""  # Object Data

    def _pack_fields(self) -> bytes:
        result = b""
        if self.odh:
            result += self.odh.pack()
        result += self.od
        return result

    def _unpack_fields(self, data: bytes, offset: int, srl: int) -> int:
        data_start = offset

        # ODH обязательный для этой подзаписи
        self.odh = ObjectDataHeader.unpack(data[offset:])
        offset += self.odh.size()

        # Object Data — ограничен SRL
        od_end = data_start + srl
        self.od = data[offset:od_end]

        return od_end


class FirmwareService(EgtsService):
    """Сервис обновления прошивки (EGTS_FIRMWARE_SERVICE)."""
    SERVICE_TYPE = ServiceType.EGTS_FIRMWARE_SERVICE
