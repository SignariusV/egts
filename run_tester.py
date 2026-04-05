#!/usr/bin/env python
"""Точка входа: запуск EGTS-тестера УСВ.

Пример:
    python run_tester.py --host 0.0.0.0 --port 5001
    python run_tester.py --host 127.0.0.1 --port 5001 --log egts_test.log
"""

from __future__ import annotations

import argparse
import asyncio
import logging
import threading
import sys
from typing import Optional

from egts_tester.server import EgtsServer
from egts_tester.cli import EgtsCli


def setup_logging(log_file: Optional[str] = None):
    """Настроить логирование: консоль + файл."""
    fmt = logging.Formatter(
        "[%(asctime)s] %(levelname)-7s %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    root = logging.getLogger()
    root.setLevel(logging.INFO)

    # Консоль
    console = logging.StreamHandler(sys.stdout)
    console.setFormatter(fmt)
    root.addHandler(console)

    # Файл
    if log_file:
        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setFormatter(fmt)
        root.addHandler(file_handler)
        logging.info(f"Логирование в файл: {log_file}")


def run_cli(server: EgtsServer, loop: asyncio.AbstractEventLoop):
    """Запустить CLI в отдельном потоке."""
    cli = EgtsCli(server, loop=loop)
    cli.cmdloop()
    # Сигнал серверу остановиться при выходе из CLI (#1 Critical)
    asyncio.run_coroutine_threadsafe(server.stop(), loop)


async def run_server(server: EgtsServer):
    """Запустить сервер в asyncio."""
    await server.start()


def main():
    parser = argparse.ArgumentParser(
        description="EGTS Тестер УСВ — консольное приложение для тестирования устройств вызова"
    )
    parser.add_argument(
        "--host",
        default="0.0.0.0",
        help="Адрес для прослушивания (по умолчанию 0.0.0.0)",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=5001,
        help="Порт для прослушивания (по умолчанию 5001)",
    )
    parser.add_argument(
        "--log",
        default=None,
        help="Путь к файлу лога (опционально)",
    )

    args = parser.parse_args()
    setup_logging(args.log)

    logging.info("=" * 60)
    logging.info("EGTS Тестер УСВ")
    logging.info("=" * 60)

    server = EgtsServer(host=args.host, port=args.port)

    # Создаём loop в главном потоке
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    # CLI в отдельном потоке — передаём loop
    cli_thread = threading.Thread(target=run_cli, args=(server, loop), daemon=True)
    cli_thread.start()

    # Сервер в главном потоке asyncio
    try:
        loop.run_until_complete(run_server(server))
    except KeyboardInterrupt:
        logging.info("Получен сигнал прерывания — остановка")
    finally:
        loop.run_until_complete(server.stop())
        loop.close()
        logging.info("Завершено")


if __name__ == "__main__":
    main()
