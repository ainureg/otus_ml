import json
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

for name in ("approved", "rejected", "error"):
    data = (Path(__file__).parent / "examples" / f"{name}.json").read_bytes()
    request = Request("http://127.0.0.1:8000/predict", data,
                      headers={"Content-Type": "application/json"})
    try:
        with urlopen(request, timeout=5) as response:
            print(response.status, json.load(response))
    except HTTPError as exc:
        if exc.code != 422:
            raise
        print(exc.code, json.load(exc)["detail"][0]["loc"][-1])
