import { RefreshCw, Search } from "lucide-react";
import { SearchTools } from "./SearchTools";

interface Props {
  position: string;
  city: string;
  loading: boolean;
  busy: boolean;
  onPosition: (value: string) => void;
  onCity: (value: string) => void;
  onRefresh: () => void;
  onSearch: () => void;
  onImportLink: (url: string) => void;
  onImportCsv: (file: File) => void;
  onImportExcel: (file: File) => void;
  onImportError: () => void;
  onLoadSample: () => void;
}

export function SearchPanel(props: Props) {
  const disabled = props.loading || props.busy;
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
        <button
          className="button button-primary"
          onClick={props.onRefresh}
          disabled={disabled}
        >
          <RefreshCw size={16} className={props.loading ? "spin" : ""} />
          Обновить отчёт
        </button>
        <button
          className="button button-outline"
          onClick={props.onSearch}
          disabled={disabled}
        >
          <Search size={16} /> Найти на HH
        </button>
      </div>
      <SearchTools
        position={props.position}
        city={props.city}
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
