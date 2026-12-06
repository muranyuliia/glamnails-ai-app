# ЛР5 — Оптимізація архітектури

**Обрані варіанти:** Б (FastAPI Backend Architecture) — основний, і додатково А
(Mobile Architecture), оскільки методичка дозволяє виконати обидва.
**Обраний сценарій:** підбір стилю манікюру та розрахунок вартості (`POST /recommend`).

Стан «ДО» зафіксовано у `backend/legacy_lab2/main.py` (архівна версія ЛР2).

---

## 1. Проблеми початкової реалізації

### Backend (варіант Б)

| # | Проблема | Компонент «ДО» | Наслідок |
|---|---|---|---|
| Б-1 | Валідація, виклик моделі, розрахунок ціни і формування відповіді в одній функції | `legacy_lab2/main.py::recommend` | неможливо змінити одне, не зачепивши інше |
| Б-2 | Прикладна логіка залежить від `HTTPException` | `legacy_lab2/main.py`, рядок з `raise HTTPException` | логіку неможливо використати поза HTTP і важко тестувати |
| Б-3 | Конкретний ML SDK (`joblib`/sklearn) викликається прямо в endpoint | `legacy_lab2/main.py`, `joblib.load`, `_model.predict_proba` | для тесту потрібен реальний файл моделі |
| Б-4 | Правила розрахунку — «магічні числа» всередині endpoint | ланцюжок `if style == ...` | неможливо протестувати ціноутворення окремо |
| Б-5 | Відповідь — довільний словник без схеми | `return {...}` | контракт не зафіксований, клієнт ламається мовчки |
| Б-6 | Конфігурація читається через `os.getenv` у місці використання | `MODEL_PATH = os.getenv(...)` | параметри розкидані, timeout і fallback відсутні |

### Mobile (варіант А)

| # | Проблема | Наслідок |
|---|---|---|
| А-1 | ViewModel створювала HTTP-клієнт і сама розбирала JSON | для тесту ViewModel потрібен запущений backend |
| А-2 | API-модель використовувалась як модель екрана | будь-яка зміна JSON ламала UI |
| А-3 | Помилки представлені довільними рядками | неможливо відрізнити категорії й протестувати поведінку |

---

## 2. Що змінилося після рефакторингу

### Цільовий потік — backend
```
FastAPI Router → Application Service → Domain interface → Infrastructure adapter
                                                          ├── MlStyleProvider (real)
                                                          ├── MockStyleProvider (fake)
                                                          └── FallbackStyleProvider
```

| Компонент | Відповідальність після рефакторингу |
|---|---|
| `api/routes/recommend.py` | приймає запит, викликає service, повертає response model |
| `schemas/recommend.py` | Pydantic request/response, окремо від domain |
| `services/recommendation_service.py` | валідація, оркестрація сценарію, без HTTP |
| `domain/interfaces.py` | `StyleProvider` (Protocol) — межа зовнішньої залежності |
| `domain/errors.py` | `ValidationError`, `AIProviderError`, `AITimeoutError`, `NoUsableResultError` |
| `api/error_handlers.py` | централізоване перетворення domain-помилок на HTTP |
| `infrastructure/providers/` | `MlStyleProvider`, `MockStyleProvider`, `FallbackStyleProvider` |
| `infrastructure/pricing/` | правила розрахунку, покриті окремими тестами |
| `core/config.py` | уся конфігурація в одному `Settings` через env vars |

### Цільовий потік — mobile
```
Screen → ViewModel → UseCase → Repository interface → Repository impl → Remote/Local source
```

| Компонент | Відповідальність |
|---|---|
| `RecommendUiState` | стани Idle / Loading / Success / Error, повтор — окрема дія |
| `RecommendViewModel` | лише стан екрана, знає тільки про use case |
| `GetRecommendationUseCase` | валідація + оркестрація + збереження успіху в історію |
| `RecommendationRepository` | інтерфейс у domain-шарі |
| `RecommendationRepositoryImpl` / `FakeRecommendationRepository` | дві взаємозамінні реалізації |
| `RecommendationMapper` | DTO ⇄ domain, технічна помилка ⇄ `AppError` |
| `AppContainer` | composition root, constructor injection |

---

## 3. Інтерфейси та дві реалізації

| Інтерфейс | Реалізація 1 (real) | Реалізація 2 (fake/друга) |
|---|---|---|
| `StyleProvider` (backend) | `MlStyleProvider` (scikit-learn) | `MockStyleProvider` (детерміновані правила) |
| `RecommendationRepository` (mobile) | `RecommendationRepositoryImpl` (Retrofit) | `FakeRecommendationRepository` |
| `HistoryRepository` (mobile) | `HistoryRepositoryImpl` (Room) | `InMemoryHistoryRepository` |

## 4. Dependency Injection
- **Backend:** `api/dependencies.py` — `get_style_provider` → `get_recommendation_service`,
  підключення через `Depends`. У тестах підміняється через `app.dependency_overrides`.
- **Mobile:** `di/AppContainer.kt` — створює репозиторії та use case;
  `AppViewModelFactories` передає їх у ViewModel через конструктор.

## 5. Перетворення технічної помилки на контрольований результат
```
sklearn Exception / файл моделі відсутній
   → AIProviderError (domain)
   → error_handlers → HTTP 503 {"code": "ai_provider_error", ...}
   → RecommendationMapper.toAppError → AppError.AiUnavailable
   → ResultState.Error → ErrorBlock з кнопкою «Повторити»
```
Stack trace і повідомлення SDK користувачу не показуються на жодному кроці.

## 6. Контрольні розширення після рефакторингу
| Варіант | Розширення | Тест |
|---|---|---|
| Б | `FallbackStyleProvider` + timeout + наскрізний `request_id` | `tests/test_fallback.py` (4 тести) |
| Б | другий endpoint `GET /styles`, що перевикористовує domain-шар | `tests/test_api.py::test_styles_endpoint` |
| А | повтор останнього невдалого запиту без втрати введених даних | `RecommendViewModelTest::retry after error succeeds without restart` |
| А | скасування активного запиту і «Новий підбір» | `RecommendViewModelTest::start new clears result and input` |

## 7. Переваги та обмеження отриманої структури
**Переваги.** Прикладна логіка тестується без мережі й без файлу моделі (40 автотестів,
0 мережевих викликів). Заміна AI-провайдера не зачіпає router і service. Помилки
мають визначені категорії, тому поведінку UI можна перевірити тестом.

**Обмеження та архітектурний борг.** Кількість файлів зросла — для дуже малої задачі
це надлишково. `AppContainer` створює всі залежності одразу, без ліниних scope.
Домен мобільного клієнта й домен backend описані окремо та синхронізуються вручну
через `api-contract.md`. Міграцій Room немає.
