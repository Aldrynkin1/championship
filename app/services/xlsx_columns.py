HEADER_FIELDS = {
    "id": "id_vacancy",
    "id вакансии": "id_vacancy",
    "источник": "source",
    "source": "source",
    "компания": "company",
    "company": "company",
    "должность": "position",
    "position": "position",
    "город": "city",
    "city": "city",
    "исходная зарплата": "salary_range",
    "зарплата": "salary_range",
    "salary_range": "salary_range",
    "тип суммы": "contract_type",
    "contract_type": "contract_type",
    "график": "schedule_graph",
    "schedule_graph": "schedule_graph",
    "условия": "working_conditions",
    "working_conditions": "working_conditions",
    "ссылка": "link",
    "link": "link",
    "дата фиксации": "fixation_date",
    "fixation_date": "fixation_date",
    "дата публикации": "publication_date",
    "publication_date": "publication_date",
}


def header_columns(headers: tuple) -> dict[str, int]:
    columns = {}
    for index, value in enumerate(headers):
        key = str(value or "").strip().casefold().replace("ё", "е")
        field = HEADER_FIELDS.get(key)
        if field:
            columns[field] = index
    return columns
