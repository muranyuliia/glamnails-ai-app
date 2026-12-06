# Architecture — GlamNails AI

## Компоненти

```
┌──────────────────────── Android (Kotlin, Jetpack Compose) ────────────────────────┐
│  presentation/                                                                     │
│    RecommendScreen ──► RecommendViewModel ──► RecommendUiState(Idle/Loading/       │
│    HistoryScreen       HistoryViewModel       Success/Error)                       │
│    DetailScreen        DetailViewModel                                             │
│                              │                                                     │
│  domain/                     ▼                                                     │
│    GetRecommendationUseCase, ObserveHistoryUseCase, DeleteHistoryItemUseCase, …    │
│    RecommendationRepository (interface)   HistoryRepository (interface)            │
│                              │                                                     │
│  data/                       ▼                                                     │
│    RecommendationRepositoryImpl ──► ApiService (Retrofit) ──► HTTP/JSON            │
│    FakeRecommendationRepository  (друга реалізація: тести, debug)                  │
│    HistoryRepositoryImpl ──► HistoryDao ──► Room (glamnails.db)                    │
│    RecommendationMapper (DTO ⇄ domain, технічна помилка ⇄ AppError)                │
│                                                                                    │
│  di/ AppContainer — composition root, constructor injection у ViewModel            │
└────────────────────────────────────────────────────────────────────────────────────┘
                                      │ HTTP JSON
                                      ▼
┌──────────────────────── Backend (Python, FastAPI) ────────────────────────────────┐
│  api/routes/        health.py, recommend.py  (лише приймання запиту та відповідь)  │
│  api/dependencies   composition root, FastAPI Depends                              │
│  api/error_handlers domain error ──► HTTP status + ErrorResponse                   │
│  schemas/           Pydantic request/response (окремо від domain)                  │
│  services/          RecommendationService — прикладний сценарій                    │
│  domain/            models.py, errors.py, interfaces.py (StyleProvider Protocol)   │
│  infrastructure/    MlStyleProvider (scikit-learn)  ◄─ реальний                    │
│                     MockStyleProvider              ◄─ fake                         │
│                     FallbackStyleProvider          ◄─ primary + secondary + timeout│
│                     pricing/price_calculator.py    ◄─ детерміновані правила        │
│  core/              config.py (env vars), logging.py                               │
│  ml/                build_dataset.py, train_model.py, artifacts/*.joblib           │
└────────────────────────────────────────────────────────────────────────────────────┘
```

## Потік даних основного сценарію

```
RecommendScreen (дія користувача)
  → RecommendViewModel.submit()
    → GetRecommendationUseCase (валідація введення)
      → RecommendationRepositoryImpl → ApiService → POST /recommend
        → FastAPI router → RecommendationService (валідація, оркестрація)
          → StyleProvider.predict()  [Fallback → Ml → (Mock)]
          → price_calculator.calculate()
        ← RecommendResponse (JSON)
      ← RecommendationMapper → Recommendation (domain) | AppError
    → HistoryRepositoryImpl.save()  (лише для успішного результату)
  → RecommendUiState.Success / Error
```

## Місце AI
AI виконується **на backend**: scikit-learn-модель (TF-IDF char n-grams + MultinomialNB)
завантажується з `backend/ml/artifacts/*.joblib`. Мобільний клієнт моделі не містить.
Пристрій надсилає лише текстовий опис і параметри, обрані користувачем.

## Ключові архітектурні межі
| Межа | Призначення |
|---|---|
| `StyleProvider` (Protocol) | ізолює конкретний ML/AI SDK від прикладної логіки |
| `RecommendationRepository` (interface) | ізолює UI від HTTP, JSON і Retrofit |
| `HistoryRepository` (interface) | ізолює сценарій від Room |
| `AppError` | перетворює технічні збої на категорії, зрозумілі UI |
| Pydantic schemas vs domain models | API-контракт можна змінювати без зміни domain |
