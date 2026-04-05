"""Обработка входящих EGTS-пакетов и авто-ответов."""

from __future__ import annotations

import logging
import threading
from datetime import datetime
from typing import Optional

from egts import EgtsPacket, PacketType, EgtsRecord
from egts.constants import (
    ServiceType,
    ResultCode,
    AuthSubrecordType,
    CommandSubrecordType,
    EcallSubrecordType,
    FirmwareSubrecordType,
)
from egts.services.auth import (
    AuthService,
    RecordResponse,
    ResultCodeSubrecord,
    TermIdentity,
    AuthParams,
    ModuleData,
    VehicleData,
    AuthInfo,
    ServiceInfo,
)
from egts.services.commands import (
    CommandsService,
    CommandResponse,
    CommandData,
)
from egts.services.ecall import EcallService
from egts.services.firmware import FirmwareService

logger = logging.getLogger(__name__)

# Счётчик номеров записей для ответов (#10 thread-safe)
_record_counter = 1
_record_counter_lock = threading.Lock()


def _next_rn() -> int:
    """Получить следующий номер записи."""
    global _record_counter
    with _record_counter_lock:
        rn = _record_counter
        _record_counter += 1
    return rn


# =============================================================================
# Форматированный вывод пакетов
# =============================================================================

_SERVICE_NAMES = {
    ServiceType.EGTS_AUTH_SERVICE: "AuthService",
    ServiceType.EGTS_TELEDATA_SERVICE: "TeledataService",
    ServiceType.EGTS_COMMANDS_SERVICE: "CommandsService",
    ServiceType.EGTS_FIRMWARE_SERVICE: "FirmwareService",
    ServiceType.EGTS_ECALL_SERVICE: "EcallService",
}

_PT_NAMES = {
    PacketType.EGTS_PT_RESPONSE: "RESPONSE",
    PacketType.EGTS_PT_APPDATA: "APPDATA",
    PacketType.EGTS_PT_SIGNED_APPDATA: "SIGNED_APPDATA",
}


def _service_name(st: int) -> str:
    try:
        return _SERVICE_NAMES[ServiceType(st)]
    except (ValueError, KeyError):
        return f"Unknown({st})"


def _format_subrecord(subrecord) -> list[str]:
    """Форматировать подзапись в читаемый вид."""
    lines = [f"      [{subrecord._SUBRECORD_TYPE}] {subrecord.__class__.__name__}"]
    for key, val in subrecord.__dict__.items():
        if key.startswith("_"):
            continue
        lines.append(f"          {key.upper():12s}: {val!r}")
    return lines


def format_packet(packet: EgtsPacket, timestamp: datetime) -> str:
    """Отформатировать пакет для вывода пользователю."""
    sep = "=" * 60
    lines = [
        sep,
        f"Входящий пакет ({timestamp.strftime('%Y-%m-%d %H:%M:%S.%f')})",
        sep,
        f"  PID        : {packet.pid}",
        f"  PT         : {_PT_NAMES.get(packet.pt, str(int(packet.pt)))} ({int(packet.pt)})",
        f"  Длина SFRD : {len(packet.sfrd)} байт",
        f"  RTE        : {packet.rte}",
    ]

    if packet.rte:
        lines.append(f"  PRA        : {packet.pra}")
        lines.append(f"  RCA        : {packet.rca}")
        lines.append(f"  TTL        : {packet.ttl}")

    lines.append("")

    # Разбираем записи
    offset = 0
    record_num = 0
    while offset < len(packet.sfrd):
        if offset + 2 > len(packet.sfrd):
            break
        try:
            record, offset = EgtsRecord.unpack(packet.sfrd, offset)
        except Exception as e:
            lines.append(f"  Ошибка разбора записи: {e}")
            break

        record_num += 1
        lines.append(f"  Запись #{record_num}:")
        lines.append(f"    RN  : {record.rn}")
        lines.append(f"    SST : {_service_name(record.sst)} ({record.sst})")
        lines.append(f"    RST : {_service_name(record.rst)} ({record.rst})")
        if record.oid is not None:
            lines.append(f"    OID : {record.oid}")
        if record.evid is not None:
            lines.append(f"    EVID: {record.evid}")
        if record.tm is not None:
            lines.append(f"    TM  : {record.tm}")

        # Разбираем подзаписи
        subrecords = _parse_subrecords(record)
        if subrecords:
            lines.append(f"    Подзаписи:")
            for sr in subrecords:
                lines.extend(_format_subrecord(sr))
        lines.append("")

    lines.append(sep)
    return "\n".join(lines)


def _parse_subrecords(record: EgtsRecord) -> list:
    """Разобрать подзаписи из записи."""
    sst = record.sst
    try:
        st = ServiceType(sst)
    except ValueError:
        return []

    services = {
        ServiceType.EGTS_AUTH_SERVICE: AuthService(),
        ServiceType.EGTS_COMMANDS_SERVICE: CommandsService(),
        ServiceType.EGTS_ECALL_SERVICE: EcallService(),
        ServiceType.EGTS_FIRMWARE_SERVICE: FirmwareService(),
        ServiceType.EGTS_TELEDATA_SERVICE: None,  # Нет подзаписей в текущей реализации
    }

    service = services.get(st)
    if service is None:
        return []

    try:
        return service.parse_record(record)
    except Exception as e:
        logger.debug(f"Ошибка разбора подзаписей сервиса {st}: {e}")
        return []


# =============================================================================
# Генерация авто-ответов
# =============================================================================

def _get_response_service(sst: int):
    """Получить сервис для формирования ответа по типу сервиса записи."""
    from egts.constants import ServiceType
    from egts.services.firmware import FirmwareService
    from egts.services.ecall import EcallService
    from egts.services.commands import CommandsService

    mapping = {
        ServiceType.EGTS_AUTH_SERVICE: AuthService,
        ServiceType.EGTS_COMMANDS_SERVICE: CommandsService,
        ServiceType.EGTS_FIRMWARE_SERVICE: FirmwareService,
        ServiceType.EGTS_ECALL_SERVICE: EcallService,
        ServiceType.EGTS_TELEDATA_SERVICE: AuthService,  # Теледанные без подзаписей
    }
    try:
        return mapping[ServiceType(sst)]()
    except (ValueError, KeyError):
        # (#9) Неизвестный тип — не отправлять ответ
        logger.debug(f"Неизвестный тип сервиса {sst} — ответ не сформирован")
        return None


def generate_response(packet: EgtsPacket, record_rn: int,
                    record_sst: int) -> Optional[bytes]:
    """Сгенерировать авто-ответ на входящий пакет.

    Args:
        packet: Входящий пакет.
        record_rn: Номер записи, на которую отвечаем.
        record_sst: Тип сервиса записи.

    Returns:
        Байты ответа или None (если ответ не нужен).
    """
    if packet.pt == PacketType.EGTS_PT_RESPONSE:
        # На Response не отвечаем
        return None

    rn = _next_rn()

    # Формируем RecordResponse + ResultCode
    response = RecordResponse(crn=record_rn, rst=record_sst)
    result = ResultCodeSubrecord(result_code=ResultCode.EGTS_PC_OK)

    # Используем сервис, соответствующий типу записи (#2, #9)
    service = _get_response_service(record_sst)
    if service is None:
        return None  # (#9) Неизвестный сервис — не отвечаем

    record = service.create_record([response, result], rn=rn)
    sfrd = record.pack()

    reply = EgtsPacket(
        pid=rn,
        pt=PacketType.EGTS_PT_APPDATA,
        sfrd=sfrd,
    )

    packed = reply.pack()
    return packed


def format_sent_response(reply_bytes: bytes) -> str:
    """Форматировать отправленный ответ для вывода."""
    sep = "-" * 60
    try:
        packet = EgtsPacket.unpack(reply_bytes)
        lines = [
            sep,
            ">>> Авто-ответ отправлен:",
            f"    PID : {packet.pid}",
            f"    PT  : {int(packet.pt)}",
            f"    SFRD: {len(packet.sfrd)} байт",
            sep,
        ]
        return "\n".join(lines)
    except Exception:
        return f"{sep}\n>>> Авто-ответ отправлен ({len(reply_bytes)} байт)\n{sep}"
