"""Тесты для базовых классов сервисов."""

import pytest

from egts.services.base import (
    EgtsSubrecord,
    EgtsService,
    register_subrecord,
    get_subrecord_class,
    _SUBRECORD_REGISTRY,
)
from egts.constants import ServiceType
from egts.exceptions import SubrecordNotRegisteredError, ServiceError
from egts.record import EgtsRecord


class DummySubrecord(EgtsSubrecord):
    """Тестовая подзапись для тестов."""

    _SUBRECORD_TYPE = 99
    value: int = 0

    def __init__(self, value: int = 0):
        self.value = value

    def _pack_fields(self) -> bytes:
        return bytes([self.value])

    def _unpack_fields(self, data: bytes, offset: int, length: int) -> int:
        self.value = data[offset]
        return offset + 1


class DummyService(EgtsService):
    """Тестовый сервис."""

    @property
    def SERVICE_TYPE(self) -> ServiceType:
        return ServiceType.EGTS_AUTH_SERVICE


class TestSubrecordPackUnpack:
    """Тесты упаковки/распаковки подзаписей."""

    def test_pack_with_header(self):
        """Тест упаковки с заголовком SRT+SRL."""
        subrecord = DummySubrecord(value=42)
        packed = subrecord.pack()
        # SRT(2) + SRL(2) + data(1) = 5 байт
        assert len(packed) == 5
        assert packed[0:2] == b'\x63\x00'  # SRT=99 little-endian
        assert packed[2:4] == b'\x01\x00'  # SRL=1 little-endian
        assert packed[4] == 42

    def test_unpack_with_header(self):
        """Тест распаковки с заголовком SRT+SRL."""
        # SRT=99, SRL=1, value=42 (0x2A)
        data = b'\x63\x00\x01\x00\x2a'
        subrecord, offset = DummySubrecord.unpack(data, 0)
        assert subrecord.value == 42
        assert offset == 5

    def test_repr(self):
        """Тест строкового представления."""
        subrecord = DummySubrecord(value=42)
        repr_str = repr(subrecord)
        assert "DummySubrecord" in repr_str
        assert "42" in repr_str


class TestServiceCreateRecord:
    """Тесты создания записей из сервиса."""

    def test_create_record_from_subrecords(self):
        """Тест создания записи из подзаписей."""
        service = DummyService()
        subrecords = [
            DummySubrecord(value=1),
            DummySubrecord(value=2),
        ]
        record = service.create_record(subrecords, rn=5)

        assert record.rn == 5
        assert record.sst == ServiceType.EGTS_AUTH_SERVICE
        assert record.rst == ServiceType.EGTS_AUTH_SERVICE
        assert len(record.rd) == 10  # 2 подзаписи × 5 байт


class TestServiceParseRecord:
    """Тесты разбора записей на подзаписи."""

    def test_parse_record_with_registered_subrecords(self):
        """Тест разбора записи с зарегистрированными подзаписями."""
        from egts.services.auth import RecordResponse

        service = DummyService()
        subrecord = RecordResponse(crn=1, rst=2)
        record = service.create_record([subrecord], rn=1)

        parsed = service.parse_record(record)
        assert len(parsed) == 1
        assert isinstance(parsed[0], RecordResponse)
        assert parsed[0].crn == 1
        assert parsed[0].rst == 2


class TestSubrecordRegistry:
    """Тесты реестра подзаписей."""

    def test_register_subrecord(self):
        """Тест регистрации подзаписи."""
        # AuthService автоматически регистрирует подзаписи
        from egts.services.auth import RecordResponse
        cls = get_subrecord_class(ServiceType.EGTS_AUTH_SERVICE, 0)
        assert cls == RecordResponse

    def test_get_subrecord_class_not_found(self):
        """Тест поиска незарегистрированной подзаписи."""
        with pytest.raises(SubrecordNotRegisteredError):
            get_subrecord_class(ServiceType.EGTS_AUTH_SERVICE, 255)

    def test_duplicate_registration_raises_error(self):
        """Тест дубликата регистрации."""
        with pytest.raises(ServiceError):
            @register_subrecord(ServiceType.EGTS_AUTH_SERVICE, 0)
            class DuplicateSubrecord(EgtsSubrecord):
                def _pack_fields(self) -> bytes:
                    return b""

                def _unpack_fields(self, data: bytes, offset: int, length: int) -> int:
                    return offset
