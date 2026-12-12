"""Plan isolation, adaptation, daily progress and feedback on real API routes."""
from datetime import date

import pytest

from linguabot.modules.exercises.generator import CATALOG, LANGUAGES
from linguabot.modules.exercises.progress import lesson
from linguabot.modules.exercises.questions import DIFFICULTIES
from test_exercises import auth_headers, answer, correct_answers, ASSESSMENT_SUBMIT, NEXT

PLAN = "/api/v1/exercises/progress"


@pytest.mark.parametrize("language", LANGUAGES)
@pytest.mark.parametrize("difficulty", DIFFICULTIES)
def test_complete_catalog(language, difficulty):
    for kind in ["grammar", "vocabulary", "listening"]:
        items = lesson(language, difficulty, kind, [], date(2026, 12, 12))
        assert len(items) >= (5 if kind == "grammar" else 15)
        for item in items:
            assert item["explanation"]
            assert len({option["text"] for option in item["options"]}) == 4
            assert item["correct_option_id"] in [v["id"] for v in item["options"]]
            if kind == "listening":
                assert item["word"] in item["example"]
                assert CATALOG[item["id"] - 40]["word"] == item["word"]


def test_private_plan_and_adaptive_review(client):
    assert client.get(PLAN).status_code == 401
    owner = auth_headers(client)
    other = auth_headers(client)
    def progress(lang="es", headers=owner):
        return client.get(PLAN, headers=headers, params={"language": lang}).json()

    result = client.post(ASSESSMENT_SUBMIT, headers=owner, json={
        "language": "es", "answers": correct_answers("es")
    }).json()
    assert all(row["explanation"] for row in result["questions"])
    initial = progress()
    assert len(initial["terms"]) == 5 and initial["cefr"] == "C2"
    assert initial["answers"] == 0
    vocab = initial["terms"][0]["id"]
    key = CATALOG[vocab]["correct_option_id"]
    wrong = answer(client, owner, vocab, key % 4 + 1).json()
    assert not wrong["correct"] and wrong["explanation"]
    assert progress()["advice"][0]["id"] == vocab
    params = dict(language="es", kind="vocabulary")
    body = client.get(NEXT, headers=owner, params=params).json()
    assert body["id"] == vocab and "correct_option_id" not in body
    assert body["audio_text"] is None
    answer(client, owner, vocab, key)
    assert progress()["words"] == []
    audio = client.get(NEXT, headers=owner, params=dict(language="es", kind="listening")).json()
    assert audio["audio_text"] and audio["id"] == vocab + 40
    answer(client, owner, audio["id"], CATALOG[audio["id"]]["correct_option_id"])
    data = progress()
    assert data["terms"] == initial["terms"]
    assert data["words"] == [CATALOG[vocab]["word"]]
    assert data["answers"] == 3 and data["correct"] == 2
    assert data["tasks"] == ["listening", "vocabulary"]
    assert data["streak"] == 1 and data["week"][-1]["count"] == 4
    for isolated in (progress("en"), progress(headers=other)):
        assert isolated["answers"] == 0 and not isolated["words"]
        assert not isolated["tasks"] and isolated["days"] == 0


def test_progress_rejects_bad_input(client):
    headers = auth_headers(client)
    for url in (PLAN + "?offset=-800", PLAN + "?language=xx", NEXT + "?kind=bad"):
        assert client.get(url, headers=headers).status_code == 422
    for body in ({"option_id": 60}, {"option_id": 1, "seconds": 900}):
        assert client.post("/api/v1/exercises/101/answer", headers=headers, json=body).status_code == 422
    assert not client.get(PLAN, headers=headers).json()["answers"]
