import {
  Activity,
  BarChart3,
  BriefcaseBusiness,
  CircleHelp,
  LayoutDashboard,
} from "lucide-react";
import type { MouseEvent } from "react";

type Route = "/" | "/vacancies" | "/report";

interface Props {
  currentRoute: Route;
  onNavigate: (route: Route) => void;
}

export function TopBar({ currentRoute, onNavigate }: Props) {
  const navigate = (event: MouseEvent<HTMLAnchorElement>, route: Route) => {
    if (
      event.button !== 0 ||
      event.metaKey ||
      event.ctrlKey ||
      event.shiftKey ||
      event.altKey
    ) {
      return;
    }
    event.preventDefault();
    onNavigate(route);
  };

  return (
    <header className="topbar">
      <a
        className="brand"
        href="/"
        aria-label="Wage Radar — главная"
        onClick={(event) => navigate(event, "/")}
      >
        <span className="brand-mark">
          <Activity size={19} strokeWidth={2.5} />
        </span>
        <span className="brand-name">
          WAGE<span>RADAR</span>
        </span>
      </a>
      <nav className="primary-nav" aria-label="Основная навигация">
        <a
          className={currentRoute === "/" ? "nav-link active" : "nav-link"}
          href="/"
          aria-current={currentRoute === "/" ? "page" : undefined}
          onClick={(event) => navigate(event, "/")}
        >
          <LayoutDashboard size={16} />
          Обзор
        </a>
        <a
          className={
            currentRoute === "/vacancies" ? "nav-link active" : "nav-link"
          }
          href="/vacancies"
          aria-current={currentRoute === "/vacancies" ? "page" : undefined}
          onClick={(event) => navigate(event, "/vacancies")}
        >
          <BriefcaseBusiness size={16} />
          Вакансии
        </a>
        <a
          className={
            currentRoute === "/report" ? "nav-link active" : "nav-link"
          }
          href="/report"
          aria-current={currentRoute === "/report" ? "page" : undefined}
          onClick={(event) => navigate(event, "/report")}
        >
          <BarChart3 size={16} />
          Отчёт
        </a>
      </nav>
      <div className="topbar-meta">
        <span className="live-indicator">
          <i /> ОТКРЫТЫЕ ДАННЫЕ
        </span>
        <a className="help-link" href="/docs" target="_blank" rel="noreferrer">
          <CircleHelp size={16} /> API
        </a>
      </div>
    </header>
  );
}
