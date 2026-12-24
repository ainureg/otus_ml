from fastapi import FastAPI, HTTPException, Request, Response
from docs_ui import enable_local_docs

app = FastAPI(title="Примеры маршрутов FastAPI", docs_url=None)
enable_local_docs(app)


# Слайд 30. Middleware выполняется для каждого HTTP-запроса.
@app.middleware("http")
async def log_request(request: Request, call_next):
    print("До обработки:", request.method, request.url.path)
    response = await call_next(request)
    print("После обработки:", request.url.path, response.status_code)
    return response


# Слайды 31–32. Response задаёт заголовки и cookie, а return — тело ответа.
@app.get("/example")
def example(response: Response):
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
