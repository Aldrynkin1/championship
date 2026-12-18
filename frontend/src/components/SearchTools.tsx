import { useRef, useState } from "react";
import {
  ArrowDownToLine,
  FileSpreadsheet,
  FileUp,
  FlaskConical,
  Link2,
} from "lucide-react";
import { csvExportUrl, xlsxExportUrl } from "../lib/api";

interface Props {
  position: string;
  city: string;
  dateFrom: string;
  dateTo: string;
  busy: boolean;
  onImportLink: (url: string) => void;
  onImportCsv: (file: File) => void;
  onImportExcel: (file: File) => void;
  onImportError: () => void;
  onLoadSample: () => void;
}

export function SearchTools(props: Props) {
  const fileInput = useRef<HTMLInputElement>(null);
  const [url, setUrl] = useState("");
  const importFile = (file?: File) => {
    if (file?.name.toLowerCase().endsWith(".csv")) props.onImportCsv(file);
    else if (file?.name.toLowerCase().endsWith(".xlsx")) {
      props.onImportExcel(file);
    } else if (file) props.onImportError();
    if (fileInput.current) fileInput.current.value = "";
  };
  return (
    <div className="search-tools">
      <div className="url-import">
        <Link2 size={16} />
        <input
          value={url}
          onChange={(event) => setUrl(event.target.value)}
          placeholder="Ссылка на вакансию HH.ru"
        />
        <button
          onClick={() => props.onImportLink(url)}
          disabled={props.busy || !url.trim()}
        >
          Добавить
        </button>
      </div>
      <div className="tool-buttons">
        <input
          ref={fileInput}
          className="visually-hidden"
          type="file"
          accept=".csv,.xlsx,text/csv,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
          onChange={(event) => importFile(event.target.files?.[0])}
        />
        <button
          className="button button-small"
          onClick={() => fileInput.current?.click()}
          disabled={props.busy}
        >
          <FileUp size={15} /> Импорт Excel / CSV
        </button>
        <a
          className="button button-small"
          href={xlsxExportUrl(
            props.position,
            props.city,
            props.dateFrom,
            props.dateTo,
          )}
        >
          <FileSpreadsheet size={15} /> Экспорт Excel
        </a>
        <a
          className="button button-small"
          href={csvExportUrl(
            props.position,
            props.city,
            props.dateFrom,
            props.dateTo,
          )}
        >
          <ArrowDownToLine size={15} /> Экспорт CSV
        </a>
        <button
          className="button button-small button-muted"
          onClick={props.onLoadSample}
          disabled={props.busy}
        >
          <FlaskConical size={15} /> Демо-данные
        </button>
      </div>
    </div>
  );
}
