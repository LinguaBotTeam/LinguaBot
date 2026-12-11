"""Интеграционные проверки грамматических упражнений."""

import uuid

import pytest

REGISTER = "/api/v1/auth/register"
LOGIN = "/api/v1/auth/login"
ASSESSMENT_SUBMIT = "/api/v1/assessment/submit"
NEXT = "/api/v1/exercises/next"

# Верные варианты фиксированных банков теста: язык → {question_id: option_id}.
CORRECT_OPTION_IDS = {
    "en": {1: 2, 2: 3, 3: 2, 4: 3, 5: 2},
    "ru": {1: 2, 2: 1, 3: 1, 4: 1, 5: 1},
    "es": {1: 1, 2: 1, 3: 2, 4: 1, 5: 1},
}

OPTION_COUNTS = {"en": 4, "ru": 3, "es": 3}

# Первое упражнение каждого уровня: язык → уровень → (id, верный option_id).
FIRST_EXERCISE = {
    "en": {
        "beginner": (101, 2),
        "intermediate": (201, 3),
        "advanced": (301, 3),
    },
    "ru": {
        "beginner": (401, 2),
        "intermediate": (501, 2),
        "advanced": (601, 1),
    },
    "es": {
        "beginner": (701, 2),
        "intermediate": (801, 3),
        "advanced": (901, 3),
    },
}


def unique_email() -> str:
    return f"exercise-{uuid.uuid4().hex[:10]}@example.com"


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


def user_with_level(
    client, answers: list[dict], language: str = "en"
) -> dict:
    headers = auth_headers(client)
    response = client.post(
        ASSESSMENT_SUBMIT,
        json={"language": language, "answers": answers},
        headers=headers,
    )
    assert response.status_code == 201
    return headers


def answer(client, headers: dict, exercise_id: int, option_id: int):
    return client.post(
        f"/api/v1/exercises/{exercise_id}/answer",
        json={"option_id": option_id},
        headers=headers,
    )


def test_next_requires_auth(client):
    response = client.get(NEXT)
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "unauthorized"


def test_answer_requires_auth(client):
    response = client.post(
        "/api/v1/exercises/101/answer", json={"option_id": 2}
    )
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "unauthorized"


def test_without_test_result_defaults_to_beginner(client):
    response = client.get(NEXT, headers=auth_headers(client))
    assert response.status_code == 200
    body = response.json()
    assert body["language"] == "en"
    assert body["difficulty"] == "beginner"
    assert body["level_source"] == "default"
    assert body["id"] == FIRST_EXERCISE["en"]["beginner"][0]
    assert body["topic"]
    assert len(body["options"]) == 4
    for option in body["options"]:
        assert set(option.keys()) == {"id", "text"}
    assert "correct_option_id" not in body
    assert "explanation" not in body


@pytest.mark.parametrize("language", ("en", "ru", "es"))
def test_difficulty_comes_from_language_result(client, language):
    headers = user_with_level(client, correct_answers(language), language)
    body = client.get(
        NEXT, params={"language": language}, headers=headers
    ).json()
    assert body["language"] == language
    assert body["difficulty"] == "advanced"
    assert body["level_source"] == "test"
    assert body["id"] == FIRST_EXERCISE[language]["advanced"][0]


def test_difficulty_comes_from_intermediate_result(client):
    answers = correct_answers()[:3] + wrong_answers()[3:]
    headers = user_with_level(client, answers)
    body = client.get(NEXT, headers=headers).json()
    assert body["difficulty"] == "intermediate"
    assert body["level_source"] == "test"
    assert body["id"] == FIRST_EXERCISE["en"]["intermediate"][0]


def test_difficulty_comes_from_beginner_result(client):
    headers = user_with_level(client, wrong_answers())
    body = client.get(NEXT, headers=headers).json()
    assert body["difficulty"] == "beginner"
    assert body["level_source"] == "test"
    assert body["id"] == FIRST_EXERCISE["en"]["beginner"][0]


def test_spanish_result_does_not_leak_into_other_languages(client):
    headers = user_with_level(client, correct_answers("es"), "es")

    spanish = client.get(
        NEXT, params={"language": "es"}, headers=headers
    ).json()
    assert spanish["difficulty"] == "advanced"
    assert spanish["id"] == FIRST_EXERCISE["es"]["advanced"][0]

    # Ни у русского, ни у английского теста не было результата.
    for language in ("ru", "en"):
        body = client.get(
            NEXT, params={"language": language}, headers=headers
        ).json()
        assert body["difficulty"] == "beginner"
        assert body["level_source"] == "default"
        assert body["id"] == FIRST_EXERCISE[language]["beginner"][0]


def test_latest_result_is_chosen_per_language(client):
    headers = auth_headers(client)
    client.post(
        ASSESSMENT_SUBMIT,
        json={"language": "ru", "answers": correct_answers("ru")},
        headers=headers,
    )
    client.post(
        ASSESSMENT_SUBMIT,
        json={"language": "en", "answers": correct_answers("en")},
        headers=headers,
    )
    client.post(
        ASSESSMENT_SUBMIT,
        json={"language": "en", "answers": wrong_answers("en")},
        headers=headers,
    )

    english = client.get(NEXT, headers=headers).json()
    assert english["difficulty"] == "beginner"
    russian = client.get(
        NEXT, params={"language": "ru"}, headers=headers
    ).json()
    assert russian["difficulty"] == "advanced"
    assert russian["id"] == FIRST_EXERCISE["ru"]["advanced"][0]


def test_exclude_returns_another_exercise(client):
    headers = auth_headers(client)
    body = client.get(NEXT + "?exclude=101", headers=headers).json()
    assert body["id"] == 102


def test_exclude_works_per_language(client):
    headers = auth_headers(client)
    body = client.get(
        NEXT + "?language=ru&exclude=401", headers=headers
    ).json()
    assert body["language"] == "ru"
    assert body["id"] == 402


@pytest.mark.parametrize("language", ("en", "ru", "es"))
def test_correct_and_wrong_answers_on_each_level(client, language):
    scenarios = [
        ("beginner", wrong_answers(language)),
        ("intermediate", correct_answers(language)[:3] + wrong_answers(language)[3:]),
        ("advanced", correct_answers(language)),
    ]
    for difficulty, assessment_answers in scenarios:
        headers = user_with_level(client, assessment_answers, language)
        exercise_id, correct_option_id = FIRST_EXERCISE[language][difficulty]

        right = answer(client, headers, exercise_id, correct_option_id)
        assert right.status_code == 200
        right_body = right.json()
        assert right_body["difficulty"] == difficulty
        assert right_body["correct"] is True
        assert right_body["correct_option_id"] == correct_option_id
        assert right_body["correct_text"]
        assert right_body["explanation"]
        assert right_body["selected_option_id"] == correct_option_id

        wrong_option_id = next(
            option_id
            for option_id in (1, 2, 3, 4)
            if option_id != correct_option_id
        )
        wrong = answer(client, headers, exercise_id, wrong_option_id)
        assert wrong.status_code == 200
        wrong_body = wrong.json()
        assert wrong_body["difficulty"] == difficulty
        assert wrong_body["correct"] is False
        assert wrong_body["correct_option_id"] == correct_option_id
        assert wrong_body["correct_text"]
        assert wrong_body["explanation"]
        assert wrong_body["selected_option_id"] == wrong_option_id


def test_unknown_exercise_returns_not_found(client):
    response = answer(client, auth_headers(client), 999, 1)
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "exercise_not_found"


def test_unknown_option_is_rejected(client):
    response = answer(client, auth_headers(client), 101, 99)
    assert response.status_code == 422
    error = response.json()["error"]
    assert error["code"] == "invalid_option"
    assert error["field"] == "option_id"


def test_answer_requires_option(client):
    response = client.post(
        "/api/v1/exercises/101/answer",
        json={},
        headers=auth_headers(client),
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"
