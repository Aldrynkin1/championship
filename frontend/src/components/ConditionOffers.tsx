import { ExternalLink } from "lucide-react";
import type { Vacancy } from "../types";

interface Condition {
  name: string;
  count: number;
}

interface Props {
  conditions: Condition[];
  vacancies: Vacancy[];
}

function normalizeCondition(value: string) {
  return value.trim().replace(/\s+/g, " ").toLocaleLowerCase("ru-RU");
}

function vacanciesForCondition(vacancies: Vacancy[], condition: string) {
  const key = normalizeCondition(condition);
  return vacancies.filter(
    (vacancy) =>
      vacancy.salary_status === "accepted" &&
      vacancy.review_status === "accepted" &&
      vacancy.working_conditions
        .split(",")
        .some((value) => normalizeCondition(value) === key),
  );
}

export function ConditionOffers({ conditions, vacancies }: Props) {
  return (
    <div className="condition-offers-section">
      <h3>По условиям</h3>
      {conditions.length ? (
        <div className="condition-offers">
          {conditions.map((condition) => {
            const matching = vacanciesForCondition(vacancies, condition.name);
            return (
              <details className="condition-offer" key={condition.name}>
                <summary>
                  <span>{condition.name}</span>
                  <strong>{matching.length}</strong>
                </summary>
                <ul>
                  {matching.map((vacancy) => (
                    <li key={vacancy.id_vacancy}>
                      <div>
                        <strong>{vacancy.company}</strong>
                        <span>
                          {vacancy.position} · {vacancy.city} ·{" "}
                          {vacancy.salary_range || "зарплата не указана"}
                        </span>
                      </div>
                      {vacancy.link ? (
                        <a href={vacancy.link} target="_blank" rel="noreferrer">
                          Вакансия <ExternalLink size={12} />
                        </a>
                      ) : (
                        <small>Ссылка не указана</small>
                      )}
                    </li>
                  ))}
                </ul>
              </details>
            );
          })}
        </div>
      ) : (
        <p className="empty-state">Пока нет проверенных предложений.</p>
      )}
    </div>
  );
}
