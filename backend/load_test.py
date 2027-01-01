import asyncio
import secrets
from time import perf_counter

import httpx

BASE_URL = "http://127.0.0.1:8080/api"
USERS_COUNT = 20

PASSWORD = "LoadTest12345"
PREFIX = f"load_{secrets.token_hex(3)}"


async def register(client: httpx.AsyncClient, number: int):
    response = await client.post(
        "/auth/register",
        json={
            "username": f"{PREFIX}_{number}",
            "password": PASSWORD,
        },
    )
    response.raise_for_status()

    response = await client.post("/auth/logout")
    response.raise_for_status()


async def login(client: httpx.AsyncClient, number: int):
    response = await client.post(
        "/auth/login",
        json={
            "username": f"{PREFIX}_{number}",
            "password": PASSWORD,
        },
    )
    response.raise_for_status()


async def load_data(client: httpx.AsyncClient, number: int):
    responses = await asyncio.gather(
        client.get("/messages"),
        client.get("/mood"),
        client.get("/preferences"),
    )

    for response in responses:
        response.raise_for_status()


async def send_message(client: httpx.AsyncClient, number: int):
    response = await client.post(
        "/chat",
        json={
            "text": f"Привет, Лиза! Я пользователь номер {number}. "
            "Расскажи, как прошёл твой день?",
        },
    )
    response.raise_for_status()

    data = response.json()

    print(f"\nПользователь {number}: {data['message']['text']}")


async def logout(client: httpx.AsyncClient, number: int):
    response = await client.post("/auth/logout")
    response.raise_for_status()


async def run_test(name: str, function, clients: list[httpx.AsyncClient]):
    print(f"\n{'=' * 50}")
    print(name)
    print("=" * 50)

    start = perf_counter()

    results = await asyncio.gather(
        *[function(client, number) for number, client in enumerate(clients, start=1)],
        return_exceptions=True,
    )

    elapsed = perf_counter() - start

    errors = 0

    for number, result in enumerate(results, start=1):
        if isinstance(result, Exception):
            errors += 1
            print(f"Ошибка пользователя {number}: {result}")

    print(f"\nУспешно: {len(clients) - errors}/{len(clients)}")
    print(f"Ошибок: {errors}")
    print(f"Общее время: {elapsed:.2f} сек.")

    return errors


async def main():
    clients = [
        httpx.AsyncClient(
            base_url=BASE_URL,
            timeout=180,
        )
        for _ in range(USERS_COUNT)
    ]

    print(f"Количество пользователей: {USERS_COUNT}")
    print(f"Префикс пользователей: {PREFIX}")

    try:
        errors = await run_test("Регистрация пользователей", register, clients)

        if errors:
            return

        await asyncio.sleep(10)

        errors = await run_test("Одновременная авторизация", login, clients)

        if errors:
            return

        await asyncio.sleep(10)

        await run_test("Одновременная загрузка данных", load_data, clients)

        await asyncio.sleep(10)

        await run_test("Одновременная отправка сообщений", send_message, clients)

    finally:
        await run_test("Выход из аккаунтов", logout, clients)

        for client in clients:
            await client.aclose()


if __name__ == "__main__":
    asyncio.run(main())
