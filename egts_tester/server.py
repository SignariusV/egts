"""Asyncio TCP-сервер для приёма EGTS-пакетов от УСВ."""

from __future__ import annotations

import asyncio
import logging
from datetime import datetime
from typing import Optional, Callable

from egts import EgtsPacket, PacketType
from egts.constants import MAX_PACKET_SIZE

from egts_tester.handler import (
    format_packet,
    generate_response,
    format_sent_response,
)

logger = logging.getLogger(__name__)

# Максимальный размер буфера (2x максимальный пакет) — защита от утечки памяти
_MAX_BUFFER_SIZE = MAX_PACKET_SIZE * 2


class EgtsServer:
    """EGTS TCP-сервер."""

    def __init__(self, host: str = "0.0.0.0", port: int = 5001):
        self._host = host
        self._port = port
        self._server: Optional[asyncio.AbstractServer] = None
        self._writer: Optional[asyncio.StreamWriter] = None
        self._connected = False
        self._buffer = bytearray()
        # Блокировка для потокобезопасного доступа к writer (#4)
        self._write_lock = asyncio.Lock()
        # Callback для CLI — уведомление о входящих пакетах
        self._on_packet: Optional[Callable] = None

    @property
    def is_connected(self) -> bool:
        return self._connected

    async def start(self):
        """Запустить сервер."""
        self._server = await asyncio.start_server(
            self._handle_client,
            self._host,
            self._port,
        )
        addr = self._server.sockets[0].getsockname()
        logger.info(f"Сервер запущен на {addr[0]}:{addr[1]}")

        async with self._server:
            await self._server.serve_forever()

    async def stop(self):
        """Остановить сервер."""
        async with self._write_lock:
            if self._writer:
                self._writer.close()
                try:
                    await asyncio.wait_for(self._writer.wait_closed(), timeout=3.0)
                except (Exception, asyncio.TimeoutError):
                    pass
                self._writer = None
            self._connected = False
        if self._server:
            self._server.close()
            try:
                await asyncio.wait_for(self._server.wait_closed(), timeout=3.0)
            except (Exception, asyncio.TimeoutError):
                pass
            logger.info("Сервер остановлен")

    def set_packet_callback(self, callback: Callable):
        """Установить callback при получении пакета."""
        self._on_packet = callback

    async def send_packet(self, data: bytes) -> bool:
        """Отправить пакет УСВ.

        Args:
            data: Байты EGTS-пакета.

        Returns:
            True если отправлено, False если нет подключения.
        """
        async with self._write_lock:  # (#4) блокировка writer
            if not self._connected or not self._writer:
                logger.warning("Нет подключения УСВ — пакет не отправлен")
                return False
            writer = self._writer

        try:
            writer.write(data)
            await asyncio.wait_for(writer.drain(), timeout=5.0)  # (#3) таймаут
            logger.info(f"Отправлен пакет: {len(data)} байт")
            return True
        except (Exception, asyncio.TimeoutError) as e:
            logger.error(f"Ошибка отправки: {e}")
            async with self._write_lock:
                self._connected = False
                self._writer = None
            return False

    async def _handle_client(
        self,
        reader: asyncio.StreamReader,
        writer: asyncio.StreamWriter,
    ):
        """Обработка подключения УСВ."""
        # Закрыть предыдущее подключение (#4)
        async with self._write_lock:
            if self._writer is not None:
                self._writer.close()
                try:
                    await asyncio.wait_for(self._writer.wait_closed(), timeout=2.0)
                except (Exception, asyncio.TimeoutError):
                    pass

            addr = writer.get_extra_info("peername")
            logger.info(f"Подключение УСВ: {addr}")
            self._connected = True
            self._writer = writer
            self._buffer = bytearray()

        try:
            while True:
                chunk = await reader.read(4096)
                if not chunk:
                    logger.info("УСВ отключился")
                    break

                # (#7) Проверка размера входящих данных
                if len(self._buffer) + len(chunk) > _MAX_BUFFER_SIZE:
                    logger.warning(
                        f"Превышен лимит буфера — сброс {len(self._buffer)} байт"
                    )
                    # (#5) Сохраняем последние байты для восстановления
                    keep = chunk[-min(len(chunk), MAX_PACKET_SIZE):]
                    self._buffer = bytearray(keep)
                else:
                    self._buffer.extend(chunk)

                await self._process_buffer()

        except ConnectionResetError:
            logger.warning("Сброс соединения УСВ")
        except Exception as e:
            logger.error(f"Ошибка обработки: {e}")
        finally:
            async with self._write_lock:
                self._connected = False
                self._writer = None
                writer.close()
                try:
                    await writer.wait_closed()
                except Exception:
                    pass

    async def _process_buffer(self):
        """Обработать накопленные данные из буфера."""
        while len(self._buffer) >= 10:  # Минимальный размер заголовка EGTS
            try:
                raw_bytes = bytes(self._buffer)
                packet = EgtsPacket.unpack(raw_bytes)

                # (#3) EgtsPacket.unpack() уже проверяет HCS и SFRCS.
                # Если мы здесь — пакет валиден.

                # Размер пакета: (#6) считаем корректно
                hl = 10
                if packet.rte:
                    hl += 5  # PRA+RCA+TTL
                hl += 1  # HCS
                packet_size = hl + len(packet.sfrd)
                if len(packet.sfrd) > 0:
                    packet_size += 2  # SFRCS

                # (#6) Проверка что packet_size не превышает буфер
                if packet_size > len(self._buffer):
                    logger.debug(
                        f"Packet size {packet_size} > buffer {len(self._buffer)} — "
                        "неполные данные"
                    )
                    break

                timestamp = datetime.now()
                formatted = format_packet(packet, timestamp)
                logger.info(f"\n{formatted}")

                # Callback для CLI
                if self._on_packet:
                    self._on_packet(packet, timestamp)

                # На Response-пакеты не отвечаем — в SFRD список подтверждений, не записи
                if packet.pt == PacketType.EGTS_PT_RESPONSE:
                    continue

                # Ищем записи для авто-ответов
                offset = 0
                while offset < len(packet.sfrd):
                    if offset + 2 > len(packet.sfrd):
                        break
                    try:
                        from egts.record import EgtsRecord
                        record, new_offset = EgtsRecord.unpack(packet.sfrd, offset)
                        offset = new_offset

                        # Генерируем ответ
                        reply = generate_response(packet, record.rn, record.sst)
                        if reply:
                            logger.info(format_sent_response(reply))
                            await self._send_auto_reply(reply)

                    except Exception as e:
                        logger.debug(f"Не удалось разобрать запись: {e}")
                        break

                # Удаляем обработанный пакет из буфера
                self._buffer = self._buffer[packet_size:]

            except Exception as e:
                # (#1) Поиск маркера начала пакета (PRV=0x01)
                try:
                    pos = self._buffer.index(0x01)
                    if pos > 0:
                        logger.debug(
                            f"Пропуск {pos} байт до маркера PRV=0x01"
                        )
                        self._buffer = self._buffer[pos:]
                    else:
                        # Маркер в начале, но парсинг всё равно не проходит
                        # (#1) Полный сброс при невозможности восстановления
                        logger.debug(
                            f"Невозможно восстановить пакет: {e}"
                        )
                        self._buffer.clear()
                        break
                except ValueError:
                    # Маркер 0x01 не найден — полный сброс
                    logger.debug("Маркер PRV=0x01 не найден — сброс буфера")
                    self._buffer.clear()
                    break

    async def _send_auto_reply(self, reply: bytes):
        """Отправить авто-ответ с блокировкой writer (#4, #8)."""
        async with self._write_lock:
            writer = self._writer
            connected = self._connected

        if not connected or not writer:
            logger.warning("Подключение потеряно — авто-ответ не отправлен")
            return

        try:
            writer.write(reply)
            await asyncio.wait_for(writer.drain(), timeout=5.0)
        except (Exception, asyncio.TimeoutError) as e:
            logger.error(f"Ошибка отправки авто-ответа: {e}")
            async with self._write_lock:
                self._connected = False
                self._writer = None
