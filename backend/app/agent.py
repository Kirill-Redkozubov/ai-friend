from pydantic_ai import Agent, RunContext
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai_compatible import OpenAICompatibleProvider
from pydantic_ai.messages import (
    ModelMessage,
    ModelRequest,
    ModelResponse,
    UserPromptPart,
    TextPart,
)
from sqlalchemy.ext.asyncio import AsyncSession

from app import crud
from app.config import settings
from app.prompts import SYSTEM_PROMPT
from app.models import Message


provider = OpenAICompatibleProvider(
    "proxyapi",
    base_url="https://api.proxyapi.ru/v1",
    api_key=settings.PROXY_API_KEY,
)

model = OpenAIChatModel(
    "deepseek/deepseek-v4.1-flash-1017",
    provider=provider,
)

agent = Agent(
    model=model,
    instructions=SYSTEM_PROMPT,
    deps_type=AsyncSession,
)

# sequential запрещает выполнять тул паралельно, только последовательно
@agent.tool(sequential=True)
async def save_memory(
    ctx: RunContext[AsyncSession],
    key: str,
    value: str,
) -> str:
    """
    Сохраняет или обновляет важный факт о пользователе.

    Используй для имени, возраста, места жительства,
    профессии, интересов и других устойчивых фактов.

    Правила:
    - Используй короткие ключи на английском в snake_case.
    - Если факт уже существует, используй существующий ключ.
    - При исправлении информации сохраняй актуальное значение.
    - Не сохраняй предположения и неподтверждённые сведения.
    - Не сохраняй временные события и планы.
    """

    await crud.save_memory(ctx.deps, key, value)

    return "Факт успешно сохранён"


@agent.instructions
async def get_memory(ctx: RunContext[AsyncSession]) -> str:
    memories = await crud.get_memories(ctx.deps)

    return f"Известные факты о пользователе: {memories}"


# преобразование сообщений из бд в список понятный pydantic_ai
def build_history(messages: list[Message]) -> list[ModelMessage]:
    history: list[ModelMessage] = []

    for message in messages:
        if message.role == "user":
            history.append(
                ModelRequest(
                    parts=[UserPromptPart(content=message.content)]
                )
            )

        elif message.role == "assistant":
            history.append(
                ModelResponse(
                    parts=[TextPart(content=message.content)]
                )
            )

    return history

# достаем последние 20 сообщений из бд, преобразуем в list[pydantic_ai обьектов] и передаем их агенту
async def chat(session: AsyncSession, text: str) -> Message:
    messages = await crud.get_messages(session, limit=20)

    history = build_history(messages)

    await crud.save_message(
        session,
        role="user",
        content=text,
    )

    result = await agent.run(
        text,
        deps=session,
        message_history=history,
    )

    response = await crud.save_message(
        session,
        role="assistant",
        content=result.output,
    )

    return response