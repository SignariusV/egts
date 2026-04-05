"""
SMS PDU кодирование/декодирование для EGTS протокола.

ГОСТ 33465-2015, раздел 5.7, таблицы 8-12.

Модуль обеспечивает передачу EGTS пакетов через SMS в режиме PDU.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum
from typing import Optional

from .types import (
    pack_byte,
    unpack_byte,
)
from .exceptions import InvalidValueError


class TPMessageType(IntEnum):
    """Тип сообщения SMS (TP-MTI)."""
    SMS_DELIVER = 0x00  # От SMSC к MS
    SMS_SUBMIT = 0x01   # От MS к SMSC
    SMS_STATUS_REPORT = 0x02  # Отчёт о статусе


class AddressTON(IntEnum):
    """Type Of Number."""
    UNKNOWN = 0x00
    INTERNATIONAL = 0x01
    NATIONAL = 0x02
    NETWORK_SPECIFIC = 0x03
    SUBSCRIBER_NUMBER = 0x04
    ALPHANUMERIC = 0x05
    ABBREVIATED = 0x06
    RESERVED = 0x07


class AddressNPI(IntEnum):
    """Numbering Plan Identification."""
    UNKNOWN = 0x00
    ISDN = 0x01
    DATA = 0x03
    TELEX = 0x04
    NATIONAL = 0x08


class ValidityPeriodFormat(IntEnum):
    """Формат периода действия (TP-VPF)."""
    NOT_PRESENT = 0x00  # TP-VP отсутствует
    RELATIVE = 0x02     # Относительный (1 байт)
    ENHANCED = 0x01     # Улучшенный (7 байт)
    ABSOLUTE = 0x03     # Абсолютный (7 байт)


@dataclass
class PhoneNumber:
    """
    Номер телефона в формате GSM 03.40.
    
    Атрибуты:
        number: Строка номера (цифры, '+' для международных).
        ton: Type Of Number.
        npi: Numbering Plan Identification.
    """
    number: str = ""
    ton: AddressTON = AddressTON.INTERNATIONAL
    npi: AddressNPI = AddressNPI.ISDN

    def encode(self) -> bytes:
        """
        Закодировать номер в формат GSM PDU.
        
        Returns:
            Байты закодированного номера.
        """
        # Убираем '+' и пробелы
        digits = self.number.replace("+", "").replace(" ", "")

        # Валидация: только hex-символы
        if not all(c in "0123456789ABCDEFabcdef" for c in digits):
            raise InvalidValueError("phone_number", self.number, "цифры, '+' и пробелы")
        
        # Если номер нечётной длины, добавляем 'F' в конец
        if len(digits) % 2 != 0:
            digits += "F"
        
        # Свапим полубайты (semi-octet representation)
        # "123456" -> "214365"
        swapped = ""
        for i in range(0, len(digits), 2):
            swapped += digits[i + 1] + digits[i]
        
        # Тип адреса
        addr_type = ((self.ton & 0x07) << 4) | (self.npi & 0x0F)
        
        return bytes([addr_type]) + bytes.fromhex(swapped)

    @classmethod
    def decode(cls, data: bytes, length_bytes: int) -> tuple[PhoneNumber, int]:
        """
        Раскодировать номер из формата GSM PDU.
        
        Args:
            data: Байты с номером.
            length_bytes: Длина в байтах (включая байт типа).
            
        Returns:
            Кортеж (номер, потреблённые байты).
        """
        if length_bytes < 1:
            return cls(), 0
        
        addr_type = data[0]
        ton = AddressTON((addr_type >> 4) & 0x07)
        npi = AddressNPI(addr_type & 0x0F)
        
        # Декодируем semi-octet
        hex_str = data[1:length_bytes].hex()
        digits = ""
        for i in range(0, len(hex_str), 2):
            digits += hex_str[i + 1] + hex_str[i]
        
        # Убираем 'F' или 'f' в конце если есть
        digits = digits.rstrip("Ff")
        
        # Добавляем '+' для международных номеров
        if ton == AddressTON.INTERNATIONAL and not digits.startswith("+"):
            digits = "+" + digits
        
        return cls(number=digits, ton=ton, npi=npi), length_bytes


@dataclass
class SmsPdu:
    """
    SMS PDU сообщение для EGTS.
    
    ГОСТ 33465-2015, таблица 8.
    
    Атрибуты:
        smsc: Номер SMSC (если None — используется SMSC SIM-карты).
        tp_mr: Message Reference (идентификатор сообщения).
        destination: Номер получателя.
        tp_pid: Protocol Identifier (должен быть 0x00).
        tp_dcs: Data Coding Scheme (0x04 для 8-битной кодировки).
        tp_vp: Validity Period (опционально).
        tp_ud: User Data (данные EGTS пакета).
        tp_srr: Status Report Request.
        tp_rp: Reply Path.
    """
    smsc: Optional[PhoneNumber] = None
    tp_mr: int = 0
    destination: Optional[PhoneNumber] = None
    tp_pid: int = 0x00
    tp_dcs: int = 0x04  # 8-bit data
    tp_vp: Optional[int] = None
    tp_ud: bytes = b""
    tp_srr: bool = False
    tp_rp: bool = False
    _ud_header: bytes = b""  # Внутренний параметр для конкатенации (TP_UD_HEADER)

    def _encode_first_octet(self, has_srr: bool, vpf: ValidityPeriodFormat,
                           has_udhi: bool, mt: TPMessageType, has_rp: bool) -> int:
        """
        Закодировать первый октет TPDU.
        
        | TP-RP | TP-UDHI | TP-SRR | TP-VPF | TP-RD | TP-MTI |
        """
        return (
            ((1 if has_rp else 0) << 7) |
            ((1 if has_udhi else 0) << 6) |
            ((1 if has_srr else 0) << 5) |
            ((vpf & 0x03) << 3) |
            (0 << 2) |  # TP-RD = 0
            (mt & 0x03)
        )

    def pack(self) -> bytes:
        """
        Упаковать SMS PDU.

        Returns:
            Байты PDU сообщения.
        """
        result = b""

        # === SMSC ===
        if self.smsc and self.smsc.number:
            smsc_encoded = self.smsc.encode()
            # Длина = количество октетов адреса (без байта типа)
            smsc_len = len(smsc_encoded)
            result += pack_byte(smsc_len)
            result += smsc_encoded
        else:
            # SMSC не указан — длина 0 (используется SMSC SIM)
            result += pack_byte(0)

        # === TPDU ===
        vpf = ValidityPeriodFormat.NOT_PRESENT
        if self.tp_vp is not None:
            vpf = ValidityPeriodFormat.RELATIVE

        has_rp = self.tp_rp
        has_udhi = len(self._ud_header) > 0

        # TP-UDL = длина данных + длина заголовка (если есть)
        tp_udl = len(self._ud_header) + len(self.tp_ud)

        first_octet = self._encode_first_octet(
            has_srr=self.tp_srr,
            vpf=vpf,
            has_udhi=has_udhi,
            mt=TPMessageType.SMS_SUBMIT,
            has_rp=has_rp,
        )
        result += pack_byte(first_octet)

        # TP-MR
        result += pack_byte(self.tp_mr)

        # TP-DA (Destination Address)
        if self.destination:
            da_encoded = self.destination.encode()
            # Длина в сими-октетах (цифрах)
            da_len = len(self.destination.number.replace("+", ""))
            result += pack_byte(da_len)
            result += da_encoded
        else:
            result += pack_byte(0)
            result += pack_byte(0)

        # TP-PID
        result += pack_byte(self.tp_pid)

        # TP-DCS
        result += pack_byte(self.tp_dcs)

        # TP-VP (опционально)
        if self.tp_vp is not None:
            result += pack_byte(self.tp_vp)

        # TP-UDL (User Data Length) — длина в байтах для 8-bit
        result += pack_byte(tp_udl)

        # TP-UD (User Data) — заголовок + данные
        result += self._ud_header
        result += self.tp_ud

        return result

    @classmethod
    def unpack(cls, data: bytes) -> SmsPdu:
        """
        Распаковать SMS PDU.
        
        Args:
            data: Байты PDU.
            
        Returns:
            Распакованное SMS PDU.
        """
        offset = 0
        
        # SMSC
        smsc_al = unpack_byte(data, offset)
        offset += 1
        
        smsc = None
        if smsc_al > 0:
            smsc, consumed = PhoneNumber.decode(data[offset:], smsc_al)
            offset += consumed
        
        # TPDU
        first_octet = unpack_byte(data, offset)
        offset += 1

        # Извлекаем флаги (некоторые используются, некоторые нет)
        tp_rp = bool((first_octet >> 7) & 0x01)
        tp_srr = bool((first_octet >> 5) & 0x01)
        tp_vpf = ValidityPeriodFormat((first_octet >> 3) & 0x03)
        
        # TP-MR
        tp_mr = unpack_byte(data, offset)
        offset += 1
        
        # TP-DA
        tp_da_l = unpack_byte(data, offset)
        offset += 1
        
        destination = None
        if tp_da_l > 0:
            # Определяем длину в байтах
            # Длина в битах = tp_da_l, округляем до байт
            da_byte_len = (tp_da_l + 1) // 2 + 1  # +1 для байта типа
            destination, consumed = PhoneNumber.decode(data[offset:], da_byte_len)
            offset += consumed
        
        # TP-PID
        tp_pid = unpack_byte(data, offset)
        offset += 1
        
        # TP-DCS
        tp_dcs = unpack_byte(data, offset)
        offset += 1
        
        # TP-VP (опционально)
        tp_vp = None
        if tp_vpf == ValidityPeriodFormat.RELATIVE:
            tp_vp = unpack_byte(data, offset)
            offset += 1
        
        # TP-UDL
        tp_udl = unpack_byte(data, offset)
        offset += 1
        
        # TP-UD
        tp_ud = data[offset:offset + tp_udl]
        
        return cls(
            smsc=smsc,
            tp_mr=tp_mr,
            destination=destination,
            tp_pid=tp_pid,
            tp_dcs=tp_dcs,
            tp_vp=tp_vp,
            tp_ud=tp_ud,
            tp_srr=tp_srr,
            tp_rp=tp_rp,
        )


def _concatenation_header(csmrn: int, mnsm: int, sncsm: int) -> bytes:
    """
    Создать TP_UD_HEADER для конкатенированного SMS.

    Таблица 12 ГОСТ: CSMRN + MNSM + SNCSM.
    Формат: LUDH(1) + IEI(1) + LIE(1) + IED(3) = 6 байт.

    Args:
        csmrn: Номер конкатенируемого сообщения.
        mnsm: Общее число частей.
        sncsm: Номер текущей части.

    Returns:
        Байты заголовка конкатенации.
    """
    return bytes([
        0x05,  # LUDH — длина заголовка (5 байт без LUDH)
        0x00,  # IEI = 0x00 (concatenated short message)
        0x03,  # LIE — длина данных информационного элемента (3 байта)
        csmrn & 0xFF,  # CSMRN
        mnsm & 0xFF,   # MNSM
        sncsm & 0xFF,  # SNCSM
    ])


# Максимальный размер TP_UD для конкатенированного SMS
# 140 (макс TP_UD) - 6 (TP_UD_HEADER) = 134 байта
_CONCAT_SMS_PAYLOAD_SIZE = 134


def split_egts_packet_for_sms(packet: bytes, max_pdu_size: int = 1360) -> list[SmsPdu]:
    """
    Разбить EGTS пакет на SMS сообщения с конкатенацией.

    Согласно ГОСТ (раздел 5.7.2.3):
    - Максимальный размер одного EGTS пакета через SMS = 1360 байт
    - Используется механизм конкатенации SMS (таблица 12)
    - Каждая часть содержит TP_UD_HEADER с CSMRN/MNSM/SNCSM
    - Размер данных на часть = 140 - 6 = 134 байта

    Args:
        packet: Байты EGTS пакета.
        max_pdu_size: Максимальный размер EGTS пакета через SMS (по умолчанию 1360).

    Returns:
        Список SMS PDU с частями пакета.
    """
    # Ограничиваем общий размер пакета
    if len(packet) > max_pdu_size:
        raise InvalidValueError(
            "packet_size", len(packet),
            f"превышает max_pdu_size={max_pdu_size}. "
            f"Согласно ГОСТ 5.7.2.3, максимум = 10 × 134 = 1360 байт"
        )

    chunks = []
    total_parts = (len(packet) + _CONCAT_SMS_PAYLOAD_SIZE - 1) // _CONCAT_SMS_PAYLOAD_SIZE
    offset = 0
    tp_mr = 1
    csmrn = tp_mr  # CSMRN = одинаковый для всех частей

    for i in range(total_parts):
        chunk = packet[offset:offset + _CONCAT_SMS_PAYLOAD_SIZE]
        sncsm = i + 1  # SNCSM = номер текущей части (1-based)

        # Заголовок конкатенации только для многосоставных сообщений
        if total_parts > 1:
            ud_header = _concatenation_header(csmrn, total_parts, sncsm)
        else:
            ud_header = b""

        pdu = SmsPdu(
            tp_mr=tp_mr,
            destination=PhoneNumber(number="112", ton=AddressTON.INTERNATIONAL),
            tp_ud=chunk,
            _ud_header=ud_header,  # внутренний параметр для pack
        )
        chunks.append(pdu)

        offset += _CONCAT_SMS_PAYLOAD_SIZE
        tp_mr += 1

    return chunks


def combine_sms_parts_to_egts(parts: list[SmsPdu]) -> bytes:
    """
    Собрать EGTS пакет из SMS частей с конкатенацией.

    Args:
        parts: Список SMS PDU.

    Returns:
        Полный EGTS пакет.
    """
    if not parts:
        return b""

    # Сортируем по TP-MR
    sorted_parts = sorted(parts, key=lambda p: p.tp_mr)

    result = b""
    for part in sorted_parts:
        result += part.tp_ud

    return result
