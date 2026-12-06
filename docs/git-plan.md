# План commit-ів (git history по етапах)

Історія commit має показувати окремі етапи аналізу, реалізації, тестування та
оновлення документації (вимога ЛР3). Виконуйте послідовно в корені репозиторію.

```bash
git add .gitignore README.md
git commit -m "chore: README, gitignore, структура репозиторію"

# --- ЛР2: MVP ---
git add backend/legacy_lab2 backend/requirements.txt backend/.env.example
git commit -m "lab2: backend MVP — FastAPI /health і /recommend з AI-класифікацією"
git add backend/ml
git commit -m "lab2: датасет і навчання моделі v1 (TF-IDF + Naive Bayes)"
git add mobile/settings.gradle.kts mobile/build.gradle.kts mobile/gradle* mobile/gradlew*
git commit -m "lab2: Android-проєкт, Gradle wrapper, залежності"
git add mobile/app
git commit -m "lab2: екран підбору, стани Idle/Loading/Success/Error, Retrofit"
git tag lab2-final

# --- ЛР3: Knowledge Base і vibe coding ---
git add docs/project-overview.md docs/requirements.md docs/architecture.md \
        docs/api-contract.md docs/ai-component.md docs/testing.md \
        docs/known-limitations.md docs/decisions.md docs/ai-instructions.md
git commit -m "lab3: Knowledge Base проєкту (docs/)"
git add docs/prompts
git commit -m "lab3: збережені prompts і порівняння планів без контексту та з KB"
git add backend/app/api/routes/recommend.py backend/app/schemas/recommend.py
git commit -m "lab3: нова функція GET /styles через контрольований vibe coding"
git tag lab3-final

# --- ЛР4: локальні дані ---
git add mobile/app/src/main/java/com/glamnails/ai/data/local
git commit -m "lab4: Room — HistoryEntity, HistoryDao, GlamNailsDatabase"
git add mobile/app/src/main/java/com/glamnails/ai/presentation/history \
        mobile/app/src/main/java/com/glamnails/ai/presentation/detail \
        mobile/app/src/main/java/com/glamnails/ai/presentation/navigation
git commit -m "lab4: екрани історії та деталей, видалення з підтвердженням"
git add docs/lab4-local-data.md
git commit -m "lab4: документація локального сховища"
git tag lab4-final

# --- ЛР5: рефакторинг архітектури ---
git add backend/app/domain backend/app/services backend/app/infrastructure backend/app/core
git commit -m "lab5: backend — domain, services, providers, централізована конфігурація"
git add backend/app/api
git commit -m "lab5: router без бізнес-логіки, DI через Depends, обробники помилок"
git add backend/tests
git commit -m "lab5: 24 автоматизовані тести без мережі та реальної моделі"
git add mobile/app/src/test
git commit -m "lab5: unit-тести mobile з fake repository"
git add docs/lab5-refactoring.md
git commit -m "lab5: документація рефакторингу"
git tag lab5-final

# --- ЛР6: розвиток AI ---
git add backend/ml/build_dataset.py backend/ml/train_model.py backend/ml/data
git commit -m "lab6: модель v2 — 8 класів, додаткові ознаки, поріг впевненості"
git add backend/eval
git commit -m "lab6: контрольний набір прикладів і порівняння v1 vs v2"
git add docs/lab6-ai-evolution.md docs/ai-eval-results.md
git commit -m "lab6: звіт про розвиток AI-функціональності"
git tag lab6-final

# --- ЛР7: фінальна інтеграція ---
git add docs/test-results-lab7.md
git commit -m "lab7: результати функціонального тестування фінальної збірки"
git add -A
git commit -m "lab7: фінальна інтеграція, оновлена документація"
git tag lab7-final

git push origin main --tags
```

> Якщо ви не хочете переписувати історію, достатньо зробити один-два commit —
> але окремі змістовні commit із тегами краще відповідають вимогам ЛР3 і ЛР7.
