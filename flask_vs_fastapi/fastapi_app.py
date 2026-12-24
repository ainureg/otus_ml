import asyncio

from fastapi import FastAPI

app = FastAPI()


@app.get("/wait")
async def wait():
    await asyncio.sleep(1)  # Пока ждём, цикл событий обслуживает другие запросы.
    return {"status": "ok"}
