"""Интерактивное CLI-меню для отправки EGTS-пакетов."""

from __future__ import annotations

import asyncio
import logging
import sys
from cmd import Cmd
from datetime import datetime

from egts import EgtsPacket, PacketType, EgtsRecord, RecordFlags
from egts.constants import (
    ServiceType,
    CommandType,
    ParameterCode,
)
from egts.types import pack_ushort, pack_byte, pack_string
from egts.services.auth import (
    AuthService,
    TermIdentity,
    AuthParams,
)
from egts.services.commands import (
    CommandsService,
    CommandData,
)
from egts.services.firmware import (
    FirmwareService,
    ServicePartData,
)

from egts_tester.handler import format_packet, format_sent_response

logger = logging.getLogger(__name__)

# Счётчик номеров пакетов/записей для отправки
_send_counter = 100


def _next_send_rn() -> int:
    """Получить следующий номер записи для отправки."""
    global _send_counter
    rn = _send_counter
    _send_counter += 1
    return rn


def _next_send_pid() -> int:
    """Получить следующий номер пакета для отправки."""
    global _send_counter
    pid = _send_counter
    _send_counter += 1
    return pid


class EgtsCli(Cmd):
    """Интерактивное CLI для EGTS-тестера."""

    intro = "EGTS Тестер УСВ — введите 'help' для справки"
    prompt = "egts> "

    def __init__(self, server):
        super().__init__()
        self._server = server

    # =====================================================================
    # Команды отправки
    # =====================================================================

    def do_send_accel(self, _arg):
        """Запросить профиль ускорения (ADR=0x1401, запрос акселерометра)."""
        print("\n>>> Запрос профиля ускорения...")
        # Тело команды: ADR + SZ|ACT + CCD
        adr = ParameterCode.EGTS_CRASH_RECORD_TIME  # 0x0251 — но для акселя 0x1401
        # Реальный ADR для запроса акселя из эталонных данных:
        adr = 0x1401
        act = 1  # запрос
        ccd = 0x0001

        command_data = pack_ushort(adr)
        command_data += pack_byte((0 << 4) | act)  # SZ=0, ACT=1
        command_data += pack_ushort(ccd)

        packet = self._make_command_packet(
            command_data=command_data,
            description="Запрос акселерометра",
        )
        asyncio.get_event_loop().run_until_complete(
            self._server.send_packet(packet)
        )

    def do_send_track(self, _arg):
        """Запросить траекторию движения (ADR=0x1501)."""
        print("\n>>> Запрос траектории движения...")
        adr = 0x1501
        act = 1  # запрос
        ccd = 0x0001

        command_data = pack_ushort(adr)
        command_data += pack_byte((0 << 4) | act)
        command_data += pack_ushort(ccd)

        packet = self._make_command_packet(
            command_data=command_data,
            description="Запрос траектории",
        )
        asyncio.get_event_loop().run_until_complete(
            self._server.send_packet(packet)
        )

    def do_send_apn(self, arg):
        """Установить APN: send_apn [internet]"""
        apn = arg.strip() or "internet"
        print(f"\n>>> Установка APN: {apn!r}")

        adr = ParameterCode.EGTS_GPRS_APN  # 0x0203
        act = 2  # установка
        ccd = 0x0001

        command_data = pack_ushort(adr)
        command_data += pack_byte((0 << 4) | act)
        command_data += pack_ushort(ccd)
        command_data += pack_string(apn)  # DT — строка с null-терминатором

        packet = self._make_command_packet(
            command_data=command_data,
            description=f"Установка APN: {apn!r}",
        )
        asyncio.get_event_loop().run_until_complete(
            self._server.send_packet(packet)
        )

    def do_send_server_addr(self, arg):
        """Установить адрес сервера: send_server_addr [200.20.2.171:9090]"""
        addr_val = arg.strip() or "200.20.2.171:9090"
        print(f"\n>>> Установка адреса сервера: {addr_val!r}")

        adr = 0x0402  # SERVER_ADDRESS
        act = 2  # установка
        ccd = 0x0001

        command_data = pack_ushort(adr)
        command_data += pack_byte((0 << 4) | act)
        command_data += pack_ushort(ccd)
        command_data += pack_string(addr_val)

        packet = self._make_command_packet(
            command_data=command_data,
            description=f"Установка адреса: {addr_val!r}",
        )
        asyncio.get_event_loop().run_until_complete(
            self._server.send_packet(packet)
        )

    def do_send_unit_id(self, arg):
        """Установить ID устройства: send_unit_id [1]"""
        try:
            unit_id = int(arg.strip()) if arg.strip() else 1
        except ValueError:
            print("Ошибка: unit_id должен быть числом")
            return

        print(f"\n>>> Установка ID устройства: {unit_id}")

        adr = 0x0404  # UNIT_ID
        act = 2  # установка
        ccd = 0x0001

        command_data = pack_ushort(adr)
        command_data += pack_byte((0 << 4) | act)
        command_data += pack_ushort(ccd)
        # DT — UINT в little-endian
        command_data += pack_ushort(unit_id & 0xFFFF)
        command_data += pack_ushort((unit_id >> 16) & 0xFFFF)

        packet = self._make_command_packet(
            command_data=command_data,
            description=f"Установка UNIT_ID: {unit_id}",
        )
        asyncio.get_event_loop().run_until_complete(
            self._server.send_packet(packet)
        )

    def do_send_phone(self, arg):
        """Установить номер телефона: send_phone [+79418100000]"""
        phone = arg.strip() or "+79418100000"
        print(f"\n>>> Установка номера телефона: {phone!r}")

        adr = 0x0D02  # Номер телефона
        act = 2  # установка
        ccd = 0x0001

        command_data = pack_ushort(adr)
        command_data += pack_byte((0 << 4) | act)
        command_data += pack_ushort(ccd)
        command_data += pack_string(phone)

        packet = self._make_command_packet(
            command_data=command_data,
            description=f"Установка телефона: {phone!r}",
        )
        asyncio.get_event_loop().run_until_complete(
            self._server.send_packet(packet)
        )

    def do_send_auth(self, _arg):
        """Отправить пакет авторизации (имитация УСВ)."""
        print("\n>>> Отправка авторизации...")
        rn = _next_send_rn()
        pid = _next_send_pid()

        term_id = TermIdentity(
            tid=12345678,
            flags=TermIdentity.FLAG_IMEI | TermIdentity.FLAG_IMSI,
            imei="860803066448313",
            imsi="250077001715643",
        )
        auth_params = AuthParams(fv=1, sv=1, md=1)

        service = AuthService()
        record = service.create_record([term_id, auth_params], rn=rn)
        sfrd = record.pack()

        packet = EgtsPacket(pid=pid, pt=PacketType.EGTS_PT_APPDATA, sfrd=sfrd)
        packed = packet.pack()

        asyncio.get_event_loop().run_until_complete(
            self._server.send_packet(packed)
        )
        timestamp = datetime.now()
        print(format_packet(packet, timestamp))

    def do_send_firmware(self, arg):
        """Отправить обновление ПО: send_firmware <путь_к_файлу>"""
        file_path = arg.strip()
        if not file_path:
            print("Использование: send_firmware <путь_к_файлу>")
            return

        try:
            with open(file_path, "rb") as f:
                fw_data = f.read()
        except FileNotFoundError:
            print(f"Файл не найден: {file_path}")
            return
        except IOError as e:
            print(f"Ошибка чтения файла: {e}")
            return

        print(f"\n>>> Отправка обновления ПО: {file_path} ({len(fw_data)} байт)")

        # Фрагментируем данные (максимум ~65000 байт на SFRD)
        chunk_size = 65000
        offset = 0
        fragment_num = 0
        total_fragments = (len(fw_data) + chunk_size - 1) // chunk_size

        while offset < len(fw_data):
            chunk = fw_data[offset:offset + chunk_size]
            rn = _next_send_rn()
            pid = _next_send_pid()
            fragment_num += 1

            service = FirmwareService()
            subrecord = ServicePartData(
                id=pid,
                pn=fragment_num,
                epq=total_fragments,
                od=chunk,
            )
            record = service.create_record([subrecord], rn=rn)
            sfrd = record.pack()

            packet = EgtsPacket(pid=pid, pt=PacketType.EGTS_PT_APPDATA, sfrd=sfrd)
            packed = packet.pack()

            print(f"  Фрагмент {fragment_num}/{total_fragments}: {len(chunk)} байт")
            success = asyncio.get_event_loop().run_until_complete(
                self._server.send_packet(packed)
            )
            if not success:
                print("  Отправка прервана!")
                break

            offset += chunk_size

        print(f">>> Отправлено фрагментов: {fragment_num}")

    def do_send_response(self, arg):
        """Отправить Response вручную: send_response [RN]"""
        try:
            rn = int(arg.strip()) if arg.strip() else 1
        except ValueError:
            print("Ошибка: RN должен быть числом")
            return

        print(f"\n>>> Отправка Response (RN={rn})...")
        pid = _next_send_pid()

        # Пакет-подтверждение: PT=0, SFRD = RPID(2) + ResultCode(1)
        from egts.transport import EgtsResponsePacket
        resp = EgtsResponsePacket(rpid=rn, result_code=0)
        packed = resp.pack()

        asyncio.get_event_loop().run_until_complete(
            self._server.send_packet(packed)
        )
        print(f"  Response отправлен: RPID={rn}, Result=OK")

    # =====================================================================
    # Служебные команды
    # =====================================================================

    def do_status(self, _arg):
        """Показать статус подключения."""
        if self._server.is_connected:
            print("\nПодключение: АКТИВНО")
        else:
            print("\nПодключение: НЕТ — ожидание УСВ...")

    def do_quit(self, _arg):
        """Выйти из тестера."""
        print("\nЗавершение работы...")
        return True

    def do_exit(self, _arg):
        """Выйти из тестера."""
        return self.do_quit(_arg)

    def do_EOF(self, _arg):
        """EOF = выход."""
        print()
        return True

    # =====================================================================
    # Внутренние методы
    # =====================================================================

    def _make_command_packet(self, command_data: bytes, description: str) -> bytes:
        """Создать пакет с командой.

        Args:
            command_data: Тело команды (CD) — ADR + SZ|ACT + CCD + DT.
            description: Описание команды (для логирования).

        Returns:
            Байты EGTS-пакета.
        """
        rn = _next_send_rn()
        pid = _next_send_pid()

        cmd = CommandData(
            ct=CommandType.CT_COM,
            cct=0,
            cid=pid,
            sid=1,
            command_data=command_data,
        )

        service = CommandsService()
        record = service.create_record([cmd], rn=rn)
        sfrd = record.pack()

        packet = EgtsPacket(pid=pid, pt=PacketType.EGTS_PT_APPDATA, sfrd=sfrd)
        packed = packet.pack()

        timestamp = datetime.now()
        print(f"  {description}")
        print(f"  PID={pid}, RN={rn}, SFRD={len(sfrd)} байт")

        return packed
