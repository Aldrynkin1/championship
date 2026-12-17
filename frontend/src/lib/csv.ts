import type { ContractType, Source, VacancyInput } from "../types";
import { parseRows } from "./csvRows";

const aliases: Record<string, keyof VacancyInput> = {
  id: "id_vacancy",
  "id вакансии": "id_vacancy",
  source: "source",
  источник: "source",
  company: "company",
  компания: "company",
  position: "position",
  должность: "position",
  city: "city",
  город: "city",
  salary_range: "salary_range",
  "исходная зарплата": "salary_range",
  "тип суммы": "contract_type",
  contract_type: "contract_type",
  график: "schedule_graph",
  schedule_graph: "schedule_graph",
  условия: "working_conditions",
  working_conditions: "working_conditions",
  ссылка: "link",
  link: "link",
  fixation_date: "fixation_date",
  publication_date: "publication_date",
};

function sourceValue(value: string): Source {
  const source = value.toLocaleLowerCase("ru-RU");
  if (source === "hh.ru") return "hh.ru";
  if (source === "avito" || source === "avito.ru") return "avito.ru";
  if (source.includes("синтет")) return "synthetic";
  return "manual";
}

function contractValue(value: string): ContractType {
  return value === "gross" || value === "net" ? value : "unknown";
}

export function parseVacancies(text: string): VacancyInput[] {
  const rows = parseRows(text);
  if (rows.length < 2)
    throw new Error("CSV-файл пуст или содержит только заголовки.");
  const keys = rows[0].map(
    (header) =>
      aliases[
        header
          .replace(/^\uFEFF/, "")
          .trim()
          .toLowerCase()
      ],
  );
  return rows.slice(1).map((cells, index) => {
    const item: Partial<Record<keyof VacancyInput, string>> = {};
    keys.forEach((key, column) => {
      if (key) item[key] = cells[column] || "";
    });
    const position = item.position?.trim() || "";
    const city = item.city?.trim() || "";
    if (!position || !city)
      throw new Error(`В строке ${index + 2} нет должности или города.`);
    return {
      id_vacancy: item.id_vacancy || `import-${Date.now()}-${index}`,
      source: sourceValue(item.source || ""),
      company: item.company || "Не указано",
      position,
      city,
      salary_range: item.salary_range || "",
      contract_type: contractValue(item.contract_type || ""),
      schedule_graph: item.schedule_graph || "",
      working_conditions: item.working_conditions || "",
      link: item.link || "",
      fixation_date: item.fixation_date || undefined,
      publication_date: item.publication_date || null,
    };
  });
}
