CSV_HEADERS = [
    "ID",
    "Источник",
    "Компания",
    "Должность",
    "Город",
    "Исходная зарплата",
    "Тип суммы",
    "Нормализовано на руки, ₽/мес",
    "Статус зарплаты",
    "Решение менеджера",
    "График",
    "Условия",
    "Ссылка",
    "Дата фиксации",
    "Дата публикации",
]


def export_row(row: dict) -> list:
    source = "Синтетические данные" if row["source"] == "synthetic" else row["source"]
    salary = row["salary_net_monthly"]
    return [
        row["id_vacancy"], source, row["company"], row["position"], row["city"],
        row["salary_range"], row["contract_type"], salary if salary is not None else "",
        row["salary_status"], row["review_status"], row["schedule_graph"],
        row["working_conditions"], row["link"], row["fixation_date"],
        row["publication_date"] or "",
    ]
