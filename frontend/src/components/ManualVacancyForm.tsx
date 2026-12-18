import { Plus } from "lucide-react";
import type { FormEvent } from "react";
import type { ContractType, VacancyInput } from "../types";

interface Props {
  busy: boolean;
  onAdd: (vacancy: VacancyInput) => void;
}

export function ManualVacancyForm({ busy, onAdd }: Props) {
  const submit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const form = event.currentTarget;
    const data = new FormData(form);
    onAdd({
      source: "manual",
      company: String(data.get("company") || "Не указано"),
      position: String(data.get("position") || ""),
      city: String(data.get("city") || ""),
      salary_range: String(data.get("salary") || ""),
      publication_date: String(data.get("publication_date") || "") || null,
      contract_type: String(
        data.get("contract_type") || "unknown",
      ) as ContractType,
      schedule_graph: String(data.get("schedule") || ""),
      working_conditions: String(data.get("conditions") || ""),
      link: String(data.get("link") || ""),
    });
    form.reset();
  };
  return (
    <section className="panel manual-panel">
      <div className="section-heading">
        <div>
          <span className="eyebrow">ДОБАВИТЬ ИСТОЧНИК</span>
          <h2>Внести вакансию вручную</h2>
        </div>
        <span className="heading-icon">
          <Plus size={18} />
        </span>
      </div>
      <form className="manual-form" onSubmit={submit}>
        <label>
          Компания
          <input name="company" required placeholder="Например, Магнит" />
        </label>
        <label>
          Должность
          <input name="position" required defaultValue="Продавец-кассир" />
        </label>
        <label>
          Город
          <input name="city" required defaultValue="Волгоград" />
        </label>
        <label>
          Зарплата
          <input name="salary" placeholder="40 000–50 000 ₽ на руки" />
        </label>
        <label>
          Дата публикации
          <input name="publication_date" type="date" />
        </label>
        <label>
          Указана как
          <select name="contract_type" defaultValue="unknown">
            <option value="unknown">Неизвестно</option>
            <option value="net">На руки</option>
            <option value="gross">До вычета налога</option>
          </select>
        </label>
        <label>
          График
          <input name="schedule" placeholder="2/2, полный день" />
        </label>
        <label className="field-wide">
          Ссылка на объявление
          <input name="link" type="url" placeholder="https://" />
        </label>
        <label className="field-wide">
          Условия
          <textarea
            name="conditions"
            rows={2}
            placeholder="Питание, обучение, бонусы…"
          />
        </label>
        <button className="button button-primary" disabled={busy}>
          <Plus size={16} /> Добавить вакансию
        </button>
      </form>
    </section>
  );
}
