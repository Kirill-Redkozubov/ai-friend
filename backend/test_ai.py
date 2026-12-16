import asyncio

from app.agent import chat
from app.database import engine, session_factory
import readline


async def main():
    try:
        while True:
            user_message = input("\nТы: ").strip()

            if user_message == "/exit":
                break

            if not user_message:
                continue

            async with session_factory() as session:
                response = await chat(session, user_message)

                print(f"\nЛиза: {response.content}")


    finally:
        await engine.dispose()


asyncio.run(main())