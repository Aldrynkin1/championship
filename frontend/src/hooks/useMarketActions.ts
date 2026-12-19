import {
  importHHUrl,
  importVacancies,
  importXlsx,
  loadDemo,
  searchHH,
  searchTrudvsem,
} from "../lib/api";
import { parseVacancies } from "../lib/csv";
import type { DashboardState, PerformAction } from "./actionTypes";

export function useMarketActions(
  state: DashboardState,
  perform: PerformAction,
) {
  const searchMarket = () =>
    perform("hh", async () => {
      const result = await searchHH(
        state.position,
        state.city,
        state.dateFrom,
        state.dateTo,
      );
      if (!(await state.refresh(state.position, state.city, true))) return;
      const details = result.warnings.slice(0, 2).join(" · ");
      const warnings = result.warnings.length
        ? ` Не прочитано: ${result.warnings.length}. ${details}${result.warnings.length > 2 ? " …" : ""}`
        : "";
      state.setNotice({
        message: `HH: рынок ${result.market_found}, целевая компания ${result.target_found}, всего ${result.found}. Добавлено ${result.imported}, обновлено ${result.updated}. ${result.method}${warnings}`,
      });
    });

  const searchTrudvsemMarket = () =>
    perform("trudvsem", async () => {
      const result = await searchTrudvsem(
        state.position,
        state.city,
        state.dateFrom,
        state.dateTo,
      );
      if (!(await state.refresh(state.position, state.city, true))) return;
      const details = result.warnings.slice(0, 2).join(" · ");
      const warnings = result.warnings.length
        ? ` Предупреждения: ${result.warnings.length}. ${details}${result.warnings.length > 2 ? " …" : ""}`
        : "";
      state.setNotice({
        message: `Работа в России: найдено ${result.found}. Добавлено ${result.imported}, обновлено ${result.updated}. ${result.method}${warnings}`,
      });
    });

  const importLink = (url: string) =>
    perform("link", async () => {
      const result = await importHHUrl(url.trim());
      if (!(await state.refresh(state.position, state.city, true))) return;
      const action = result.updated
        ? "Обновлена"
        : result.imported
          ? "Добавлена"
          : "Уже есть";
      state.setNotice({
        message: `${action} вакансия HH · ${result.vacancy.position}. ${result.method}`,
      });
    });

  const loadSample = () =>
    perform("demo", async () => {
      const result = await loadDemo();
      if (!(await state.refresh(state.position, state.city, true))) return;
      state.setNotice({
        message: `Добавлено учебных синтетических записей: ${result.loaded}.`,
      });
    });

  const importCsv = (file: File) =>
    perform("csv", async () => {
      const records = parseVacancies(await file.text());
      const result = await importVacancies(records);
      if (!(await state.refresh(state.position, state.city, true))) return;
      state.setNotice({
        message: `Импортировано вакансий: ${result.imported}.`,
      });
    });

  const importExcel = (file: File) =>
    perform("excel", async () => {
      const result = await importXlsx(file);
      if (!(await state.refresh(state.position, state.city, true))) return;
      state.setNotice({
        message: `Импортировано вакансий из Excel: ${result.imported}.`,
      });
    });

  const invalidFile = () =>
    state.setNotice({
      message: "Поддерживаются только файлы .xlsx и .csv.",
      error: true,
    });

  return {
    searchMarket,
    searchTrudvsemMarket,
    importLink,
    loadSample,
    importCsv,
    importExcel,
    invalidFile,
  };
}
