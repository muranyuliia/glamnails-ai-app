"""Прогін контрольного набору прикладів для AI-компонента.

Порівнює версії моделі v1 і v2 на однакових входах (ЛР6, етап 5)
і формує таблицю результатів для звіту (ЛР7, розділ 3).

Запуск з каталогу backend:  python eval/run_eval.py
Результат: eval/results.md, eval/results.csv
"""
from __future__ import annotations

import asyncio
import csv
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.config import get_settings  # noqa: E402
from app.domain.errors import NoUsableResultError, ValidationError  # noqa: E402
from app.domain.models import NailLength, Occasion, RecommendationInput  # noqa: E402
from app.infrastructure.providers.ml_style_provider import MlStyleProvider  # noqa: E402
from app.services.recommendation_service import RecommendationService  # noqa: E402

BASE = Path(__file__).resolve().parent
settings = get_settings()


def make_service(version: str) -> RecommendationService:
    path = settings.model_path_v1 if version == "v1" else settings.model_path_v2
    return RecommendationService(
        MlStyleProvider(path, version, settings.confidence_threshold)
    )


async def run_case(service: RecommendationService, case: dict) -> dict:
    data = RecommendationInput(
        description=case["description"],
        length=NailLength(case["length"]),
        removal_needed=case["removal_needed"],
        occasion=Occasion(case["occasion"]),
    )
    started = time.perf_counter()
    try:
        result = await service.recommend(data)
        actual, extra = result.style.value, f"{result.confidence:.2f}"
    except ValidationError:
        actual, extra = "validation_error", "-"
    except NoUsableResultError:
        actual, extra = "unknown", "-"
    except Exception as exc:  # noqa: BLE001
        actual, extra = f"error:{type(exc).__name__}", "-"
    elapsed = int((time.perf_counter() - started) * 1000)
    return {"actual": actual, "confidence": extra, "ms": elapsed}


async def main() -> None:
    cases = json.loads((BASE / "test_cases.json").read_text(encoding="utf-8"))["cases"]
    svc = {v: make_service(v) for v in ("v1", "v2")}

    rows = []
    for case in cases:
        r1 = await run_case(svc["v1"], case)
        r2 = await run_case(svc["v2"], case)
        rows.append(
            {
                "id": case["id"],
                "category": case["category"],
                "legacy": "так" if case["legacy"] else "ні",
                "input": case["description"],
                "expected": case["expected_style"],
                "v1_actual": r1["actual"],
                "v2_actual": r2["actual"],
                "v2_confidence": r2["confidence"],
                "v2_ms": r2["ms"],
                "v1_ok": "+" if r1["actual"] == case["expected_style"] else "-",
                "v2_ok": "+" if r2["actual"] == case["expected_style"] else "-",
            }
        )

    scored = [r for r in rows if r["category"] != "invalid"]
    acc1 = sum(r["v1_ok"] == "+" for r in scored) / len(scored)
    acc2 = sum(r["v2_ok"] == "+" for r in scored) / len(scored)
    legacy = [r for r in rows if r["legacy"] == "так"]
    legacy_ok = sum(r["v2_ok"] == "+" for r in legacy)

    with (BASE / "results.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    header = "| ID | Тип | Вхід | Очікувано | v1 | v2 | conf v2 | час, мс | v1 | v2 |"
    sep = "|---|---|---|---|---|---|---|---|---|---|"
    lines = [
        "# Результати контрольного набору AI-компонента",
        "",
        f"Модель: TF-IDF(char_wb 3-5) + MultinomialNB(alpha=0.2), scikit-learn. "
        f"Поріг впевненості v2: {settings.confidence_threshold}.",
        "",
        header,
        sep,
    ]
    for r in rows:
        lines.append(
            f"| {r['id']} | {r['category']} | {r['input']} | {r['expected']} | "
            f"{r['v1_actual']} | {r['v2_actual']} | {r['v2_confidence']} | {r['v2_ms']} | "
            f"{r['v1_ok']} | {r['v2_ok']} |"
        )
    lines += [
        "",
        f"- Правильність на валідних прикладах (некоректні входи не враховано): "
        f"**v1 = {acc1:.0%}, v2 = {acc2:.0%}**",
        f"- Регресія базової функції ЛР2: {legacy_ok}/{len(legacy)} прикладів збережено",
        "",
        "Результат характеризує лише перевірені приклади і не узагальнюється на всі можливі описи.",
    ]
    (BASE / "results.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    asyncio.run(main())
