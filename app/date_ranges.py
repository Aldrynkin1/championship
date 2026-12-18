from datetime import date


def date_range_error(date_from: date | None, date_to: date | None) -> str | None:
    if date_from is not None and date_to is not None and date_from > date_to:
        return "Дата «с» не может быть позже даты «по»."
    return None
