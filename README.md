# Credit Scoring API

Пример сервиса на FastAPI: логистическая регрессия обрабатывает кредитную заявку и возвращает решение и вероятность. Доступны JSON API и HTML-форма. Модель обучается на восьми синтетических примерах.

## Запуск в Docker

Из корня репозитория соберите образ и запустите контейнер через [Makefile](Makefile).

```bash
make build
make run
```

Для входа в работающий контейнер откройте второй терминал в этой же папке.

```bash
make shell
```

Внутри можно выполнить `ls` и увидеть файлы приложения и `model.pkl`. Команда `exit` закрывает оболочку, приложение продолжает работать.

При сборке Docker устанавливает зависимости из `requirements-api.txt`, копирует код, шаблоны и файлы Swagger UI, затем выполняет `train_dummy.py`. Готовая модель находится в образе. При запуске контейнера Uvicorn поднимает API и загружает модель.

Внутри контейнера Uvicorn слушает порт 8000 на всех интерфейсах. `make run` публикует этот порт на локальном адресе компьютера. Если порт 8000 занят, запустите `make run PORT=8080` и обращайтесь к порту 8080.

Во втором терминале проверьте доступность API и отправьте пример заявки.

```bash
curl -fsS http://127.0.0.1:8000/health
curl -fsS -H "Content-Type: application/json" \
  -d @examples/approved.json http://127.0.0.1:8000/predict
```

Первый запрос вернёт `{"status":"ok"}`, второй — прогноз с `"approved":true`. В браузере доступны [форма заявки](http://127.0.0.1:8000/) и [Swagger UI](http://127.0.0.1:8000/docs). Для остановки контейнера нажмите Ctrl+C в терминале с `make run`.

## Запуск в локальном окружении

Из корня репозитория в Linux или macOS (Python 3.12)

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python train_dummy.py
python -m uvicorn app:app --reload
```

`train_dummy.py` создаёт `model.pkl`, который приложение загружает при старте. После смены окружения обучите модель заново. Для остановки сервера нажмите Ctrl+C.

Откройте:

- [Форму заявки](http://127.0.0.1:8000/) — попробуйте возраст `40`, доход `150000`, кредитную историю `1`.
- [Swagger UI](http://127.0.0.1:8000/docs) — отправка запросов из браузера.
- [OpenAPI](http://127.0.0.1:8000/openapi.json) — схема API.

Swagger UI загружает JavaScript и стили из папки `static/swagger-ui`, поэтому `/docs` работает без доступа к внешним сайтам. После обновления файлов проекта перезапустите сервер, если он запущен без `--reload`, и обновите страницу через Ctrl+F5.

## Запросы

При работающем сервере во втором терминале из этой же папки:

```bash
source .venv/bin/activate
python client.py
curl -i -H "Content-Type: application/json" -d @examples/approved.json http://127.0.0.1:8000/predict
curl -i -H "Content-Type: application/json" -d @examples/error.json http://127.0.0.1:8000/predict
```

Клиент показывает одобренную и отклонённую заявки со статусом `200`, затем ошибку `422` для отрицательного дохода. Поле `approved` содержит решение, `probability` — вероятность класса 1, округлённую до двух знаков. В PowerShell используйте `curl.exe` и заключите `"@examples/approved.json"` в кавычки.

| Маршрут | Назначение |
|---|---|
| GET / | HTML-форма |
| POST /predict/form | Результат отправки формы |
| POST /predict | Прогноз по одной заявке |
| POST /predict/batch | Прогноз по массиву из 1–32 заявок |
| GET /health | Проверка доступности |
| GET /model | Информация о модели |

## Динамический маршрут: любое имя в URL

В `hello.py` маршрут `/user/{name}` принимает имя из адреса. Одна функция обрабатывает разные значения:

```python
@app.get("/user/{name}")
def user(name: str):
    return {"message": f"Hello, {name}!"}
```

Запустите из корня проекта в отдельном терминале:

```bash
source .venv/bin/activate
python -m uvicorn hello:app --port 8001 --reload
```

> **Для разбора middleware в IPython нужен прямой запуск `python hello.py --port 8000`.** Команда выше подходит для просмотра маршрутов. При запуске через `uvicorn hello:app --reload` вызов `embed()` отключён. См. [Middleware в IPython](#middleware-в-ipython).

Откройте в браузере:

- http://127.0.0.1:8001/user/Alex — `{"message":"Hello, Alex!"}`.
- http://127.0.0.1:8001/user/Ainur — `{"message":"Hello, Ainur!"}`.
- http://127.0.0.1:8001/user/anything — `{"message":"Hello, anything!"}`.

Замените последнюю часть URL любым именем. Параметр `name` получает это значение, функция подставляет его в ответ. Дополнительные маршруты создавать не нужно. Все маршруты примера доступны в http://127.0.0.1:8001/docs.

## Middleware в IPython

> [!IMPORTANT]
> **Чтобы «пощупать» `request` и `response`, запускайте `hello.py` напрямую во вкладке Terminal.** Если запущен `uvicorn hello:app --reload`, остановите его через Ctrl+C. Uvicorn импортирует модуль, поэтому `inspect_responses` остаётся `False` и паузы не будет.

Если IPython ещё не установлен, выполните `python -m pip install ipython` в активном окружении. Из корня репозитория запустите:

```bash
python hello.py --port 8000
```

В терминале должна появиться строка **«Для входа в IPython откройте…»**. Откройте [`/example`](http://127.0.0.1:8000/example) в браузере или отправьте запрос из второго терминала.

```bash
curl -i http://127.0.0.1:8000/example
```

После строки **«3. После call_next: статус 200»** в терминале сервера появится приглашение `In [1]:`. Посмотрите, что пришло в запросе и что уйдёт в ответе.

```python
request.method
request.url.path
dict(request.headers)
response.status_code
dict(response.headers)
response.headers["X-Demo"] = "added-in-ipython"
exit
```

Пока открыт IPython, клиент ждёт. После `exit` middleware доходит до `return response`, и клиент получает ответ с заголовком `X-Demo`. Если порт 8000 занят, остановите старый сервер или используйте свободный порт и в команде запуска, и в URL.

## Сравнение Flask и FastAPI

В папке [flask_vs_fastapi](flask_vs_fastapi/README.md) два обработчика GET /wait имитируют ожидание внешнего сервиса. Три одновременных запроса занимают около 3 секунд у однопоточного Flask и около 1 секунды у FastAPI с одним worker Uvicorn.

Из корня проекта:

```bash
python -m flask_vs_fastapi.benchmark
```

Скрипт сам запускает и останавливает серверы на портах 8100 и 8101. Скоринг на порту 8000 можно оставить работающим.

## Файлы

- `train_dummy.py` — данные и обучение модели.
- `app.py` — загрузка модели, проверка входных данных и обработчики запросов.
- `templates/` — форма и страница результата.
- `examples/` — готовые JSON-запросы и схема OpenAPI.
- `client.py` — запросы к работающему сервису.
- `hello.py` — динамический маршрут `/user/{name}`, каталог моделей и проверка доступности: `python -m uvicorn hello:app --port 8001 --reload`.
- `starter/app.py` — заготовка для самостоятельной реализации POST /predict и POST /predict/batch.
- `flask_vs_fastapi/` — сравнение Flask и FastAPI на трёх одновременных запросах.

Пример предназначен для изучения API. Восьми синтетических наблюдений недостаточно для оценки реальных кредитных рисков.
