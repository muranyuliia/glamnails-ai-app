# Prompt 3 — План З Knowledge Base

## Prompt
```
Спочатку прочитай docs/ai-instructions.md, docs/project-overview.md,
docs/architecture.md, docs/api-contract.md, docs/decisions.md.
Потім склади план для функції «довідник стилів»: користувач бачить перелік
підтримуваних стилів манікюру.
Дотримуйся правил з ai-instructions.md: мінімальні кроки, перелік файлів,
критерії готовності, жодних нових залежностей без обґрунтування.
```

## Отриманий план
1. **Backend.** Перевикористати наявний `STYLE_TITLE_UA` з `app/domain/models.py`.
   Додати схеми `StyleItem`/`StylesResponse` у `app/schemas/recommend.py`
   і endpoint `GET /styles` у `app/api/routes/recommend.py`. Нових залежностей не потрібно.
2. **Документація.** Додати `GET /styles` до `docs/api-contract.md`.
3. **Тести.** Додати `test_styles_endpoint` у `backend/tests/test_api.py`
   (перевірка 200 і кількості класів).
4. **Критерії готовності.** `pytest` зелений; `GET /styles` повертає 8 стилів;
   попередній сценарій `POST /recommend` не зламано.

**Файли до зміни:** `app/domain/models.py` (без змін, лише читання),
`app/schemas/recommend.py`, `app/api/routes/recommend.py`,
`backend/tests/test_api.py`, `docs/api-contract.md`.

## Таблиця порівняння планів

| Критерій | Без контексту | З Knowledge Base |
|---|---|---|
| Відповідність фактичній архітектурі | ні (вигадана серверна БД) | так |
| Нові зовнішні залежності | PostgreSQL, SQLAlchemy, Hilt, CDN | немає |
| Вихід за межі MVP | так (авторизація, CRUD, адмінка) | ні |
| Перевикористання наявного коду | ні | так (`STYLE_TITLE_UA`, наявний router) |
| Перелік конкретних файлів | відсутній | 5 файлів |
| Критерії готовності | відсутні | 3 конкретні критерії |
| Оновлення документації | не згадано | передбачено |
| Орієнтовний обсяг змін | 15+ файлів, нова інфраструктура | 3 файли коду + тест + docs |

## Висновок
Knowledge Base прибрала головну проблему — вигадані компоненти. Найбільший вплив дали
`architecture.md` (реальні межі та відсутність серверної БД) і `decisions.md`
(зафіксовані рішення: ручний DI, локальне зберігання). `ai-instructions.md` змусила
агента дати перелік файлів і критерії готовності замість загального опису.
