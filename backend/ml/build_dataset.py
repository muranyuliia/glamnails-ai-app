"""Детерміноване формування навчального набору описів манікюру.

Дані синтетичні (ЛР2/ЛР3: реальні персональні дані не використовуються).
Запуск:  python ml/build_dataset.py
Результат: ml/data/dataset_v2.csv  (8 класів)  та ml/data/dataset_v1.csv (5 класів v1)
"""
from __future__ import annotations

import csv
import itertools
import random
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data"
RANDOM_SEED = 42

# Ключові фрази для кожного стилю (українською, як вводить користувач)
CORE: dict[str, list[str]] = {
    "french": [
        "класичний френч", "ніжний френч з білою усмішкою", "французький манікюр",
        "френч з тонкою лінією", "бежевий френч", "кольоровий френч",
        "френч на весілля", "молочний френч", "френч із золотою смужкою",
    ],
    "gradient": [
        "градієнт", "омбре", "розтяжка кольору", "плавний перехід рожевого",
        "градієнт від темного до світлого", "омбре в синіх тонах",
        "перехід кольору на нігтях", "градієнт пудровий",
    ],
    "minimal": [
        "мінімалізм", "тонкі лінії", "лаконічний дизайн", "мінімалістичні крапки",
        "одна смужка на акцентному пальці", "геометрія мінімал", "простий стриманий дизайн",
        "майже без декору",
    ],
    "bright_art": [
        "яскравий арт", "складний малюнок", "розпис на нігтях", "неонові кольори",
        "квіти намальовані вручну", "абстрактний арт", "яскравий дизайн з принтом",
        "мультяшний малюнок", "леопардовий принт яскравий",
    ],
    "classic": [
        "однотонне покриття", "класичний червоний лак", "просте покриття гель лаком",
        "один колір без дизайну", "бордове однотонне", "класика без малюнків",
        "суцільний колір",
    ],
    "matte": [
        "матове покриття", "матовий топ", "матовий чорний", "матова текстура",
        "без блиску матове", "матовий бордо", "оксамитове матове покриття",
    ],
    "glitter": [
        "блискітки", "глітер", "мерехтливий дизайн", "сяючі нігті",
        "глітерний акцент", "блиск на двох пальцях", "дзеркальна втирка з блиском",
        "новорічні блискітки",
    ],
    "nude": [
        "нюд", "тілесний відтінок", "натуральний колір", "ніжний бежевий",
        "прозоро рожевий", "молочний нюдовий", "майже прозоре покриття",
        "спокійний тілесний тон",
    ],
}

# Додаткові фрази-обгортки, що імітують живе введення
WRAPPERS = [
    "{}",
    "хочу {}",
    "{}, щоб виглядало охайно",
    "мені потрібен {}",
    "можна {}",
    "{} на коротких нігтях",
    "{} для роботи",
    "{} на свято",
    "{}, нічого зайвого",
    "шукаю {}",
]

LENGTHS = ["short", "medium", "long"]
OCCASIONS = ["everyday", "work", "party", "wedding"]

# Типові поєднання: впливають лише як додаткові ознаки у v2
STYLE_BIAS: dict[str, tuple[list[str], list[str]]] = {
    "french":     (["medium", "long"], ["wedding", "work"]),
    "gradient":   (["medium", "long"], ["party", "everyday"]),
    "minimal":    (["short", "medium"], ["work", "everyday"]),
    "bright_art": (["medium", "long"], ["party"]),
    "classic":    (["short", "medium"], ["everyday", "work"]),
    "matte":      (["short", "medium"], ["everyday", "party"]),
    "glitter":    (["medium", "long"], ["party", "wedding"]),
    "nude":       (["short", "medium"], ["work", "everyday"]),
}

V1_CLASSES = ["french", "gradient", "minimal", "bright_art", "classic"]


def build_rows() -> list[dict[str, str]]:
    rnd = random.Random(RANDOM_SEED)
    rows: list[dict[str, str]] = []
    for style, phrases in CORE.items():
        pref_len, pref_occ = STYLE_BIAS[style]
        for phrase, wrapper in itertools.product(phrases, WRAPPERS):
            text = wrapper.format(phrase)
            length = rnd.choice(pref_len if rnd.random() < 0.75 else LENGTHS)
            occasion = rnd.choice(pref_occ if rnd.random() < 0.75 else OCCASIONS)
            rows.append(
                {"text": text, "length": length, "occasion": occasion, "style": style}
            )
    rnd.shuffle(rows)
    return rows


def write_csv(path: Path, rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["text", "length", "occasion", "style"])
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    rows = build_rows()
    write_csv(DATA_DIR / "dataset_v2.csv", rows)
    write_csv(DATA_DIR / "dataset_v1.csv", [r for r in rows if r["style"] in V1_CLASSES])
    print(f"dataset_v2.csv: {len(rows)} рядків, {len(CORE)} класів")
    print(f"dataset_v1.csv: {sum(1 for r in rows if r['style'] in V1_CLASSES)} рядків, {len(V1_CLASSES)} класів")


if __name__ == "__main__":
    main()
