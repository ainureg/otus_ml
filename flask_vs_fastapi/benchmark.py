"""Три одновременных запроса к каждому серверу."""
import asyncio
from contextlib import contextmanager
import socket
import subprocess
import sys
from time import perf_counter

import httpx2 as httpx


async def measure(client):
    start = perf_counter()
    responses = await asyncio.gather(
        client.get("/wait"),
        client.get("/wait"),
        client.get("/wait"),
    )
    elapsed = perf_counter() - start
    for response in responses:
        response.raise_for_status()
        if response.json() != {"status": "ok"}:
            raise ValueError("Неожиданный ответ сервера")
    return elapsed


@contextmanager
def server(*args):
    process = subprocess.Popen([sys.executable, "-m", *args], stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL)
    try:
        yield process
    finally:
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


async def run(name, port, *args):
    url = f"http://127.0.0.1:{port}"
    with socket.socket() as probe:
        probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            probe.bind(("127.0.0.1", port))
        except OSError as exc:
            raise RuntimeError(f"Порт {port} занят") from exc

    with server(*args) as process:
        async with httpx.AsyncClient(base_url=url, trust_env=False, timeout=10) as client:
            # Дожидаемся запуска сервера до начала замера.
            for _ in range(100):
                await asyncio.sleep(0.1)
                if process.poll() is not None:
                    raise RuntimeError(f"{name} не запустился. Проверьте порт {port} и зависимости.")
                try:
                    await client.options("/wait")
                    break
                except httpx.ConnectError:
                    continue
            else:
                raise TimeoutError(f"{name} не отвечает на порту {port}")
            elapsed = await measure(client)
            print(f"{name}: {elapsed:.2f} с", flush=True)


async def main():
    await run("Flask (WSGI, один поток)", 8100, "flask_vs_fastapi.flask_app")
    await run("FastAPI (ASGI, один worker)", 8101, "uvicorn",
              "flask_vs_fastapi.fastapi_app:app", "--port", "8101", "--workers", "1", "--ws", "none")


if __name__ == "__main__":
    asyncio.run(main())
