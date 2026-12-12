"""Private per-user, per-language history and study plan."""
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone

from sqlalchemy import select

from linguabot.modules.assessment.models import TestResult
from linguabot.modules.assessment.repository import TestResultRepository
from linguabot.modules.dialogues.models import Dialogue, Message
from linguabot.modules.dialogues.scenarios.catalog import SCENARIOS
from .generator import CATALOG
from .models import Attempt


def local_day(offset, stamp=None):
    value = stamp or datetime.now(timezone.utc)
    return (value + timedelta(minutes=offset)).date()


async def history(session, user_id, language):
    statement = select(Attempt).where(
        Attempt.user_id == user_id, Attempt.language == language
    ).order_by(Attempt.id)
    return list(await session.scalars(statement))


def lesson(language, level, kind, attempts, day, excluded=()):
    """Revisit errors first, rotate new words daily, then review oldest successes."""
    items = [item for item in CATALOG.values()
             if item["language"] == language and item["difficulty"] == level
             and item["kind"] == kind]
    if kind != "grammar":
        start = (day.toordinal() * 5) % len(items)
        items = items[start:] + items[:start]
    latest = {a.exercise_id: a for a in attempts}

    def priority(item):
        last = latest.get(item["id"])
        if not last:
            return (1, 0)
        return (2 if last.correct else 0, last.id)

    available = [item for item in items if item["id"] not in excluded]
    return sorted(available or items, key=priority)


def example(item):
    key = item["correct_option_id"]
    answer = next(o["text"] for o in item["options"] if o["id"] == key)
    return item["prompt"].replace("___", answer)


async def plan(session, user, language, offset):
    today = local_day(offset)
    result = await TestResultRepository(session).get_latest_by_user(user.id, language)
    level = result.level if result and result.level in ("beginner", "intermediate", "advanced") else "beginner"
    attempts = await history(session, user.id, language)
    days = Counter()
    latest = {}
    tasks = set()
    for attempt in attempts:
        day = local_day(offset, attempt.created_at)
        days[day] += 1
        item = CATALOG.get(attempt.exercise_id)
        if item:
            latest[attempt.exercise_id] = attempt.correct
            if day == today and attempt.correct:
                tasks.add(item["kind"])

    chat = await session.execute(
        select(Dialogue.scenario, Message.created_at, Message.correction.is_not(None))
        .join(Message, Message.dialogue_id == Dialogue.id)
        .where(Dialogue.user_id == user.id, Dialogue.language == language,
               Message.role == "user")
    )
    scenarios, fixes = set(), Counter()
    for scenario, stamp, corrected in chat:
        day = local_day(offset, stamp)
        days[day] += 1
        if day == today:
            tasks.add("chat")
        if scenario in SCENARIOS:
            scenarios.add(scenario)
            if corrected:
                fixes[scenario] += 1
    tests = await session.scalars(select(TestResult.taken_at).where(
        TestResult.user_id == user.id, TestResult.language == language
    ))
    for stamp in tests:
        days[local_day(offset, stamp)] += 1
    streak = 0
    cursor = today if days[today] else today - timedelta(days=1)
    while days[cursor]:
        streak += 1
        cursor -= timedelta(days=1)

    words = defaultdict(set)
    topics = set()
    for key, correct in latest.items():
        item = CATALOG[key]
        if correct:
            if "word" in item:
                words[item["word"]].add(item["kind"])
            else:
                topics.add(item["topic"])
    mastered = sorted(w for w, kinds in words.items() if len(kinds) == 2)

    # Keep today's examples stable after a successful answer.
    prior = [a for a in attempts if local_day(offset, a.created_at) < today]
    terms = lesson(language, level, "vocabulary", prior, today)[:5]
    grammar = lesson(language, level, "grammar", attempts, today)[0]
    advice = []
    for key, ok in reversed(latest.items()):
        item = CATALOG[key]
        if not ok and item["difficulty"] == level:
            label = item.get("word", item["topic"])
            hint = {"grammar": "Повторите правило", "vocabulary": "Закрепите слово",
                    "listening": "Разберите на слух"}[item["kind"]]
            advice.append(dict(text=f"{hint} «{label}»", kind=item["kind"], id=key))
            if len(advice) == 3:
                break
    if not advice:
        advice.append(dict(text=f'Попробуйте тему «{grammar["topic"]}»',
                           kind="grammar", id=grammar["id"]))
    suggested = next((s for s in SCENARIOS if s not in scenarios), "introductions")
    if fixes:
        suggested = fixes.most_common(1)[0][0]
    week = [today - timedelta(days=i) for i in reversed(range(7))]
    return dict(
        language=language, level=level, cefr=result.cefr if result else None,
        week=[dict(date=d.isoformat(), count=days[d]) for d in week],
        streak=streak, days=len(days), tasks=sorted(tasks), words=mastered,
        topics=sorted(topics), scenarios=sorted(SCENARIOS[s].title for s in scenarios),
        answers=len(attempts), correct=sum(a.correct for a in attempts),
        seconds=sum(a.seconds for a in attempts), advice=advice,
        scenario=SCENARIOS[suggested].title, corrections=fixes[suggested],
        grammar=dict(topic=grammar["topic"], rule=grammar["explanation"],
                     example=example(grammar), id=grammar["id"]),
        terms=[dict(word=t["word"], example=t["example"], gloss=t["gloss"],
                    id=t["id"], listening_id=t["id"] + 40)
               for t in terms],
    )
