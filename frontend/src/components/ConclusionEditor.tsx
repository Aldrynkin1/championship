import { Check, FileText, X } from "lucide-react";
import { ReportSources } from "./ReportSources";
import type { DraftDecision } from "../types";
import type { Vacancy } from "../types";

interface Props {
  text: string;
  decision: DraftDecision;
  busy: boolean;
  vacancies: Vacancy[];
  onEdit: (value: string) => void;
  onSave: (decision: "accepted" | "rejected") => void;
}

const labels: Record<DraftDecision, string> = {
  pending: "ОЖИДАЕТ РЕШЕНИЯ",
  accepted: "ПРИНЯТ",
  rejected: "ОТКЛОНЁН",
};

export function ConclusionEditor({
  text,
  decision,
  busy,
  vacancies,
  onEdit,
  onSave,
}: Props) {
  return (
    <section className="panel conclusion-panel">
      <div className="section-heading">
        <div>
          <span className="eyebrow">РЕЗУЛЬТАТ АНАЛИЗА</span>
          <h2>Черновик вывода</h2>
        </div>
        <span className="heading-icon">
          <FileText size={18} />
        </span>
      </div>
      <span className={`draft-status draft-${decision}`}>
        {labels[decision]}
      </span>
      <textarea
        value={text}
        onChange={(event) => onEdit(event.target.value)}
        rows={6}
      />
      <div className="draft-actions">
        <button
          className="button button-primary"
          onClick={() => onSave("accepted")}
          disabled={busy}
        >
          <Check size={16} /> Принять и сохранить
        </button>
        <button
          className="button button-outline"
          onClick={() => onSave("rejected")}
          disabled={busy}
        >
          <X size={16} /> Отклонить
        </button>
      </div>
      <ReportSources vacancies={vacancies} />
    </section>
  );
}
