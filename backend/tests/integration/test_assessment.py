"""Интеграционные проверки теста уровня (контракт API LinguaBot)."""

import uuid

import pytest

REGISTER = "/api/v1/auth/register"
LOGIN = "/api/v1/auth/login"
QUESTIONS = "/api/v1/assessment/questions"
SUBMIT = "/api/v1/assessment/submit"
RESULT = "/api/v1/assessment/result"

# Верные варианты фиксированных банков вопросов: язык → {question_id: option_id}.
CORRECT_OPTION_IDS = {
    "en": {1: 2, 2: 3, 3: 2, 4: 3, 5: 2},
    "ru": {1: 2, 2: 1, 3: 1, 4: 1, 5: 1},
    "es": {1: 1, 2: 1, 3: 2, 4: 1, 5: 1},
}

OPTION_COUNTS = {"en": 4, "ru": 3, "es": 3}

LANGUAGES = tuple(CORRECT_OPTION_IDS)


def unique_email() -> str:
    return f"tester-{uuid.uuid4().hex[:10]}@example.com"


def auth_headers(client) -> dict:
    email = unique_email()
    client.post(
        REGISTER,
        json={"name": "Тест", "email": email, "password": "secret123"},
    )
    login = client.post(
        LOGIN, json={"email": email, "password": "secret123"}
    )
    token = login.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def correct_answers(language: str = "en") -> list[dict]:
    answers = CORRECT_OPTION_IDS[language]
    return [
        {"question_id": question_id, "option_id": answers[question_id]}
        for question_id in sorted(answers)
    ]


def wrong_answers(language: str = "en") -> list[dict]:
    answers = CORRECT_OPTION_IDS[language]
    count = OPTION_COUNTS[language]
    return [
        {
            "question_id": question_id,
            "option_id": next(
                option_id
                for option_id in range(1, count + 1)
                if option_id != answers[question_id]
            ),
        }
        for question_id in sorted(answers)
    ]


def test_questions_requires_auth(client):
    response = client.get(QUESTIONS)
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "unauthorized"


def test_questions_returns_five_without_answers(client):
    response = client.get(QUESTIONS, headers=auth_headers(client))
    assert response.status_code == 200
    body = response.json()
    assert body["language"] == "en"
    assert len(body["questions"]) == 5
    for question in body["questions"]:
        assert set(question.keys()) == {"id", "text", "options"}
        assert len(question["options"]) == 4
        for option in question["options"]:
            assert set(option.keys()) == {"id", "text"}
        assert "correct" not in question
        assert "correct_option_id" not in question


@pytest.mark.parametrize("language", LANGUAGES)
def test_questions_available_for_every_language(client, language):
    response = client.get(
        QUESTIONS, params={"language": language}, headers=auth_headers(client)
    )
    assert response.status_code == 200
    body = response.json()
    assert body["language"] == language
    assert len(body["questions"]) == 5
    assert {question["id"] for question in body["questions"]} == {1, 2, 3, 4, 5}


def test_questions_rejects_unknown_language(client):
    response = client.get(
        QUESTIONS, params={"language": "de"}, headers=auth_headers(client)
    )
    assert response.status_code == 422
    error = response.json()["error"]
    assert error["code"] == "validation_error"
    assert error["field"] == "language"


@pytest.mark.parametrize("language", LANGUAGES)
def test_submit_perfect_score(client, language):
    response = client.post(
        SUBMIT,
        json={"language": language, "answers": correct_answers(language)},
        headers=auth_headers(client),
    )
    assert response.status_code == 201
    body = response.json()
    assert body["score"] == 100
    assert body["level"] == "advanced"
    assert body["cefr"] == "C2"
    assert body["language"] == language
    assert len(body["questions"]) == 5
    assert all(item["correct"] for item in body["questions"])
    assert body["taken_at"]


def test_submit_all_wrong_gives_beginner(client):
    response = client.post(
        SUBMIT,
        json={"answers": wrong_answers()},
        headers=auth_headers(client),
    )
    assert response.status_code == 201
    body = response.json()
    assert body["score"] == 0
    assert body["level"] == "beginner"
    assert body["cefr"] == "A1"
    assert body["language"] == "en"
    assert all(not item["correct"] for item in body["questions"])


def test_result_saved_and_returned(client):
    headers = auth_headers(client)
    assert client.get(RESULT, headers=headers).status_code == 404

    client.post(SUBMIT, json={"answers": correct_answers()}, headers=headers)

    response = client.get(RESULT, headers=headers)
    assert response.status_code == 200
    body = response.json()
    assert body["score"] == 100
    assert body["level"] == "advanced"

    # Повторное прохождение перезаписывает «последний» результат.
    partial = correct_answers()[:3] + wrong_answers()[3:]
    client.post(SUBMIT, json={"answers": partial}, headers=headers)
    latest = client.get(RESULT, headers=headers).json()
    assert latest["score"] == 60
    assert latest["level"] == "intermediate"
    assert latest["cefr"] == "B2"


def test_results_are_stored_separately_per_language(client):
    headers = auth_headers(client)

    client.post(
        SUBMIT,
        json={"language": "en", "answers": correct_answers("en")},
        headers=headers,
    )
    client.post(
        SUBMIT,
        json={"language": "es", "answers": wrong_answers("es")},
        headers=headers,
    )

    english = client.get(RESULT, params={"language": "en"}, headers=headers)
    assert english.status_code == 200
    assert english.json()["level"] == "advanced"
    assert english.json()["language"] == "en"

    spanish = client.get(RESULT, params={"language": "es"}, headers=headers)
    assert spanish.status_code == 200
    assert spanish.json()["level"] == "beginner"
    assert spanish.json()["language"] == "es"

    # Для русского теста ещё не было: чужой результат не подставляется.
    russian = client.get(RESULT, params={"language": "ru"}, headers=headers)
    assert russian.status_code == 404
    assert russian.json()["error"]["code"] == "result_not_found"


def test_result_defaults_to_english(client):
    headers = auth_headers(client)
    client.post(
        SUBMIT,
        json={"language": "ru", "answers": correct_answers("ru")},
        headers=headers,
    )
    # Без параметра language отдаётся только английский результат.
    assert client.get(RESULT, headers=headers).status_code == 404
    assert (
        client.get(RESULT, params={"language": "ru"}, headers=headers).status_code
        == 200
    )


def test_submit_requires_auth(client):
    response = client.post(SUBMIT, json={"answers": correct_answers()})
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "unauthorized"


def test_submit_rejects_missing_question(client):
    response = client.post(
        SUBMIT,
        json={"answers": correct_answers()[:-1]},
        headers=auth_headers(client),
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "invalid_answers"


def test_submit_rejects_unknown_question(client):
    answers = correct_answers()[:-1] + [{"question_id": 99, "option_id": 1}]
    response = client.post(
        SUBMIT, json={"answers": answers}, headers=auth_headers(client)
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "invalid_answers"


def test_submit_rejects_wrong_option(client):
    answers = [
        {"question_id": 1, "option_id": 99},
        {"question_id": 2, "option_id": 1},
        {"question_id": 3, "option_id": 1},
        {"question_id": 4, "option_id": 3},
        {"question_id": 5, "option_id": 1},
    ]
    response = client.post(
        SUBMIT, json={"answers": answers}, headers=auth_headers(client)
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "invalid_answers"


def test_submit_rejects_duplicate_question(client):
    answers = correct_answers()[:-1] + [correct_answers()[0]]
    response = client.post(
        SUBMIT, json={"answers": answers}, headers=auth_headers(client)
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "invalid_answers"


def test_submit_rejects_unknown_language(client):
    response = client.post(
        SUBMIT,
        json={"language": "de", "answers": correct_answers()},
        headers=auth_headers(client),
    )
    assert response.status_code == 422
    error = response.json()["error"]
    assert error["code"] == "validation_error"
    assert error["field"] == "language"


def test_submit_requires_answers(client):
    response = client.post(
        SUBMIT, json={"answers": []}, headers=auth_headers(client)
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"
