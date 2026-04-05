"""
Сервисы уровня поддержки услуг протокола EGTS.

Модули сервисов:
- base: Базовые классы EgtsSubrecord, EgtsService
- auth: Сервис авторизации (EGTS_AUTH_SERVICE)
- commands: Сервис команд (EGTS_COMMANDS_SERVICE)
- teledata: Сервис телематических данных (EGTS_TELEDATA_SERVICE)
- firmware: Сервис обновления прошивки (EGTS_FIRMWARE_SERVICE)
- ecall: Сервис экстренного вызова (EGTS_ECALL_SERVICE)

Примечание: Подзаписи AccelData (тип 20), RawMsdData (тип 40)
и TrackData (тип 62) принадлежат сервису EGTS_ECALL_SERVICE
согласно таблице 40 ГОСТ 33465-2015 и находятся в модуле ecall.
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
from egts.services.teledata import TeledataService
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
    AccelDataSubrecord,
    RawMsdDataSubrecord,
    TrackDataSubrecord,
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
    # Firmware
    "FirmwareService",
    "ObjectDataHeader",
    "ServicePartData",
    "ServiceFullData",
    # Ecall
    "EcallService",
    "AccelDataStructure",
    "TrackDataStructure",
    "AccelDataSubrecord",
    "RawMsdDataSubrecord",
    "TrackDataSubrecord",
]
