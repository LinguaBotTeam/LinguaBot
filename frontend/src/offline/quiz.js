(() => {
  const bank = {
    en: [
      ['We ___ friends.', 'are', 'am', 'is', 'С we глагол be принимает форму are.'],
      ['She ___ two cats.', 'has', 'have', 'having', 'В настоящем времени после she нужен глагол has.'],
      ['We eat soup with a ___.', 'spoon', 'pencil', 'key', 'Spoon — ложка, pencil — карандаш, key — ключ.'],
      ['I ___ him yesterday.', 'met', 'meet', 'meets', 'Yesterday указывает на прошлое. Прошедшая форма meet — met.'],
      ['The opposite of cold is ___.', 'hot', 'slow', 'sad', 'Cold означает «холодный», hot означает «горячий».'],
    ],
    ru: [
      ['Я ___ дома.', 'живу', 'живёт', 'живёте', 'С местоимением «я» нужна форма первого лица.'],
      ['Она купила ___ ручку.', 'синюю', 'синий', 'синей', 'Винительный падеж женского рода требует формы «синюю».'],
      ['Утром мы едим ___.', 'завтрак', 'полдник', 'ужин', 'Завтрак — первый утренний приём пищи.'],
      ['У меня нет ___.', 'билета', 'билет', 'билету', 'После «нет» нужен родительный падеж.'],
      ['Поезд прибывает на ___.', 'вокзал', 'аэропорт', 'магазин', 'Железнодорожный вокзал обслуживает пассажиров поездов.'],
    ],
    es: [
      ['Nosotros ___ en casa.', 'estamos', 'estoy', 'estás', 'Para indicar ubicación usamos estar. Nosotros estamos.'],
      ['Ella ___ dos gatos.', 'tiene', 'tengo', 'tienes', 'La tercera persona singular de tener es tiene.'],
      ['Bebo agua en un ___.', 'vaso', 'libro', 'zapato', 'Usamos un vaso para beber.'],
      ['Las casas son ___.', 'blancas', 'blanco', 'blanca', 'Casas es femenino plural. El adjetivo concuerda en género y número.'],
      ['El contrario de alto es ___.', 'bajo', 'verde', 'dulce', 'Alto y bajo describen alturas opuestas.'],
    ],
  };
  const get = id => document.getElementById(id);
  let index, correct;
  function show() {
    const rows = bank[get('lang').value];
    get('score').textContent = 'Верно — ' + correct + ' из ' + rows.length;
    get('options').replaceChildren();
    get('hint').textContent = '';
    get('next').hidden = true;
    if (index >= rows.length) {
      get('phrase').textContent = 'Практика завершена';
      get('next').hidden = false;
      get('next').textContent = 'Ещё раз';
      return;
    }
    get('next').textContent = 'Дальше';
    const [phrase, answer, b, c, rule] = rows[index];
    get('phrase').textContent = phrase;
    const choices = [answer, b, c];
    const start = Math.floor(Math.random() * 3);
    for (let i = 0; i < 3; i++) {
      const value = choices[(i + start) % 3];
      const button = document.createElement('button');
      button.className = 'option';
      button.textContent = value;
      button.onclick = () => {
        for (const option of get('options').children) option.disabled = true;
        if (value === answer) correct++;
        get('hint').textContent = (value === answer ? 'Верно! ' : 'Правильный ответ — ' + answer + '. ') + rule;
        get('score').textContent = 'Верно — ' + correct + ' из ' + rows.length;
        get('next').hidden = false;
      };
      get('options').append(button);
    }
  }
  function reset() { index = correct = 0; show(); }
  get('next').onclick = () => {
    if (index === bank[get('lang').value].length) reset();
    else { index++; show(); }
  };
  get('lang').onchange = reset;
  reset();
  if (navigator.serviceWorker) {
    navigator.serviceWorker.register('/sw.js')
      .then(() => navigator.serviceWorker.ready)
      .then(() => { get('cache').textContent = 'Готово к работе без сети. Сохраните эту страницу в закладки.'; })
      .catch(() => { get('cache').textContent = 'Браузер не смог сохранить задания офлайн.'; });
  }
})();
