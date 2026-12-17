import { Activity, CircleHelp } from "lucide-react";

export function TopBar() {
  return (
    <header className="topbar">
      <a className="brand" href="/" aria-label="Wage Radar — главная">
        <span className="brand-mark">
          <Activity size={19} strokeWidth={2.5} />
        </span>
        <span className="brand-name">
          WAGE<span>RADAR</span>
        </span>
      </a>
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
