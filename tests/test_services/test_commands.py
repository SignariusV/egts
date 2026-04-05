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
            cct=0,
            cid=1,
            sid=100,
            command_data=b"internet",
        )
        packed = sr.pack()
        unpacked, _ = CommandData.unpack(packed)
        assert unpacked.ct == CommandType.CT_COM
        assert unpacked.cid == 1
        assert unpacked.sid == 100
        assert unpacked.command_data == b"internet"
        assert unpacked.acfe is False
        assert unpacked.chsfe is False

    def test_pack_unpack_with_auth_code(self):
        """Тест с кодом авторизации (ACFE=1)."""
        sr = CommandData(
            ct=CommandType.CT_COM,
            cct=0,
            cid=2,
            sid=200,
            acfe=True,
            ac=b"\xAB\xCD\xEF",
            command_data=b"test",
        )
        packed = sr.pack()
        unpacked, _ = CommandData.unpack(packed)
        assert unpacked.acfe is True
        assert unpacked.ac == b"\xAB\xCD\xEF"
        assert unpacked.command_data == b"test"

    def test_pack_unpack_with_charset(self):
        """Тест с кодировкой (CHSFE=1)."""
        sr = CommandData(
            ct=CommandType.CT_COM,
            cct=0,
            cid=3,
            sid=300,
            chsfe=True,
            chs=Charset.ASCII,
            command_data=b"hello",
        )
        packed = sr.pack()
        unpacked, _ = CommandData.unpack(packed)
        assert unpacked.chsfe is True
        assert unpacked.chs == Charset.ASCII

    def test_pack_unpack_with_both_flags(self):
        """Тест с обоими флагами."""
        sr = CommandData(
            ct=CommandType.CT_COM,
            cct=0,
            cid=4,
            sid=400,
            acfe=True,
            ac=b"\x01\x02",
            chsfe=True,
            chs=Charset.ASCII,
            command_data=b"apn.test",
        )
        packed = sr.pack()
        unpacked, _ = CommandData.unpack(packed)
        assert unpacked.acfe is True
        assert unpacked.ac == b"\x01\x02"
        assert unpacked.chsfe is True
        assert unpacked.chs == Charset.ASCII
        assert unpacked.command_data == b"apn.test"

    def test_empty_command_data(self):
        """Тест с пустыми данными команды."""
        sr = CommandData(
            ct=CommandType.CT_MSGCONF,
            cct=0,
            cid=5,
            sid=500,
            command_data=b"",
        )
        packed = sr.pack()
        unpacked, _ = CommandData.unpack(packed)
        assert unpacked.command_data == b""

    def test_ct_cct_packing(self):
        """Тест что CT и CCT упакованы в один байт."""
        sr = CommandData(
            ct=CommandType.CT_COM,
            cct=CommandConfirmType.CC_OK,
            cid=1,
            sid=100,
        )
        packed = sr.pack()
        # pack добавляет SRT(2) + SRL(2) перед данными
        # CT+CCT находится на позиции 4 (после SRT+SRL)
        ct_cct_byte = packed[4]
        # CT_COM=5 (0b0101), CC_OK=0 -> (5<<4)|0 = 0x50
        assert ct_cct_byte == 0x50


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
            cct=0,
            cid=1,
            sid=100,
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
            cct=0,
            cid=1,
            sid=100,
            command_data=b"data",
        )
        record = service.create_record([cmd], rn=1)
        parsed = service.parse_record(record)
        assert len(parsed) == 1
        assert isinstance(parsed[0], CommandData)
        assert parsed[0].cid == 1
