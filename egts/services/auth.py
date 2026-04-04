"""
Сервис авторизации протокола EGTS (ГОСТ 33465-2015).

Модуль содержит подзаписи сервиса авторизации (таблицы 17-25 ГОСТ):
- RecordResponse (тип 0)
- TermIdentity (тип 1)
- ModuleData (тип 2)
- VehicleData (тип 3)
- AuthParams (тип 4)
- AuthInfo (тип 5)
- ServiceInfo (тип 6)
- ResultCodeSubrecord (тип 7)

А также класс AuthService для создания и разбора записей авторизации.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from egts.constants import ServiceType, AuthSubrecordType, ServiceState
from egts.types import (
    pack_byte,
    unpack_byte,
    pack_ushort,
    unpack_ushort,
    pack_uint,
    unpack_uint,
    pack_fixed_string,
    unpack_fixed_string,
)
from egts.services.base import EgtsSubrecord, EgtsService, register_subrecord


# =============================================================================
# Подзаписи сервиса авторизации
# =============================================================================


@dataclass
@register_subrecord(ServiceType.EGTS_AUTH_SERVICE, AuthSubrecordType.EGTS_SR_RECORD_RESPONSE)
class RecordResponse(EgtsSubrecord):
    """
    Подзапись ответа на запись (Таблица 18 ГОСТ).

    Attributes:
        crn: Номер записи, на которую дается ответ.
        rst: Тип сервиса-получателя.
    """

    crn: int = 0
    rst: int = 0

    def _pack_fields(self) -> bytes:
        data = pack_ushort(self.crn)
        data += pack_byte(self.rst)
        return data

    def _unpack_fields(self, data: bytes, offset: int, length: int) -> int:
        self.crn = unpack_ushort(data, offset)
        offset += 2
        self.rst = unpack_byte(data, offset)
        offset += 1
        return offset


@dataclass
@register_subrecord(ServiceType.EGTS_AUTH_SERVICE, AuthSubrecordType.EGTS_SR_TERM_IDENTITY)
class TermIdentity(EgtsSubrecord):
    """
    Подзапись идентификации терминала (Таблица 19 ГОСТ).

    Attributes:
        tid: Идентификатор терминала.
        flags: Флаги наличия полей.
        hdid: ID домашнего диспетчера (опц.).
        imei: IMEI терминала (опц., 15 символов).
        imsi: IMSI SIM-карты (опц., 16 символов).
        lngc: Код языка (опц.).
        nid: ID сети (опц.).
        bs: Размер буфера (опц.).
        msisdn: Номер телефона (опц.).
    """

    tid: int = 0
    flags: int = 0
    hdid: Optional[int] = None
    imei: Optional[str] = None
    imsi: Optional[str] = None
    lngc: Optional[int] = None
    nid: Optional[int] = None
    bs: Optional[int] = None
    msisdn: Optional[str] = None

    # Битовые флаги
    FLAG_MSISDN = 0x01
    FLAG_BS = 0x02
    FLAG_NID = 0x04
    FLAG_SSRA = 0x08
    FLAG_LNGC = 0x10
    FLAG_IMSI = 0x20
    FLAG_IMEI = 0x40
    FLAG_HDID = 0x80

    def _pack_fields(self) -> bytes:
        data = pack_uint(self.tid)
        data += pack_byte(self.flags)

        if self.flags & self.FLAG_HDID:
            data += pack_uint(self.hdid if self.hdid is not None else 0)
        if self.flags & self.FLAG_IMEI:
            data += pack_fixed_string(self.imei or "", 15)
        if self.flags & self.FLAG_IMSI:
            data += pack_fixed_string(self.imsi or "", 16)
        if self.flags & self.FLAG_LNGC:
            data += pack_byte(self.lngc if self.lngc is not None else 0)
        if self.flags & self.FLAG_NID:
            data += pack_uint(self.nid if self.nid is not None else 0)
        if self.flags & self.FLAG_BS:
            data += pack_ushort(self.bs if self.bs is not None else 0)
        if self.flags & self.FLAG_MSISDN:
            msisdn_bytes = (self.msisdn or "").encode("cp1251")
            data += pack_byte(len(msisdn_bytes))
            data += msisdn_bytes

        return data

    def _unpack_fields(self, data: bytes, offset: int, length: int) -> int:
        self.tid = unpack_uint(data, offset)
        offset += 4
        self.flags = unpack_byte(data, offset)
        offset += 1

        if self.flags & self.FLAG_HDID:
            self.hdid = unpack_uint(data, offset)
            offset += 4
        if self.flags & self.FLAG_IMEI:
            self.imei = unpack_fixed_string(data, offset, 15)
            offset += 15
        if self.flags & self.FLAG_IMSI:
            self.imsi = unpack_fixed_string(data, offset, 16)
            offset += 16
        if self.flags & self.FLAG_LNGC:
            self.lngc = unpack_byte(data, offset)
            offset += 1
        if self.flags & self.FLAG_NID:
            self.nid = unpack_uint(data, offset)
            offset += 4
        if self.flags & self.FLAG_BS:
            self.bs = unpack_ushort(data, offset)
            offset += 2
        if self.flags & self.FLAG_MSISDN:
            msisdn_len = unpack_byte(data, offset)
            offset += 1
            self.msisdn = data[offset:offset + msisdn_len].decode("cp1251")
            offset += msisdn_len

        return offset


@dataclass
@register_subrecord(ServiceType.EGTS_AUTH_SERVICE, AuthSubrecordType.EGTS_SR_MODULE_DATA)
class ModuleData(EgtsSubrecord):
    """
    Подзапись данных о модуле (Таблица 21 ГОСТ).

    Attributes:
        mt: Тип модуля.
        vid: ID вендора.
        fwv: Версия прошивки.
        swv: Версия ПО.
        md: Дата производства.
        st: Состояние модуля.
        srn: Серийный номер.
        dscr: Описание.
    """

    mt: int = 0
    vid: int = 0
    fwv: int = 0
    swv: int = 0
    md: int = 0
    st: int = 0
    srn: int = 0
    dscr: str = ""

    def _pack_fields(self) -> bytes:
        data = pack_byte(self.mt)
        data += pack_uint(self.vid)
        data += pack_uint(self.fwv)
        data += pack_uint(self.swv)
        data += pack_uint(self.md)
        data += pack_byte(self.st)
        data += pack_uint(self.srn)
        dscr_bytes = self.dscr.encode("cp1251") if self.dscr else b""
        data += pack_byte(len(dscr_bytes))
        data += dscr_bytes
        return data

    def _unpack_fields(self, data: bytes, offset: int, length: int) -> int:
        self.mt = unpack_byte(data, offset)
        offset += 1
        self.vid = unpack_uint(data, offset)
        offset += 4
        self.fwv = unpack_uint(data, offset)
        offset += 4
        self.swv = unpack_uint(data, offset)
        offset += 4
        self.md = unpack_uint(data, offset)
        offset += 4
        self.st = unpack_byte(data, offset)
        offset += 1
        self.srn = unpack_uint(data, offset)
        offset += 4
        dscr_len = unpack_byte(data, offset)
        offset += 1
        self.dscr = data[offset:offset + dscr_len].decode("cp1251")
        offset += dscr_len
        return offset


@dataclass
@register_subrecord(ServiceType.EGTS_AUTH_SERVICE, AuthSubrecordType.EGTS_SR_VEHICLE_DATA)
class VehicleData(EgtsSubrecord):
    """
    Подзапись данных о транспортном средстве (Таблица 22 ГОСТ).

    Attributes:
        vin: VIN транспортного средства (17 символов).
        vht: Тип транспортного средства (BYTE).
    """

    vin: str = ""
    vht: int = 0

    def _pack_fields(self) -> bytes:
        data = pack_fixed_string(self.vin, 17)
        data += pack_byte(self.vht)
        return data

    def _unpack_fields(self, data: bytes, offset: int, length: int) -> int:
        self.vin = unpack_fixed_string(data, offset, 17)
        offset += 17
        self.vht = unpack_byte(data, offset)
        offset += 1
        return offset


@dataclass
@register_subrecord(ServiceType.EGTS_AUTH_SERVICE, AuthSubrecordType.EGTS_SR_AUTH_PARAMS)
class AuthParams(EgtsSubrecord):
    """
    Подзапись параметров авторизации (Таблица 23 ГОСТ).

    Attributes:
        acl: Число попыток авторизации.
        ac: Код авторизации.
    """

    acl: int = 0
    ac: int = 0

    def _pack_fields(self) -> bytes:
        data = pack_byte(self.acl)
        data += pack_uint(self.ac)
        return data

    def _unpack_fields(self, data: bytes, offset: int, length: int) -> int:
        self.acl = unpack_byte(data, offset)
        offset += 1
        self.ac = unpack_uint(data, offset)
        offset += 4
        return offset


@dataclass
@register_subrecord(ServiceType.EGTS_AUTH_SERVICE, AuthSubrecordType.EGTS_SR_AUTH_INFO)
class AuthInfo(EgtsSubrecord):
    """
    Подзапись информации об авторизации (Таблица 24 ГОСТ).

    Attributes:
        ai: Информация об авторизации (произвольные данные).
    """

    ai: bytes = b""

    def _pack_fields(self) -> bytes:
        return self.ai

    def _unpack_fields(self, data: bytes, offset: int, length: int) -> int:
        self.ai = data[offset:offset + length]
        return offset + length


@dataclass
@register_subrecord(ServiceType.EGTS_AUTH_SERVICE, AuthSubrecordType.EGTS_SR_SERVICE_INFO)
class ServiceInfo(EgtsSubrecord):
    """
    Подзапись информации о сервисе (Таблица 25 ГОСТ).

    Attributes:
        st: Тип сервиса.
        ss: Состояние сервиса.
        srvp: Параметры сервиса.
    """

    st: int = 0
    ss: ServiceState = ServiceState.EGTS_SST_IN_SERVICE
    srvp: bytes = b""

    def _pack_fields(self) -> bytes:
        data = pack_byte(self.st)
        data += pack_byte(self.ss)
        data += self.srvp
        return data

    def _unpack_fields(self, data: bytes, offset: int, length: int) -> int:
        self.st = unpack_byte(data, offset)
        offset += 1
        self.ss = ServiceState(unpack_byte(data, offset))
        offset += 1
        self.srvp = data[offset:offset + length - 2]
        return offset + (length - 2)


@dataclass
@register_subrecord(ServiceType.EGTS_AUTH_SERVICE, AuthSubrecordType.EGTS_SR_RESULT_CODE)
class ResultCodeSubrecord(EgtsSubrecord):
    """
    Подзапись кода результата авторизации.

    Attributes:
        result_code: Код результата.
    """

    result_code: int = 0

    def _pack_fields(self) -> bytes:
        return pack_byte(self.result_code)

    def _unpack_fields(self, data: bytes, offset: int, length: int) -> int:
        self.result_code = unpack_byte(data, offset)
        offset += 1
        return offset


# =============================================================================
# Сервис авторизации
# =============================================================================


class AuthService(EgtsService):
    """
    Сервис авторизации (EGTS_AUTH_SERVICE).

    ГОСТ 33465-2015, таблицы 17-25.
    """

    @property
    def SERVICE_TYPE(self) -> ServiceType:
        return ServiceType.EGTS_AUTH_SERVICE
