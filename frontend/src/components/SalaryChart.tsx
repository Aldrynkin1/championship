import { BarChart3 } from "lucide-react";
import { formatMoney } from "../lib/format";
import type { Analysis } from "../types";

interface Props {
  entries: Analysis["salary_distribution"] | undefined;
}

export function SalaryChart({ entries = [] }: Props) {
  const sorted = [...entries].sort((a, b) => b.salary - a.salary);
  const maxSalary = Math.max(...sorted.map((entry) => entry.salary), 1);
  return (
    <section className="panel chart-panel">
      <div className="section-heading">
        <div>
          <span className="eyebrow">РАСПРЕДЕЛЕНИЕ</span>
          <h2>Зарплаты по компаниям</h2>
        </div>
        <span className="heading-icon">
          <BarChart3 size={18} />
        </span>
      </div>
      {sorted.length ? (
        <div className="chart-list">
          {sorted.map((entry) => (
            <div className="chart-row" key={entry.id_vacancy}>
              <span className="chart-label" title={entry.company}>
                {entry.company}
              </span>
              <span className="chart-track">
                <i
                  style={{
                    width: `${Math.max(4, (entry.salary / maxSalary) * 100)}%`,
                  }}
                />
              </span>
              <strong>{formatMoney(entry.salary)}</strong>
            </div>
          ))}
        </div>
      ) : (
        <p className="empty-state">
          Добавьте вакансии с распознанной зарплатой — здесь появится сравнение.
        </p>
      )}
      <p className="panel-footnote">
        Учитываются только проверенные зарплаты после нормализации к сумме «на
        руки».
      </p>
    </section>
  );
}
