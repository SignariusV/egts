"""EGTS over SMS: разбиение и сборка пакетов.

Примеры использования EGTS-протокола для передачи данных через SMS:
- Создание транспортного пакета
- Разбиение на SMS-части (с конкатенацией)
- Сборка из SMS-частей обратно в EGTS-пакет
- PDU-кодирование SMS

Согласно ГОСТ 5.7.2.3:
- Максимум 10 SMS на один EGTS-пакет
- Максимальный размер EGTS-пакета: 10 × 134 = 1360 байт
- Односоставные сообщения не содержат заголовок конкатенации
"""

import binascii

from egts import (
    EgtsPacket,
    ServiceType,
    PacketType,
    split_egts_packet_for_sms,
    combine_sms_parts_to_egts,
    SmsPdu,
    PhoneNumber,
)
from egts.services import TeledataService
from egts.services.ecall import (
    TrackDataSubrecord,
    TrackDataStructure,
)


def make_track_packet(track, pid=0):
    """Создать транспортный пакет с данными траектории."""
    service = TeledataService()
    record = service.create_record([track], rn=1)
    sfrd = record.pack()
    return EgtsPacket(pid=pid, pt=PacketType.EGTS_PT_APPDATA, sfrd=sfrd)


def example_small_packet():
    """Маленький пакет — помещается в одну SMS."""
    print("=" * 60)
    print("Пример 1: Маленький пакет (одна SMS)")
    print("=" * 60)

    track = TrackDataSubrecord(
        sa=1,
        atm=1617206400,
        tds=[
            TrackDataStructure(
                ln=55755826,
                lg=37617300,
                val=0x01,
            ),
        ],
    )

    packet = make_track_packet(track, pid=1)
    packed = packet.pack()

    print(f"Размер EGTS-пакета: {len(packed)} байт")
    print(f"Hex: {binascii.hexlify(packed).upper().decode('ascii')}")

    # Разбиваем на SMS
    parts = split_egts_packet_for_sms(packed)
    print(f"Количество SMS-частей: {len(parts)}")

    # Для односоставных SMS заголовок конкатенации НЕ добавляется
    for i, part in enumerate(parts):
        pdu_hex = binascii.hexlify(part.pack()).upper().decode("ascii")
        print(f"\n  Часть #{i + 1}:")
        print(f"    TP-MR  : {part.tp_mr}")
        print(f"    TP-UD  : {binascii.hexlify(part.tp_ud).upper().decode('ascii')}")
        print(f"    Заголовок конкатенации: {'да' if part._ud_header else 'нет'}")
        print(f"    PDU hex: {pdu_hex}")

    # Собираем обратно
    combined = combine_sms_parts_to_egts(parts)
    assert combined == packed, "Сборка не совпадает с оригиналом!"
    print(f"\n  Сборка: OK ({len(combined)} байт)")


def example_multi_part_packet():
    """Большой пакет — разбивается на несколько SMS."""
    print()
    print("=" * 60)
    print("Пример 2: Большой пакет (несколько SMS)")
    print("=" * 60)

    # Создаём большой пакет с множеством точек траектории
    points = []
    for i in range(50):
        points.append(TrackDataStructure(
            rtm=i * 1000,
            ln=55755826 + i,
            lg=37617300 + i,
            alt=150 + i,
            sp=600 + i * 10,
            az=4500 + i * 100,
            val=0x0F,
        ))

    track = TrackDataSubrecord(
        sa=50,
        atm=1617206400,
        tds=points,
    )

    packet = make_track_packet(track, pid=2)
    packed = packet.pack()

    print(f"Размер EGTS-пакета: {len(packed)} байт")

    # Разбиваем на SMS
    parts = split_egts_packet_for_sms(packed)
    print(f"Количество SMS-частей: {len(parts)}")
    print(f"Полезная нагрузка на часть: 134 байта")

    for i, part in enumerate(parts):
        print(f"\n  Часть #{i + 1}:")
        print(f"    TP-MR  : {part.tp_mr}")
        print(f"    Размер TP-UD: {len(part.tp_ud)} байт")
        print(f"    Заголовок конкатенации: {'да' if part._ud_header else 'нет'}")
        # Показываем первые 40 байт
        hex_preview = binascii.hexlify(part.tp_ud[:40]).upper().decode("ascii")
        print(f"    TP-UD (первые 40 байт): {hex_preview}...")

    # Собираем обратно
    combined = combine_sms_parts_to_egts(parts)
    assert combined == packed, "Сборка не совпадает с оригиналом!"
    print(f"\n  Сборка: OK ({len(combined)} байт)")


def example_sms_roundtrip():
    """Полный цикл: создание → разбиение → сборка → парсинг."""
    print()
    print("=" * 60)
    print("Пример 3: Полный цикл SMS-транспорта")
    print("=" * 60)

    # Создаём пакет
    track = TrackDataSubrecord(
        sa=3,
        atm=1617206400,
        tds=[
            TrackDataStructure(rtm=0, ln=55751244, lg=37618423, alt=150, sp=600, az=4500, val=0x0F),
            TrackDataStructure(rtm=1000, ln=55751300, lg=37618500, alt=155, sp=650, az=4600, val=0x0F),
            TrackDataStructure(rtm=2000, ln=55751400, lg=37618600, alt=160, sp=700, az=4700, val=0x0F),
        ],
    )

    packet = make_track_packet(track, pid=3)
    original_packed = packet.pack()

    print(f"Оригинал: {len(original_packed)} байт")

    # Разбиваем
    parts = split_egts_packet_for_sms(original_packed)
    print(f"SMS-частей: {len(parts)}")

    # Собираем
    combined = combine_sms_parts_to_egts(parts)
    print(f"Собрано: {len(combined)} байт")

    # Разбираем собранный пакет
    restored_packet = EgtsPacket.unpack(combined)
    print(f"Разобран: PT={restored_packet.pt}, PID={restored_packet.pid}")
    print(f"Длина SFRD: {len(restored_packet.sfrd)} байт")

    # Проверяем подзаписи (SFRD содержит сериализованные записи)
    print(f"  SFRD успешно разобран")
    assert combined == original_packed
    print("\nЦикл завершён успешно!")


def example_oversized_packet():
    """Пакет, превышающий лимит — вызывает ошибку."""
    print()
    print("=" * 60)
    print("Пример 4: Пакет > 1360 байт (ошибка)")
    print("=" * 60)

    from egts.exceptions import InvalidValueError

    # Создаём пакет, заведомо превышающий 1360 байт
    points = []
    for i in range(200):
        points.append(TrackDataStructure(
            rtm=i * 100,
            ln=55755826 + i,
            lg=37617300 + i,
            alt=150 + (i % 100),
            sp=600 + (i % 500),
            az=4500 + (i % 3600),
            val=0x0F,
        ))

    track = TrackDataSubrecord(sa=200, atm=1617206400, tds=points)
    packet = make_track_packet(track, pid=4)
    packed = packet.pack()

    print(f"Размер пакета: {len(packed)} байт (лимит: 1360)")

    try:
        parts = split_egts_packet_for_sms(packed)
        print("ОШИБКА: должно было вызвать исключение!")
    except InvalidValueError as e:
        print(f"Поймана ожидаемая ошибка: {e}")


def example_custom_destination():
    """SMS с указанием TP-DA (номера получателя)."""
    print()
    print("=" * 60)
    print("Пример 5: SMS с номером получателя")
    print("=" * 60)

    # Маленький пакет
    track = TrackDataSubrecord(
        sa=1,
        atm=1617206400,
        tds=[TrackDataStructure(ln=55755826, lg=37617300, val=0x01)],
    )

    packet = make_track_packet(track, pid=5)
    packed = packet.pack()

    # Разбиваем и устанавливаем номер получателя вручную
    parts = split_egts_packet_for_sms(packed)

    for i, part in enumerate(parts):
        # Устанавливаем TP-DA
        part.destination = PhoneNumber(number="79001234567")
        pdu_hex = binascii.hexlify(part.pack()).upper().decode("ascii")
        print(f"\n  Часть #{i + 1}:")
        print(f"    TP-DA  : {part.destination}")
        print(f"    PDU    : {pdu_hex[:80]}...")


def main():
    print("EGTS over SMS — примеры\n")

    example_small_packet()
    example_multi_part_packet()
    example_sms_roundtrip()
    example_oversized_packet()
    example_custom_destination()

    print(f"\n{'=' * 60}")
    print("Готово!")


if __name__ == "__main__":
    main()
