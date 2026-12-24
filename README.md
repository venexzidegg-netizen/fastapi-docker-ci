# Счётчик посещений на FastAPI

[![CI](https://github.com/venexzidegg-netizen/fastapi-docker-ci/actions/workflows/ci.yml/badge.svg)](https://github.com/venexzidegg-netizen/fastapi-docker-ci/actions/workflows/ci.yml)

Сервис считает обращения к главной странице. Redis хранит число посещений в ключе `visits`. Команда `INCR` увеличивает значение за одну операцию, поэтому одновременные запросы не перезаписывают результаты друг друга.

## Запуск

Понадобятся Git и Docker с Compose v2. На Windows запустите Docker Desktop и откройте PowerShell.

```sh
git clone https://github.com/venexzidegg-netizen/fastapi-docker-ci.git
cd fastapi-docker-ci
cp .env.example .env
docker compose config --quiet
docker compose up -d --build --wait
docker compose ps
```

Откройте [главную страницу](http://127.0.0.1:8000/) и обновите её. Значение `visits` вырастет на единицу. Затем откройте [проверку состояния](http://127.0.0.1:8000/health). Интерактивная документация доступна в [Swagger UI](http://127.0.0.1:8000/docs).

| Запрос | Пример ответа | Назначение |
| --- | --- | --- |
| `GET /` | `{"message":"Привет!","visits":1}` | Считает запросы, включая повторные обращения одного пользователя |
| `GET /health` | `{"status":"ok"}` | Отправляет PING в Redis без изменения счётчика |

Если Redis недоступен, оба маршрута возвращают HTTP 503 и `{"status":"unavailable"}`.

## Настройки и остановка

Compose передаёт переменную `REDIS_URL` из локального файла `.env`. По умолчанию используется `redis://redis:6379/0`. Имя хоста совпадает с именем сервиса во внутренней сети Docker. Порт Redis на компьютере не публикуется. Файл `.env` исключён из Git и контекста сборки.

Для остановки выполните `docker compose down`. Счётчик сохранится в томе `redis_data`. Команда `docker compose down -v` удаляет том вместе с данными.

## Проверка

На работающем проекте запустите `python tests/check_api.py` из корня репозитория. Тест выполнит два обращения к главной странице и один запрос состояния между ними. Во время теста не обновляйте главную страницу вручную.

При каждом push и pull request GitHub Actions проверяет конфигурацию, собирает образ, запускает оба контейнера и ждёт успешного healthcheck. Затем CI проверяет счётчик, останавливает Redis и ожидает HTTP 503 от API. Последний шаг удаляет тестовые контейнеры и том даже при ошибке.
