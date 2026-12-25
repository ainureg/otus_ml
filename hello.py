from sys import stdin

from fastapi import FastAPI, HTTPException, Request, Response

from docs_ui import enable_local_docs

app = FastAPI(title="Примеры маршрутов FastAPI", docs_url=None)
enable_local_docs(app)
inspect_responses = __name__ == "__main__" and stdin.isatty()


# Слайд 30. Middleware выполняется для каждого HTTP-запроса.
@app.middleware("http")
async def inspect_response(request: Request, call_next):
    print("1. До call_next:", request.method, request.url.path)
    response = await call_next(request)
    print("3. После call_next: статус", response.status_code)
    if inspect_responses and request.url.path == "/example":
        import readline  # Backspace и стрелки в простом режиме ввода.

        from IPython import embed

        embed(simple_prompt=True)
    return response


# Слайды 31–32. Response задаёт заголовки и cookie, а return — тело ответа.
@app.get("/example")
def example(response: Response):
    print("2. Обработчик /example")
    response.headers["X-Version"] = "1.0"
    response.set_cookie("answer", "42")
    return {"message": "OK"}


@app.get("/user/{name}")
def user(name: str):
    return {"message": f"Hello, {name}!"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/models/{name}")
def describe(name: str, response: Response, verbose: bool = False):
    if name != "credit":
        raise HTTPException(status_code=404, detail="Модель не найдена")
    response.headers["X-Model-Version"] = "1"
    if verbose:
        return {"name": name, "features": 3}
    return {"name": name}


if __name__ == "__main__":
    from argparse import ArgumentParser

    import uvicorn

    parser = ArgumentParser()
    parser.add_argument("--port", type=int, default=8001)
    args = parser.parse_args()
    if inspect_responses:
        print(f"Для входа в IPython откройте http://127.0.0.1:{args.port}/example", flush=True)
    else:
        print("IPython отключён: запустите hello.py в интерактивном терминале.", flush=True)
    uvicorn.run(app, host="127.0.0.1", port=args.port)
