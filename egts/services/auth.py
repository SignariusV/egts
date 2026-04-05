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
    pack_string,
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
        hdid: ID домашнего диспетчера (опц., USHORT).
        imei: IMEI терминала (опц., 15 символов).
        imsi: IMSI SIM-карты (опц., 16 символов).
        lngc: Код языка (опц., STRING 3 + разделитель).
        nid: ID сети (опц., BINARY 3 байта, MCC+MNC).
        bs: Размер буфера (опц.).
        msisdn: Номер телефона (опц., STRING 15 + разделитель).
    """

    tid: int = 0
    flags: int = 0
    hdid: Optional[int] = None
    imei: Optional[str] = None
    imsi: Optional[str] = None
    lngc: Optional[str] = None
    nid: Optional[bytes] = None
    bs: Optional[int] = None
    msisdn: Optional[str] = None

    # Битовые флаги
    FLAG_MSISDN = 0x01  # MNE
    FLAG_BS = 0x02  # BSE
    FLAG_NID = 0x04  # NIDE
    FLAG_SSRA = 0x08  # SSRA
    FLAG_LNGC = 0x10  # LNGCE
    FLAG_IMSI = 0x20  # IMSIE
    FLAG_IMEI = 0x40  # IMEIE
    FLAG_HDID = 0x80  # HDIDE

    def _pack_fields(self) -> bytes:
        data = pack_uint(self.tid)
        data += pack_byte(self.flags)

        if self.flags & self.FLAG_HDID:
            data += pack_ushort(self.hdid if self.hdid is not None else 0)
        if self.flags & self.FLAG_IMEI:
            data += pack_fixed_string(self.imei or "", 15)
        if self.flags & self.FLAG_IMSI:
            data += pack_fixed_string(self.imsi or "", 16)
        if self.flags & self.FLAG_LNGC:
            data += pack_string(self.lngc or "")
        if self.flags & self.FLAG_NID:
            nid_val = self.nid if self.nid is not None else b"\x00\x00\x00"
            data += nid_val[:3]
        if self.flags & self.FLAG_BS:
            data += pack_ushort(self.bs if self.bs is not None else 0)
        if self.flags & self.FLAG_MSISDN:
            data += pack_string(self.msisdn or "")

        return data

    def _unpack_fields(self, data: bytes, offset: int, length: int) -> int:
        data_start = offset
        end = data_start + length

        self.tid = unpack_uint(data, offset)
        offset += 4
        self.flags = unpack_byte(data, offset)
        offset += 1

        if self.flags & self.FLAG_HDID:
            self.hdid = unpack_ushort(data, offset)
            offset += 2
        if self.flags & self.FLAG_IMEI:
            self.imei = unpack_fixed_string(data, offset, 15)
            offset += 15
        if self.flags & self.FLAG_IMSI:
            self.imsi = unpack_fixed_string(data, offset, 16)
            offset += 16
        if self.flags & self.FLAG_LNGC:
            null_pos = data.find(b'\x00', offset, end)
            if null_pos < 0:
                self.lngc = ""
                offset = end
            else:
                self.lngc = data[offset:null_pos].decode("cp1251")
                offset = null_pos + 1
        if self.flags & self.FLAG_NID:
            if offset + 3 <= end:
                self.nid = data[offset:offset + 3]
                offset += 3
        if self.flags & self.FLAG_BS:
            if offset + 2 <= end:
                self.bs = unpack_ushort(data, offset)
                offset += 2
        if self.flags & self.FLAG_MSISDN:
            null_pos = data.find(b'\x00', offset, end)
            if null_pos < 0:
                self.msisdn = ""
                offset = end
            else:
                self.msisdn = data[offset:null_pos].decode("cp1251")
                offset = null_pos + 1

        return offset


@dataclass
@register_subrecord(ServiceType.EGTS_AUTH_SERVICE, AuthSubrecordType.EGTS_SR_MODULE_DATA)
class ModuleData(EgtsSubrecord):
    """
    Подзапись данных о модуле (Таблица 21 ГОСТ).

    Attributes:
        mt: Тип модуля (SHORT, 1 байт со знаком).
        vid: Код производителя.
        fwv: Версия аппаратной части модуля.
        swv: Версия программной части модуля.
        md: Код модификации программной части модуля.
        st: Состояние модуля.
        srn: Серийный номер модуля (опционально, STRING + разделитель).
        dscr: Описание модуля (опционально, STRING + разделитель).
    """

    mt: int = 0
    vid: int = 0
    fwv: int = 0
    swv: int = 0
    md: int = 0
    st: int = 0
    srn: str = ""
    dscr: str = ""

    def _pack_fields(self) -> bytes:
        data = pack_byte(self.mt)
        data += pack_uint(self.vid)
        data += pack_ushort(self.fwv)
        data += pack_ushort(self.swv)
        data += pack_byte(self.md)
        data += pack_byte(self.st)
        # SRN + разделитель (всегда передаётся, даже если пустая строка)
        data += pack_string(self.srn)
        # DSCR + разделитель (всегда передаётся)
        data += pack_string(self.dscr)
        return data

    def _unpack_fields(self, data: bytes, offset: int, length: int) -> int:
        data_start = offset
        end = data_start + length

        self.mt = unpack_byte(data, offset)
        offset += 1
        self.vid = unpack_uint(data, offset)
        offset += 4
        self.fwv = unpack_ushort(data, offset)
        offset += 2
        self.swv = unpack_ushort(data, offset)
        offset += 2
        self.md = unpack_byte(data, offset)
        offset += 1
        self.st = unpack_byte(data, offset)
        offset += 1

        # SRN — STRING + разделитель
        null_pos = data.find(b'\x00', offset, end)
        if null_pos < 0:
            self.srn = ""
            offset = end
        else:
            self.srn = data[offset:null_pos].decode("cp1251")
            offset = null_pos + 1

        # DSCR — STRING + разделитель
        null_pos = data.find(b'\x00', offset, end)
        if null_pos < 0:
            self.dscr = ""
            offset = end
        else:
            self.dscr = data[offset:null_pos].decode("cp1251")
            offset = null_pos + 1

        return offset


@dataclass
@register_subrecord(ServiceType.EGTS_AUTH_SERVICE, AuthSubrecordType.EGTS_SR_VEHICLE_DATA)
class VehicleData(EgtsSubrecord):
    """
    Подзапись данных о транспортном средстве (Таблица 22 ГОСТ).

    Attributes:
        vin: VIN транспортного средства (17 символов).
        vht: Тип транспортного средства (UINT, битовые флаги).
        vpst: Тип энергоносителя (UINT, битовые флаги).
    """

    vin: str = ""
    vht: int = 0
    vpst: int = 0

    def _pack_fields(self) -> bytes:
        data = pack_fixed_string(self.vin, 17)
        data += pack_uint(self.vht)
        data += pack_uint(self.vpst)
        return data

    def _unpack_fields(self, data: bytes, offset: int, length: int) -> int:
        self.vin = unpack_fixed_string(data, offset, 17)
        offset += 17
        self.vht = unpack_uint(data, offset)
        offset += 4
        self.vpst = unpack_uint(data, offset)
        offset += 4
        return offset


@dataclass
@register_subrecord(ServiceType.EGTS_AUTH_SERVICE, AuthSubrecordType.EGTS_SR_AUTH_PARAMS)
class AuthParams(EgtsSubrecord):
    """
    Подзапись параметров авторизации (Таблица 23 ГОСТ).

    Attributes:
        fv: Версия прошивки УСВ (основного модуля).
        sv: Версия программного обеспечения УСВ.
        md: Код модификации программной части модуля.
        tl: Время жизни пакета (опционально).
    """

    fv: int = 0
    sv: int = 0
    md: int = 0
    tl: Optional[int] = None

    def _pack_fields(self) -> bytes:
        data = pack_ushort(self.fv)
        data += pack_ushort(self.sv)
        data += pack_byte(self.md)
        if self.tl is not None:
            data += pack_ushort(self.tl)
        return data

    def _unpack_fields(self, data: bytes, offset: int, length: int) -> int:
        data_start = offset
        end = data_start + length

        # FV (USHORT) + SV (USHORT) + MD (BYTE) = 5 байт обязательных
        self.fv = unpack_ushort(data, offset)
        offset += 2
        self.sv = unpack_ushort(data, offset)
        offset += 2
        self.md = unpack_byte(data, offset)
        offset += 1

        # TL опционально — если есть ещё минимум 2 байта в пределах подзаписи
        if offset + 2 <= end:
            self.tl = unpack_ushort(data, offset)
            offset += 2

        return offset


@dataclass
@register_subrecord(ServiceType.EGTS_AUTH_SERVICE, AuthSubrecordType.EGTS_SR_AUTH_INFO)
class AuthInfo(EgtsSubrecord):
    """
    Подзапись информации об авторизации (Таблица 24 ГОСТ).

    Attributes:
        unm: Имя пользователя (строка + разделитель).
        upsw: Пароль пользователя (строка + разделитель).
        ss: Серийный номер сервера (опционально, строка + разделитель).
    """

    unm: str = ""
    upsw: str = ""
    ss: Optional[str] = None

    def _pack_fields(self) -> bytes:
        data = pack_string(self.unm)
        data += pack_string(self.upsw)
        if self.ss is not None:
            data += pack_string(self.ss)
        return data

    def _unpack_fields(self, data: bytes, offset: int, length: int) -> int:
        data_start = offset
        end = data_start + length

        # UNM — STRING + разделитель
        null_pos = data.find(b'\x00', offset, end)
        if null_pos < 0:
            self.unm = ""
            offset = end
        else:
            self.unm = data[offset:null_pos].decode("cp1251")
            offset = null_pos + 1

        # UPSW — STRING + разделитель
        null_pos = data.find(b'\x00', offset, end)
        if null_pos < 0:
            self.upsw = ""
            offset = end
        else:
            self.upsw = data[offset:null_pos].decode("cp1251")
            offset = null_pos + 1

        # SS — опционально, STRING + разделитель
        if offset < end:
            null_pos = data.find(b'\x00', offset, end)
            if null_pos < 0:
                self.ss = data[offset:end].decode("cp1251", errors="replace")
                offset = end
            else:
                self.ss = data[offset:null_pos].decode("cp1251")
                offset = null_pos + 1
        else:
            self.ss = None

        return offset


@dataclass
@register_subrecord(ServiceType.EGTS_AUTH_SERVICE, AuthSubrecordType.EGTS_SR_SERVICE_INFO)
class ServiceInfo(EgtsSubrecord):
    """
    Подзапись информации о сервисе (Таблица 25 ГОСТ).

    Attributes:
        st: Тип сервиса.
        ss: Состояние сервиса.
        srvp: Параметры сервиса (1 байт):
            бит 7 — SRVA (0=поддерживаемый, 1=запрашиваемый),
            биты 0-1 — SRVRP (приоритет: 00=наивысший, 01=высокий, 10=средний, 11=низкий).
    """

    st: int = 0
    ss: ServiceState = ServiceState.EGTS_SST_IN_SERVICE
    srvp: int = 0

    # Битовые флаги для SRVP
    SRVA = 0x80  # Service Attribute: 0=поддерживаемый, 1=запрашиваемый

    def _pack_fields(self) -> bytes:
        data = pack_byte(self.st)
        data += pack_byte(self.ss)
        data += pack_byte(self.srvp)
        return data

    def _unpack_fields(self, data: bytes, offset: int, length: int) -> int:
        self.st = unpack_byte(data, offset)
        offset += 1
        self.ss = ServiceState(unpack_byte(data, offset))
        offset += 1
        self.srvp = unpack_byte(data, offset)
        offset += 1
        return offset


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
