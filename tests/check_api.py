"""Проверка работающего сервиса без дополнительных пакетов."""
import json
from urllib.request import urlopen


def get(path):
    with urlopen("http://127.0.0.1:8000" + path, timeout=5) as response:
        assert response.status == 200
        return json.load(response)


first = get("/")["visits"]
assert isinstance(first, int) and first >= 1
assert get("/health") == {"status": "ok"}
second = get("/")["visits"]
assert second == first + 1
print(f"OK: visits {first} -> {second}, health ok")
