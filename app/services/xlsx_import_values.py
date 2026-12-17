from datetime import date, datetime


def cell_text(value) -> str:
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    return str(value or "").strip()


def date_text(value: str) -> str:
    if not value:
        return ""
    for pattern in ("%d.%m.%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(value, pattern).date().isoformat()
        except ValueError:
            continue
    return value


def source_value(value: str, row_number: int) -> str:
    normalized = value.casefold().strip().replace(" ", "")
    sources = {
        "": "manual",
        "manual": "manual",
        "вручную": "manual",
        "hh": "hh.ru",
        "hh.ru": "hh.ru",
        "синтетическиеданные": "synthetic",
        "synthetic": "synthetic",
        "avito": "avito.ru",
        "avito.ru": "avito.ru",
    }
    if normalized not in sources:
        raise ValueError(f"Строка {row_number}: неизвестный источник «{value}».")
    return sources[normalized]


def contract_type_value(value: str, row_number: int) -> str:
    normalized = value.casefold().strip().replace("ё", "е")
    if normalized in ("", "unknown", "неизвестно"):
        return "unknown"
    if normalized in ("gross", "до вычета", "до вычета налогов"):
        return "gross"
    if normalized in ("net", "на руки", "после вычета"):
        return "net"
    raise ValueError(f"Строка {row_number}: неизвестный тип суммы «{value}».")
