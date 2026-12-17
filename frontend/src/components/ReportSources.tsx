import { ExternalLink } from "lucide-react";
import type { Vacancy } from "../types";

interface Props {
  vacancies: Vacancy[];
}

export function ReportSources({ vacancies }: Props) {
  const linked = vacancies.filter((vacancy) => vacancy.link);
  return (
    <details className="report-sources">
      <summary>
        Источники в отчёте
        <span>
          {linked.length} ссылок · {vacancies.length} вакансий
        </span>
      </summary>
      <ol>
        {vacancies.map((vacancy) => (
          <li key={vacancy.id_vacancy}>
            <div>
              <strong>{vacancy.company}</strong>
              <span>
                {vacancy.position} ·{" "}
                {vacancy.salary_range || "зарплата не указана"}
              </span>
            </div>
            {vacancy.link ? (
              <a href={vacancy.link} target="_blank" rel="noreferrer">
                Оригинал <ExternalLink size={13} />
              </a>
            ) : (
              <span className="missing-link">Нет ссылки</span>
            )}
          </li>
        ))}
      </ol>
    </details>
  );
}
