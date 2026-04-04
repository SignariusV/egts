"""Тесты для сервиса команд."""

import pytest

from egts.services.commands import (
    CommandsService,
    CommandResponse,
    CommandData,
)
from egts.constants import ServiceType, CommandType, CommandConfirmType, Charset


class TestCommandResponse:
    """Тесты CommandResponse."""

    def test_pack_unpack(self):
        """Тест round-trip."""
        sr = CommandResponse(crn=3, rst=4)
        packed = sr.pack()
        unpacked, _ = CommandResponse.unpack(packed)
        assert unpacked.crn == 3
        assert unpacked.rst == 4


class TestCommandData:
    """Тесты CommandData."""

    def test_pack_unpack_basic(self):
        """Тест базовой команды без опциональных полей."""
        sr = CommandData(
            ct=CommandType.CT_COM,
            cid=1,
            sid=100,
            flags=0,
            adr=0,
            act_sz=0,
            ccd=0x0203,  # EGTS_GPRS_APN
            command_data=b"internet",
        )
        packed = sr.pack()
        unpacked, _ = CommandData.unpack(packed)
        assert unpacked.ct == CommandType.CT_COM
        assert unpacked.cid == 1
        assert unpacked.sid == 100
        assert unpacked.ccd == 0x0203
        assert unpacked.command_data == b"internet"

    def test_pack_unpack_with_auth_code(self):
        """Тест с кодом авторизации (ACFE=1)."""
        sr = CommandData(
            ct=CommandType.CT_COM,
            cid=2,
            sid=200,
            flags=CommandData.FLAG_ACFE,
            adr=0,
            act_sz=4,
            ccd=0x0203,
            authorization_code=b"\xAB\xCD\xEF",
            command_data=b"test",
        )
        packed = sr.pack()
        unpacked, _ = CommandData.unpack(packed)
        assert unpacked.authorization_code == b"\xAB\xCD\xEF"
        assert unpacked.command_data == b"test"

    def test_pack_unpack_with_charset(self):
        """Тест с кодировкой (CHSFE=1)."""
        sr = CommandData(
            ct=CommandType.CT_COM,
            cid=3,
            sid=300,
            flags=CommandData.FLAG_CHSFE,
            adr=0,
            act_sz=0,
            ccd=0x0203,
            charset=Charset.ASCII,
            command_data=b"hello",
        )
        packed = sr.pack()
        unpacked, _ = CommandData.unpack(packed)
        assert unpacked.charset == Charset.ASCII

    def test_pack_unpack_with_both_flags(self):
        """Тест с обоими флагами."""
        sr = CommandData(
            ct=CommandType.CT_COM,
            cid=4,
            sid=400,
            flags=CommandData.FLAG_ACFE | CommandData.FLAG_CHSFE,
            adr=10,
            act_sz=3,
            ccd=0x0204,
            authorization_code=b"\x01\x02",
            charset=Charset.ASCII,
            command_data=b"apn.test",
        )
        packed = sr.pack()
        unpacked, _ = CommandData.unpack(packed)
        assert unpacked.authorization_code == b"\x01\x02"
        assert unpacked.charset == Charset.ASCII
        assert unpacked.command_data == b"apn.test"

    def test_empty_command_data(self):
        """Тест с пустыми данными команды."""
        sr = CommandData(
            ct=CommandType.CT_MSGCONF,
            cid=5,
            sid=500,
            flags=0,
            adr=0,
            act_sz=0,
            ccd=0,
            command_data=b"",
        )
        packed = sr.pack()
        unpacked, _ = CommandData.unpack(packed)
        assert unpacked.command_data == b""


class TestCommandsService:
    """Тесты CommandsService."""

    def test_service_type(self):
        """Тест типа сервиса."""
        service = CommandsService()
        assert service.SERVICE_TYPE == ServiceType.EGTS_COMMANDS_SERVICE

    def test_create_record(self):
        """Тест создания записи."""
        service = CommandsService()
        cmd = CommandData(
            ct=CommandType.CT_COM,
            cid=1,
            sid=100,
            flags=0,
            adr=0,
            act_sz=0,
            ccd=0x0203,
            command_data=b"test",
        )
        record = service.create_record([cmd], rn=1)
        assert record.sst == ServiceType.EGTS_COMMANDS_SERVICE
        assert record.rst == ServiceType.EGTS_COMMANDS_SERVICE

    def test_parse_record(self):
        """Тест разбора записи."""
        service = CommandsService()
        cmd = CommandData(
            ct=CommandType.CT_COM,
            cid=1,
            sid=100,
            flags=0,
            adr=0,
            act_sz=0,
            ccd=0x0203,
            command_data=b"data",
        )
        record = service.create_record([cmd], rn=1)
        parsed = service.parse_record(record)
        assert len(parsed) == 1
        assert isinstance(parsed[0], CommandData)
        assert parsed[0].cid == 1
        assert parsed[0].ccd == 0x0203
