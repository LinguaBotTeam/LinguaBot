"""Trusted correction guidance and examples for each learning language."""

from dataclasses import dataclass

from linguabot.core.languages import Language


@dataclass(frozen=True)
class LanguageGuidance:
    name: str
    grammar: str
    examples: str
    farewell: str


GUIDANCE: dict[Language, LanguageGuidance] = {
    "en": LanguageGuidance(
        name="English",
        grammar=(
            "Check agreement, verb forms, articles and question order. "
            "Never change I to you or my to your when correcting."
        ),
        examples=(
            'learner: He work here. -> {"reply":"What does he do?",'
            '"corrected_text":"He works here."} '
            'learner: Can I have tea? -> '
            '{"reply":"Of course. Would you like milk?",'
            '"corrected_text":null} '
            'learner: What country am I from? -> '
            '{"reply":"You have not told me yet.","corrected_text":null} '
        ),
        farewell="Goodbye! Take care.",
    ),
    "ru": LanguageGuidance(
        name="Russian",
        grammar=(
            "Check noun case, gender and subject-verb agreement. "
            "Check whether the verb agrees with the subject in questions "
            "as well as statements."
        ),
        examples=(
            'learner: Я хочу чашка чая. -> {"reply":"Конечно. С лимоном?",'
            '"corrected_text":"Я хочу чашку чая."} '
            'learner: Где находятся эта станция? -> '
            '{"reply":"Рядом с парком.",'
            '"corrected_text":"Где находится эта станция?"} '
            'learner: Можно чай? -> {"reply":"Конечно. С лимоном?",'
            '"corrected_text":null} '
            'learner: Из какой я страны? -> '
            '{"reply":"Вы ещё не сказали.","corrected_text":null} '
        ),
        farewell="До свидания! Всего доброго.",
    ),
    "es": LanguageGuidance(
        name="Spanish",
        grammar="Check gender, number, articles and verb agreement.",
        examples=(
            'learner: Yo quiere un café. -> {"reply":"¿Con leche?",'
            '"corrected_text":"Yo quiero un café."} '
            'learner: ¿Me pone un té? -> {"reply":"Claro. ¿Con limón?",'
            '"corrected_text":null} '
            'learner: ¿De qué país soy? -> '
            '{"reply":"Aún no me lo has dicho.","corrected_text":null} '
        ),
        farewell="¡Adiós! Que te vaya bien.",
    ),
}
