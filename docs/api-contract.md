# API Contract — GlamNails AI Backend v2.0.0

Base URL (емулятор): `http://127.0.0.1:8000/` + `adb reverse tcp:8000 tcp:8000`
Base URL (фізичний телефон): `http://<локальна-IP-ноутбука>:8000/`
Swagger UI: `http://127.0.0.1:8000/docs`

Кожна відповідь містить заголовок `X-Request-ID`; його ж повертає тіло відповіді/помилки.

---

## GET /health

Перевірка доступності сервісу та готовності AI-компонента.

**200 OK**
```json
{
  "status": "ok",
  "app_version": "2.0.0",
  "model_version": "v2",
  "provider": "fallback",
  "ai_ready": true
}
```

---

## POST /recommend

Основний сценарій: підбір стилю манікюру та розрахунок вартості й тривалості.

**Запит**
```json
{
  "description": "ніжний бежевий френч на весілля",
  "length": "medium",
  "removal_needed": true,
  "occasion": "wedding"
}
```

| Поле | Тип | Обовʼязкове | Допустимі значення |
|---|---|---|---|
| `description` | string | так | 1–500 символів, має містити літери |
| `length` | string | ні (default `medium`) | `short`, `medium`, `long` |
| `removal_needed` | bool | ні (default `false`) | — |
| `occasion` | string \| null | ні | `everyday`, `work`, `party`, `wedding` |

**200 OK**
```json
{
  "style": "french",
  "style_title": "Френч",
  "confidence": 0.98,
  "price": {
    "price_uah": 750,
    "duration_minutes": 105,
    "breakdown": { "base": 450, "style": 120, "length": 80, "removal": 100 }
  },
  "explanation": "В описі переважають ознаки французького манікюру.",
  "advice": ["Врахуйте додатково 15 хв на зняття старого покриття"],
  "model_version": "v2",
  "processing_ms": 7,
  "request_id": "f1f0…"
}
```

**Помилки** — єдиний формат, без stack trace:
```json
{ "code": "...", "message": "...", "field": null, "advice": [], "request_id": "..." }
```

| HTTP | `code` | Коли виникає | Реакція мобільного клієнта |
|---|---|---|---|
| 422 | `validation_error` | порожній/некоректний опис | повідомлення під полем вводу |
| 422 | `no_usable_result` | AI не впевнений у жодному класі | чесне повідомлення + поради з `advice` |
| 503 | `ai_provider_error` | модель не завантажилась, збій провайдера | «AI тимчасово недоступний» + повтор |
| 504 | `ai_timeout` | провайдер не вклався в timeout | «Сервер не відповів вчасно» + повтор |
| 500 | `internal_error` | неперехоплена помилка | загальне повідомлення + повтор |

---

## GET /styles

Довідник підтримуваних стилів (перевикористовує domain-шар).

**200 OK**
```json
{ "styles": [{ "code": "french", "title": "Френч" }], "model_version": "v2" }
```
