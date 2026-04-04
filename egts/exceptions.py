"""
Иерархия исключений протокола EGTS (ГОСТ 33465-2015).

Модуль содержит все классы исключений, используемые при обработке ошибок
протокола EGTS.
"""

from typing import Any


class EgtsError(Exception):
    """Базовое исключение для всех ошибок протокола EGTS."""

    def __init__(self, message: str, expected: Any = None, actual: Any = None):
        self.message = message
        self.expected = expected
        self.actual = actual
        super().__init__(self.message)


# =============================================================================
# Ошибки протокола
# =============================================================================


class ProtocolError(EgtsError):
    """Ошибка уровня протокола."""


class InvalidProtocolVersionError(ProtocolError):
    """Неподдерживаемая версия протокола."""

    def __init__(self, expected: int = 0x01, actual: int = 0):
        super().__init__(
            message=f"Неподдерживаемая версия протокола: {actual:#04x}, ожидалось {expected:#04x}",
            expected=expected,
            actual=actual,
        )


class InvalidPrefixError(ProtocolError):
    """Неверный префикс заголовка."""

    def __init__(self, expected: int = 0x00, actual: int = 0):
        super().__init__(
            message=f"Неверный префикс заголовка: {actual:#04x}, ожидалось {expected:#04x}",
            expected=expected,
            actual=actual,
        )


class UnsupportedPacketTypeError(ProtocolError):
    """Неподдерживаемый тип пакета."""

    def __init__(self, packet_type: int):
        super().__init__(
            message=f"Неподдерживаемый тип пакета: {packet_type:#04x}",
            expected=None,
            actual=packet_type,
        )


# =============================================================================
# Ошибки пакетов
# =============================================================================


class PacketError(EgtsError):
    """Базовое исключение для ошибок пакетов."""


class HeaderError(PacketError):
    """Базовое исключение для ошибок заголовка."""


class InvalidHeaderLengthError(HeaderError):
    """Неверная длина заголовка."""

    def __init__(self, expected: int, actual: int):
        super().__init__(
            message=f"Неверная длина заголовка: {actual}, ожидалось {expected}",
            expected=expected,
            actual=actual,
        )


class HeaderChecksumError(HeaderError):
    """Ошибка контрольной суммы заголовка."""

    def __init__(self, expected: int, actual: int):
        super().__init__(
            message=f"Ошибка контрольной суммы заголовка: {actual:#04x}, ожидалось {expected:#04x}",
            expected=expected,
            actual=actual,
        )


class DataError(PacketError):
    """Базовое исключение для ошибок данных."""


class InvalidDataFormatError(DataError):
    """Неверный формат данных."""


class InvalidDataLengthError(DataError):
    """Неверная длина данных."""

    def __init__(self, max_length: int, actual: int):
        super().__init__(
            message=f"Неверная длина данных: {actual}, максимум {max_length}",
            expected=max_length,
            actual=actual,
        )


class DataChecksumError(DataError):
    """Ошибка контрольной суммы данных."""

    def __init__(self, expected: int, actual: int):
        super().__init__(
            message=f"Ошибка контрольной суммы данных: {actual:#06x}, ожидалось {expected:#06x}",
            expected=expected,
            actual=actual,
        )


class PacketSizeError(PacketError):
    """Превышен максимальный размер пакета."""

    def __init__(self, max_size: int, actual: int):
        super().__init__(
            message=f"Превышен максимальный размер пакета: {actual}, максимум {max_size}",
            expected=max_size,
            actual=actual,
        )


# =============================================================================
# Ошибки записей
# =============================================================================


class RecordError(EgtsError):
    """Базовое исключение для ошибок записей."""


class InvalidRecordLengthError(RecordError):
    """Неверная длина записи."""

    def __init__(self, min_length: int = 7, actual: int = 0):
        super().__init__(
            message=f"Неверная длина записи: {actual}, минимум {min_length}",
            expected=min_length,
            actual=actual,
        )


class RecordNotFoundError(RecordError):
    """Запись не найдена."""

    def __init__(self, record_number: int):
        super().__init__(
            message=f"Запись не найдена: {record_number}",
            expected=None,
            actual=record_number,
        )


class RecordFlagsMismatchError(RecordError):
    """Несоответствие флагов записи и полей."""

    def __init__(self, flag_name: str, is_set: bool):
        super().__init__(
            message=f"Несоответствие флагов: флаг {flag_name}={'установлен' if is_set else 'не установлен'}, но поле {'отсутствует' if is_set else 'присутствует'}",
            expected=None,
            actual=flag_name,
        )


# =============================================================================
# Ошибки сервисов
# =============================================================================


class ServiceError(EgtsError):
    """Базовое исключение для ошибок сервисов."""


class ServiceNotFoundError(ServiceError):
    """Сервис не найден."""

    def __init__(self, service_type: int):
        super().__init__(
            message=f"Сервис не найден: {service_type}",
            expected=None,
            actual=service_type,
        )


class UnsupportedServiceTypeError(ServiceError):
    """Неподдерживаемый тип сервиса."""

    def __init__(self, service_type: int):
        super().__init__(
            message=f"Неподдерживаемый тип сервиса: {service_type}",
            expected=None,
            actual=service_type,
        )


# =============================================================================
# Ошибки подзаписей
# =============================================================================


class SubrecordError(EgtsError):
    """Базовое исключение для ошибок подзаписей."""


class SubrecordNotFoundError(SubrecordError):
    """Подзапись не найдена."""

    def __init__(self, subrecord_type: int):
        super().__init__(
            message=f"Подзапись не найдена: {subrecord_type}",
            expected=None,
            actual=subrecord_type,
        )


class InvalidSubrecordLengthError(SubrecordError):
    """Неверная длина подзаписи."""

    def __init__(self, expected: int, actual: int):
        super().__init__(
            message=f"Неверная длина подзаписи: {actual}, ожидалось {expected}",
            expected=expected,
            actual=actual,
        )


class SubrecordNotRegisteredError(SubrecordError):
    """Подзапись не зарегистрирована в реестре."""

    def __init__(self, service_type: int, subrecord_type: int):
        super().__init__(
            message=f"Подзапись не зарегистрирована: сервис={service_type}, тип={subrecord_type}",
            expected=None,
            actual=(service_type, subrecord_type),
        )


# =============================================================================
# Ошибки валидации
# =============================================================================


class ValidationError(EgtsError):
    """Базовое исключение для ошибок валидации."""


class InvalidValueError(ValidationError):
    """Неверное значение поля."""

    def __init__(self, field_name: str, value: Any, valid_range: str = ""):
        msg = f"Неверное значение поля '{field_name}': {value}"
        if valid_range:
            msg += f" (допустимо: {valid_range})"
        super().__init__(message=msg, expected=valid_range, actual=value)


class MissingRequiredFieldError(ValidationError):
    """Отсутствует обязательное поле."""

    def __init__(self, field_name: str):
        super().__init__(
            message=f"Отсутствует обязательное поле: {field_name}",
            expected=None,
            actual=field_name,
        )


class OutOfRangeError(ValidationError):
    """Значение выходит за допустимый диапазон."""

    def __init__(self, field_name: str, value: Any, min_val: Any, max_val: Any):
        super().__init__(
            message=f"Значение поля '{field_name}' выходит за диапазон: {value} (допустимо {min_val}..{max_val})",
            expected=f"{min_val}..{max_val}",
            actual=value,
        )


class InvalidStringLengthError(ValidationError):
    """Неверная длина строки."""

    def __init__(self, field_name: str, value: str, expected_length: int):
        super().__init__(
            message=f"Неверная длина строки '{field_name}': {len(value)}, ожидалось {expected_length}",
            expected=expected_length,
            actual=len(value),
        )


# =============================================================================
# Ошибки маршрутизации
# =============================================================================


class RoutingError(EgtsError):
    """Базовое исключение для ошибок маршрутизации."""


class RouteNotFoundError(RoutingError):
    """Маршрут не найден."""

    def __init__(self, recipient_address: int):
        super().__init__(
            message=f"Маршрут не найден для адреса: {recipient_address}",
            expected=None,
            actual=recipient_address,
        )


class TtlExpiredError(RoutingError):
    """Превышено время жизни пакета."""

    def __init__(self, ttl: int = 0):
        super().__init__(
            message=f"Превышено время жизни пакета: {ttl}",
            expected=None,
            actual=ttl,
        )


# =============================================================================
# Ошибки авторизации
# =============================================================================


class AuthorizationError(EgtsError):
    """Базовое исключение для ошибок авторизации."""


class AuthFailedError(AuthorizationError):
    """Ошибка авторизации."""

    def __init__(self, reason: str = "Авторизация не пройдена"):
        super().__init__(
            message=reason,
            expected=None,
            actual=reason,
        )


class InvalidAuthMethodError(AuthorizationError):
    """Неподдерживаемый метод авторизации."""

    def __init__(self, method: int):
        super().__init__(
            message=f"Неподдерживаемый метод авторизации: {method}",
            expected=None,
            actual=method,
        )


# =============================================================================
# Ошибки обработки
# =============================================================================


class ProcessingError(EgtsError):
    """Базовое исключение для ошибок обработки."""


class ModuleFaultError(ProcessingError):
    """Внутренний сбой модуля."""

    def __init__(self, module_name: str = "", detail: str = ""):
        msg = "Внутренний сбой модуля"
        if module_name:
            msg += f" '{module_name}'"
        if detail:
            msg += f": {detail}"
        super().__init__(message=msg, expected=None, actual=module_name)


# =============================================================================
# Ошибки криптографии
# =============================================================================


class CryptographyError(EgtsError):
    """Базовое исключение для ошибок криптографии."""


class SignatureVerificationError(CryptographyError):
    """Ошибка проверки цифровой подписи."""

    def __init__(self, detail: str = ""):
        msg = "Ошибка проверки цифровой подписи"
        if detail:
            msg += f": {detail}"
        super().__init__(message=msg, expected=None, actual=detail)


class EncryptionError(CryptographyError):
    """Ошибка шифрования."""

    def __init__(self, detail: str = ""):
        msg = "Ошибка шифрования"
        if detail:
            msg += f": {detail}"
        super().__init__(message=msg, expected=None, actual=detail)


class DecryptionError(CryptographyError):
    """Ошибка расшифровки."""

    def __init__(self, detail: str = ""):
        msg = "Ошибка расшифровки"
        if detail:
            msg += f": {detail}"
        super().__init__(message=msg, expected=None, actual=detail)


# =============================================================================
# Ошибки парсинга
# =============================================================================


class ParseError(EgtsError):
    """Базовое исключение для ошибок парсинга."""


class NotEnoughDataError(ParseError):
    """Недостаточно данных для парсинга."""

    def __init__(self, expected: int, actual: int):
        super().__init__(
            message=f"Недостаточно данных: требуется {expected}, имеется {actual}",
            expected=expected,
            actual=actual,
        )


class InvalidStructureError(ParseError):
    """Неверная структура данных."""

    def __init__(self, detail: str = ""):
        msg = "Неверная структура данных"
        if detail:
            msg += f": {detail}"
        super().__init__(message=msg, expected=None, actual=detail)
