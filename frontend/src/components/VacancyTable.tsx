import { BriefcaseBusiness } from "lucide-react";
import { VacancyRow } from "./VacancyRow";
import type { Vacancy } from "../types";

interface Props {
  vacancies: Vacancy[];
  busy: boolean;
  onDecision: (id: string, decision: "accepted" | "rejected") => void;
}

export function VacancyTable({ vacancies, busy, onDecision }: Props) {
  return (
    <section className="panel vacancy-panel">
      <div className="section-heading">
        <div>
          <span className="eyebrow">ИСТОЧНИКИ ДАННЫХ</span>
          <h2>
            Вакансии <span className="count-chip">{vacancies.length}</span>
          </h2>
        </div>
        <span className="heading-icon">
          <BriefcaseBusiness size={18} />
        </span>
      </div>
      {vacancies.length ? (
        <div className="table-scroll">
          <table>
            <thead>
              <tr>
                <th>КОМПАНИЯ И ИСТОЧНИК</th>
                <th>ЗАРПЛАТА В ОБЪЯВЛЕНИИ</th>
                <th>НА РУКИ / МЕС.</th>
                <th>ГРАФИК И УСЛОВИЯ</th>
                <th>ПРОВЕРКА</th>
              </tr>
            </thead>
            <tbody>
              {vacancies.map((vacancy) => (
                <VacancyRow
                  key={vacancy.id_vacancy}
                  vacancy={vacancy}
                  busy={busy}
                  onDecision={onDecision}
                />
              ))}
            </tbody>
          </table>
        </div>
      ) : (
        <p className="empty-state">
          Вакансий пока нет. Загрузите реальные данные с HH или импортируйте
          CSV.
        </p>
      )}
    </section>
  );
}
