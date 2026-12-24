import os
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from redis.asyncio import Redis
from redis.exceptions import RedisError

load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    client = Redis.from_url(
        os.getenv("REDIS_URL", "redis://redis:6379/0"),
        socket_connect_timeout=1,
        socket_timeout=1,
    )
    app.state.redis = client
    try:
        yield
    finally:
        await client.aclose()


app = FastAPI(title="Счётчик посещений", lifespan=lifespan)


@app.exception_handler(RedisError)
async def unavailable(request: Request, exc: RedisError):
    return JSONResponse(status_code=503, content={"status": "unavailable"})


@app.get("/", summary="Зарегистрировать посещение главной страницы")
async def home(request: Request):
    visits = await request.app.state.redis.incr("visits")
    return {"message": "Привет!", "visits": visits}


@app.get("/health", summary="Проверить API и соединение с Redis")
async def health(request: Request):
    await request.app.state.redis.ping()
    return {"status": "ok"}
