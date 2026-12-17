import { ArrowDownRight, ArrowUpRight, Minus, Target } from "lucide-react";
import { formatMoney } from "../lib/format";
import type { TargetComparison as Comparison } from "../types";

interface Props {
  comparison: Comparison | undefined;
}

export function TargetComparison({ comparison }: Props) {
  const difference = comparison?.difference_net_monthly;
  const Icon =
    difference == null
      ? Minus
      : difference > 0
        ? ArrowUpRight
        : difference < 0
          ? ArrowDownRight
          : Minus;
  const outcome =
    difference == null
      ? "Ожидает данных"
      : difference > 0
        ? "Выше рынка"
        : difference < 0
          ? "Ниже рынка"
          : "На уровне рынка";
  return (
    <section className="target-card">
      <div className="target-heading">
        <span className="target-icon">
          <Target size={18} />
        </span>
        <div>
          <span className="eyebrow">СРАВНЕНИЕ С ЦЕЛЕВОЙ КОМПАНИЕЙ</span>
          <h2>Конфетки-Бараночки</h2>
        </div>
        <span
          className={`comparison-pill ${difference == null ? "" : difference > 0 ? "positive" : difference < 0 ? "negative" : ""}`}
        >
          <Icon size={15} /> {outcome}
        </span>
      </div>
      <p>
        {comparison?.found
          ? `Средняя по ${comparison.included} вакансиям — ${formatMoney(comparison.average_salary_net_monthly)} на руки.`
          : "Вакансии пока не найдены. Поиск HH запрашивает их отдельно от общей выборки."}
        {comparison?.market_average_salary_net_monthly != null &&
          ` У остальных работодателей (${comparison.market_count}) — ${formatMoney(comparison.market_average_salary_net_monthly)}.`}
        {difference != null &&
          difference !== 0 &&
          ` Разница: ${formatMoney(Math.abs(difference))} (${Math.abs(comparison?.difference_percent ?? 0)}%).`}
      </p>
      {comparison && comparison.found > comparison.included && (
        <small>
          {comparison.found - comparison.included} вакансии требуют проверки
          зарплаты или ссылки.
        </small>
      )}
      {comparison?.reference_link && (
        <a
          className="target-link"
          href={comparison.reference_link}
          target="_blank"
          rel="noreferrer"
        >
          Открыть объявление-ориентир ↗
        </a>
      )}
    </section>
  );
}
