const Study = (() => {
  const api = window.LinguaBotAPI;
  const picker = document.querySelector('[data-study-language]');
  const locales = {en: 'en-US', ru: 'ru-RU', es: 'es-ES'};
  const key = name => 'linguabot-' + name + '-' + (api.getStoredUser()?.id ?? 'guest');
  function read(name) {
    try { return localStorage.getItem(key(name)); } catch { return null; }
  }
  function save(name, value) {
    try {
      if (value === null) localStorage.removeItem(key(name));
      else localStorage.setItem(key(name), value);
      return true;
    } catch { return false; }
  }
  let current;
  function choose(code) {
    current = Object.hasOwn(locales, code) ? code : 'en';
    if (picker) picker.value = current;
    save('study', current);
  }
  choose(read('study'));
  picker?.addEventListener('change', () => {
    choose(picker.value);
    window.speechSynthesis?.cancel();
    document.dispatchEvent(new Event('study-change'));
  });
  document.addEventListener('linguabot:auth-changed', () => {
    window.speechSynthesis?.cancel();
    choose(read('study') || current);
  });

  function say(text, language, status) {
    const synth = window.speechSynthesis;
    if (!synth || !window.SpeechSynthesisUtterance) {
      status.textContent = 'Для озвучивания нужен браузер с синтезом речи.';
      return;
    }
    synth.cancel();
    const clip = new SpeechSynthesisUtterance(text);
    clip.lang = locales[language];
    clip.rate = 0.88;
    const voice = synth.getVoices().find(v => v.lang.toLowerCase().startsWith(language));
    if (voice) clip.voice = voice;
    status.textContent = '';
    clip.onerror = event => {
      if (!['canceled', 'interrupted'].includes(event.error))
        status.textContent = 'Не удалось воспроизвести. Проверьте голос для выбранного языка на устройстве.';
    };
    synth.speak(clip);
  }

  async function notify(title, body, tag) {
    if (window.Notification?.permission !== 'granted') return false;
    try {
      const registration = await navigator.serviceWorker?.getRegistration();
      if (registration?.active) await registration.showNotification(title, {body, tag});
      else new Notification(title, {body, tag});
      return true;
    } catch { return false; }
  }
  async function checkReminder() {
    const time = read('reminder');
    if (!time || !api.getToken()) return;
    const now = new Date();
    const date = now.toDateString();
    if (now.toTimeString().slice(0, 5) < time || read('sent') === date) return;
    const owner = key('sent');
    if (await notify('LinguaBot', 'Время практики. Откройте план на сегодня.', 'practice')
        && owner === key('sent')) save('sent', date);
  }
  if ('serviceWorker' in navigator) {
    navigator.serviceWorker.register('./sw.js').catch(() => {
      document.querySelectorAll('a[href="./offline.html"]').forEach(a => {
        a.textContent = 'Базовая практика (кеш недоступен)';
      });
    });
  }
  setInterval(checkReminder, 60000);
  checkReminder();
  document.addEventListener('visibilitychange', checkReminder);
  window.addEventListener('pageshow', event => { if (event.persisted) location.reload(); });
  window.addEventListener('storage', event => {
    if (event.key === 'linguabot-token') location.reload();
  });
  return {language: () => current, choose, save, read, say, notify, checkReminder};
})();
