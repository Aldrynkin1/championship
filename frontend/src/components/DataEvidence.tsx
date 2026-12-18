import type { Vacancy } from "../types";

interface Props {
  vacancies: Vacancy[];
}

const sourceLabels: Record<string, string> = {
  "hh.ru": "HH.ru",
  "avito.ru": "Avito",
  manual: "вручную",
  synthetic: "демо",
};

export function DataEvidence({ vacancies }: Props) {
  const fieldCount = (count: number) =>
    vacancies.length ? `${count}/${vacancies.length}` : "—";
  const fieldCounts = {
    salary: vacancies.filter((vacancy) => vacancy.salary_range.trim()).length,
    schedule: vacancies.filter((vacancy) => vacancy.schedule_graph.trim()).length,
    link: vacancies.filter((vacancy) => vacancy.link.trim()).length,
  };
  const sourceCounts = vacancies.reduce<Record<string, number>>((counts, vacancy) => {
    counts[vacancy.source] = (counts[vacancy.source] || 0) + 1;
    return counts;
  }, {});
  const latestFixationDate = vacancies
    .map((vacancy) => vacancy.fixation_date)
    .filter((value): value is string => Boolean(value))
    .sort()
    .at(-1);

  return (
    <section className="data-evidence" aria-label="Состав и полнота данных">
      <div className="data-evidence-heading">
        <strong>Состав и полнота данных</strong>
        <span>{vacancies.length} записей в текущей выборке</span>
      </div>
      <div className="data-evidence-details">
        <span>
          Зарплата: {fieldCount(fieldCounts.salary)}
        </span>
        <span>
          График: {fieldCount(fieldCounts.schedule)}
        </span>
        <span>
          Ссылка: {fieldCount(fieldCounts.link)}
        </span>
        {Object.entries(sourceCounts).map(([source, count]) => (
          <span key={source}>
            {sourceLabels[source] || source}: {count}
          </span>
        ))}
        {latestFixationDate && <span>Последняя фиксация: {latestFixationDate}</span>}
      </div>
      <p>
        Пустое поле означает, что значение не получено или не распознано, а не
        подтверждённое отсутствие в объявлении. Проверяйте первоисточник перед
        кадровым решением.
      </p>
    </section>
  );
}
