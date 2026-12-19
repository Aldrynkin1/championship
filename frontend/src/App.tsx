import {
  ArrowRight,
  ArrowUpRight,
  BarChart3,
  BriefcaseBusiness,
  Radar,
} from "lucide-react";
import { useEffect, useState } from "react";
import { CompanyOffers } from "./components/CompanyOffers";
import { ConclusionEditor } from "./components/ConclusionEditor";
import { DataEvidence } from "./components/DataEvidence";
import { ManualVacancyForm } from "./components/ManualVacancyForm";
import { MetricCards } from "./components/MetricCards";
import { NoticeBanner } from "./components/NoticeBanner";
import { SalaryChart } from "./components/SalaryChart";
import { SearchPanel } from "./components/SearchPanel";
import { TargetComparison } from "./components/TargetComparison";
import { TopBar } from "./components/TopBar";
import { VacancyTable } from "./components/VacancyTable";
import { useDashboardActions } from "./hooks/useDashboardActions";
import { useMonitoring } from "./hooks/useMonitoring";

type Route = "/" | "/vacancies" | "/report";

function routeFromPath(pathname: string): Route {
  if (pathname === "/vacancies" || pathname === "/report") return pathname;
  return "/";
}

export default function App() {
  const data = useMonitoring();
  const actions = useDashboardActions(data);
  const [route, setRoute] = useState<Route>(() =>
    routeFromPath(window.location.pathname),
  );
  const hasDemo = data.vacancies.some(({ source }) => source === "synthetic");
  const busy = actions.busy !== null;

  useEffect(() => {
    const syncRoute = () => setRoute(routeFromPath(window.location.pathname));
    window.addEventListener("popstate", syncRoute);
    return () => window.removeEventListener("popstate", syncRoute);
  }, []);

  const navigate = (nextRoute: Route) => {
    if (nextRoute === route) return;
    window.history.pushState({}, "", nextRoute);
    setRoute(nextRoute);
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  return (
    <div className="app-shell">
      <TopBar currentRoute={route} onNavigate={navigate} />
      <main className="page-content">
        {route === "/" && (
          <>
            <section className="hero">
              <div className="hero-copy">
                <span className="eyebrow">РЫНОК ТРУДА · ВОЛГОГРАД</span>
                <h1>
                  Понимайте рынок.
                  <br />
                  Принимайте решения уверенно.
                </h1>
                <p>
                  Реальные вакансии, понятное сравнение зарплат и условий — всё
                  в одном рабочем пространстве.
                </p>
                <div className="hero-actions">
                  <button
                    className="button button-light"
                    onClick={() => navigate("/vacancies")}
                  >
                    Перейти к вакансиям <ArrowRight size={16} />
                  </button>
                  <button
                    className="button button-hero-ghost"
                    onClick={() => navigate("/report")}
                  >
                    Открыть отчёт <ArrowUpRight size={16} />
                  </button>
                </div>
              </div>
              <div className="hero-summary">
                <span className="hero-summary-icon">
                  <Radar size={22} />
                </span>
                <span className="hero-summary-label">ВАКАНСИЙ В ВЫБОРКЕ</span>
                <strong>{data.vacancies.length}</strong>
                <span className="hero-summary-caption">
                  Данные собраны из открытых источников
                </span>
                <div className="hero-summary-footer">
                  <span className="hero-live-dot" />
                  Период и источники — на странице вакансий
                </div>
              </div>
              <span className="hero-orbit hero-orbit-one" />
              <span className="hero-orbit hero-orbit-two" />
            </section>

            <NoticeBanner
              notice={data.notice}
              onDismiss={() => data.setNotice(null)}
            />
            {hasDemo && (
              <div className="demo-warning">
                Демонстрационные записи помечены и не смешиваются с реальными
                данными при расчёте рыночного ориентира.
              </div>
            )}

            <div className="section-lead">
              <div>
                <span className="eyebrow">КЛЮЧЕВЫЕ ПОКАЗАТЕЛИ</span>
                <h2>Срез рынка</h2>
              </div>
              <button className="text-link" onClick={() => navigate("/report")}>
                Подробный отчёт <ArrowRight size={15} />
              </button>
            </div>
            <MetricCards analysis={data.analysis} loading={data.loading} />

            <div className="overview-grid">
              <SalaryChart entries={data.analysis?.salary_distribution} />
              <CompanyOffers
                conditions={data.analysis?.conditions ?? []}
                vacancies={data.vacancies}
              />
            </div>

            <section className="next-steps">
              <div className="next-step-icon">
                <BriefcaseBusiness size={19} />
              </div>
              <div>
                <span className="eyebrow">СЛЕДУЮЩИЙ ШАГ</span>
                <h2>Добавьте свежие вакансии в сравнение</h2>
                <p>
                  Найдите объявления HH за нужный период, импортируйте файл или
                  добавьте вакансию по ссылке.
                </p>
              </div>
              <button
                className="button button-primary"
                onClick={() => navigate("/vacancies")}
              >
                К поиску <ArrowRight size={16} />
              </button>
            </section>
          </>
        )}

        {route === "/vacancies" && (
          <>
            <section className="page-heading">
              <div>
                <span className="eyebrow">ПОИСК И УПРАВЛЕНИЕ ДАННЫМИ</span>
                <h1>Вакансии</h1>
                <p>
                  Ищите объявления, добавляйте свои источники и проверяйте
                  каждую запись.
                </p>
              </div>
              <div className="page-heading-count">
                <BriefcaseBusiness size={18} />
                <strong>{data.vacancies.length}</strong>
                <span>в выборке</span>
              </div>
            </section>

            <NoticeBanner
              notice={data.notice}
              onDismiss={() => data.setNotice(null)}
            />
            {hasDemo && (
              <div className="demo-warning">
                Демонстрационные записи помечены и не смешиваются с реальными
                данными при расчёте рыночного ориентира.
              </div>
            )}
            <SearchPanel
              position={data.position}
              city={data.city}
              dateFrom={data.dateFrom}
              dateTo={data.dateTo}
              loading={data.loading}
              busy={busy}
              onPosition={data.setPosition}
              onCity={data.setCity}
              onDateFrom={data.setDateFrom}
              onDateTo={data.setDateTo}
              onRefresh={() => data.refresh(data.position, data.city, true)}
              onSearch={actions.searchMarket}
              onSearchTrudvsem={actions.searchTrudvsemMarket}
              onImportLink={actions.importLink}
              onImportCsv={actions.importCsv}
              onImportExcel={actions.importExcel}
              onImportError={actions.invalidFile}
              onLoadSample={actions.loadSample}
            />
            <div className="page-section-heading">
              <div>
                <span className="eyebrow">ИСТОЧНИКИ ДАННЫХ</span>
                <h2>Список вакансий</h2>
              </div>
              <button className="text-link" onClick={() => navigate("/report")}>
                К отчёту <ArrowRight size={15} />
              </button>
            </div>
            <VacancyTable
              vacancies={data.vacancies}
              busy={busy}
              onDecision={actions.decide}
            />
            <div className="manual-entry">
              <ManualVacancyForm busy={busy} onAdd={actions.addVacancy} />
            </div>
          </>
        )}

        {route === "/report" && (
          <>
            <section className="page-heading">
              <div>
                <span className="eyebrow">АНАЛИТИКА И ДОКАЗАТЕЛЬСТВА</span>
                <h1>Отчёт по рынку</h1>
                <p>
                  Сравнение с целевой компанией, полнота выборки и выводы,
                  которые можно проверить по источникам.
                </p>
              </div>
              <span className="page-heading-art">
                <BarChart3 size={24} />
              </span>
            </section>

            <NoticeBanner
              notice={data.notice}
              onDismiss={() => data.setNotice(null)}
            />
            {hasDemo && (
              <div className="demo-warning">
                В отчёте есть демонстрационные записи. Проверьте маркировку
                перед использованием выводов.
              </div>
            )}
            <TargetComparison comparison={data.analysis?.target_comparison} />
            <DataEvidence vacancies={data.vacancies} />
            <div className="report-layout">
              <div className="report-context">
                <section className="panel report-method">
                  <span className="eyebrow">КАК ЧИТАТЬ РЕЗУЛЬТАТ</span>
                  <h2>Сначала данные — затем выводы</h2>
                  <p>
                    В сравнении используются распознанные зарплаты, приведённые
                    к месячной сумме «на руки». Неполные и неоднозначные поля
                    отмечены для ручной проверки.
                  </p>
                  <button
                    className="text-link"
                    onClick={() => navigate("/vacancies")}
                  >
                    Проверить вакансии <ArrowRight size={15} />
                  </button>
                </section>
                <ConclusionEditor
                  text={data.draftText}
                  decision={data.draftDecision}
                  busy={busy}
                  vacancies={data.vacancies}
                  onEdit={data.editDraft}
                  onSave={actions.saveDraft}
                />
              </div>
            </div>
          </>
        )}

        <footer className="page-footer">
          <span>
            WAGE RADAR · Оценка по открытым данным, не оффер работодателя.
          </span>
          <a href="/docs" target="_blank" rel="noreferrer">
            Документация API ↗
          </a>
        </footer>
      </main>
    </div>
  );
}
