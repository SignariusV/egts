"""
Записи уровня поддержки услуг протокола EGTS (ГОСТ 33465-2015).

Модуль содержит класс EgtsRecord для работы с записями уровня поддержки услуг.
Структура записи определяется таблицами 14-15 ГОСТ 33465-2015.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from .constants import RecordFlags
from .types import (
    pack_ushort,
    unpack_ushort,
    pack_byte,
    unpack_byte,
    pack_uint,
    unpack_uint,
)
from .exceptions import (
    InvalidRecordLengthError,
    RecordFlagsMismatchError,
    NotEnoughDataError,
)


@dataclass
class EgtsRecord:
    """
    Запись уровня поддержки услуг (Service Data Record).

    ГОСТ 33465-2015, таблица 14.

    Attributes:
        rn: Номер записи.
        rfl: Флаги записи.
        oid: ID объекта (опционально, при SODR=1).
        evid: ID события (опционально, при EVF=1).
        tm: Время (опционально, при PPT=1).
        sst: Тип сервиса-отправителя.
        rst: Тип сервиса-получателя.
        rd: Данные записи (подзаписи).
    """

    rn: int = 0
    rfl: RecordFlags = RecordFlags(0)
    sst: int = 0
    rst: int = 0
    rd: bytes = b""

    # Опциональные поля
    oid: Optional[int] = None
    evid: Optional[int] = None
    tm: Optional[int] = None

    # Минимальная длина записи (RL + RN + RFL + SST + RST = 7)
    MIN_LENGTH = 7

    def pack(self) -> bytes:
        """
        Упаковать запись в байты.

        Returns:
            Байтовое представление записи.

        Raises:
            RecordFlagsMismatchError: Если флаги не соответствуют полям.
            InvalidRecordLengthError: Если длина записи меньше минимальной.
        """
        self._validate_flags()

        # Формируем данные
        data = b""

        # RL (будет пересчитан)
        # RN (2)
        data += pack_ushort(self.rn)

        # RFL (1)
        data += pack_byte(self.rfl)

        # OID (4) — если SODR
        if RecordFlags.SODR in self.rfl:
            if self.oid is None:
                raise RecordFlagsMismatchError("SODR", True)
            data += pack_uint(self.oid)

        # EVID (4) — если EVF
        if RecordFlags.EVF in self.rfl:
            if self.evid is None:
                raise RecordFlagsMismatchError("EVF", True)
            data += pack_uint(self.evid)

        # TM (4) — если PPT
        if RecordFlags.PPT in self.rfl:
            if self.tm is None:
                raise RecordFlagsMismatchError("PPT", True)
            data += pack_uint(self.tm)

        # SST (1)
        data += pack_byte(self.sst)

        # RST (1)
        data += pack_byte(self.rst)

        # RD (данные)
        data += self.rd

        # Рассчитываем RL (длина записи включая RL)
        rl = len(data) + 2  # +2 для самого RL

        # Вставляем RL в начало
        return pack_ushort(rl) + data

    @classmethod
    def unpack(cls, data: bytes, offset: int = 0) -> tuple[EgtsRecord, int]:
        """
        Распаковать запись из байтов.

        Args:
            data: Байтовые данные.
            offset: Смещение начала записи.

        Returns:
            Кортеж (запись, новое смещение).

        Raises:
            NotEnoughDataError: Если недостаточно данных.
            InvalidRecordLengthError: Если длина записи некорректна.
        """
        if len(data) < offset + 2:
            raise NotEnoughDataError(offset + 2, len(data))

        # RL
        rl = unpack_ushort(data, offset)
        offset += 2

        if rl < cls.MIN_LENGTH:
            raise InvalidRecordLengthError(cls.MIN_LENGTH, rl)

        if len(data) < offset + rl - 2:
            raise NotEnoughDataError(offset + rl - 2, len(data))

        # Конец записи
        record_end = offset + rl - 2

        # RN
        rn = unpack_ushort(data, offset)
        offset += 2

        # RFL
        rfl_value = unpack_byte(data, offset)
        offset += 1
        rfl = RecordFlags(rfl_value)

        # OID (если SODR)
        oid = None
        if RecordFlags.SODR in rfl:
            oid = unpack_uint(data, offset)
            offset += 4

        # EVID (если EVF)
        evid = None
        if RecordFlags.EVF in rfl:
            evid = unpack_uint(data, offset)
            offset += 4

        # TM (если PPT)
        tm = None
        if RecordFlags.PPT in rfl:
            tm = unpack_uint(data, offset)
            offset += 4

        # SST
        sst = unpack_byte(data, offset)
        offset += 1

        # RST
        rst = unpack_byte(data, offset)
        offset += 1

        # RD
        rd_length = record_end - offset
        rd = data[offset:record_end]
        offset = record_end

        return cls(
            rn=rn,
            rfl=rfl,
            sst=sst,
            rst=rst,
            rd=rd,
            oid=oid,
            evid=evid,
            tm=tm,
        ), offset

    def _validate_flags(self) -> None:
        """Проверить соответствие флагов и полей."""
        has_sodr = RecordFlags.SODR in self.rfl
        has_evf = RecordFlags.EVF in self.rfl
        has_ppt = RecordFlags.PPT in self.rfl

        if has_sodr and self.oid is None:
            raise RecordFlagsMismatchError("SODR", True)
        if not has_sodr and self.oid is not None:
            raise RecordFlagsMismatchError("SODR", False)

        if has_evf and self.evid is None:
            raise RecordFlagsMismatchError("EVF", True)
        if not has_evf and self.evid is not None:
            raise RecordFlagsMismatchError("EVF", False)

        if has_ppt and self.tm is None:
            raise RecordFlagsMismatchError("PPT", True)
        if not has_ppt and self.tm is not None:
            raise RecordFlagsMismatchError("PPT", False)

    @property
    def length(self) -> int:
        """Рассчитать полную длину записи в байтах (включая RL)."""
        length = 7  # RL(2) + RN(2) + RFL(1) + SST(1) + RST(1)
        if RecordFlags.SODR in self.rfl:
            length += 4
        if RecordFlags.EVF in self.rfl:
            length += 4
        if RecordFlags.PPT in self.rfl:
            length += 4
        length += len(self.rd)
        return length
