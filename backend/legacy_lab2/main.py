"""GlamNails AI backend — початкова версія MVP (ЛР2).

АРХІВ. Саме ця реалізація рефакторилася в ЛР5: уся логіка в одному файлі,
endpoint сам створює модель, формує відповідь і обробляє помилки.
"""
import os
import time

import joblib
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="GlamNails AI Backend", version="1.0.0",
              description="Backend service for nail classification and dynamic pricing in GlamNails AI.")

MODEL_PATH = os.getenv("MODEL_PATH", "ml/artifacts/style_clf_v1.joblib")
_model = None

TITLES = {
    "french": "Френч", "gradient": "Градієнт (омбре)", "minimal": "Мінімалізм",
    "bright_art": "Яскравий арт", "classic": "Класичне однотонне покриття",
}


class RecommendRequest(BaseModel):
    description: str
    length: str = "medium"
    removal_needed: bool = False


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/recommend")
def recommend(body: RecommendRequest):
    # ПРОБЛЕМА 1: валідація, виклик моделі, розрахунок ціни і формування
    # відповіді змішані в одній функції endpoint.
    global _model
    started = time.time()

    if not body.description or len(body.description.strip()) < 3:
        # ПРОБЛЕМА 2: прикладна логіка залежить від HTTPException (FastAPI).
        raise HTTPException(status_code=400, detail="description is too short")

    # ПРОБЛЕМА 3: конкретний ML SDK використовується прямо в endpoint,
    # підмінити його fake-реалізацією для тесту неможливо.
    if _model is None:
        _model = joblib.load(MODEL_PATH)

    proba = _model.predict_proba([body.description])[0]
    classes = list(_model.classes_)
    best = max(zip(classes, proba), key=lambda p: p[1])
    style, confidence = best[0], float(best[1])

    # ПРОБЛЕМА 4: «магічні числа» розрахунку розкидані по коду endpoint.
    price = 450
    minutes = 60
    if style == "french":
        price += 120
        minutes += 20
    elif style == "gradient":
        price += 150
        minutes += 25
    elif style == "bright_art":
        price += 250
        minutes += 45
    elif style == "minimal":
        price += 60
        minutes += 10
    if body.length == "medium":
        price += 80
        minutes += 10
    elif body.length == "long":
        price += 160
        minutes += 20
    if body.removal_needed:
        price += 100
        minutes += 15

    # ПРОБЛЕМА 5: формат відповіді — довільний словник без схеми.
    return {
        "style": style,
        "style_title": TITLES.get(style, style),
        "confidence": round(confidence, 4),
        "price_uah": price,
        "duration_minutes": minutes,
        "processing_ms": int((time.time() - started) * 1000),
    }


# ПРОБЛЕМА 6: конфігурація (шлях моделі) читається прямо тут через os.getenv,
# таймауту й fallback немає — будь-який збій моделі валить запит з 500.
