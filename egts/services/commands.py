"""
Сервис команд протокола EGTS (ГОСТ 33465-2015).

Модуль содержит подзаписи сервиса команд (таблицы 28-32 ГОСТ):
- CommandResponse (тип 0)
- CommandData (тип 51)

А также класс CommandsService для создания и разбора записей команд.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from egts.constants import (
    ServiceType,
    CommandSubrecordType,
    CommandType,
    Charset,
)
from egts.types import (
    pack_byte,
    unpack_byte,
    pack_ushort,
    unpack_ushort,
    pack_uint,
    unpack_uint,
)
from egts.services.base import EgtsSubrecord, EgtsService, register_subrecord


# =============================================================================
# Подзаписи сервиса команд
# =============================================================================


@dataclass
@register_subrecord(ServiceType.EGTS_COMMANDS_SERVICE, CommandSubrecordType.EGTS_SR_RECORD_RESPONSE)
class CommandResponse(EgtsSubrecord):
    """
    Подзапись ответа на запись команд (Таблица 28, тип 0).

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
@register_subrecord(ServiceType.EGTS_COMMANDS_SERVICE, CommandSubrecordType.EGTS_SR_COMMAND_DATA)
class CommandData(EgtsSubrecord):
    """
    Подзапись данных команды (Таблицы 29-30 ГОСТ).

    Таблица 29:
    - CT (старшие 4 бита) + CCT (младшие 4 бита) = 1 байт
    - CID = UINT (4 байта)
    - SID = UINT (4 байта)
    - Flags (ACFE, CHSFE) = 1 байт
    - CHS = BYTE (опц., при CHSFE=1)
    - ACL = BYTE (опц., при ACFE=1)
    - AC = BINARY 0..255 (опц., при ACFE=1)
    - CD = BINARY (тело команды, содержит таблицу 30 или другие данные)

    Таблица 30 (формат команд внутри CD):
    - ADR = USHORT (2 байта)
    - SZ (старшие 4 бита) + ACT (младшие 4 бита) = 1 байт
    - CCD = USHORT (2 байта)
    - DT = BINARY (опц.)

    Attributes:
        ct: Тип команды (старшие 4 бита).
        cct: Тип подтверждения команды (младшие 4 бита).
        cid: Идентификатор команды.
        sid: Идентификатор отправителя.
        acfe: Флаг наличия кода авторизации.
        chsfe: Флаг наличия кодировки.
        chs: Кодировка данных команды (опц., при CHSFE=1).
        acl: Длина кода авторизации (опц., при ACFE=1).
        ac: Код авторизации (опц., при ACFE=1).
        command_data: Тело команды (CD).
    """

    ct: CommandType = CommandType.CT_COM
    cct: int = 0
    cid: int = 0
    sid: int = 0
    acfe: bool = False
    chsfe: bool = False
    chs: int = Charset.CP1251
    acl: int = 0
    ac: bytes = b""
    command_data: bytes = b""

    # Битовые флаги (таблица 29)
    FLAG_ACFE = 0x80  # Наличие кода авторизации
    FLAG_CHSFE = 0x40  # Наличие кодировки

    def _pack_fields(self) -> bytes:
        # CT (старшие 4 бита) + CCT (младшие 4 бита)
        ct_cct = ((int(self.ct) & 0x0F) << 4) | (int(self.cct) & 0x0F)
        data = pack_byte(ct_cct)
        data += pack_uint(self.cid)
        data += pack_uint(self.sid)

        # Flags
        flags = 0
        if self.acfe:
            flags |= self.FLAG_ACFE
        if self.chsfe:
            flags |= self.FLAG_CHSFE
        data += pack_byte(flags)

        # CHS опционально
        if self.chsfe:
            data += pack_byte(self.chs)

        # AC опционально
        if self.acfe:
            acl_val = len(self.ac)
            data += pack_byte(acl_val)
            data += self.ac

        # Тело команды
        data += self.command_data
        return data

    def _unpack_fields(self, data: bytes, offset: int, length: int) -> int:
        end_offset = offset + length

        # CT (старшие 4 бита) + CCT (младшие 4 бита)
        ct_cct = unpack_byte(data, offset)
        offset += 1
        self.ct = CommandType((ct_cct >> 4) & 0x0F)
        self.cct = int(ct_cct) & 0x0F

        self.cid = unpack_uint(data, offset)
        offset += 4
        self.sid = unpack_uint(data, offset)
        offset += 4

        # Flags
        flags = unpack_byte(data, offset)
        offset += 1
        self.acfe = bool(flags & self.FLAG_ACFE)
        self.chsfe = bool(flags & self.FLAG_CHSFE)

        # CHS опционально
        if self.chsfe:
            if offset < end_offset:
                self.chs = unpack_byte(data, offset)
                offset += 1

        # AC опционально
        if self.acfe:
            if offset < end_offset:
                self.acl = unpack_byte(data, offset)
                offset += 1
                if offset + self.acl <= end_offset:
                    self.ac = data[offset:offset + self.acl]
                    offset += self.acl

        # Тело команды (всё оставшееся)
        if offset < end_offset:
            self.command_data = data[offset:end_offset]
            offset = end_offset

        return offset


# =============================================================================
# Сервис команд
# =============================================================================


class CommandsService(EgtsService):
    """
    Сервис команд (EGTS_COMMANDS_SERVICE).

    ГОСТ 33465-2015, таблицы 28-32.
    """

    @property
    def SERVICE_TYPE(self) -> ServiceType:
        return ServiceType.EGTS_COMMANDS_SERVICE
