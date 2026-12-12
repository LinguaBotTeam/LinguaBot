(function () {
  const api = window.LinguaBotAPI;
  const root = document.querySelector('[data-chat]');
  if (!api || !root) return;

  const find = (name) => root.querySelector('[data-chat-' + name + ']');
  const auth = find('auth');
  const workspace = find('workspace');
  const create = find('create');
  const list = find('dialogues');
  const listEmpty = find('list-empty');
  const name = find('name');
  const languageLabel = find('language');
  const thread = find('thread');
  const empty = find('empty');
  const messages = find('messages');
  const status = find('status');
  const errorBox = find('error');
  const reload = find('reload');
  const form = find('form');
  const example = find('example');
  const exampleText = find('example-text');
  const input = form.elements.content;
  const send = find('send');
  const picker = find('picker');
  const pickerLanguage = find('picker-language');
  const pickerList = find('picker-list');
  const pickerStatus = find('picker-status');
  const pickerError = find('picker-error');
  const pickerClose = find('picker-close');
  const pickerRetry = find('picker-retry');

  const dateFormat = new Intl.DateTimeFormat('ru-RU', {
    day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit',
  });
  const pageSize = 100;
  const defaultLanguage = 'en';
  const languages = {
    en: { label: 'Английский', example: 'I would like a tea, please.' },
    ru: { label: 'Русский', example: 'Можно чашку чая, пожалуйста?' },
    es: { label: 'Испанский', example: 'Quisiera un té, por favor.' },
  };

  let dialogues = [];
  let active = null;
  let historyReady = false;
  let busy = false;
  let generation = 0;
  let creatingDialogue = false;

  function getDialogueLanguage(dialogue) {
    const language = dialogue?.language;
    return Object.hasOwn(languages, language) ? language : defaultLanguage;
  }

  function formatDate(value) {
    if (!value) return '';
    const date = new Date(/(Z|[+-]\d{2}:?\d{2})$/i.test(value) ? value : value + 'Z');
    return Number.isNaN(date.getTime()) ? '' : dateFormat.format(date);
  }

  function syncControls() {
    create.disabled = busy;
    reload.disabled = busy;
    list.querySelectorAll('button').forEach((button) => { button.disabled = busy; });
    form.hidden = !active || !historyReady;
    input.disabled = busy;
    send.disabled = busy || !input.value.trim();
    example.disabled = busy;
    pickerLanguage.disabled = creatingDialogue;
    pickerList.querySelectorAll('button').forEach((button) => { button.disabled = busy; });
    pickerClose.disabled = creatingDialogue;
    pickerRetry.disabled = busy;
  }

  function setStatus(message) {
    busy = Boolean(message);
    status.textContent = message;
    syncControls();
  }

  function setError(message, canReload = false) {
    errorBox.textContent = message;
    errorBox.hidden = !message;
    reload.hidden = !message || !canReload;
  }

  function renderDialogues() {
    list.replaceChildren();
    listEmpty.hidden = dialogues.length > 0;
    dialogues.forEach((dialogue) => {
      const item = document.createElement('li');
      const button = document.createElement('button');
      const label = document.createElement('strong');
      const details = document.createElement('span');
      button.className = 'chat-dialogue';
      button.type = 'button';
      if (active && dialogue.id === active.id) button.setAttribute('aria-current', 'true');
      label.textContent = dialogue.title;
      details.className = 'chat-muted';
      details.textContent = [languages[getDialogueLanguage(dialogue)].label,
        formatDate(dialogue.created_at)].filter(Boolean).join(' · ');
      button.append(label, details);
      button.addEventListener('click', () => {
        run('Загружаем историю…', (current) => openDialogue(dialogue, current), true);
      });
      item.append(button);
      list.append(item);
    });
    syncControls();
  }

  function setActive(dialogue) {
    active = dialogue;
    historyReady = false;
    name.textContent = dialogue ? dialogue.title : 'Выберите диалог';
    const language = getDialogueLanguage(dialogue);
    languageLabel.textContent = dialogue ? languages[language].label : '';
    languageLabel.hidden = !dialogue;
    messages.replaceChildren();
    empty.hidden = false;
    empty.textContent = dialogue
      ? 'Напишите первое сообщение, чтобы начать разговор.'
      : 'Создайте диалог или выберите сохранённый.';
    input.value = '';
    example.hidden = !dialogue || dialogue.scenario !== 'cafe';
    exampleText.lang = language;
    exampleText.textContent = languages[language].example;
    renderDialogues();
  }

  function appendMessage(message) {
    const language = getDialogueLanguage(active);
    const item = document.createElement('li');
    item.className = 'chat-message' + (message.role === 'user' ? ' is-user' : '');
    const speaker = document.createElement('p');
    speaker.className = 'chat-speaker';
    speaker.textContent = message.role === 'user' ? 'Вы' : 'LinguaBot';
    const content = document.createElement('p');
    content.className = 'chat-message-text';
    content.lang = language;
    content.textContent = message.content;
    item.append(speaker, content);
    if (message.role === 'assistant' && 'speechSynthesis' in window) {
      const listen = document.createElement('button');
      listen.type = 'button';
      listen.className = 'link-button';
      listen.textContent = 'Прослушать';
      listen.onclick = () => Study.say(message.content, language, find('status'));
      item.append(listen);
    }
    if (message.correction) {
      const correction = document.createElement('p');
      correction.className = 'chat-correction';
      correction.lang = language === 'es' ? 'es' : 'ru';
      correction.textContent = message.correction;
      item.append(correction);
    }
    messages.append(item);
    empty.hidden = true;
    example.hidden = true;
  }

  function scrollToLatest() {
    thread.scrollTop = thread.scrollHeight;
  }

  async function readPages(request, isCurrent) {
    const items = new Map();
    let offset = 0;
    while (isCurrent()) {
      const page = await request(pageSize, offset);
      if (!isCurrent()) break;
      if (!Array.isArray(page)) throw new Error('Сервер вернул неожиданный ответ.');
      page.forEach((item) => items.set(item.id, item));
      if (page.length < pageSize) break;
      offset += page.length;
    }
    return Array.from(items.values());
  }

  async function openDialogue(dialogue, isCurrent) {
    setActive(dialogue);
    const history = await readPages(
      (limit, offset) => api.getDialogueMessages(dialogue.id, limit, offset), isCurrent,
    );
    if (!isCurrent()) return;
    history.forEach(appendMessage);
    historyReady = true;
    syncControls();
    scrollToLatest();
    const url = new URL(window.location.href);
    url.searchParams.set('dialogue', String(dialogue.id));
    window.history.replaceState(null, '', url);
  }

  async function run(message, action, canReload = false, onError = null) {
    if (busy) return;
    const token = api.getToken();
    if (!token) {
      refresh();
      return;
    }
    const version = ++generation;
    const isCurrent = () => version === generation && token === api.getToken();
    setError('');
    setStatus(message);
    try {
      await action(isCurrent);
    } catch (error) {
      if (isCurrent() && error.code === 'unauthorized') {
        api.clearSession();
        document.dispatchEvent(new CustomEvent('linguabot:auth-changed'));
      } else if (isCurrent()) {
        if (onError) onError(error);
        else setError(error.message || 'Не удалось выполнить запрос.', canReload);
      }
    } finally {
      if (isCurrent()) {
        setStatus('');
      } else if (version === generation) {
        refresh();
      }
    }
  }

  function refresh() {
    generation += 1;
    creatingDialogue = false;
    if (picker.open) picker.close();
    const signedIn = Boolean(api.getToken());
    auth.hidden = signedIn;
    workspace.hidden = !signedIn;
    dialogues = [];
    setStatus('');
    setError('');
    setActive(null);
    if (!signedIn) return;

    run('Загружаем диалоги…', async (isCurrent) => {
      const items = await readPages(api.listDialogues, isCurrent);
      if (!isCurrent()) return;
      dialogues = items;
      renderDialogues();
      const requested = new URLSearchParams(window.location.search).get('dialogue');
      const selected = dialogues.find((item) => String(item.id) === requested)
        || dialogues.find(item => getDialogueLanguage(item) === Study.language());
      if (selected) await openDialogue(selected, isCurrent);
    }, true);
  }

  function setPickerError(message, canRetry = false) {
    pickerError.textContent = message;
    pickerError.hidden = !message;
    pickerRetry.hidden = !canRetry;
  }

  async function loadScenarios() {
    if (busy || !picker.open) return;
    pickerList.replaceChildren();
    pickerList.hidden = true;
    setPickerError('');
    pickerStatus.textContent = 'Загружаем темы…';
    await run('Загружаем темы…', async (isCurrent) => {
      const topics = await api.listScenarios();
      if (!isCurrent() || !picker.open) return;
      if (!Array.isArray(topics) || topics.some((topic) =>
        !topic || typeof topic.title !== 'string' || !topic.title.trim() ||
        typeof topic.scenario !== 'string' || !topic.scenario.trim(),
      )) {
        throw new Error('Сервер вернул неожиданный список тем.');
      }
      if (!topics.length) {
        setPickerError('Темы пока недоступны.', true);
        return;
      }
      topics.forEach((topic) => {
        const item = document.createElement('li');
        const button = document.createElement('button');
        button.className = 'chat-dialogue chat-scenario-option';
        button.type = 'button';
        button.textContent = topic.title;
        button.addEventListener('click', () => createDialogue(topic));
        item.append(button);
        pickerList.append(item);
      });
      pickerList.hidden = false;
      syncControls();
    }, false, () => {
      if (picker.open) setPickerError('Не удалось загрузить темы. Попробуйте ещё раз.', true);
    });
    if (!picker.open) return;
    pickerStatus.textContent = '';
    if (document.activeElement === pickerClose || document.activeElement === pickerRetry ||
        document.activeElement === document.body) {
      (pickerRetry.hidden ? pickerLanguage : pickerRetry).focus();
    }
  }

  async function createDialogue(topic) {
    if (busy || creatingDialogue || !picker.open) return;
    const language = pickerLanguage.value;
    let opened = null;
    creatingDialogue = true;
    setPickerError('');
    pickerStatus.textContent = 'Создаём диалог…';
    await run('Создаём диалог…', async (isCurrent) => {
      const dialogue = await api.createDialogue(topic.title, topic.scenario, language);
      if (!isCurrent()) return;
      Study.choose(language);
      picker.close();
      dialogues.unshift(dialogue);
      await openDialogue(dialogue, isCurrent);
      if (isCurrent()) opened = dialogue;
    }, true, (error) => {
      const message = error.message || 'Не удалось создать диалог.';
      if (picker.open) setPickerError(message);
      else setError(message, true);
    });
    creatingDialogue = false;
    pickerStatus.textContent = '';
    syncControls();
    if (!busy && opened && active === opened && historyReady) input.focus();
  }

  create.addEventListener('click', () => {
    if (busy || picker.open) return;
    if (!api.getToken()) {
      refresh();
      return;
    }
    pickerLanguage.value = Study.language();
    picker.showModal();
    loadScenarios();
  });
  pickerClose.addEventListener('click', () => picker.close());
  pickerRetry.addEventListener('click', loadScenarios);
  picker.addEventListener('cancel', (event) => {
    if (creatingDialogue) event.preventDefault();
  });
  reload.addEventListener('click', refresh);

  form.addEventListener('submit', (event) => {
    event.preventDefault();
    const content = input.value.trim();
    if (!active || !historyReady || !content || content.length > 4000) return;
    const dialogueId = active.id;
    run('LinguaBot готовит ответ…', async (isCurrent) => {
      const started = performance.now();
      const pair = await api.sendDialogueMessage(dialogueId, content);
      if (!isCurrent()) return;
      appendMessage(pair.user_message);
      appendMessage(pair.assistant_message);
      // Local timings only. Never put message text or identifiers into marks.
      if (performance.measure) {
        try { performance.measure('LinguaBot.reply', {start: started}); } catch {}
      }
      input.value = '';
      scrollToLatest();
    }).then(() => {
      if (!workspace.hidden && active && active.id === dialogueId && !input.disabled) {
        input.focus();
      }
    });
  });
  input.addEventListener('input', syncControls);
  input.addEventListener('keydown', (event) => {
    if (event.key === 'Enter' && !event.shiftKey && !event.isComposing && event.keyCode !== 229) {
      event.preventDefault();
      if (!send.disabled) form.requestSubmit();
    }
  });
  example.addEventListener('click', () => {
    input.value = exampleText.textContent;
    syncControls();
    input.focus();
  });
  root.querySelectorAll('[data-chat-auth-mode]').forEach((button) => {
    button.addEventListener('click', () => window.LinguaBotAuth.open(button.dataset.chatAuthMode));
  });
  document.addEventListener('linguabot:auth-changed', refresh);
  refresh();
})();
