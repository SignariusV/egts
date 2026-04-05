"""
Пакеты транспортного уровня протокола EGTS (ГОСТ 33465-2015).

Модуль содержит классы для работы с пакетами транспортного уровня:
- EgtsPacket — пакет данных приложения (PT=1)
- EgtsResponsePacket — пакет-подтверждение (PT=0)
- EgtsSignedAppdataPacket — пакет с цифровой подписью (PT=2)

Структура пакетов определяется таблицами 3-6 ГОСТ 33465-2015.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from .constants import (
    PRV,
    PRF,
    MAX_SFRD_SIZE,
    PacketType,
    Priority,
)
from .crc import crc8, crc16
from .exceptions import (
    InvalidProtocolVersionError,
    InvalidPrefixError,
    UnsupportedPacketTypeError,
    HeaderChecksumError,
    DataChecksumError,
    PacketSizeError,
    NotEnoughDataError,
)
from .types import (
    pack_byte,
    unpack_byte,
    pack_ushort,
    unpack_ushort,
)


@dataclass
class EgtsPacket:
    """
    Пакет протокола транспортного уровня.

    ГОСТ 33465-2015, таблица 3.

    Attributes:
        prv: Версия протокола (должна быть 0x01).
        skid: Идентификатор ключа шифрования.
        prf: Префикс заголовка (должен быть 0x00).
        rte: Флаг маршрутизации.
        ena: Алгоритм шифрования.
        cmp: Флаг сжатия данных.
        priority: Приоритет маршрутизации.
        hl: Длина заголовка.
        he: Кодирование заголовка.
        fdl: Размер данных SFRD.
        pid: Номер пакета.
        pt: Тип пакета.
        pra: Адрес отправителя (опционально, при RTE=1).
        rca: Адрес получателя (опционально, при RTE=1).
        ttl: Время жизни пакета (опционально, при RTE=1).
        hcs: Контрольная сумма заголовка.
        sfrd: Данные уровня поддержки услуг.
        sfrcs: Контрольная сумма данных SFRD.
    """

    # Обязательные поля заголовка
    skid: int = 0
    priority: Priority = Priority.LOW
    rte: bool = False
    ena: int = 0
    cmp: bool = False
    he: int = 0
    pid: int = 0
    pt: PacketType = PacketType.EGTS_PT_APPDATA

    # Опциональные поля маршрутизации
    pra: Optional[int] = None
    rca: Optional[int] = None
    ttl: Optional[int] = None

    # Данные
    sfrd: bytes = b""

    # Автоматически рассчитываемые поля
    hcs: int = 0
    sfrcs: int = 0

    # Фиксированные значения
    prv: int = field(default=PRV, init=False)
    prf: int = field(default=PRF, init=False)

    # Минимальная длина заголовка без HCS
    HEADER_MIN_LEN = 9  # PRV+SKID+PRF+HL+HE+FDL(2)+PID(2)+PT
    HEADER_WITH_ROUTE = 14  # + PRA(2) + RCA(2) + TTL(1)

    def pack(self) -> bytes:
        """
        Упаковать пакет в байты.

        Returns:
            Байтовое представление пакета.

        Raises:
            PacketSizeError: Если размер SFRD превышает максимум.
        """
        fdl = len(self.sfrd)
        if fdl > MAX_SFRD_SIZE:
            raise PacketSizeError(MAX_SFRD_SIZE, fdl)

        # Рассчитываем HL
        hl = self.HEADER_MIN_LEN + (3 if self.rte else 0)

        # Формируем байт PRF+RTE+ENA+CMP+PR
        prf_byte = (
            (self.prf << 5)
            | ((1 if self.rte else 0) << 4)
            | ((self.ena & 0x03) << 2)
            | ((1 if self.cmp else 0) << 1)
            | (self.priority & 0x03)
        )

        # Формируем заголовок до HCS
        header = b""
        header += pack_byte(self.prv)
        header += pack_byte(self.skid)
        header += pack_byte(prf_byte)
        header += pack_byte(hl)
        header += pack_byte(self.he)
        header += pack_ushort(fdl)
        header += pack_ushort(self.pid)
        header += pack_byte(self.pt)

        # Опциональные поля маршрутизации
        if self.rte:
            header += pack_ushort(self.pra if self.pra is not None else 0)
            header += pack_ushort(self.rca if self.rca is not None else 0)
            header += pack_byte(self.ttl if self.ttl is not None else 0)

        # Рассчитываем HCS (CRC считаем от всех байт заголовка ДО HCS)
        header_before_hcs = header  # Все байты заголовка до HCS
        self.hcs = crc8(header_before_hcs)
        header += pack_byte(self.hcs)

        # Добавляем SFRD и SFRCS
        result = header + self.sfrd
        if fdl > 0:
            self.sfrcs = crc16(self.sfrd)
            result += pack_ushort(self.sfrcs)

        return result

    @classmethod
    def unpack(cls, data: bytes) -> EgtsPacket:
        """
        Распаковать пакет из байтов.

        Args:
            data: Байтовые данные пакета.

        Returns:
            Распакованный пакет.

        Raises:
            NotEnoughDataError: Если недостаточно данных.
            InvalidProtocolVersionError: Если неверная версия протокола.
            InvalidPrefixError: Если неверный префикс.
            HeaderChecksumError: Если ошибка контрольной суммы заголовка.
            DataChecksumError: Если ошибка контрольной суммы данных.
        """
        if len(data) < cls.HEADER_MIN_LEN:
            raise NotEnoughDataError(cls.HEADER_MIN_LEN, len(data))

        offset = 0

        # PRV
        prv = unpack_byte(data, offset)
        offset += 1
        if prv != PRV:
            raise InvalidProtocolVersionError(PRV, prv)

        # SKID
        skid = unpack_byte(data, offset)
        offset += 1

        # PRF+RTE+ENA+CMP+PR
        prf_byte = unpack_byte(data, offset)
        offset += 1
        prf = (prf_byte >> 5) & 0x07
        rte = bool((prf_byte >> 4) & 0x01)
        ena = (prf_byte >> 2) & 0x03
        cmp_flag = bool((prf_byte >> 1) & 0x01)
        priority = Priority(prf_byte & 0x03)

        if prf != PRF:
            raise InvalidPrefixError(PRF, prf)

        # HL (проверяем что заголовок корректен)
        unpack_byte(data, offset)  # hl
        offset += 1

        # HE
        he = unpack_byte(data, offset)
        offset += 1

        # FDL
        fdl = unpack_ushort(data, offset)
        offset += 2

        if fdl > MAX_SFRD_SIZE:
            raise PacketSizeError(MAX_SFRD_SIZE, fdl)

        # PID
        pid = unpack_ushort(data, offset)
        offset += 2

        # PT
        pt = unpack_byte(data, offset)
        offset += 1
        try:
            packet_type = PacketType(pt)
        except ValueError:
            raise UnsupportedPacketTypeError(pt)

        # Опциональные поля
        pra = None
        rca = None
        ttl = None
        if rte:
            if len(data) < offset + 5:  # PRA + RCA + TTL
                raise NotEnoughDataError(offset + 5, len(data))
            pra = unpack_ushort(data, offset)
            offset += 2
            rca = unpack_ushort(data, offset)
            offset += 2
            ttl = unpack_byte(data, offset)
            offset += 1

        # HCS
        if len(data) < offset + 1:
            raise NotEnoughDataError(offset + 1, len(data))
        received_hcs = unpack_byte(data, offset)
        # offset пока указывает на начало HCS, CRC считаем до HCS
        header_before_hcs = data[:offset]
        offset += 1

        # Проверка HCS
        calculated_hcs = crc8(header_before_hcs)
        if received_hcs != calculated_hcs:
            raise HeaderChecksumError(calculated_hcs, received_hcs)

        # SFRD
        sfrd = b""
        sfrcs = 0
        if fdl > 0:
            if len(data) < offset + fdl + 2:
                raise NotEnoughDataError(offset + fdl + 2, len(data))
            sfrd = data[offset : offset + fdl]
            offset += fdl

            # SFRCS
            received_sfrcs = unpack_ushort(data, offset)
            offset += 2
            calculated_sfrcs = crc16(sfrd)
            if received_sfrcs != calculated_sfrcs:
                raise DataChecksumError(calculated_sfrcs, received_sfrcs)
            sfrcs = received_sfrcs

        return cls(
            skid=skid,
            priority=priority,
            rte=rte,
            ena=ena,
            cmp=cmp_flag,
            he=he,
            pid=pid,
            pt=packet_type,
            pra=pra,
            rca=rca,
            ttl=ttl,
            sfrd=sfrd,
            hcs=calculated_hcs,
            sfrcs=sfrcs,
        )

    def validate(self) -> None:
        """
        Проверить корректность полей пакета.

        Raises:
            InvalidProtocolVersionError: Если PRV != 0x01.
            InvalidPrefixError: Если PRF != 0x00.
            PacketSizeError: Если FDL > MAX_SFRD_SIZE.
        """
        if self.prv != PRV:
            raise InvalidProtocolVersionError(PRV, self.prv)
        if self.prf != PRF:
            raise InvalidPrefixError(PRF, self.prf)
        if len(self.sfrd) > MAX_SFRD_SIZE:
            raise PacketSizeError(MAX_SFRD_SIZE, len(self.sfrd))


@dataclass
class EgtsResponsePacket:
    """
    Пакет-подтверждение протокола транспортного уровня.

    ГОСТ 33465-2015, таблица 6.

    Attributes:
        rpid: ID подтверждаемого пакета.
        result_code: Код результата обработки.
        records: Записи уровня поддержки услуг (опционально).
    """

    rpid: int = 0
    result_code: int = 0
    records: bytes = b""

    def pack(self) -> bytes:
        """
        Упаковать пакет-подтверждение.

        Returns:
            Байтовое представление пакета.
        """
        sfrd = pack_ushort(self.rpid)
        sfrd += pack_byte(self.result_code)
        sfrd += self.records

        packet = EgtsPacket(
            pt=PacketType.EGTS_PT_RESPONSE,
            sfrd=sfrd,
        )
        return packet.pack()

    @classmethod
    def unpack(cls, data: bytes) -> EgtsResponsePacket:
        """
        Распаковать пакет-подтверждение.

        Args:
            data: Байтовые данные пакета.

        Returns:
            Распакованный пакет-подтверждение.
        """
        packet = EgtsPacket.unpack(data)
        if packet.pt != PacketType.EGTS_PT_RESPONSE:
            raise UnsupportedPacketTypeError(PacketType.EGTS_PT_RESPONSE)

        sfrd = packet.sfrd
        if len(sfrd) < 3:  # RPID(2) + PR(1)
            raise NotEnoughDataError(3, len(sfrd))

        rpid = unpack_ushort(sfrd, 0)
        result_code = unpack_byte(sfrd, 2)
        records = sfrd[3:]

        return cls(rpid=rpid, result_code=result_code, records=records)


@dataclass
class EgtsSignedAppdataPacket:
    """
    Пакет с цифровой подписью.

    ГОСТ 33465-2015, таблица 7.

    SFRD структура:
    - SIGL (USHORT) — длина подписи
    - SIGD (BINARY) — данные подписи (0..512 байт)
    - SDR 1..n — записи уровня поддержки услуг

    Attributes:
        sign: Цифровая подпись (SIGD).
        records: Записи уровня поддержки услуг.
    """

    sign: bytes = b""
    records: bytes = b""

    def pack(self) -> bytes:
        """
        Упаковать пакет с цифровой подписью.

        Returns:
            Байтовое представление пакета.
        """
        # SIGL + SIGD + SDRs
        sfrd = pack_ushort(len(self.sign)) + self.sign + self.records

        packet = EgtsPacket(
            pt=PacketType.EGTS_PT_SIGNED_APPDATA,
            sfrd=sfrd,
        )
        return packet.pack()

    @classmethod
    def unpack(cls, data: bytes) -> EgtsSignedAppdataPacket:
        """
        Распаковать пакет с цифровой подписью.

        Args:
            data: Байтовые данные пакета.

        Returns:
            Распакованный пакет.
        """
        packet = EgtsPacket.unpack(data)
        if packet.pt != PacketType.EGTS_PT_SIGNED_APPDATA:
            raise UnsupportedPacketTypeError(PacketType.EGTS_PT_SIGNED_APPDATA)

        sfrd = packet.sfrd
        if len(sfrd) < 2:  # SIGL минимум
            raise NotEnoughDataError(2, len(sfrd))

        sigl = unpack_ushort(sfrd, 0)
        offset = 2

        if len(sfrd) < offset + sigl:
            raise NotEnoughDataError(offset + sigl, len(sfrd))

        sign = sfrd[offset:offset + sigl]
        offset += sigl
        records = sfrd[offset:]

        return cls(sign=sign, records=records)
