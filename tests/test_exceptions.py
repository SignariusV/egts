"""Тесты для модуля exceptions."""

import pytest

from egts.exceptions import (
    EgtsError,
    ProtocolError,
    InvalidProtocolVersionError,
    InvalidPrefixError,
    UnsupportedPacketTypeError,
    PacketError,
    HeaderError,
    InvalidHeaderLengthError,
    HeaderChecksumError,
    DataError,
    InvalidDataFormatError,
    InvalidDataLengthError,
    DataChecksumError,
    PacketSizeError,
    RecordError,
    InvalidRecordLengthError,
    RecordNotFoundError,
    RecordFlagsMismatchError,
    ServiceError,
    ServiceNotFoundError,
    UnsupportedServiceTypeError,
    SubrecordError,
    SubrecordNotFoundError,
    InvalidSubrecordLengthError,
    SubrecordNotRegisteredError,
    ValidationError,
    InvalidValueError,
    MissingRequiredFieldError,
    OutOfRangeError,
    InvalidStringLengthError,
    RoutingError,
    RouteNotFoundError,
    TtlExpiredError,
    AuthorizationError,
    AuthFailedError,
    InvalidAuthMethodError,
    ProcessingError,
    ModuleFaultError,
    CryptographyError,
    SignatureVerificationError,
    EncryptionError,
    DecryptionError,
    ParseError,
    NotEnoughDataError,
    InvalidStructureError,
)


class TestEgtsError:
    """Тесты базового исключения EgtsError."""

    def test_basic_creation(self):
        """Тест создания базового исключения."""
        err = EgtsError("test message")
        assert str(err) == "test message"
        assert err.message == "test message"
        assert err.expected is None
        assert err.actual is None

    def test_with_expected_actual(self):
        """Тест создания исключения с expected/actual."""
        err = EgtsError("test", expected=1, actual=2)
        assert err.expected == 1
        assert err.actual == 2


class TestProtocolError:
    """Тесты исключений протокола."""

    def test_invalid_protocol_version(self):
        """Тест неверной версии протокола."""
        err = InvalidProtocolVersionError(expected=0x01, actual=0x02)
        assert isinstance(err, ProtocolError)
        assert isinstance(err, EgtsError)
        assert err.expected == 0x01
        assert err.actual == 0x02

    def test_invalid_prefix(self):
        """Тест неверного префикса."""
        err = InvalidPrefixError(expected=0x00, actual=0x01)
        assert isinstance(err, ProtocolError)
        assert err.expected == 0x00
        assert err.actual == 0x01

    def test_unsupported_packet_type(self):
        """Тест неподдерживаемого типа пакета."""
        err = UnsupportedPacketTypeError(packet_type=5)
        assert isinstance(err, ProtocolError)
        assert err.actual == 5


class TestPacketError:
    """Тесты исключений пакетов."""

    def test_invalid_header_length(self):
        """Тест неверной длины заголовка."""
        err = InvalidHeaderLengthError(expected=11, actual=10)
        assert isinstance(err, HeaderError)
        assert isinstance(err, PacketError)
        assert err.expected == 11
        assert err.actual == 10

    def test_header_checksum_error(self):
        """Тест ошибки контрольной суммы заголовка."""
        err = HeaderChecksumError(expected=0x32, actual=0x33)
        assert isinstance(err, HeaderError)
        assert err.expected == 0x32
        assert err.actual == 0x33

    def test_invalid_data_length(self):
        """Тест неверной длины данных."""
        err = InvalidDataLengthError(max_length=65517, actual=70000)
        assert isinstance(err, DataError)
        assert err.expected == 65517
        assert err.actual == 70000

    def test_data_checksum_error(self):
        """Тест ошибки контрольной суммы данных."""
        err = DataChecksumError(expected=0x1234, actual=0x5678)
        assert isinstance(err, DataError)
        assert err.expected == 0x1234
        assert err.actual == 0x5678

    def test_packet_size_error(self):
        """Тест ошибки размера пакета."""
        err = PacketSizeError(max_size=65535, actual=70000)
        assert isinstance(err, PacketError)
        assert err.expected == 65535
        assert err.actual == 70000


class TestRecordError:
    """Тесты исключений записей."""

    def test_invalid_record_length(self):
        """Тест неверной длины записи."""
        err = InvalidRecordLengthError(min_length=7, actual=5)
        assert isinstance(err, RecordError)
        assert err.expected == 7
        assert err.actual == 5

    def test_record_not_found(self):
        """Тест поиска записи."""
        err = RecordNotFoundError(record_number=5)
        assert isinstance(err, RecordError)
        assert err.actual == 5

    def test_record_flags_mismatch(self):
        """Тест несоответствия флагов."""
        err = RecordFlagsMismatchError(flag_name="SODR", is_set=True)
        assert isinstance(err, RecordError)


class TestServiceError:
    """Тесты исключений сервисов."""

    def test_service_not_found(self):
        """Тест поиска сервиса."""
        err = ServiceNotFoundError(service_type=99)
        assert isinstance(err, ServiceError)
        assert err.actual == 99

    def test_unsupported_service_type(self):
        """Тест неподдерживаемого типа сервиса."""
        err = UnsupportedServiceTypeError(service_type=99)
        assert isinstance(err, ServiceError)
        assert err.actual == 99


class TestSubrecordError:
    """Тесты исключений подзаписей."""

    def test_subrecord_not_found(self):
        """Тест поиска подзаписи."""
        err = SubrecordNotFoundError(subrecord_type=99)
        assert isinstance(err, SubrecordError)
        assert err.actual == 99

    def test_invalid_subrecord_length(self):
        """Тест неверной длины подзаписи."""
        err = InvalidSubrecordLengthError(expected=10, actual=5)
        assert isinstance(err, SubrecordError)
        assert err.expected == 10
        assert err.actual == 5

    def test_subrecord_not_registered(self):
        """Тест незарегистрированной подзаписи."""
        err = SubrecordNotRegisteredError(service_type=1, subrecord_type=99)
        assert isinstance(err, SubrecordError)


class TestValidationError:
    """Тесты исключений валидации."""

    def test_invalid_value(self):
        """Тест неверного значения."""
        err = InvalidValueError(field_name="test", value=100, valid_range="0-50")
        assert isinstance(err, ValidationError)
        assert err.actual == 100
        assert err.expected == "0-50"

    def test_missing_required_field(self):
        """Тест отсутствующего обязательного поля."""
        err = MissingRequiredFieldError(field_name="test_field")
        assert isinstance(err, ValidationError)
        assert err.actual == "test_field"

    def test_out_of_range(self):
        """Тест выхода за диапазон."""
        err = OutOfRangeError(field_name="test", value=100, min_val=0, max_val=50)
        assert isinstance(err, ValidationError)
        assert err.actual == 100
        assert err.expected == "0..50"

    def test_invalid_string_length(self):
        """Тест неверной длины строки."""
        err = InvalidStringLengthError(field_name="imei", value="123", expected_length=15)
        assert isinstance(err, ValidationError)


class TestRoutingError:
    """Тесты исключений маршрутизации."""

    def test_route_not_found(self):
        """Тест поиска маршрута."""
        err = RouteNotFoundError(recipient_address=123)
        assert isinstance(err, RoutingError)
        assert err.actual == 123

    def test_ttl_expired(self):
        """Тест истечения TTL."""
        err = TtlExpiredError(ttl=0)
        assert isinstance(err, RoutingError)
        assert err.actual == 0


class TestAuthorizationError:
    """Тесты исключений авторизации."""

    def test_auth_failed(self):
        """Тест ошибки авторизации."""
        err = AuthFailedError(reason="Invalid credentials")
        assert isinstance(err, AuthorizationError)
        assert err.message == "Invalid credentials"

    def test_invalid_auth_method(self):
        """Тест неверного метода авторизации."""
        err = InvalidAuthMethodError(method=99)
        assert isinstance(err, AuthorizationError)
        assert err.actual == 99


class TestProcessingError:
    """Тесты исключений обработки."""

    def test_module_fault(self):
        """Тест сбоя модуля."""
        err = ModuleFaultError(module_name="test_module", detail="crash")
        assert isinstance(err, ProcessingError)


class TestCryptographyError:
    """Тесты исключений криптографии."""

    def test_signature_verification_error(self):
        """Тест ошибки проверки подписи."""
        err = SignatureVerificationError(detail="Invalid signature")
        assert isinstance(err, CryptographyError)

    def test_encryption_error(self):
        """Тест ошибки шифрования."""
        err = EncryptionError(detail="Key not found")
        assert isinstance(err, CryptographyError)

    def test_decryption_error(self):
        """Тест ошибки расшифровки."""
        err = DecryptionError(detail="Bad padding")
        assert isinstance(err, CryptographyError)


class TestParseError:
    """Тесты исключений парсинга."""

    def test_not_enough_data(self):
        """Тест недостатка данных."""
        err = NotEnoughDataError(expected=100, actual=50)
        assert isinstance(err, ParseError)
        assert err.expected == 100
        assert err.actual == 50

    def test_invalid_structure(self):
        """Тест неверной структуры."""
        err = InvalidStructureError(detail="Bad format")
        assert isinstance(err, ParseError)


class TestExceptionHierarchy:
    """Тесты иерархии наследования."""

    def test_all_inherit_from_egts_error(self):
        """Все исключения наследуются от EgtsError."""
        exceptions_to_test = [
            ProtocolError("test"),
            InvalidProtocolVersionError(),
            PacketError("test"),
            HeaderError("test"),
            DataError("test"),
            RecordError("test"),
            ServiceError("test"),
            SubrecordError("test"),
            ValidationError("test"),
            RoutingError("test"),
            AuthorizationError("test"),
            ProcessingError("test"),
            CryptographyError("test"),
            ParseError("test"),
        ]
        for exc in exceptions_to_test:
            assert isinstance(exc, EgtsError)
