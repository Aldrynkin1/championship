import {
  importHHUrl,
  importVacancies,
  importXlsx,
  loadDemo,
  searchHH,
  searchTrudvsem,
} from "../lib/api";
import { parseVacancies } from "../lib/csv";
import { errorMessage } from "../lib/format";
import type { DashboardState, PerformAction } from "./actionTypes";

export function useMarketActions(
  state: DashboardState,
  perform: PerformAction,
) {
  const searchMarket = () =>
    perform("hh", async () => {
      const [hhResult, trudvsemResult] = await Promise.allSettled([
        searchHH(state.position, state.city, state.dateFrom, state.dateTo),
        searchTrudvsem(
          state.position,
          state.city,
          state.dateFrom,
          state.dateTo,
        ),
      ]);
      if (
        hhResult.status === "rejected" &&
        trudvsemResult.status === "rejected"
      ) {
        throw new Error(
          `HH: ${errorMessage(hhResult.reason)} · Работа в России: ${errorMessage(trudvsemResult.reason)}`,
        );
      }
      if (!(await state.refresh(state.position, state.city, true))) return;

      const messages: string[] = [];
      let hasError = false;
      if (hhResult.status === "fulfilled") {
        const result = hhResult.value;
        const details = result.warnings.slice(0, 2).join(" · ");
        const warnings = result.warnings.length
          ? ` Предупреждения: ${result.warnings.length}. ${details}${result.warnings.length > 2 ? " …" : ""}`
          : "";
        messages.push(
          `HH: рынок ${result.market_found}, целевая компания ${result.target_found}, всего ${result.found}. Добавлено ${result.imported}, обновлено ${result.updated}. ${result.method}${warnings}`,
        );
      } else {
        hasError = true;
        messages.push(`HH: ${errorMessage(hhResult.reason)}`);
      }
      if (trudvsemResult.status === "fulfilled") {
        const result = trudvsemResult.value;
        const details = result.warnings.slice(0, 2).join(" · ");
        const warnings = result.warnings.length
          ? ` Предупреждения: ${result.warnings.length}. ${details}${result.warnings.length > 2 ? " …" : ""}`
          : "";
        messages.push(
          `Работа в России: найдено ${result.found}. Добавлено ${result.imported}, обновлено ${result.updated}. ${result.method}${warnings}`,
        );
      } else {
        hasError = true;
        messages.push(
          `Работа в России: ${errorMessage(trudvsemResult.reason)}`,
        );
      }
      state.setNotice({
        message: messages.join(" · "),
        error: hasError,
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
