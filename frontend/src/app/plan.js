(() => {
  const api = window.LinguaBotAPI;
  const find = name => document.querySelector('[data-' + name + ']');
  const put = (name, value) => { find(name).textContent = value; };
  function element(tag, value) {
    const node = document.createElement(tag);
    node.textContent = value;
    return node;
  }
  function link(label, href, external = false) {
    const node = element('a', label);
    node.className = 'text-link';
    node.href = href;
    if (external) {
      node.target = '_blank';
      node.rel = 'noopener noreferrer';
    }
    return node;
  }
  const route = (kind, id) => './exercise.html?kind=' + kind + (id ? '&focus=' + id : '');
  const labels = {grammar: 'Грамматика', vocabulary: 'Лексика', listening: 'Аудирование', chat: 'Диалог'};
  function render(data) {
    const lang = data.language;
    put('speech-status', '');
    put('level', data.cefr ? 'Уровень ' + data.cefr : 'Начальный уровень · тест ещё не пройден');
    put('goal', data.tasks.length + ' из 4');
    document.querySelector('progress').value = data.tasks.length;
    find('tasks').replaceChildren();
    for (const [kind, label] of Object.entries(labels)) {
      const done = data.tasks.includes(kind);
      const task = link((done ? '✓ ' : '○ ') + label, kind === 'chat' ? './chat.html' : route(kind));
      task.className = done ? 'task done' : 'task';
      task.setAttribute('aria-label', label + (done ? ' выполнено' : ' начать'));
      find('tasks').append(task);
    }
    put('award', data.tasks.length === 4 ? '★ Полный круг! План на сегодня выполнен.' :
      'Дайте по одному верному ответу в каждом разделе и обменяйтесь репликами с ботом.');
    find('words').replaceChildren();
    for (const term of data.terms) {
      const card = element('article', '');
      const play = element('button', 'Прослушать');
      play.className = 'link-button';
      play.onclick = () => Study.say(term.example, lang, find('speech-status'));
      const title = element('h3', term.word);
      title.lang = lang;
      title.append(play);
      const phrase = element('p', term.example);
      phrase.lang = lang;
      const tools = element('div', '');
      const word = encodeURIComponent(term.word.toLowerCase());
      const target = lang === 'ru' ? 'en' : 'ru';
      tools.append(link('Проверить', route('vocabulary', term.id)),
        link('На слух', route('listening', term.listening_id)),
        link('Викисловарь ↗', 'https://' + lang + '.wiktionary.org/wiki/' + word, true),
        link('Перевести ↗', 'https://translate.google.com/?sl=' + lang + '&tl=' + target +
          '&text=' + encodeURIComponent(term.example) + '&op=translate', true));
      card.append(title, phrase, element('small', term.gloss), tools);
      find('words').append(card);
    }
    find('advice').replaceChildren();
    data.advice.forEach(item => {
      const li = element('li', '');
      li.append(link(item.text, route(item.kind, item.id)));
      find('advice').append(li);
    });
    put('conversation', data.corrections ?
      'Разберите исправления в теме «' + data.scenario + '» и попробуйте ещё раз. Исправлений за всё время — ' + data.corrections + '.' :
      'Для следующего разговора попробуйте тему «' + data.scenario + '».');
    put('topic', data.grammar.topic);
    put('rule', data.grammar.rule);
    put('example', data.grammar.example);
    find('rule-link').href = route('grammar', data.grammar.id);
    put('totals', 'Слов — ' + data.words.length + ' · Тем — ' + data.topics.length +
      ' · Сценариев — ' + data.scenarios.length);
    put('counts', 'Верных ответов в упражнениях — ' + data.correct + ' из ' + data.answers +
      '. Время на ответы — около ' + Math.round(data.seconds / 60) + ' мин.');
    find('week').replaceChildren();
    const max = Math.max(1, ...data.week.map(day => day.count));
    data.week.forEach(day => {
      const col = element('div', '');
      const bar = element('i', '');
      bar.style.height = (day.count / max * 58 + 2) + 'px';
      const name = new Date(day.date + 'T12:00:00').toLocaleDateString('ru', {weekday: 'short'});
      col.title = day.date;
      col.append(element('b', day.count), bar, element('span', name));
      find('week').append(col);
    });
    put('series', 'Дней подряд — ' + data.streak + '. Дней практики — ' + data.days + '.');
    const awards = [];
    if (data.correct) awards.push('Первый успех');
    if (data.streak >= 3) awards.push('Три дня подряд');
    if (data.words.length >= 5) awards.push('Знаток слов');
    if (data.scenarios.length >= 3) awards.push('Собеседник');
    put('achievements', awards.length ? '★ ' + awards.join(' · ') : 'Первый верный ответ откроет награду.');
    find('details').replaceChildren();
    for (const [key, title] of [['words','Выучено слов'], ['topics','Темы с верным ответом'],
                                ['scenarios','Темы диалогов']]) {
      const list = data[key];
      find('details').append(element('p', title + ' — ' + list.length +
        (list.length ? '. ' + list.join(', ') : '')));
    }
    find('details').append(element('small', 'Слово засчитывается за верный последний ответ и в контексте, и на слух. График учитывает ответы, сообщения и тесты.'));
    find('dashboard').hidden = false;
  }

  let serial = 0;
  async function load() {
    const version = ++serial;
    clearRecording();
    find('dashboard').hidden = true;
    find('sign-in').hidden = !!api.getToken();
    find('reload').hidden = true;
    if (!api.getToken()) {
      put('status', 'Войдите, чтобы получить персональный план и увидеть прогресс.');
      return;
    }
    put('status', 'Загружаем ваш план…');
    try {
      const data = await api.getProgress(Study.language());
      if (version !== serial) return;
      put('status', '');
      render(data);
      reminderSettings();
    } catch (error) {
      if (version !== serial) return;
      put('status', error.message);
      find('reload').hidden = false;
    }
  }

  function reminderSettings() {
    const time = Study.read('reminder');
    find('time').value = time || '19:00';
    find('disable').hidden = !time;
    put('remind', time ? 'Изменить время' : 'Включить');
    put('notice', time ? 'Напоминание включено на ' + time + '. Также сообщим о верных ответах.' : '');
  }
  find('remind').onclick = async () => {
    if (!find('time').reportValidity()) return;
    const token = api.getToken();
    try {
      if (!window.Notification || await Notification.requestPermission() !== 'granted')
        throw new Error();
      if (api.getToken() !== token) return;
      if (!Study.save('reminder', find('time').value)) throw new Error();
      reminderSettings();
      Study.checkReminder();
    } catch {
      put('notice', 'Уведомления недоступны. Можно скачать напоминание для календаря.');
    }
  };
  find('disable').onclick = () => {
    Study.save('reminder', null);
    reminderSettings();
  };
  find('calendar').onclick = () => {
    if (!find('time').reportValidity()) return;
    const now = new Date();
    const [hour, minute] = find('time').value.split(':').map(Number);
    const start = new Date(now);
    start.setHours(hour, minute, 0, 0);
    if (start <= now) start.setDate(start.getDate() + 1);
    const compact = d => d.toISOString().replace(/[-:]/g, '').slice(0, 15);
    const local = new Date(start.getTime() - start.getTimezoneOffset() * 60000);
    const file = ['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//LinguaBot//Study//RU',
      'BEGIN:VEVENT','UID:' + now.getTime() + '@linguabot','DTSTAMP:' + compact(now) + 'Z',
      'DTSTART:' + compact(local),'DURATION:PT15M','RRULE:FREQ=DAILY',
      'SUMMARY:LinguaBot · Практика','URL:' + location.origin + '/plan.html',
      'BEGIN:VALARM','TRIGGER:PT0S','ACTION:DISPLAY','DESCRIPTION:LinguaBot',
      'END:VALARM','END:VEVENT','END:VCALENDAR',''].join('\r\n');
    const a = link('', URL.createObjectURL(new Blob([file], {type:'text/calendar'})));
    a.download = 'LinguaBot.ics';
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 5000);
  };

  let recorder, recordingUrl;
  function clearRecording() {
    if (recorder?.state === 'recording') recorder.stop();
    recorder = null;
    if (recordingUrl) URL.revokeObjectURL(recordingUrl);
    recordingUrl = null;
    find('recording').removeAttribute('src');
    find('recording').hidden = true;
    put('record', 'Записать голос');
    put('mic', '');
  }
  find('record').onclick = async () => {
    if (recorder?.state === 'recording') {
      recorder.stop();
      return;
    }
    clearRecording();
    const version = serial;
    const button = find('record');
    button.disabled = true;
    let stream;
    try {
      stream = await navigator.mediaDevices.getUserMedia({audio: true});
      if (version !== serial) {
        stream.getTracks().forEach(track => track.stop());
        return;
      }
      const capture = new MediaRecorder(stream);
      recorder = capture;
      const chunks = [];
      capture.ondataavailable = e => chunks.push(e.data);
      capture.onstop = () => {
        stream.getTracks().forEach(track => track.stop());
        if (recorder !== capture) return;
        recordingUrl = URL.createObjectURL(new Blob(chunks, {type: capture.mimeType}));
        find('recording').src = recordingUrl;
        find('recording').hidden = false;
        put('record', 'Записать ещё раз');
      };
      capture.start();
      put('record', 'Остановить запись');
      setTimeout(() => { if (capture.state === 'recording') capture.stop(); }, 15000);
    } catch {
      stream?.getTracks().forEach(track => track.stop());
      put('mic', 'Проверьте доступ к микрофону и поддержку записи в браузере.');
    } finally { button.disabled = false; }
  };
  window.addEventListener('pagehide', clearRecording);
  find('sign-in').onclick = () => window.LinguaBotAuth.open('login');
  find('reload').onclick = load;
  document.addEventListener('linguabot:auth-changed', load);
  document.addEventListener('study-change', load);
  load();
})();
