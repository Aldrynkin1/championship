from app.analysis_numbers import format_rubles
from app.config import TARGET_EMPLOYER_NAME


def build_draft(
    position: str,
    city: str,
    rows: list[dict],
    analysis_rows: list[dict],
    included: list[dict],
    summary: dict,
    comparison: dict,
) -> str:
    if included:
        text = _salary_conclusion(position, city, included, summary)
        text += _synthetic_note(rows, analysis_rows, included)
    else:
        text = (
            f"Для «{position}» в городе {city} пока нет принятых вакансий с распознанной зарплатой. "
            "Добавьте проверяемые объявления; вывод и рекомендации не сформированы."
        )
    return text + _comparison_conclusion(comparison)


def _salary_conclusion(position: str, city: str, included: list[dict], summary: dict) -> str:
    return (
        f"По выборке из {len(included)} принятых вакансий для «{position}» в городе {city} "
        f"средняя зарплата после нормализации составляет {format_rubles(summary['average'])} ₽ в месяц, "
        f"медианная — {format_rubles(summary['median'])} ₽. "
        f"Диапазон: {format_rubles(summary['minimum'])}–{format_rubles(summary['maximum'])} ₽. "
        "Проверьте исходные объявления и условия перед принятием решения."
    )


def _synthetic_note(rows: list[dict], analysis_rows: list[dict], included: list[dict]) -> str:
    if any(row["source"] == "synthetic" for row in included):
        return " В выборке есть учебные синтетические данные: этот вывод нельзя считать рыночным."
    if len(analysis_rows) < len(rows):
        return " Учебные синтетические записи исключены из расчётов."
    return ""


def _comparison_conclusion(comparison: dict) -> str:
    if comparison["included"] and comparison["market_count"]:
        difference = comparison["difference_net_monthly"]
        if difference == 0:
            difference_text = "на уровне рынка"
        else:
            direction = "выше" if difference > 0 else "ниже"
            difference_text = (
                f"на {format_rubles(abs(difference))} ₽ "
                f"({abs(comparison['difference_percent'])}%) {direction} рынка"
            )
        return (
            f" Сравнение с целевой компанией: у «{TARGET_EMPLOYER_NAME}» средняя по "
            f"{comparison['included']} вакансиям — "
            f"{format_rubles(comparison['average_salary_net_monthly'])} ₽ на руки; "
            f"у других работодателей по {comparison['market_count']} вакансиям — "
            f"{format_rubles(comparison['market_average_salary_net_monthly'])} ₽. "
            f"Это {difference_text}."
        )
    if comparison["found"] and not comparison["included"]:
        return (
            f" Вакансии «{TARGET_EMPLOYER_NAME}» найдены, но зарплата не распознана "
            "и сравнение пока невозможно."
        )
    if not comparison["found"]:
        return (
            f" Вакансия «{TARGET_EMPLOYER_NAME}» пока не найдена. "
            "Запустите поиск HH, чтобы добавить её отдельно."
        )
    return ""
