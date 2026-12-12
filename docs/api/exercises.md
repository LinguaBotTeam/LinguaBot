# API упражнений и плана

Один формат упражнения: выбрать верный вариант из четырёх. Сложность
подбирается по последнему результату теста уровня **того же языка**.
Правильный ответ и объяснение не отдаются в запросе задания — только в
ответе на проверку. Все запросы требуют
`Authorization: Bearer <access_token>`.

## Маршруты

| Запрос | Тело | Ответ |
| --- | --- | --- |
| `GET /api/v1/exercises/next` | — | 200, `ExerciseRead` |
| `GET /api/v1/exercises/next?exclude=101,102` | — | 200, `ExerciseRead` |
| `GET /api/v1/exercises/next?language=ru` | — | 200, `ExerciseRead` |
| `POST /api/v1/exercises/{id}/answer` | `{"option_id": 2}` | 200, `AnswerFeedback` |

`language` принимает `ru`, `en` или `es`; без параметра используется `en`.
Упражнения и результаты теста разных языков не смешиваются: испанский
уровень не влияет на русские упражнения.

`ExerciseRead` (без правильного ответа):

```json
{
  "id": 101,
  "language": "en",
  "difficulty": "beginner",
  "level_source": "test",
  "topic": "Present Simple",
  "prompt": "She ___ to work by bus every day.",
  "options": [
    {"id": 1, "text": "go"},
    {"id": 2, "text": "goes"},
    {"id": 3, "text": "going"},
    {"id": 4, "text": "gone"}
  ]
}
```

`AnswerFeedback`:

```json
{
  "exercise_id": 101,
  "difficulty": "beginner",
  "selected_option_id": 1,
  "correct": false,
  "correct_option_id": 2,
  "correct_text": "goes",
  "explanation": "В Present Simple после he/she/it к глаголу добавляется -s: she goes to work."
}
```

Правила:

- `difficulty` — `beginner`, `intermediate` или `advanced`.
- `level_source` — `test`, если сложность взята из последнего результата
  теста выбранного языка, или `default`, если тест на этом языке ещё не
  пройден (тогда `beginner`).
- `exclude` — необязательный список ID через запятую, чтобы не повторять
  уже показанные задания. Когда исключены все варианты, начинается новый круг с учётом ошибок.
- `explanation` приходит и для верного, и для неверного ответа.
- Ошибки: 401 `unauthorized`, 404 `exercise_not_found`,
  422 `invalid_option` (`field: "option_id"`), 422 `validation_error`.

## Примеры заданий по уровням

| Уровень | Тема | Задание | Верный ответ |
| --- | --- | --- | --- |
| beginner | Present Simple | She ___ to work by bus every day. | goes |
| beginner | Past Simple | Yesterday we ___ to the cinema. | went |
| beginner | Артикль a/an | I have ___ apple every morning. | an |
| intermediate | Present Perfect | I ___ in this city since 2019. | have lived |
| intermediate | First Conditional | If it ___ tomorrow, we will stay at home. | rains |
| intermediate | Степени сравнения | This task is ___ than the previous one. | more difficult |
| advanced | Past Perfect | By the time we arrived, the film ___. | had already started |
| advanced | Passive after modal | The report must ___ by Friday, no exceptions. | be submitted |
| advanced | Third Conditional | Had I known about the delay, I ___ earlier. | would have left |

Грамматические задания и генератор хранятся в `questions.py` и `generator.py` в модуле exercises.

## Подбор и история

Параметр `kind` у `GET /api/v1/exercises/next` принимает `grammar` (по умолчанию), `vocabulary` или `listening`. Поле `audio_text` содержит текст для озвучивания только у заданий на слух. Это учебная практика с доступным в браузере текстом. Параметр `focus` выбирает конкретное задание из плана, если совпадают язык, навык и уровень. Приоритет получают ошибки, новые примеры и затем самые давние верные ответы.

`POST /api/v1/exercises/{id}/answer` принимает дополнительно `seconds` от 0 до 600. Каждая успешная проверка записывает попытку. Сервер определяет язык и правильность по ID задания.

`GET /api/v1/exercises/progress?language=ru&offset=300` возвращает недельную активность, серию дней, задания, примеры слов, правило и рекомендации текущего пользователя. Параметр `offset` для плана и подбора упражнений задаётся в минутах к UTC от −720 до 840. По умолчанию используется UTC.
