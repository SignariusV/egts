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
    CommandConfirmType,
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

    Attributes:
        ct: Тип команды.
        cid: Идентификатор команды.
        sid: Идентификатор отправителя.
        flags: Флаги (ACFE, CHSFE).
        adr: Адрес модуля.
        act_sz: Действие + размер авторизации.
        ccd: Код команды.
        authorization_code: Код авторизации (опц., если ACFE=1).
        charset: Кодировка данных команды (опц., если CHSFE=1).
        command_data: Данные команды.
    """

    ct: CommandType = CommandType.CT_COM
    cid: int = 0
    sid: int = 0
    flags: int = 0
    adr: int = 0
    act_sz: int = 0
    ccd: int = 0
    authorization_code: Optional[bytes] = None
    charset: Charset = Charset.CP1251
    command_data: bytes = b""

    # Битовые флаги
    FLAG_ACFE = 0x80  # Наличие кода авторизации
    FLAG_CHSFE = 0x40  # Наличие кодировки

    def _pack_fields(self) -> bytes:
        data = pack_byte(self.ct)
        data += pack_uint(self.cid)
        data += pack_uint(self.sid)
        data += pack_byte(self.flags)
        data += pack_ushort(self.adr)
        data += pack_byte(self.act_sz)
        data += pack_ushort(self.ccd)

        # Код авторизации (если ACFE=1)
        if self.flags & self.FLAG_ACFE:
            auth_code = self.authorization_code or b""
            data += pack_byte(len(auth_code))
            data += auth_code

        # Кодировка (если CHSFE=1)
        if self.flags & self.FLAG_CHSFE:
            data += pack_byte(self.charset)

        # Данные команды
        data += self.command_data

        return data

    def _unpack_fields(self, data: bytes, offset: int, length: int) -> int:
        end_offset = offset + length

        self.ct = CommandType(unpack_byte(data, offset))
        offset += 1
        self.cid = unpack_uint(data, offset)
        offset += 4
        self.sid = unpack_uint(data, offset)
        offset += 4
        self.flags = unpack_byte(data, offset)
        offset += 1
        self.adr = unpack_ushort(data, offset)
        offset += 2
        self.act_sz = unpack_byte(data, offset)
        offset += 1
        self.ccd = unpack_ushort(data, offset)
        offset += 2

        # Код авторизации (если ACFE=1)
        if self.flags & self.FLAG_ACFE:
            if offset < end_offset:
                auth_len = unpack_byte(data, offset)
                offset += 1
                self.authorization_code = data[offset:offset + auth_len]
                offset += auth_len

        # Кодировка (если CHSFE=1)
        if self.flags & self.FLAG_CHSFE:
            if offset < end_offset:
                self.charset = Charset(unpack_byte(data, offset))
                offset += 1

        # Данные команды (всё оставшееся)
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
