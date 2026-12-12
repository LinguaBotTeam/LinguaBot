"""One-shot Workers AI adapter; never upgrades or changes providers."""

from asyncio import get_running_loop
from contextlib import asynccontextmanager

import httpx

from linguabot.ai.feedback import build_correction
from linguabot.integrations.llm.client import (
    ChatMessage,
    LLMInvalidResponseError,
    LLMUnavailableError,
    ModelReply,
)
from linguabot.integrations.llm.cloudflare_settings import CloudflareSettings
from linguabot.integrations.llm.response import OllamaReply as GeneratedReply


# The app owns the connection pool. Standalone callers and explicit test
# transports keep the previous one-request lifetime.
_pools = {}


@asynccontextmanager
async def cloud_connections():
    loop = get_running_loop()
    _pools[loop] = None
    try:
        yield
    finally:
        client = _pools.pop(loop)
        if client is not None:
            await client.aclose()


@asynccontextmanager
async def connection(transport):
    loop = get_running_loop()
    if transport is not None or loop not in _pools:
        async with httpx.AsyncClient(transport=transport, trust_env=False) as client:
            yield client
        return
    if _pools[loop] is None:
        _pools[loop] = httpx.AsyncClient(
            trust_env=False, limits=httpx.Limits(keepalive_expiry=30),
        )
    yield _pools[loop]


class CloudflareClient:
    def __init__(
        self,
        settings: CloudflareSettings,
        *,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self._settings = settings
        self._transport = transport

    async def generate(self, messages: list[ChatMessage]) -> ModelReply:
        if not messages or messages[-1].role != "user":
            raise LLMInvalidResponseError()
        learner_message = messages[-1]
        settings = self._settings
        url = (
            "https://api.cloudflare.com/client/v4/accounts/"
            f"{settings.account_id}/ai/run/{settings.model}"
        )
        payload = {
            "messages": [message.model_dump() for message in messages],
            "stream": False,
            "max_tokens": settings.max_output_tokens,
            "temperature": 0.3,
            "response_format": {
                "type": "json_schema",
                "json_schema": GeneratedReply.model_json_schema(),
            },
        }
        try:
            async with connection(self._transport) as client:
                response = await client.post(
                    url,
                    json=payload,
                    timeout=settings.timeout_seconds,
                    headers={
                        "Authorization": (
                            f"Bearer {settings.api_token.get_secret_value()}"
                        ),
                    },
                )
                response.raise_for_status()
        except httpx.HTTPError:
            raise LLMUnavailableError() from None

        try:
            body = response.json()
            if not isinstance(body, dict):
                raise ValueError
            if body.get("success") is False:
                raise LLMUnavailableError()
            if body.get("success") is not True:
                raise ValueError
            result = body.get("result")
            if not isinstance(result, dict):
                raise ValueError
            if result.get("finish_reason") in ("length", "content_filter"):
                raise ValueError
            content = result.get("response")
            if isinstance(content, str):
                generated = GeneratedReply.model_validate_json(content)
            else:
                generated = GeneratedReply.model_validate(content)
            generated.reply.encode("utf-8")
            if generated.corrected_text is not None:
                generated.corrected_text.encode("utf-8")
            return ModelReply(
                reply=generated.reply,
                correction=build_correction(
                    learner_message.content, generated.corrected_text,
                    language=learner_message.language, tip=generated.tip,
                ),
            )
        except ValueError:
            raise LLMInvalidResponseError() from None
