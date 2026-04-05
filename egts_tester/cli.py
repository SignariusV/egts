"""Интерактивное CLI-меню для отправки EGTS-пакетов."""

from __future__ import annotations

import asyncio
import logging
from cmd import Cmd
from datetime import datetime
from typing import Optional

from egts import EgtsPacket, PacketType
from egts.constants import (
    ServiceType,
    CommandType,
    ParameterCode,
)
from egts.types import pack_ushort, pack_byte, pack_string, pack_uint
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
from egts.transport import EgtsResponsePacket

from egts_tester.handler import format_packet

logger = logging.getLogger(__name__)

# Лимит ожидания ответа от сервера (секунды)
_SEND_TIMEOUT = 5


class PacketCounter:
    """Счётчик номеров пакетов/записей для отправки."""

    def __init__(self, start: int = 100):
        self._counter = start

    def next(self) -> int:
        rn = self._counter
        self._counter += 1
        return rn


class EgtsCli(Cmd):
    """Интерактивное CLI для EGTS-тестера."""

    intro = "EGTS Тестер УСВ — введите 'help' для справки"
    prompt = "egts> "

    def print_topics(self, header, cmds, cmdlen, colsep):
        """Переопределить — не выводить стандартные заголовки Cmd."""
        pass

    def __init__(self, server: "EgtsServer", loop: asyncio.AbstractEventLoop):
        super().__init__()
        self._server = server
        self._loop = loop
        self._counter = PacketCounter()

    # =====================================================================
    # Helpers
    # =====================================================================

    def _check_connected(self) -> bool:
        """Проверить подключение и вывести сообщение."""
        if not self._server.is_connected:
            print("Ошибка: нет подключения УСВ!")
            return False
        return True

    def _send_packet(self, packet_bytes: bytes) -> bool:
        """Безопасно отправить пакет из синхронного CLI.

        Использует run_coroutine_threadsafe для корректной работы
        с asyncio loop в другом потоке.
        """
        if not self._check_connected():
            return False
        future = asyncio.run_coroutine_threadsafe(
            self._server.send_packet(packet_bytes),
            self._loop,
        )
        try:
            return future.result(timeout=_SEND_TIMEOUT)
        except Exception as e:
            print(f"Ошибка отправки: {e}")
            return False

    def _make_command_packet(
        self, command_data: bytes, description: str,
    ) -> Optional[bytes]:
        """Создать пакет с командой.

        Args:
            command_data: Тело команды (CD) — ADR + SZ|ACT + CCD + DT.
            description: Описание команды.

        Returns:
            Байты EGTS-пакета или None при ошибке.
        """
        rn = self._counter.next()
        pid = self._counter.next()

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

        print(f"  {description}")
        print(f"  PID={pid}, RN={rn}, SFRD={len(sfrd)} байт")
        return packed

    def _make_command_with_adr(
        self, adr: int, act: int, ccd: int, dt: bytes = b"",
        description: Optional[str] = None,
    ) -> bool:
        """Создать и отправить команду с указанным ADR.

        Args:
            adr: Код параметра (из эталонных данных).
            act: Тип действия (1=запрос, 2=установка).
            ccd: Код подкоманды.
            dt: Данные команды (опционально).
            description: Описание (генерируется автоматически если None).

        Returns:
            True если отправлено.
        """
        command_data = pack_ushort(adr)
        command_data += pack_byte((0 << 4) | act)  # SZ=0
        command_data += pack_ushort(ccd)
        if dt:
            command_data += dt

        if description is None:
            description = f"Команда ADR=0x{adr:04X}, ACT={act}"

        packed = self._make_command_packet(command_data, description)
        if packed is None:
            return False
        return self._send_packet(packed)

    # =====================================================================
    # Команды: запросы данных
    # =====================================================================

    def _cmd_accel(self):
        """Запросить профиль ускорения (ADR=0x1401)."""
        print("\n>>> Запрос профиля ускорения...")
        self._make_command_with_adr(
            adr=ParameterCode.EGTS_REQ_ACCEL_DATA,
            act=1,  # запрос
            ccd=0x0001,
            description="Запрос акселерометра",
        )

    def _cmd_track(self):
        """Запросить траекторию движения (ADR=0x1501)."""
        print("\n>>> Запрос траектории движения...")
        self._make_command_with_adr(
            adr=ParameterCode.EGTS_REQ_TRACK_DATA,
            act=1,  # запрос
            ccd=0x0001,
            description="Запрос траектории",
        )

    def _cmd_apn(self, arg):
        """Установить APN."""
        apn = arg.strip() or "internet"
        print(f"\n>>> Установка APN: {apn!r}")
        dt = pack_string(apn)
        self._make_command_with_adr(
            adr=ParameterCode.EGTS_GPRS_APN,
            act=2,
            ccd=0x0001,
            dt=dt,
            description=f"Установка APN: {apn!r}",
        )

    def _cmd_server_addr(self, arg):
        """Установить адрес сервера."""
        addr_val = arg.strip() or "200.20.2.171:9090"
        print(f"\n>>> Установка адреса сервера: {addr_val!r}")
        dt = pack_string(addr_val)
        self._make_command_with_adr(
            adr=0x0402,
            act=2,
            ccd=0x0001,
            dt=dt,
            description=f"Установка адреса: {addr_val!r}",
        )

    def _cmd_unit_id(self, arg):
        """Установить ID устройства."""
        try:
            unit_id = int(arg.strip()) if arg.strip() else 1
        except ValueError:
            print("Ошибка: unit_id должен быть числом")
            return
        print(f"\n>>> Установка ID устройства: {unit_id}")
        dt = pack_uint(unit_id)
        self._make_command_with_adr(
            adr=ParameterCode.EGTS_UNIT_ID,
            act=2,
            ccd=0x0001,
            dt=dt,
            description=f"Установка UNIT_ID: {unit_id}",
        )

    def _cmd_phone(self, arg):
        """Установить номер телефона."""
        phone = arg.strip() or "+79418100000"
        print(f"\n>>> Установка номера телефона: {phone!r}")
        dt = pack_string(phone)
        self._make_command_with_adr(
            adr=ParameterCode.EGTS_USV_PHONE_NUMBER,
            act=2,
            ccd=0x0001,
            dt=dt,
            description=f"Установка телефона: {phone!r}",
        )

    def _cmd_auth(self):
        """Отправить авторизацию (имитация УСВ)."""
        if not self._check_connected():
            return
        print("\n>>> Отправка авторизации...")
        rn = self._counter.next()
        pid = self._counter.next()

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

        timestamp = datetime.now()
        print(format_packet(packet, timestamp))
        self._send_packet(packed)

    def _cmd_firmware(self, arg):
        """Отправить обновление ПО."""
        if not self._check_connected():
            return
        file_path = arg.strip()
        if not file_path:
            print("Использование: send firmware <путь_к_файлу>")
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
        chunk_size = 65000
        offset = 0
        fragment_num = 0
        total_fragments = (len(fw_data) + chunk_size - 1) // chunk_size

        while offset < len(fw_data):
            chunk = fw_data[offset:offset + chunk_size]
            rn = self._counter.next()
            pid = self._counter.next()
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
            if not self._send_packet(packed):
                print("  Отправка прервана!")
                break

            offset += chunk_size

        print(f">>> Отправлено фрагментов: {fragment_num}")

    def _cmd_response(self, arg):
        """Отправить Response."""
        try:
            rn = int(arg.strip()) if arg.strip() else 1
        except ValueError:
            print("Ошибка: RN должен быть числом")
            return
        print(f"\n>>> Отправка Response (RN={rn})...")
        pid = self._counter.next()
        resp = EgtsResponsePacket(rpid=rn, result_code=0)
        packed = resp.pack()
        if self._send_packet(packed):
            print(f"  Response отправлен: RPID={rn}, Result=OK")

    # =====================================================================
    # Диспетчер команд send
    # =====================================================================

    _SEND_SUBCOMMANDS = {
        "accel":      ("accel",      lambda: self._cmd_accel()),
        "track":      ("track",      lambda: self._cmd_track()),
        "apn":        ("apn",        lambda: self._cmd_apn("")),
        "server_addr":("server_addr", lambda: self._cmd_server_addr("")),
        "unit_id":    ("unit_id",    lambda: self._cmd_unit_id("")),
        "phone":      ("phone",      lambda: self._cmd_phone("")),
        "auth":       ("auth",       lambda: self._cmd_auth()),
        "firmware":   ("firmware",   lambda: None),  # обрабатывается отдельно
        "response":   ("response",   lambda: self._cmd_response("")),
    }

    def do_send(self, arg):
        """Отправить пакет: send <subcommand> [args]"""
        parts = arg.strip().split(None, 1)
        if not parts:
            print("Использование: send <команда> [аргументы]")
            print("Введите 'help' для списка команд")
            return

        subcmd = parts[0].lower()
        subarg = parts[1] if len(parts) > 1 else ""

        if subcmd == "firmware":
            self._cmd_firmware(subarg)
        elif subcmd == "apn":
            self._cmd_apn(subarg)
        elif subcmd == "server_addr":
            self._cmd_server_addr(subarg)
        elif subcmd == "unit_id":
            self._cmd_unit_id(subarg)
        elif subcmd == "phone":
            self._cmd_phone(subarg)
        elif subcmd == "response":
            self._cmd_response(subarg)
        elif subcmd in self._SEND_SUBCOMMANDS:
            self._SEND_SUBCOMMANDS[subcmd][1]()
        else:
            print(f"Неизвестная подкоманда: send {subcmd}")
            print("Введите 'help' для списка команд")

    # =====================================================================
    # Помощь
    # =====================================================================

    _COMMANDS_HELP = [
        ("send accel",            "Запросить профиль ускорения"),
        ("send track",            "Запросить траекторию движения"),
        ("send apn [name]",       "Установить APN (по умолч. internet)"),
        ("send server_addr [addr]", "Установить адрес сервера"),
        ("send unit_id [id]",     "Установить ID устройства"),
        ("send phone [+7..]",     "Установить номер телефона"),
        ("send auth",             "Отправить авторизацию (имитация УСВ)"),
        ("send firmware <file>",  "Отправить обновление ПО"),
        ("send response [rn]",    "Отправить Response вручную"),
        ("status",                "Статус подключения"),
        ("quit",                  "Выйти"),
    ]

    def do_help(self, _arg):
        """Показать список команд."""
        print()
        print("Команды:")
        for cmd, desc in self._COMMANDS_HELP:
            print(f"  {cmd:28s} {desc}")
        print()

    def do_status(self, _arg):
        """Показать статус подключения."""
        print()
        if self._server.is_connected:
            print("Подключение: АКТИВНО")
        else:
            print("Подключение: НЕТ — ожидание УСВ...")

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
