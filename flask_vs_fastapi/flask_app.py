import time

from flask import Flask

app = Flask(__name__)


@app.get("/wait")
def wait():
    time.sleep(1)  # Имитируем ожидание ответа от внешнего сервиса.
    return {"status": "ok"}


if __name__ == "__main__":
    app.run(port=8100, threaded=False, use_reloader=False)
