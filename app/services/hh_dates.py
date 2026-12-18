from datetime import date


def hh_date_parameters(
    date_from: date | None, date_to: date | None
) -> dict[str, str]:
    parameters = {}
    if date_from is not None:
        parameters["date_from"] = f"{date_from.isoformat()}T00:00:00+0300"
    if date_to is not None:
        parameters["date_to"] = f"{date_to.isoformat()}T23:59:59+0300"
    return parameters
