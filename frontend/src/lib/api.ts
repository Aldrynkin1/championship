import type {
  Analysis,
  DraftDecision,
  SearchResult,
  Vacancy,
  VacancyInput,
} from "../types";

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const headers = new Headers(init.headers);
  if (init.body && !(init.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }
  const response = await fetch(path, { ...init, headers });
  const payload: unknown = await response.json().catch(() => null);
  if (!response.ok) {
    const detail =
      payload && typeof payload === "object" && "detail" in payload
        ? payload.detail
        : `Ошибка сервера (${response.status})`;
    throw new Error(typeof detail === "string" ? detail : String(detail));
  }
  return payload as T;
}

function query(
  position: string,
  city: string,
  dateFrom?: string,
  dateTo?: string,
): string {
  const params = new URLSearchParams({ position, city });
  if (dateFrom) params.set("date_from", dateFrom);
  if (dateTo) params.set("date_to", dateTo);
  return params.toString();
}

export const getAnalysis = (
  position: string,
  city: string,
  dateFrom?: string,
  dateTo?: string,
) =>
  request<Analysis>(
    `/api/analysis?${query(position, city, dateFrom, dateTo)}`,
  );
export const getVacancies = (
  position: string,
  city: string,
  dateFrom?: string,
  dateTo?: string,
) =>
  request<Vacancy[]>(
    `/api/vacancies?${query(position, city, dateFrom, dateTo)}`,
  );
export const searchHH = (
  position: string,
  city: string,
  dateFrom?: string,
  dateTo?: string,
) =>
  request<SearchResult>("/api/hh/search", {
    method: "POST",
    body: JSON.stringify({
      position,
      city,
      ...(dateFrom ? { date_from: dateFrom } : {}),
      ...(dateTo ? { date_to: dateTo } : {}),
    }),
  });
export const searchTrudvsem = (
  position: string,
  city: string,
  dateFrom?: string,
  dateTo?: string,
) =>
  request<{
    found: number;
    imported: number;
    updated: number;
    date_from: string | null;
    date_to: string | null;
    method: string;
    warnings: string[];
  }>("/api/trudvsem/search", {
    method: "POST",
    body: JSON.stringify({
      position,
      city,
      ...(dateFrom ? { date_from: dateFrom } : {}),
      ...(dateTo ? { date_to: dateTo } : {}),
    }),
  });
export const importHHUrl = (url: string) =>
  request<{
    imported: number;
    updated: number;
    vacancy: Vacancy;
    method: string;
  }>("/api/hh/import-url", { method: "POST", body: JSON.stringify({ url }) });
export const loadDemo = () =>
  request<{ loaded: number }>("/api/demo/load", { method: "POST" });
export const importVacancies = (vacancies: VacancyInput[]) =>
  request<{ imported: number }>("/api/vacancies/import", {
    method: "POST",
    body: JSON.stringify({ vacancies }),
  });
export const importXlsx = (file: File) => {
  const body = new FormData();
  body.append("file", file);
  return request<{ imported: number }>("/api/vacancies/import-xlsx", {
    method: "POST",
    body,
  });
};
export const updateDecision = (id: string, status: "accepted" | "rejected") =>
  request<Vacancy>(`/api/vacancies/${encodeURIComponent(id)}/decision`, {
    method: "PATCH",
    body: JSON.stringify({ status }),
  });
export const updateDraft = (
  position: string,
  city: string,
  dateFrom: string | undefined,
  dateTo: string | undefined,
  text: string,
  decision: DraftDecision,
) =>
  request<{ decision: DraftDecision }>("/api/draft", {
    method: "PUT",
    body: JSON.stringify({
      position,
      city,
      ...(dateFrom ? { date_from: dateFrom } : {}),
      ...(dateTo ? { date_to: dateTo } : {}),
      text,
      decision,
    }),
  });
export const csvExportUrl = (
  position: string,
  city: string,
  dateFrom?: string,
  dateTo?: string,
) => `/api/export.csv?${query(position, city, dateFrom, dateTo)}`;
export const xlsxExportUrl = (
  position: string,
  city: string,
  dateFrom?: string,
  dateTo?: string,
) => `/api/export.xlsx?${query(position, city, dateFrom, dateTo)}`;
