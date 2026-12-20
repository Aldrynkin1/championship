import { RefreshCw, Search } from "lucide-react";
import { SearchTools } from "./SearchTools";

interface Props {
  position: string;
  city: string;
  dateFrom: string;
  dateTo: string;
  loading: boolean;
  busy: boolean;
  onPosition: (value: string) => void;
  onCity: (value: string) => void;
  onDateFrom: (value: string) => void;
  onDateTo: (value: string) => void;
  onRefresh: () => void;
  onSearch: () => void;
  onSearchTrudvsem: () => void;
  onImportLink: (url: string) => void;
  onImportCsv: (file: File) => void;
  onImportExcel: (file: File) => void;
  onImportError: () => void;
  onLoadSample: () => void;
}

export function SearchPanel(props: Props) {
  const disabled = props.loading || props.busy;
  const invalidDateRange = Boolean(
    props.dateFrom && props.dateTo && props.dateFrom > props.dateTo,
  );
  return (
    <section className="search-panel">
      <div className="search-fields">
        <label>
          Должность
          <input
            value={props.position}
            onChange={(event) => props.onPosition(event.target.value)}
          />
        </label>
        <label>
          Город
          <input
            value={props.city}
            onChange={(event) => props.onCity(event.target.value)}
          />
        </label>
        <label>
          Дата публикации с
          <input
            type="date"
            value={props.dateFrom}
            max={props.dateTo}
            onChange={(event) => props.onDateFrom(event.target.value)}
          />
        </label>
        <label>
          По
          <input
            type="date"
            value={props.dateTo}
            min={props.dateFrom}
            onChange={(event) => props.onDateTo(event.target.value)}
          />
        </label>
        <button
          className="button button-primary"
          onClick={props.onRefresh}
          disabled={disabled || invalidDateRange}
        >
          <RefreshCw size={16} className={props.loading ? "spin" : ""} />
          Обновить отчёт
        </button>
        <button
          className="button button-outline"
          onClick={props.onSearch}
          disabled={disabled || invalidDateRange}
        >
          <Search size={16} /> Найти на HH + Работа в России
        </button>
        <button
          className="button button-outline"
          onClick={props.onSearchTrudvsem}
          disabled={disabled || invalidDateRange}
        >
          <Search size={16} /> Только Работа в России
        </button>
      </div>
      <SearchTools
        position={props.position}
        city={props.city}
        dateFrom={props.dateFrom}
        dateTo={props.dateTo}
        busy={disabled}
        onImportLink={props.onImportLink}
        onImportCsv={props.onImportCsv}
        onImportExcel={props.onImportExcel}
        onImportError={props.onImportError}
        onLoadSample={props.onLoadSample}
      />
    </section>
  );
}
