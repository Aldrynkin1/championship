import re

CONDITION_TERMS = (
    (r"\bдмс\b", "ДМС"),
    (r"питан", "Питание"),
    (r"обучен", "Обучение"),
    (r"медицинск(?:ий|ое|ого)\s+осмотр", "Медосмотр"),
    (r"социальн\w*\s+пакет", "Социальный пакет"),
    (r"соц\.?\s*пакет", "Социальный пакет"),
    (r"преми", "Премии"),
    (r"развоз", "Развозка"),
    (r"карьерн", "Карьерный рост"),
    (r"материальн\w*\s+помощ", "Материальная помощь"),
    (r"бонус", "Бонусы"),
)


def _conditions(text: str) -> str:
    lowered = text.casefold()
    matches = [
        label for pattern, label in CONDITION_TERMS if re.search(pattern, lowered)
    ]
    return ", ".join(matches)
