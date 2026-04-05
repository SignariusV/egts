"""Базовый пример: создание и парсинг транспортного пакета EGTS."""

import binascii

import egts
from egts import (
    EgtsPacket,
    ServiceType,
    PacketType,
)
from egts.services import (
    AuthService,
    AuthParams,
    TermIdentity,
    VehicleData,
    RecordResponse,
)


def example_create_packet():
    """Создание транспортного пакета с записью авторизации."""
    print("=" * 60)
    print("Создание транспортного пакета")
    print("=" * 60)

    # Создаём подзаписи
    term_id = TermIdentity(
        tid=12345678,  # идентификатор терминала
        flags=TermIdentity.FLAG_IMEI | TermIdentity.FLAG_IMSI,
        imei="860803066448313",
        imsi="250077001715643",
    )

    auth_params = AuthParams(
        fv=1,  # версия протокола
        sv=1,  # версия подсистемы
        md=1,  # метод авторизации
    )

    # Создаём сервисную запись через сервис авторизации
    service = AuthService()
    record = service.create_record([term_id, auth_params], rn=1)

    # Упаковываем запись в SFRD
    sfrd = record.pack()

    # Создаём транспортный пакет
    packet = EgtsPacket(
        pid=1,  # идентификатор пакета
        pt=PacketType.EGTS_PT_APPDATA,  # данные приложения
        sfrd=sfrd,
    )

    # Упаковываем в бинарные данные
    packed = packet.pack()
    hex_str = binascii.hexlify(packed).upper().decode("ascii")
    print(f"Hex пакета: {hex_str}")
    print(f"Длина: {len(packed)} байт")

    return packed


def example_parse_packet(data: bytes):
    """Разбор транспортного пакета из бинарных данных."""
    print()
    print("=" * 60)
    print("Разбор транспортного пакета")
    print("=" * 60)

    hex_str = binascii.hexlify(data).upper().decode("ascii")
    print(f"Входные данные: {hex_str}")

    # Разбираем пакет
    packet = EgtsPacket.unpack(data)

    print(f"Заголовок:")
    print(f"  PRV        : {packet.prv}")
    print(f"  SKID       : {packet.skid}")
    print(f"  PID        : {packet.pid}")
    print(f"  PT         : {packet.pt}")
    print(f"  Длина SFRD : {len(packet.sfrd)} байт")
    print(f"  HCS        : 0x{packet.hcs:02X}")
    print(f"  SFRD CS    : 0x{packet.sfrcs:04X}")
    print(f"\nSFRD (hex): {binascii.hexlify(packet.sfrd).upper().decode('ascii')}")
    print(f"Длина SFRD: {len(packet.sfrd)} байт")


def example_create_response():
    """Создание ответа — RecordResponse."""
    print()
    print("=" * 60)
    print("Создание ответа (RecordResponse)")
    print("=" * 60)

    response = RecordResponse(
        crn=1,      # номер исходной записи
        rst=1,      # тип сервиса-получателя
    )

    service = AuthService()
    record = service.create_record([response], rn=100)
    sfrd = record.pack()

    packet = EgtsPacket(
        pid=1,
        pt=PacketType.EGTS_PT_RESPONSE,  # подтверждение
        sfrd=sfrd,
    )

    packed = packet.pack()
    hex_str = binascii.hexlify(packed).upper().decode("ascii")
    print(f"Hex ответа: {hex_str}")
    print(f"Длина: {len(packed)} байт")

    # Проверяем round-trip
    restored = EgtsPacket.unpack(packed)
    assert restored.sfrd == sfrd, "Round-trip failed!"
    print("Round-trip: OK")


if __name__ == "__main__":
    # 1. Создаём пакет
    packed = example_create_packet()

    # 2. Разбираем его обратно
    example_parse_packet(packed)

    # 3. Создаём ответ
    example_create_response()
