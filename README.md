# GlamNails AI

Android-застосунок для клієнтів і майстрів манікюру: за текстовим описом побажань
AI визначає стиль манікюру та розраховує орієнтовну вартість і тривалість послуги.
Результати зберігаються в локальній історії на пристрої.

Курс «Програмування мобільних додатків». Лабораторні роботи 1–7, один репозиторій.

---

## Зміст репозиторію

```
backend/      FastAPI + scikit-learn (AI-компонент, розрахунок ціни)
  app/        clean-архітектура: api / schemas / services / domain / infrastructure / core
  ml/         генерація датасету та навчання моделей v1 і v2
  eval/       контрольний набір прикладів та порівняння версій моделі
  tests/      24 автоматизовані тести
  legacy_lab2/ архівна версія MVP з ЛР2 (стан «ДО» для рефакторингу ЛР5)
mobile/       Android (Kotlin, Jetpack Compose, Room, Retrofit), 16 unit-тестів
docs/         Knowledge Base, звіти по лабораторних, prompts
```

---

## Вимоги до середовища

| Компонент | Версія |
|---|---|
| Python | 3.11+ |
| JDK | 17 |
| Android Studio | Ladybug (2024.2) або новіша |
| Android SDK | compileSdk 35, minSdk 24 |
| Gradle | 8.9 (через wrapper) |

---

## 1. Запуск backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python ml/build_dataset.py         # згенерувати навчальні дані (seed 42)
python ml/train_model.py           # навчити моделі v1 і v2 -> ml/artifacts/*.joblib

uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Перевірка: `http://127.0.0.1:8000/health` → `{"status":"ok", ..., "ai_ready":true}`
Swagger UI: `http://127.0.0.1:8000/docs`

> `--host 0.0.0.0` обовʼязковий, щоб backend був доступний з емулятора й телефона.

### Конфігурація
Усі параметри — через environment variables з префіксом `GLAMNAILS_`
(зразок без секретів: `backend/.env.example`).

| Змінна | За замовчуванням | Призначення |
|---|---|---|
| `GLAMNAILS_STYLE_PROVIDER` | `ml` | `ml` — реальна модель, `mock` — детермінований провайдер |
| `GLAMNAILS_MODEL_VERSION` | `v2` | `v1` — базова модель ЛР2, `v2` — розширена ЛР6 |
| `GLAMNAILS_CONFIDENCE_THRESHOLD` | `0.45` | нижче порога → «стиль не визначено» |
| `GLAMNAILS_PROVIDER_TIMEOUT_SECONDS` | `5` | timeout AI-провайдера |
| `GLAMNAILS_ENABLE_FALLBACK` | `true` | резервний провайдер при збої основного |

API-ключів у проєкті немає: модель працює локально. Секрети в Git не зберігаються.

---

## 2. Запуск мобільного застосунку

```bash
cd mobile
./gradlew assembleDebug            # APK: app/build/outputs/apk/debug/app-debug.apk
./gradlew installDebug             # встановити на підключений пристрій/емулятор
```
Або відкрити папку `mobile/` в Android Studio і натиснути **Run ‘app’**.

### Налаштування адреси backend
Адреса задана в `mobile/app/build.gradle.kts`:

```kotlin
buildConfigField("String", "API_BASE_URL", "\"http://10.0.2.2:8000/\"")
```

| Де запускається застосунок | Значення |
|---|---|
| Емулятор Android | `http://10.0.2.2:8000/` (це хост-машина з емулятора) |
| Фізичний телефон у спільній Wi-Fi | `http://<локальна-IP-ноутбука>:8000/`, напр. `http://192.168.0.105:8000/` |

Локальна IP: `ipconfig` (Windows) або `ip addr` / `ifconfig` (macOS, Linux).
Після зміни адреси додайте її в `mobile/app/src/main/res/xml/network_security_config.xml`
і перезберіть APK. Перевірити звʼязок можна, відкривши `http://<IP>:8000/health`
у браузері телефона.

---

## 3. Перевірка

```bash
cd backend && pytest -q              # 24 passed
cd backend && python eval/run_eval.py  # контрольний набір AI, порівняння v1 vs v2
cd mobile  && ./gradlew test         # 16 passed
```

Ручні сценарії перевірки — `docs/testing.md`, результати ЛР7 — `docs/test-results-lab7.md`.

---

## 4. Основний сценарій

1. Ввести опис побажань, обрати довжину, привід і потребу зняття покриття.
2. «Підібрати стиль» → запит `POST /recommend`.
3. Екран показує стиль, орієнтовну вартість і тривалість; результат зберігається в історію.
4. Подальша дія: відкрити деталі з історії, видалити запис або почати новий підбір.

## 5. AI-компонент
TF-IDF (символьні n-грами 3–5) + Multinomial Naive Bayes, scikit-learn, виконується
на backend. Модель не входить до APK; артефакти створюються командою
`python ml/train_model.py` з синтетичного датасету у `backend/ml/data/`.
Деталі та обмеження — `docs/ai-component.md`.

---

## 6. Документація (Knowledge Base)

| Документ | Зміст |
|---|---|
| `docs/project-overview.md` | проблема, користувач, основний сценарій, межі MVP |
| `docs/requirements.md` | реалізовані вимоги та критерії готовності |
| `docs/architecture.md` | компоненти, потік даних, місце AI |
| `docs/api-contract.md` | endpoints, моделі запиту/відповіді, помилки |
| `docs/ai-component.md` | модель, версії, обмеження, fallback |
| `docs/testing.md` | команди запуску тестів і обовʼязкові сценарії |
| `docs/known-limitations.md` | дефекти, технічний борг, ризики |
| `docs/decisions.md` | прийняті технічні рішення та причини |
| `docs/ai-instructions.md` | правила роботи coding agent із репозиторієм |
| `docs/prompts/` | збережені prompts і порівняння планів (ЛР3) |
| `docs/lab4-local-data.md` | локальне сховище (ЛР4) |
| `docs/lab5-refactoring.md` | проблеми «ДО» і результат рефакторингу (ЛР5) |
| `docs/lab6-ai-evolution.md` | розвиток AI-функціональності (ЛР6) |
| `docs/test-results-lab7.md` | функціональні перевірки фінальної збірки (ЛР7) |

## 7. Внесок coding agent
Структура проєкту, частина коду та документації сформовані за допомогою AI-асистента
за правилами `docs/ai-instructions.md`. Кожна зміна перевірена автором через `git diff`,
запуск застосунку та автоматизовані тести. Перелік prompts — `docs/prompts/`.

## Автор
[ПІБ], група [номер]. Викладач: доц. Андрущак В. С.

---

## Примітка: адреса backend на емуляторі

У цьому середовищі NAT-адреса емулятора (10.0.2.2) виявилася недоступною, тому
застосунок налаштовано на `http://127.0.0.1:8000/` разом із прокиданням порту:

    adb reverse tcp:8000 tcp:8000

Команду треба виконувати після кожного запуску емулятора. Перевірка звʼязку:
відкрити `http://127.0.0.1:8000/health` у браузері емулятора, має повернутися
`{"status":"ok"}`.

Якщо NAT емулятора працює нормально, можна повернути `http://10.0.2.2:8000/`
у `mobile/app/build.gradle.kts`, і прокидання порту не знадобиться.
