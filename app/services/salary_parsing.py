import re

NUMBER_PATTERN = re.compile(
    r"(?<!\d)(\d{1,3}(?:(?:[ \u00a0.,])\d{3})+(?:[.,]\d{1,2})?|\d+(?:[.,]\d{1,2})?)(?!\d)"
)
CURRENCY_CODE_PATTERN = re.compile(r"(?<![A-Z])([A-Z]{3})(?![A-Z])")
CURRENCY_SYMBOLS = {
    "$": "USD",
    "€": "EUR",
    "£": "GBP",
    "¥": "JPY/CNY",
    "₸": "KZT",
    "₾": "GEL",
}
NON_CURRENCY_CODES = {"DAY", "NET", "PER", "RUB", "RUR"}


def _numbers(text: str) -> list[float]:
    values: list[float] = []
    for match in NUMBER_PATTERN.findall(text):
        compact = match.replace("\u00a0", "").replace(" ", "")
        separators = [index for index, char in enumerate(compact) if char in ".,"]
        if not separators:
            normalized = compact
        elif "." in compact and "," in compact:
            decimal_index = max(separators)
            normalized = (
                compact[:decimal_index].replace(".", "").replace(",", "")
                + "."
                + compact[decimal_index + 1 :]
            )
        elif len(separators) > 1 or len(compact) - separators[-1] - 1 == 3:
            normalized = compact.replace(".", "").replace(",", "")
        else:
            normalized = compact.replace(",", ".")
        try:
            value = float(normalized)
        except ValueError:
            continue
        if value > 0:
            values.append(value)
    return values


def _foreign_currency(text: str) -> str | None:
    for symbol, code in CURRENCY_SYMBOLS.items():
        if symbol in text:
            return code
    for code in CURRENCY_CODE_PATTERN.findall(text.upper()):
        if code not in NON_CURRENCY_CODES:
            return code
    return None
