def format_rubles(amount: float | int) -> str:
    return f"{amount:,}".replace(",", " ")


def round_half_up(value: float) -> int:
    return int(value + 0.5)
