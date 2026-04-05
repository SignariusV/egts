"""Создание сервисных записей различных типов.

Примеры создания подзаписей (subrecords) для всех сервисов EGTS:
- AuthService: TermIdentity, AuthParams, VehicleData, AuthInfo
- TeledataService: AccelData, TrackData, RawMsdData
- CommandsService: CommandData
- FirmwareService: ObjectDataHeader, ServicePartData
- EcallService: AccelData, TrackData (структуры ГОСТ)
"""

import binascii

from egts import EgtsPacket, PacketType, CommandType, CommandConfirmType
from egts.services import (
    AuthService,
    TeledataService,
    CommandsService,
    FirmwareService,
    EcallService,
    RecordResponse,
    ResultCodeSubrecord,
    TermIdentity,
    AuthParams,
    VehicleData,
    AuthInfo,
    ModuleData,
    ServiceInfo,
    CommandData,
    ObjectDataHeader,
    ServicePartData,
    AccelDataSubrecord,
    TrackDataSubrecord,
    RawMsdDataSubrecord,
)
from egts.services.ecall import (
    AccelDataStructure,
    TrackDataStructure,
)
from egts.services.firmware import (
    ModuleType,
    ObjectType,
)


def make_packet(service, subrecords, pid=0):
    """Создать транспортный пакет из сервиса и подзаписей."""
    record = service.create_record(subrecords, rn=1)
    sfrd = record.pack()
    return EgtsPacket(pid=pid, pt=PacketType.EGTS_PT_APPDATA, sfrd=sfrd)


def pack_and_show(name: str, packet: EgtsPacket) -> bytes:
    """Упаковать пакет и вывести hex."""
    packed = packet.pack()
    hex_str = binascii.hexlify(packed).upper().decode("ascii")
    print(f"\n{'─' * 50}")
    print(f"{name}")
    print(f"Hex  : {hex_str}")
    print(f"Длина: {len(packed)} байт")
    return packed


def example_term_identity():
    """Идентификация терминала (Таблица 19 ГОСТ)."""
    term_id = TermIdentity(
        tid=12345678,
        flags=TermIdentity.FLAG_IMEI | TermIdentity.FLAG_IMSI,
        imei="860803066448313",
        imsi="250077001715643",
    )
    packet = make_packet(AuthService(), [term_id], pid=1)
    return pack_and_show("TermIdentity — идентификация терминала", packet)


def example_auth_params():
    """Параметры авторизации (Таблица 23 ГОСТ)."""
    auth_params = AuthParams(
        fv=1,   # версия протокола
        sv=1,   # версия подсистемы
        md=1,   # метод авторизации (0 — без аутентификации)
        tl=300, # таймаут жизни соединения (опционально)
    )
    packet = make_packet(AuthService(), [auth_params], pid=2)
    return pack_and_show("AuthParams — параметры авторизации", packet)


def example_vehicle_data():
    """Данные ТС (Таблица 22 ГОСТ)."""
    vehicle = VehicleData(
        vin="D4GP25B038108775",
        vht=1,         # тип ТС
        vpst=1,        # тип энергоносителя
    )
    packet = make_packet(AuthService(), [vehicle], pid=3)
    return pack_and_show("VehicleData — данные ТС", packet)


def example_accel_data():
    """Профиль ускорения (Таблица 40 ГОСТ)."""
    accel = AccelDataSubrecord(
        sa=3,
        atm=1617206400,
        ads=[
            AccelDataStructure(rtm=0, xaav=100, yaav=0, zaav=980),
            AccelDataStructure(rtm=100, xaav=150, yaav=-10, zaav=985),
            AccelDataStructure(rtm=200, xaav=200, yaav=-20, zaav=990),
        ],
    )
    packet = make_packet(TeledataService(), [accel], pid=10)
    return pack_and_show("AccelData — профиль ускорения", packet)


def example_track_data():
    """Данные траектории (Таблица 45 ГОСТ)."""
    track = TrackDataSubrecord(
        sa=2,
        atm=1617206400,
        tds=[
            TrackDataStructure(
                rtm=0, ln=55755826, lg=37617300,
                alt=150, sp=600, az=4500, val=0x0F,
            ),
            TrackDataStructure(
                rtm=1000, ln=55755900, lg=37617400,
                alt=155, sp=650, az=4600, val=0x0F,
            ),
        ],
    )
    packet = make_packet(TeledataService(), [track], pid=11)
    return pack_and_show("TrackData — данные траектории", packet)


def example_track_data_minimal():
    """Минимальные данные траектории (только LN + LG + Val)."""
    track = TrackDataSubrecord(
        sa=1,
        atm=1617206400,
        tds=[TrackDataStructure(ln=55755826, lg=37617300, val=0x01)],
    )
    packet = make_packet(TeledataService(), [track], pid=12)
    return pack_and_show("TrackData (минимальный) — только координаты", packet)


def example_command_data():
    """Команда конфигурации (Таблица 28 ГОСТ)."""
    cmd = CommandData(
        ct=CommandType.CT_COM,
        cct=CommandConfirmType.CC_OK,
        cid=1,
        sid=100,
        acfe=True,
        ac=b"\x01\x02",
        chsfe=True,
        command_data=b"apn.internet.ru",
    )
    packet = make_packet(CommandsService(), [cmd], pid=20)
    return pack_and_show("CommandData — команда конфигурации", packet)


def example_raw_msd_data():
    """Необработанные данные MSD (Таблица 40 ГОСТ)."""
    raw_msd = RawMsdDataSubrecord(
        fm=1,
        msd=b"\x01\x02\x03\x04\x05",
    )
    packet = make_packet(TeledataService(), [raw_msd], pid=30)
    return pack_and_show("RawMsdData — необработанные данные MSD", packet)


def example_object_data_header():
    """Заголовок объектных данных (Таблица 37 ГОСТ)."""
    header = ObjectDataHeader(
        oa=1,
        ot=ObjectType.OT_FIRMWARE,
        mt=ModuleType.MT_USV,
        cmi=1,
        ver=0x0201,  # v2.1
        fn="firmware_v2.1.bin",
    )
    packet = make_packet(FirmwareService(), [header], pid=40)
    return pack_and_show("ObjectDataHeader — заголовок объектных данных", packet)


def example_service_part_data():
    """Фрагмент данных сервиса (Таблица 36 ГОСТ)."""
    part_data = ServicePartData(
        id=1,
        pn=1,
        epq=10,
        od=b"\xDE\xAD\xBE\xEF",
    )
    packet = make_packet(FirmwareService(), [part_data], pid=41)
    return pack_and_show("ServicePartData — фрагмент данных сервиса", packet)


def example_record_response():
    """Ответ на запись (Таблица 10 ГОСТ)."""
    response = RecordResponse(
        crn=1,
        rst=1,
    )
    packet = make_packet(AuthService(), [response], pid=50)
    return pack_and_show("RecordResponse — ответ на запись", packet)


def example_result_code():
    """Код результата (Таблица 8 ГОСТ)."""
    result = ResultCodeSubrecord(
        result_code=0,
    )
    packet = make_packet(AuthService(), [result], pid=51)
    return pack_and_show("ResultCode — код результата", packet)


def main():
    print("Создание сервисных записей EGTS")
    print("=" * 60)

    examples = [
        example_term_identity,
        example_auth_params,
        example_vehicle_data,
        example_accel_data,
        example_track_data,
        example_track_data_minimal,
        example_command_data,
        example_raw_msd_data,
        example_object_data_header,
        example_service_part_data,
        example_record_response,
        example_result_code,
    ]

    for example in examples:
        try:
            example()
        except Exception as e:
            print(f"\n{'─' * 50}")
            print(f"{example.__name__} — ОШИБКА: {e}")
            import traceback
            traceback.print_exc()

    print(f"\n{'=' * 60}")
    print("Готово!")


if __name__ == "__main__":
    main()
