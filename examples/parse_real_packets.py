"""Разбор реальных пакетов из эталонного набора.

Эталонные пакеты извлечены из Excel-файлов ГОСТ 33465-2015 и сохранены
в docs/packet_examples.json. Этот скрипт последовательно разбирает каждый
пакет, выводя его структуру.
"""

import json
import os
import binascii

from egts import EgtsPacket, PacketType

# Путь к эталонному набору относительно корня проекта
PACKETS_FILE = os.path.join(
    os.path.dirname(__file__), "..", "docs", "packet_examples.json"
)


def load_packets():
    """Загрузить пакеты из JSON-файла."""
    with open(PACKETS_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    packets = []
    for file_info in data["files"]:
        for sheet in file_info["sheets"]:
            packets.append({
                "source": file_info["filename"],
                "sheet": sheet["sheet_name"],
                "hex": sheet["hex"],
                "length": sheet["length_bytes"],
            })
    return packets


PT_NAMES = {
    PacketType.EGTS_PT_RESPONSE: "RESPONSE",
    PacketType.EGTS_PT_APPDATA: "APPDATA",
    PacketType.EGTS_PT_SIGNED_APPDATA: "SIGNED_APPDATA",
}


def parse_packet_info(hex_data: str) -> dict:
    """Разобрать hex-строку в информацию о пакете."""
    raw = bytes.fromhex(hex_data)
    packet = EgtsPacket.unpack(raw)

    info = {
        "prv": packet.prv,
        "pid": packet.pid,
        "pt": PT_NAMES.get(packet.pt, f"unknown({packet.pt})"),
        "sfrd_len": len(packet.sfrd),
        "hcs": packet.hcs,
        "sfrcs": packet.sfrcs,
    }

    return info


def main():
    packets = load_packets()
    print(f"Загружено {len(packets)} пакетов из эталонного набора\n")

    ok_count = 0
    fail_count = 0

    for i, pkt in enumerate(packets):
        hex_data = pkt["hex"]
        print("=" * 70)
        print(f"Пакет #{i + 1}")
        print(f"Источник : {pkt['source']}")
        print(f"Лист     : {pkt['sheet']}")
        print(f"Hex      : {hex_data[:80]}{'...' if len(hex_data) > 80 else ''}")
        print(f"Длина    : {pkt['length']} байт")

        try:
            info = parse_packet_info(hex_data)
            print(f"PRV      : {info['prv']}")
            print(f"PID      : {info['pid']}")
            print(f"PT       : {info['pt']}")
            print(f"SFRD len : {info['sfrd_len']} байт")
            print(f"HCS      : 0x{info['hcs']:02X}")
            print(f"SFRD CS  : 0x{info['sfrcs']:04X}")
            ok_count += 1

        except Exception as e:
            print(f"  ОШИБКА РАЗБОРА: {type(e).__name__}: {e}")
            fail_count += 1

        print()

    print("=" * 70)
    print(f"Итого: {ok_count} успешно, {fail_count} ошибок из {len(packets)} пакетов")


if __name__ == "__main__":
    main()

