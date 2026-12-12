"""Stable IDs: append rows within a level, never renumber existing ones."""
import re
from typing import Literal

from .questions import DIFFICULTIES, EXERCISES_BY_ID

Kind = Literal["grammar", "vocabulary", "listening"]
LANGUAGES = ("en", "ru", "es")
# Brackets mark the phrase to remove in cloze mode or recognise by ear.
LESSONS = {
    "beginner": """
I read a [book] before bed.|Перед сном я читаю [книгу].|Leo un [libro] antes de dormir.
I drink [water] when I am thirsty.|Когда мне хочется пить, я пью [воду].|Bebo [agua] cuando tengo sed.
We catch the [bus] at the stop.|На остановке мы садимся в [автобус].|Tomamos el [autobús] en la parada.
I cut the [bread] into slices.|Я нарезаю [хлеб] ломтиками.|Corto el [pan] en rebanadas.
I open the [window] for fresh air.|Я открываю [окно], чтобы проветрить комнату.|Abro la [ventana] para ventilar.
The [train] leaves from platform two.|[Поезд] отправляется со второго пути.|El [tren] sale del andén dos.
The [sun] rises in the east.|[Солнце] встаёт на востоке.|El [sol] sale por el este.
This [key] opens the door.|Этот [ключ] открывает дверь.|Esta [llave] abre la puerta.
An [umbrella] keeps me dry in the rain.|В дождь меня спасает [зонт].|Uso un [paraguas] cuando llueve.
I pay the [bill] after dinner.|После ужина я оплачиваю [счёт].|Pago la [cuenta] después de cenar.
The [doctor] sees patients at the clinic.|В клинике [врач] принимает пациентов.|El [médico] atiende a los pacientes en la clínica.
The [museum] displays old paintings.|В этом [музее] выставлены старые картины.|El [museo] expone cuadros antiguos.
I buy a [ticket] for the concert.|Я покупаю [билет] на концерт.|Compro una [entrada] para el concierto.
My [sister] is my parents’ daughter.|Моя [сестра] — дочь моих родителей.|Mi [hermana] es hija de mis padres.
I wear a [coat] in winter.|Зимой я ношу [пальто].|En invierno llevo un [abrigo].
""",
    "intermediate": """
We have a job [interview] on Monday.|В понедельник у нас [собеседование] с кандидатом.|El lunes tenemos una [entrevista] de trabajo.
We missed our [flight] at the airport.|В аэропорту мы опоздали на свой [рейс].|Perdimos nuestro [vuelo] en el aeropuerto.
Please keep the [receipt] as proof of purchase.|Сохраните [чек] для подтверждения покупки.|Guarde el [recibo] como comprobante de compra.
I signed a rental [contract] for a year.|Я подписал [договор] аренды на год.|Firmé un [contrato] de alquiler por un año.
The [deadline] for applications is Friday.|[Срок] подачи заявок истекает в пятницу.|El [plazo] de inscripción vence el viernes.
She asked for a [refund] after returning the shoes.|Вернув обувь, она попросила [возврат] денег.|Pidió un [reembolso] al devolver los zapatos.
We need [permission] to enter the building.|Для входа в здание нужно [разрешение].|Necesitamos [permiso] para entrar en el edificio.
I made a table [reservation] for two.|Я оформил [бронь] столика на двоих.|Hice una [reserva] de mesa para dos.
They offer a student [discount] of ten percent.|Студентам положена [скидка] в десять процентов.|Ofrecen un [descuento] del diez por ciento a estudiantes.
The [luggage] is too heavy to carry.|Этот [багаж] слишком тяжёлый, чтобы нести его в руках.|El [equipaje] pesa demasiado para llevarlo a mano.
We reached an [agreement] after negotiations.|После переговоров мы заключили [соглашение].|Llegamos a un [acuerdo] tras negociar.
The [forecast] promises rain tomorrow.|[Прогноз] погоды обещает завтра дождь.|El [pronóstico] anuncia lluvia para mañana.
The storm caused a two-hour [delay].|Из-за грозы произошла [задержка] на два часа.|La tormenta provocó un [retraso] de dos horas.
My [neighbour] lives next door.|Мой [сосед] живёт за стеной.|Mi [vecino] vive al lado.
The [schedule] lists all departure times.|В [расписании] указано время отправления всех поездов.|El [horario] indica todas las salidas.
""",
    "advanced": """
The board assessed the [feasibility] of the proposal.|Совет оценил [осуществимость] предложения.|La junta evaluó la [viabilidad] de la propuesta.
Both sides made [concessions] to end the dispute.|Чтобы прекратить спор, стороны пошли на [уступки].|Ambas partes hicieron [concesiones] para zanjar la disputa.
The audit exposed a [discrepancy] between the figures.|Аудит выявил [расхождение] между цифрами.|La auditoría reveló una [discrepancia] entre las cifras.
This [clause] limits liability under the contract.|Этот [пункт] договора ограничивает ответственность.|Esta [cláusula] limita la responsabilidad contractual.
The new law sets a [precedent] for future cases.|Новый закон создаёт [прецедент] для будущих дел.|La nueva ley sienta un [precedente] para casos futuros.
The wording leaves room for [ambiguity].|Формулировка допускает [двусмысленность].|La redacción deja margen para la [ambigüedad].
The team showed [resilience] in the face of setbacks.|Команда проявила [стойкость] перед лицом неудач.|El equipo mostró [resiliencia] ante los contratiempos.
The editor questioned the source’s [credibility].|Редактор поставил под сомнение [достоверность] источника.|El editor puso en duda la [credibilidad] de la fuente.
They reached a [consensus] after a lengthy debate.|После долгих дебатов участники достигли [консенсуса].|Alcanzaron un [consenso] tras un largo debate.
The committee rejected the [amendment] to the bill.|Комитет отклонил [поправку] к законопроекту.|La comisión rechazó la [enmienda] al proyecto de ley.
The project exceeded its budget due to an [oversight].|Из-за досадного [упущения] проект вышел за рамки бюджета.|El proyecto superó el presupuesto por un [descuido].
Lack of funding is a major [obstacle] to research.|Нехватка средств стала серьёзным [препятствием] для исследований.|La falta de fondos es un [obstáculo] para la investigación.
The ruling has far-reaching [implications] for trade.|Решение имеет далеко идущие [последствия] для торговли.|El fallo tiene profundas [repercusiones] en el comercio.
Greater [transparency] helps prevent corruption.|Большая [прозрачность] помогает предотвратить коррупцию.|Una mayor [transparencia] ayuda a prevenir la corrupción.
The essay challenges a common [misconception].|Эссе опровергает распространённое [заблуждение].|El ensayo refuta una [idea errónea] muy extendida.
""",
}

# Each template supplies interchangeable contexts and a set of inflections.
TEMPLATES = {
    "en": [
        ("Present Simple", "{} ___ here every day.", "Anna|Ben|My sister", "works|work|working|worked", "В настоящем времени с подлежащим в третьем лице единственного числа добавляем -s."),
        ("Second Conditional", "If I had time, I ___ {}.", "more|at home|with you", "would study|will study|study|studies", "Воображаемое условие в настоящем требует would и инфинитива без to."),
        ("Инверсия", "Never before ___ such {}.", "a view|a delay|an offer", "had I seen|I had seen|I saw|did I seen", "После отрицательного оборота в начале предложения вспомогательный глагол выносим перед подлежащим."),
    ],
    "ru": [
        ("Согласование", "На столе лежит ___ {}.", "тетрадь|газета|книга", "новая|новый|новое|новые", "Существительное женского рода в единственном числе требует формы «новая»."),
        ("Дательный падеж", "Мы подошли к ___ {}.", "дому|зданию|окну", "большому|большим|большого|большом", "После предлога «к» нужен дательный падеж. У прилагательного здесь окончание -ому."),
        ("Управление", "Вопреки ___ {}, встреча состоялась.", "эксперта|комиссии|аналитиков", "прогнозу|прогноза|прогнозом|прогноз", "Производный предлог «вопреки» требует дательного падежа."),
    ],
    "es": [
        ("Presente", "{} ___ español.", "Ana|Luis|Mi hermano", "habla|hablas|hablo|hablan", "Con un sujeto singular de tercera persona, hablar termina en -a."),
        ("Subjuntivo", "Quiero que tú ___ {}.", "mañana|a tiempo|antes de las seis", "llegues|llegas|llegar|llegarás", "Un deseo con cambio de sujeto exige que y el subjuntivo."),
        ("Condicional compuesto", "Si lo hubiera sabido, yo ___ {}.", "antes|a tiempo|ayer", "habría llamado|llamaré|llamaba|he llamado", "Para un resultado hipotético pasado usamos habría y el participio."),
    ],
}


def options(values, shift):
    rotated = values[shift:] + values[:shift]
    return [{"id": i, "text": text} for i, text in enumerate(rotated, 1)], rotated.index(values[0]) + 1


def generate():
    for lang_index, language in enumerate(LANGUAGES):
        for level_index, difficulty in enumerate(DIFFICULTIES):
            base = 10000 + lang_index * 1000 + level_index * 100
            shared = dict(language=language, difficulty=difficulty)
            topic, template, contexts, forms, rule = TEMPLATES[language][level_index]
            for i, context in enumerate(contexts.split("|")):
                choices, key = options(forms.split("|"), (i + level_index) % 4)
                yield dict(**shared, id=base + i, topic=topic, kind="grammar",
                           prompt=template.format(context), options=choices,
                           correct_option_id=key, explanation=rule)
            rows = [line.split("|") for line in LESSONS[difficulty].strip().splitlines()]
            phrases = [row[lang_index] for row in rows]
            words = [re.search(r"\[(.+?)\]", phrase)[1] for phrase in phrases]
            for i, phrase in enumerate(phrases):
                example = phrase.replace("[", "").replace("]", "")
                gloss = rows[i][0 if language == "ru" else 1].replace("[", "").replace("]", "")
                for kind, offset in (("vocabulary", 10), ("listening", 50)):
                    values = [words[(i + j) % len(words)] for j in (0, 3, 7, 11)]
                    choices, key = options(values, (i * 3 + level_index + offset // 10) % 4)
                    listening = kind == "listening"
                    yield dict(
                        **shared, id=base + offset + i, kind=kind, word=words[i],
                        topic="На слух" if listening else "Слово в контексте",
                        prompt="Какое слово или выражение прозвучало?" if listening
                        else re.sub(r"\[.+?\]", "___", phrase) + " · " + gloss,
                        options=choices, correct_option_id=key, example=example, gloss=gloss,
                        explanation=f"{example} — {gloss}",
                    )


CATALOG = {key: dict(item, kind="grammar") for key, item in EXERCISES_BY_ID.items()}
CATALOG.update({item["id"]: item for item in generate()})
