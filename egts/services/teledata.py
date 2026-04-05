"""
Сервис телематических данных протокола EGTS (ГОСТ 33465-2015).

Модуль содержит сервис телематических данных (EGTS_TELEDATA_SERVICE).
Подзаписи для eCall (AccelData, TrackData, RawMsdData) находятся в
модуле egts.services.ecall и зарегистрированы на EGTS_ECALL_SERVICE
согласно таблице 40 ГОСТ 33465-2015.
"""

from __future__ import annotations

from egts.constants import ServiceType
from egts.services.base import EgtsService


class TeledataService(EgtsService):
    """
    Сервис телематических данных (EGTS_TELEDATA_SERVICE).

    ГОСТ 33465-2015.
    """

    @property
    def SERVICE_TYPE(self) -> ServiceType:
        return ServiceType.EGTS_TELEDATA_SERVICE
