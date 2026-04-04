"""
Базовые классы сервисов протокола EGTS (ГОСТ 33465-2015).

Модуль содержит абстрактные базовые классы для сервисов и подзаписей,
а также реестр автоматической регистрации подзаписей.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import ClassVar, Dict, List, Type, TYPE_CHECKING

if TYPE_CHECKING:
    from egts.record import EgtsRecord
    from egts.constants import ServiceType

from egts.types import pack_ushort, unpack_ushort
from egts.exceptions import (
    SubrecordNotRegisteredError,
    ServiceError,
    NotEnoughDataError,
)


# =============================================================================
# Реестр подзаписей
# =============================================================================

_SUBRECORD_REGISTRY: Dict[ServiceType, Dict[int, Type[EgtsSubrecord]]] = {}


def register_subrecord(service_type: "ServiceType", subrecord_type: int):
    """
    Декоратор для автоматической регистрации подзаписи в реестре.

    Args:
        service_type: Тип сервиса.
        subrecord_type: Тип подзаписи.

    Returns:
        Декоратор класса.
    """

    def decorator(cls: Type[EgtsSubrecord]) -> Type[EgtsSubrecord]:
        if service_type not in _SUBRECORD_REGISTRY:
            _SUBRECORD_REGISTRY[service_type] = {}
        if subrecord_type in _SUBRECORD_REGISTRY[service_type]:
            raise ServiceError(
                f"Подзапись {subrecord_type} уже зарегистрирована для сервиса {service_type}"
            )
        _SUBRECORD_REGISTRY[service_type][subrecord_type] = cls
        cls._SUBRECORD_TYPE = subrecord_type
        return cls

    return decorator


def get_subrecord_class(
    service_type: "ServiceType", subrecord_type: int
) -> Type[EgtsSubrecord]:
    """
    Получить класс подзаписи из реестра.

    Args:
        service_type: Тип сервиса.
        subrecord_type: Тип подзаписи.

    Returns:
        Класс подзаписи.

    Raises:
        SubrecordNotRegisteredError: Если подзапись не найдена.
    """
    if service_type not in _SUBRECORD_REGISTRY:
        raise SubrecordNotRegisteredError(service_type, subrecord_type)
    if subrecord_type not in _SUBRECORD_REGISTRY[service_type]:
        raise SubrecordNotRegisteredError(service_type, subrecord_type)
    return _SUBRECORD_REGISTRY[service_type][subrecord_type]


class EgtsSubrecord(ABC):
    """
    Абстрактный базовый класс подзаписи сервиса.

    Каждая подзапись имеет заголовок SRT (тип подзаписи) и SRL (длина подзаписи).
    """

    _SUBRECORD_TYPE: ClassVar[int] = 0

    @abstractmethod
    def _pack_fields(self) -> bytes:
        """
        Упаковать поля подзаписи (без заголовка SRT+SRL).

        Returns:
            Байты полей подзаписи.
        """

    @abstractmethod
    def _unpack_fields(self, data: bytes, offset: int, length: int) -> int:
        """
        Распаковать поля подзаписи.

        Args:
            data: Байтовые данные.
            offset: Смещение начала данных подзаписи.
            length: Длина данных подзаписи.

        Returns:
            Новое смещение (должно быть offset + length).
        """

    def pack(self) -> bytes:
        """
        Упаковать подзапись с заголовком SRT+SRL.

        Returns:
            Байтовое представление подзаписи.
        """
        fields_data = self._pack_fields()
        header = pack_ushort(self._SUBRECORD_TYPE)
        header += pack_ushort(len(fields_data))
        return header + fields_data

    @classmethod
    def unpack(cls, data: bytes, offset: int = 0) -> tuple[EgtsSubrecord, int]:
        """
        Распаковать подзапись из байтов.

        Args:
            data: Байтовые данные.
            offset: Смещение начала подзаписи.

        Returns:
            Кортеж (подзапись, новое смещение).

        Raises:
            NotEnoughDataError: Если недостаточно данных.
        """
        if len(data) < offset + 4:  # SRT(2) + SRL(2)
            raise NotEnoughDataError(offset + 4, len(data))

        srt = unpack_ushort(data, offset)
        offset += 2
        srl = unpack_ushort(data, offset)
        offset += 2

        if len(data) < offset + srl:
            raise NotEnoughDataError(offset + srl, len(data))

        # Создаём экземпляр и распаковываем поля
        instance = cls.__new__(cls)
        # Вызываем __init__ для инициализации атрибутов
        instance.__init__()
        new_offset = instance._unpack_fields(data, offset, srl)
        return instance, new_offset

    def __repr__(self) -> str:
        fields = ", ".join(
            f"{k}={v!r}"
            for k, v in self.__dict__.items()
            if not k.startswith("_")
        )
        return f"{self.__class__.__name__}({fields})"


class EgtsService(ABC):
    """
    Абстрактный базовый класс сервиса уровня поддержки услуг.

    Каждый сервис определяет тип сервиса (SERVICE_TYPE) и умеет:
    - Создавать записи из подзаписей
    - Разбирать записи на подзаписи
    """

    @property
    @abstractmethod
    def SERVICE_TYPE(self) -> "ServiceType":
        """Тип сервиса (определяется в подклассе)."""

    def create_record(
        self,
        subrecords: list[EgtsSubrecord],
        rn: int = 0,
        sst: int = 0,
        rst: int = 0,
        **record_kwargs,
    ) -> "EgtsRecord":
        """
        Создать запись уровня поддержки услуг из списка подзаписей.

        Args:
            subrecords: Список подзаписей.
            rn: Номер записи.
            sst: Тип сервиса-отправителя.
            rst: Тип сервиса-получателя.
            **record_kwargs: Дополнительные параметры записи (oid, evid, tm, rfl).

        Returns:
            Запись уровня поддержки услуг.
        """
        from egts.record import EgtsRecord

        rd = b"".join(sr.pack() for sr in subrecords)

        return EgtsRecord(
            rn=rn,
            sst=sst or self.SERVICE_TYPE,
            rst=rst or self.SERVICE_TYPE,
            rd=rd,
            **record_kwargs,
        )

    def parse_record(self, record: "EgtsRecord") -> list[EgtsSubrecord]:
        """
        Разобрать запись уровня поддержки услуг на подзаписи.

        Args:
            record: Запись уровня поддержки услуг.

        Returns:
            Список подзаписей.

        Raises:
            SubrecordNotRegisteredError: Если подзапись не найдена в реестре.
        """
        subrecords = []
        data = record.rd
        offset = 0

        while offset < len(data):
            if offset + 4 > len(data):  # SRT(2) + SRL(2)
                break

            srt = unpack_ushort(data, offset)
            srl = unpack_ushort(data, offset + 2)

            if offset + 4 + srl > len(data):
                break

            # Получаем класс подзаписи из реестра
            sr_class = get_subrecord_class(self.SERVICE_TYPE, srt)
            subrecord, offset = sr_class.unpack(data, offset)
            subrecords.append(subrecord)

        return subrecords
