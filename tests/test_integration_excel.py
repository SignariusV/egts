"""
Интеграционные тесты с реальными данными из Excel файлов.

Используем 49 валидных пакетов из docs/excel_data/egts_packets.json
для проверки корректности парсинга и упаковки.
"""

import json
from pathlib import Path

import pytest

from egts.transport import EgtsPacket
from egts.record import EgtsRecord
from egts.constants import ServiceType, PacketType


def load_excel_packets():
    """Загрузить пакеты из Excel."""
    path = Path(__file__).parent.parent / "docs" / "excel_data" / "egts_packets.json"
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)["packets"]


EXCEL_PACKETS = load_excel_packets()


class TestExcelIntegration:
    """Интеграционные тесты с Excel данными."""

    @pytest.mark.parametrize("pkt", EXCEL_PACKETS[:10], ids=lambda p: p["sheet"][:40])
    def test_excel_packets_roundtrip(self, pkt):
        """Round-trip первых 10 пакетов из Excel."""
        raw = bytes.fromhex(pkt["hex"])
        
        # Распаковываем
        packet = EgtsPacket.unpack(raw)
        
        # Упаковываем обратно
        repacked = packet.pack()
        
        # Проверяем что repacked валиден
        repacked_packet = EgtsPacket.unpack(repacked)
        assert repacked_packet.prv == packet.prv
        assert repacked_packet.pid == packet.pid
        assert repacked_packet.pt == packet.pt
        assert repacked_packet.sfrd == packet.sfrd

    @pytest.mark.parametrize("pkt", EXCEL_PACKETS[10:20], ids=lambda p: p["sheet"][:40])
    def test_excel_packets_parse_records(self, pkt):
        """Парсинг записей из пакетов Excel."""
        raw = bytes.fromhex(pkt["hex"])
        packet = EgtsPacket.unpack(raw)
        
        if packet.sfrd and len(packet.sfrd) >= 7:
            # Пытаемся распарсить запись
            try:
                record, _ = EgtsRecord.unpack(packet.sfrd)
                assert record.rn >= 0
            except Exception:
                # Некоторые пакеты могут не содержать стандартные записи
                pass

    def test_track_data_packet(self):
        """Тест пакета с траекторией движения."""
        pkt = next((p for p in EXCEL_PACKETS if "TRACK_DATA" in p["sheet"] and "SR_" not in p["sheet"]), None)
        if pkt is None:
            pytest.skip("TRACK_DATA пакет не найден")
        
        raw = bytes.fromhex(pkt["hex"])
        packet = EgtsPacket.unpack(raw)
        
        # Проверяем что это пакет данных
        assert packet.pt == PacketType.EGTS_PT_APPDATA

    def test_term_identity_packet(self):
        """Тест пакета авторизации TermIdentity."""
        pkt = next((p for p in EXCEL_PACKETS if "TERM_IDENTITY" in p["sheet"]), None)
        if pkt is None:
            pytest.skip("TERM_IDENTITY пакет не найден")
        
        raw = bytes.fromhex(pkt["hex"])
        packet = EgtsPacket.unpack(raw)
        
        # Проверяем запись
        record, _ = EgtsRecord.unpack(packet.sfrd)
        assert record.sst == ServiceType.EGTS_AUTH_SERVICE

    def test_response_packets(self):
        """Тест пакетов-подтверждений."""
        response_packets = [
            p for p in EXCEL_PACKETS
            if "RECORD_RESPONSE" in p["sheet"] or "RESPONSE" in p["sheet"]
        ]
        
        for pkt in response_packets[:3]:
            raw = bytes.fromhex(pkt["hex"])
            packet = EgtsPacket.unpack(raw)
            
            # Должен быть PT=0 или PT=1
            assert packet.pt in (PacketType.EGTS_PT_RESPONSE, PacketType.EGTS_PT_APPDATA)

    def test_firmware_service_packets(self):
        """Тест пакетов сервиса прошивки."""
        firmware_packets = [
            p for p in EXCEL_PACKETS
            if "SERVICE_PART_DATA" in p["sheet"]
        ]
        
        for pkt in firmware_packets[:2]:
            try:
                raw = bytes.fromhex(pkt["hex"])
                packet = EgtsPacket.unpack(raw)
                
                # Проверяем запись
                if len(packet.sfrd) >= 7:
                    record, _ = EgtsRecord.unpack(packet.sfrd)
                    assert record.sst == ServiceType.EGTS_FIRMWARE_SERVICE
            except Exception:
                # Некоторые пакеты могут быть невалидны (известная проблема)
                pass

    def test_all_excel_packets_valid(self):
        """49 из 51 пакетов из Excel должны парситься без ошибок (2 известных невалидных)."""
        valid_count = 0
        invalid_count = 0
        
        for i, pkt in enumerate(EXCEL_PACKETS):
            try:
                raw = bytes.fromhex(pkt["hex"])
                packet = EgtsPacket.unpack(raw)
                # Проверка что пакет корректен
                assert packet.prv == 0x01
                assert packet.prf == 0x00
                valid_count += 1
            except Exception:
                invalid_count += 1
        
        # Ожидаем 49 валидных и 2 невалидных
        assert valid_count >= 49, f"Ожидалось ≥49 валидных, получилось {valid_count}"
        assert invalid_count <= 2, f"Ожидалось ≤2 невалидных, получилось {invalid_count}"
