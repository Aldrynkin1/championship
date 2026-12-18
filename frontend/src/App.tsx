import { AlertTriangle, ArrowRight } from "lucide-react";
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

export default function App() {
  const data = useMonitoring();
  const actions = useDashboardActions(data);
  const hasDemo = data.vacancies.some(({ source }) => source === "synthetic");
  return (
    <div className="app-shell">
      <TopBar />
      <main className="page-content">
        <section className="hero">
          <div>
            <span className="eyebrow">ПАНЕЛЬ АНАЛИТИКИ · ВОЛГОГРАД</span>
            <h1>Зарплатный радар</h1>
            <p>
              Рынок вакансий розничной торговли — реальные объявления и
              прозрачное сравнение.
            </p>
          </div>
          <span className="hero-mark">
            <ArrowRight size={24} />
          </span>
        </section>
        <SearchPanel
          position={data.position}
          city={data.city}
          dateFrom={data.dateFrom}
          dateTo={data.dateTo}
          loading={data.loading}
          busy={actions.busy !== null}
          onPosition={data.setPosition}
          onCity={data.setCity}
          onDateFrom={data.setDateFrom}
          onDateTo={data.setDateTo}
          onRefresh={() => data.refresh(data.position, data.city, true)}
          onSearch={actions.searchMarket}
          onImportLink={actions.importLink}
          onImportCsv={actions.importCsv}
          onImportExcel={actions.importExcel}
          onImportError={actions.invalidFile}
          onLoadSample={actions.loadSample}
        />
        <NoticeBanner
          notice={data.notice}
          onDismiss={() => data.setNotice(null)}
        />
        {hasDemo && (
          <div className="demo-warning">
            <AlertTriangle size={17} />В выборке есть демонстрационные данные.
            Они не используются в расчёте при наличии реальных вакансий.
          </div>
        )}
        <DataEvidence vacancies={data.vacancies} />
        <MetricCards analysis={data.analysis} loading={data.loading} />
        <TargetComparison comparison={data.analysis?.target_comparison} />
        <div className="insights-grid">
          <SalaryChart entries={data.analysis?.salary_distribution} />
          <CompanyOffers
            conditions={data.analysis?.conditions ?? []}
            vacancies={data.vacancies}
          />
        </div>
        <VacancyTable
          vacancies={data.vacancies}
          busy={actions.busy !== null}
          onDecision={actions.decide}
        />
        <div className="bottom-grid">
          <ManualVacancyForm
            busy={actions.busy !== null}
            onAdd={actions.addVacancy}
          />
          <ConclusionEditor
            text={data.draftText}
            decision={data.draftDecision}
            busy={actions.busy !== null}
            vacancies={data.vacancies}
            onEdit={data.editDraft}
            onSave={actions.saveDraft}
          />
        </div>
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
