"""Use synthetic dialogue and assessment data with offline provider replies."""

import asyncio
import json

import httpx
import pytest
from pydantic import SecretStr

from linguabot.db.session import SessionLocal
from linguabot.integrations.llm import LanguageModel, OllamaClient
from linguabot.integrations.llm.cloudflare import CloudflareClient
from linguabot.integrations.llm.cloudflare_settings import CloudflareSettings
from linguabot.integrations.llm.settings import LLMSettings
from linguabot.modules.assessment.repository import (
    TestResultRepository as AssessmentRepository,
)
from linguabot.modules.dialogues import service

from test_dialogues import (
    assert_error, create_dialogue, messages_url, sign_in,
)


@pytest.mark.parametrize("provider", ["ollama", "cloudflare"])
def test_language_controls_provider_feedback_and_assessment(
    client, monkeypatch, provider,
) -> None:
    examples = {
        "en": ("English", "I wants tea.", "I want tea.", "Milk?", "C1"),
        "ru": ("Russian", "Я хочу чашка чая.", "Я хочу чашку чая.",
               "С лимоном?", "B1"),
        "es": ("Spanish", "Yo quiere un café.", "Yo quiero un café.",
               "¿Con leche?", "A1"),
    }
    corrections = {
        "en": "Предлагаемое исправление",
        "ru": "Предлагаемое исправление",
        "es": "Corrección sugerida",
    }
    headers, user = sign_in(client)

    async def seed_assessment():
        async with SessionLocal() as session:
            repository = AssessmentRepository(session)
            for language, cefr in (("en", "C1"), ("ru", "B1")):
                await repository.create(
                    user_id=user["id"], language=language, score=8,
                    level="intermediate", cefr=cefr,
                    details={"language": language, "questions": []},
                )

    asyncio.run(seed_assessment())
    prompts = []

    def handler(request):
        messages = json.loads(request.content)["messages"]
        prompts.append(messages)
        learner = messages[-1]
        assert set(learner) == {"role", "content"}
        original, fixed, reply = next(
            (original, fixed, reply)
            for _, original, fixed, reply, _ in examples.values()
            if learner["content"] in (original, fixed)
        )
        generated = {
            "reply": reply,
            "corrected_text": fixed if learner["content"] == original
            else None,
        }
        if provider == "cloudflare":
            body = {"success": True, "result": {"response": generated}}
        else:
            body = {"done": True, "message": {
                "role": "assistant", "content": json.dumps(generated),
            }}
        return httpx.Response(200, json=body)

    transport = httpx.MockTransport(handler)
    model: LanguageModel
    if provider == "cloudflare":
        settings = CloudflareSettings.model_construct(
            account_id="a" * 32,
            api_token=SecretStr("synthetic-test-token"),
        )
        model = CloudflareClient(settings, transport=transport)
    else:
        ollama_settings = LLMSettings.model_construct()
        model = OllamaClient(ollama_settings, transport=transport)
    monkeypatch.setattr(service, "get_language_model", lambda: model)

    for language, (name, original, fixed, reply, cefr) in examples.items():
        dialogue = create_dialogue(
            client, headers, scenario="cafe", language=language
        )
        url = messages_url(dialogue)
        invalid = client.post(url, headers=headers, json={
            "content": original, "language": "es",
        })
        assert_error(invalid, 422, "validation_error", "language")
        response = client.post(
            url, headers=headers, json={"content": original}
        )
        assert response.status_code == 201
        pair = response.json()
        feedback = pair["user_message"]["correction"]
        assert feedback.startswith(corrections[language])
        assert fixed in feedback
        assert pair["assistant_message"]["content"] == reply
        assert pair["assistant_message"]["correction"] is None

        assert len(prompts[-1]) == 2
        system = prompts[-1][0]["content"]
        assert f"conversational response in {name}" in system
        assert f"only the genuine {name} errors fixed" in system
        assert f"Trusted learner CEFR: {cefr}." in system
        assert "barista" in system
        repeat = client.post(url, headers=headers, json={"content": fixed})
        assert repeat.status_code == 201
        next_pair = repeat.json()
        assert next_pair["user_message"]["correction"] is None
        assert [message["content"] for message in prompts[-1][1:]] == [
            original, reply, fixed,
        ]
        assert client.get(url, headers=headers).json() == [
            pair["user_message"], pair["assistant_message"],
            next_pair["user_message"], next_pair["assistant_message"],
        ]
