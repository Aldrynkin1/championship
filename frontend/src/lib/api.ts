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

function query(position: string, city: string): string {
  return new URLSearchParams({ position, city }).toString();
}

export const getAnalysis = (position: string, city: string) =>
  request<Analysis>(`/api/analysis?${query(position, city)}`);
export const getVacancies = (position: string, city: string) =>
  request<Vacancy[]>(`/api/vacancies?${query(position, city)}`);
export const searchHH = (position: string, city: string) =>
  request<SearchResult>("/api/hh/search", {
    method: "POST",
    body: JSON.stringify({ position, city, limit: 15 }),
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
  text: string,
  decision: DraftDecision,
) =>
  request<{ decision: DraftDecision }>("/api/draft", {
    method: "PUT",
    body: JSON.stringify({ position, city, text, decision }),
  });
export const csvExportUrl = (position: string, city: string) =>
  `/api/export.csv?${query(position, city)}`;
export const xlsxExportUrl = (position: string, city: string) =>
  `/api/export.xlsx?${query(position, city)}`;
