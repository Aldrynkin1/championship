import { ListChecks } from "lucide-react";
import { ConditionOffers } from "./ConditionOffers";
import { OfferItem } from "./OfferItem";
import type { Vacancy } from "../types";

interface Props {
  conditions: Array<{ name: string; count: number }>;
  vacancies: Vacancy[];
}

function groupByCompany(vacancies: Vacancy[]) {
  const groups = new Map<string, Vacancy[]>();
  vacancies.forEach((vacancy) => {
    const company = vacancy.company.trim() || "Компания не указана";
    groups.set(company, [...(groups.get(company) || []), vacancy]);
  });
  return [...groups.entries()].sort(([first], [second]) =>
    first.localeCompare(second, "ru"),
  );
}

export function CompanyOffers({ conditions, vacancies }: Props) {
  const companies = groupByCompany(vacancies);
  return (
    <section className="panel conditions-panel">
      <div className="section-heading">
        <div>
          <span className="eyebrow">УСЛОВИЯ ПО РАБОТОДАТЕЛЯМ</span>
          <h2>Что предлагают</h2>
        </div>
        <span className="heading-icon">
          <ListChecks size={18} />
        </span>
      </div>
      <ConditionOffers conditions={conditions} vacancies={vacancies} />
      <h3 className="company-offers-heading">По компаниям</h3>
      {companies.length ? (
        <div className="company-offers">
          {companies.map(([company, offers]) => (
            <details className="company-offer" key={company}>
              <summary>
                <strong>{company}</strong>
                <span>{offers.length} ваканс.</span>
              </summary>
              <ul>
                {offers.map((vacancy) => (
                  <OfferItem key={vacancy.id_vacancy} vacancy={vacancy} />
                ))}
              </ul>
            </details>
          ))}
        </div>
      ) : (
        <p className="empty-state">
          Загрузите вакансии, чтобы сравнить условия компаний.
        </p>
      )}
      <p className="panel-footnote">
        Раскройте условие или компанию, чтобы увидеть конкретные вакансии и
        источники.
      </p>
    </section>
  );
}
