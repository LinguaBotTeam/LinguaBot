(function () {
  const api = window.LinguaBotAPI;
  const root = document.querySelector('[data-exercise]');
  if (!api || !root) {
    return;
  }

  const states = {};
  root.querySelectorAll('[data-state]').forEach(function (node) {
    states[node.dataset.state] = node;
  });

  const form = root.querySelector('[data-exercise-form]');
  const optionsBox = root.querySelector('[data-exercise-options]');
  const prompt = root.querySelector('[data-exercise-prompt]');
  const topic = root.querySelector('[data-exercise-topic]');
  const difficulty = root.querySelector('[data-exercise-difficulty]');
  const source = root.querySelector('[data-exercise-source]');
  const exerciseError = root.querySelector('[data-exercise-error]');
  const feedback = root.querySelector('[data-exercise-feedback]');
  const verdict = root.querySelector('[data-exercise-verdict]');
  const answerLine = root.querySelector('[data-exercise-answer]');
  const explanation = root.querySelector('[data-exercise-explanation]');
  const checkButton = root.querySelector('[data-exercise-check]');
  const nextButton = root.querySelector('[data-exercise-next]');
  const errorMessage = root.querySelector('[data-error-message]');

  const DIFFICULTY_LABELS = {
    beginner: 'Начальный уровень',
    intermediate: 'Средний уровень',
    advanced: 'Продвинутый уровень',
  };

  const kind = root.querySelector('[data-kind]');
  const audio = root.querySelector('[data-audio]');
  const speechStatus = root.querySelector('[data-speech-status]');
  const params = new URLSearchParams(location.search);
  if (['grammar', 'vocabulary', 'listening'].includes(params.get('kind'))) {
    kind.value = params.get('kind');
  }
  let focus = Number(params.get('focus')) || null;
  let revision = 0;
  let started;
  let current = null;
  root.querySelector('[data-play]').onclick = () => {
    if (current?.audio_text) Study.say(current.audio_text, current.language, speechStatus);
  };
  let seen = [];
  let answered = false;
  let checking = false;

  function showState(name) {
    Object.keys(states).forEach(function (key) {
      states[key].hidden = key !== name;
    });
  }

  function openAuth(mode) {
    if (window.LinguaBotAuth) {
      window.LinguaBotAuth.open(mode);
    }
  }

  function showErrorState(message) {
    errorMessage.textContent =
      message || 'Произошла ошибка. Попробуйте ещё раз.';
    showState('error');
  }

  function showFormError(message) {
    exerciseError.textContent = message;
    exerciseError.hidden = false;
  }

  function clearFormError() {
    exerciseError.textContent = '';
    exerciseError.hidden = true;
  }

  function setOptionsDisabled(disabled) {
    optionsBox.setAttribute('aria-disabled', String(disabled));
    optionsBox.querySelectorAll('input').forEach(function (input) {
      input.disabled = disabled;
    });
  }

  function renderExercise(exercise) {
    if (seen.indexOf(exercise.id) !== -1) {
      seen = [];
    }
    current = exercise;
    started = performance.now();
    speechStatus.textContent = '';
    audio.hidden = !exercise.audio_text;
    answered = false;
    checking = false;

    difficulty.textContent =
      DIFFICULTY_LABELS[exercise.difficulty] || exercise.difficulty;
    topic.textContent = exercise.topic || '';
    source.textContent =
      exercise.level_source === 'test'
        ? 'Сложность подобрана по результату теста уровня.'
        : 'Тест ещё не пройден — показываем начальный уровень. Пройдите тест, чтобы подобрать сложность.';
    prompt.textContent = exercise.prompt;
    clearFormError();

    optionsBox.replaceChildren();
    (exercise.options || []).forEach(function (option) {
      const label = document.createElement('label');
      label.className = 'option';

      const input = document.createElement('input');
      input.type = 'radio';
      input.name = 'exercise-answer';
      input.value = String(option.id);
      input.addEventListener('change', clearFormError);

      const text = document.createElement('span');
      text.textContent = option.text;

      label.append(input, text);
      optionsBox.append(label);
    });
    setOptionsDisabled(false);

    feedback.hidden = true;
    verdict.className = 'exercise-verdict';
    verdict.textContent = '';
    answerLine.textContent = '';
    explanation.textContent = '';
    checkButton.hidden = false;
    checkButton.disabled = false;
    checkButton.textContent = 'Проверить';

    showState('exercise');
  }

  function renderFeedback(result) {
    answered = true;
    checking = false;
    if (seen.indexOf(current.id) === -1) {
      seen.push(current.id);
    }
    setOptionsDisabled(true);

    verdict.className =
      'exercise-verdict ' + (result.correct ? 'is-correct' : 'is-wrong');
    verdict.textContent = result.correct ? 'Верно!' : 'Неверно';
    answerLine.textContent = result.correct
      ? 'Вы выбрали: ' + result.correct_text
      : 'Правильный ответ: ' + result.correct_text;
    explanation.textContent = result.explanation || '';
    feedback.hidden = false;
    checkButton.hidden = true;
  }

  async function load() {
    const request = ++revision;
    window.speechSynthesis?.cancel();
    if (!api.getToken()) {
      showState('auth');
      return;
    }

    showState('loading');
    try {
      const exercise = await api.getNextExercise(seen, Study.language(), kind.value, focus);
      if (request !== revision) return;
      focus = null;
      if (!exercise || !exercise.id) {
        throw new Error('Сервер не вернул упражнение.');
      }
      renderExercise(exercise);
    } catch (error) {
      if (request !== revision) return;
      if (error && error.code === 'unauthorized') {
        api.clearSession();
        showState('auth');
      } else {
        showErrorState(error.message);
      }
    }
  }

  form.addEventListener('submit', async function (event) {
    event.preventDefault();
    if (answered || checking || !current) {
      return;
    }

    const selected = optionsBox.querySelector(
      'input[name="exercise-answer"]:checked',
    );
    if (!selected) {
      showFormError('Выберите вариант ответа.');
      return;
    }

    clearFormError();
    const request = ++revision;
    checking = true;
    checkButton.disabled = true;
    checkButton.textContent = 'Проверяем…';

    try {
      const result = await api.submitExerciseAnswer(
        current.id,
        Number(selected.value),
        Math.min(600, Math.round((performance.now() - started) / 1000)),
      );
      if (request !== revision) return;
      renderFeedback(result);
      if (result.correct && Study.read('reminder')) {
        Study.notify('LinguaBot · Верно!', 'Задание зачтено в план на сегодня.', 'progress');
      }
    } catch (error) {
      if (request !== revision) return;
      checking = false;
      if (error && error.code === 'unauthorized') {
        api.clearSession();
        showState('auth');
      } else {
        checkButton.disabled = false;
        checkButton.textContent = 'Проверить';
        showFormError(error.message || 'Не удалось проверить ответ.');
      }
    }
  });

  nextButton.addEventListener('click', function () {
    load();
  });

  root.querySelectorAll('[data-open-login]').forEach(function (button) {
    button.addEventListener('click', function () {
      openAuth('login');
    });
  });

  root.querySelectorAll('[data-open-register]').forEach(function (button) {
    button.addEventListener('click', function () {
      openAuth('register');
    });
  });

  root.querySelectorAll('[data-exercise-retry]').forEach(function (button) {
    button.addEventListener('click', load);
  });

  function reset() {
    seen = [];
    current = null;
    focus = null;
    history.replaceState(null, '', '?kind=' + kind.value);
    load();
  }
  kind.addEventListener('change', reset);
  document.addEventListener('study-change', reset);
  document.addEventListener('linguabot:auth-changed', reset);

  load();
})();
