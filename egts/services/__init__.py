"""
Сервисы уровня поддержки услуг протокола EGTS.

Модули сервисов:
- base: Базовые классы EgtsSubrecord, EgtsService
- auth: Сервис авторизации (EGTS_AUTH_SERVICE)
- commands: Сервис команд (EGTS_COMMANDS_SERVICE)
- teledata: Сервис телематических данных (EGTS_TELEDATA_SERVICE)
- firmware: Сервис обновления прошивки (EGTS_FIRMWARE_SERVICE)
- ecall: Сервис экстренного вызова (EGTS_ECALL_SERVICE)
"""

from egts.services.base import EgtsSubrecord, EgtsService, register_subrecord, get_subrecord_class
from egts.services.auth import (
    AuthService,
    RecordResponse,
    TermIdentity,
    ModuleData,
    VehicleData,
    AuthParams,
    AuthInfo,
    ServiceInfo,
    ResultCodeSubrecord,
)
from egts.services.commands import (
    CommandsService,
    CommandResponse,
    CommandData,
)
from egts.services.teledata import (
    TeledataService,
    AccelPoint,
    AccelDataSubrecord,
    TrackPoint,
    TrackDataSubrecord,
    RawMsdDataSubrecord,
)
from egts.services.firmware import (
    FirmwareService,
    ObjectDataHeader,
    ServicePartData,
    ServiceFullData,
)
from egts.services.ecall import (
    EcallService,
    AccelDataStructure,
    TrackDataStructure,
    AccelDataSubrecord as EcallAccelDataSubrecord,
    RawMsdDataSubrecord as EcallRawMsdDataSubrecord,
    TrackDataSubrecord as EcallTrackDataSubrecord,
)

__all__ = [
    # Base
    "EgtsSubrecord",
    "EgtsService",
    "register_subrecord",
    "get_subrecord_class",
    # Auth
    "AuthService",
    "RecordResponse",
    "TermIdentity",
    "ModuleData",
    "VehicleData",
    "AuthParams",
    "AuthInfo",
    "ServiceInfo",
    "ResultCodeSubrecord",
    # Commands
    "CommandsService",
    "CommandResponse",
    "CommandData",
    # Teledata
    "TeledataService",
    "AccelPoint",
    "AccelDataSubrecord",
    "TrackPoint",
    "TrackDataSubrecord",
    "RawMsdDataSubrecord",
    # Firmware
    "FirmwareService",
    "ObjectDataHeader",
    "ServicePartData",
    "ServiceFullData",
    # Ecall
    "EcallService",
    "AccelDataStructure",
    "TrackDataStructure",
    "EcallAccelDataSubrecord",
    "EcallRawMsdDataSubrecord",
    "EcallTrackDataSubrecord",
]
