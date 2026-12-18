import { ExternalLink } from "lucide-react";
import { formatMoney } from "../lib/format";
import type { Vacancy } from "../types";

interface Props {
  vacancy: Vacancy;
}

export function OfferItem({ vacancy }: Props) {
  const conditions =
    vacancy.working_conditions ||
    "Условия не удалось извлечь автоматически — проверьте объявление.";
  const schedule =
    vacancy.schedule_graph ||
    "Не удалось определить автоматически — проверьте объявление.";
  return (
    <li className="offer-item">
      <div className="offer-title">
        <strong>{vacancy.position}</strong>
        <span>{vacancy.city}</span>
      </div>
      <dl className="offer-facts">
        <div>
          <dt>В объявлении</dt>
          <dd>{vacancy.salary_range || "Зарплата не указана"}</dd>
        </div>
        <div>
          <dt>Оценка на руки</dt>
          <dd>{formatMoney(vacancy.salary_net_monthly)}</dd>
        </div>
        <div>
          <dt>График</dt>
          <dd>{schedule}</dd>
        </div>
      </dl>
      <p className="offer-conditions">{conditions}</p>
      {vacancy.link ? (
        <a href={vacancy.link} target="_blank" rel="noreferrer">
          Открыть вакансию <ExternalLink size={13} />
        </a>
      ) : (
        <span className="missing-link">Ссылка не указана — нужна проверка</span>
      )}
    </li>
  );
}
