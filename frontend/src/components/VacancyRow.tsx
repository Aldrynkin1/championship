import { ExternalLink } from "lucide-react";
import { formatMoney, isTargetEmployer } from "../lib/format";
import type { Vacancy } from "../types";

interface Props {
  vacancy: Vacancy;
  busy: boolean;
  onDecision: (id: string, decision: "accepted" | "rejected") => void;
}

const sourceNames: Record<string, string> = {
  "hh.ru": "HH.RU",
  "avito.ru": "AVITO",
  manual: "ВРУЧНУЮ",
  synthetic: "ДЕМО",
};

export function VacancyRow({ vacancy, busy, onDecision }: Props) {
  const needsReview =
    vacancy.review_status === "requires_review" ||
    vacancy.salary_status === "requires_review";
  const accepted = vacancy.review_status === "accepted" && !needsReview;
  const notes = [vacancy.salary_note, vacancy.review_note]
    .filter(Boolean)
    .join(" ");
  const nextDecision = accepted ? "rejected" : "accepted";
  return (
    <tr>
      <td className="vacancy-company">
        <strong>{vacancy.company}</strong>
        {isTargetEmployer(vacancy.company) && (
          <span className="target-tag">ЦЕЛЕВАЯ</span>
        )}
        <span>
          {vacancy.position} · {vacancy.city}
        </span>
        <small className={vacancy.source === "synthetic" ? "source-demo" : ""}>
          {sourceNames[vacancy.source] || vacancy.source}
          {vacancy.publication_date && ` · ${vacancy.publication_date}`}
        </small>
        {vacancy.link ? (
          <a href={vacancy.link} target="_blank" rel="noreferrer">
            Источник <ExternalLink size={12} />
          </a>
        ) : (
          <small className="missing-link">Ссылка не указана</small>
        )}
      </td>
      <td>
        {vacancy.salary_range || "Не указана"}
        {notes && <small className="salary-note">{notes}</small>}
      </td>
      <td className="salary-net">{formatMoney(vacancy.salary_net_monthly)}</td>
      <td className="vacancy-terms-cell">
        <details className="vacancy-details">
          <summary>Показать график и условия</summary>
          <div>
            <p>
              <strong>График:</strong>{" "}
              {vacancy.schedule_graph ||
                "не удалось определить автоматически — проверьте объявление"}
            </p>
            <p>
              <strong>Что предлагает:</strong>{" "}
              {vacancy.working_conditions ||
                "не удалось извлечь автоматически — проверьте объявление"}
            </p>
          </div>
        </details>
      </td>
      <td>
        <span
          className={`status-badge ${needsReview ? "status-review" : accepted ? "status-accepted" : "status-rejected"}`}
        >
          {needsReview ? "Проверить" : accepted ? "Принято" : "Отклонено"}
        </span>
        <button
          className="row-action"
          disabled={busy || needsReview}
          onClick={() => onDecision(vacancy.id_vacancy, nextDecision)}
        >
          {needsReview ? "Нужны данные" : accepted ? "Отклонить" : "Принять"}
        </button>
      </td>
    </tr>
  );
}
