import { BadgeCheck, CircleAlert, Coins, Store } from "lucide-react";
import { formatMoney } from "../lib/format";
import type { Analysis } from "../types";

interface Props {
  analysis: Analysis | null;
  loading: boolean;
}

export function MetricCards({ analysis, loading }: Props) {
  const metrics = [
    {
      label: "Средняя зарплата",
      value: formatMoney(analysis?.average_salary_net_monthly),
      icon: Coins,
      tone: "violet",
    },
    {
      label: "Медианная",
      value: formatMoney(analysis?.median_salary_net_monthly),
      icon: BadgeCheck,
      tone: "blue",
    },
    {
      label: "В расчёте",
      value: analysis?.included ?? "—",
      icon: Store,
      tone: "green",
      suffix: "вакансий",
    },
    {
      label: "Проверить",
      value: analysis?.requires_review ?? "—",
      icon: CircleAlert,
      tone: "amber",
      suffix: "вакансий",
    },
  ];
  return (
    <section
      className={`metric-grid ${loading ? "is-loading" : ""}`}
      aria-label="Сводка рынка"
    >
      {metrics.map(({ label, value, icon: Icon, tone, suffix }) => (
        <article className="metric-card" key={label}>
          <div className={`metric-icon ${tone}`}>
            <Icon size={18} />
          </div>
          <span className="metric-label">{label}</span>
          <strong>{value}</strong>
          {suffix && <small>{suffix}</small>}
        </article>
      ))}
    </section>
  );
}
