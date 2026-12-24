# Credit Scoring API

Пример сервиса на FastAPI: логистическая регрессия обрабатывает кредитную заявку и возвращает решение и вероятность. Доступны JSON API и HTML-форма. Модель обучается на восьми синтетических примерах.

## Запуск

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

Откройте в браузере:

- http://127.0.0.1:8001/user/Alex — `{"message":"Hello, Alex!"}`.
- http://127.0.0.1:8001/user/Ainur — `{"message":"Hello, Ainur!"}`.
- http://127.0.0.1:8001/user/anything — `{"message":"Hello, anything!"}`.

Замените последнюю часть URL любым именем. Параметр `name` получает это значение, функция подставляет его в ответ. Дополнительные маршруты создавать не нужно. Все маршруты примера доступны в http://127.0.0.1:8001/docs.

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

Основа проекта: [OTUS-RestAPI](https://github.com/cptcroissant/OTUS-RestAPI).
