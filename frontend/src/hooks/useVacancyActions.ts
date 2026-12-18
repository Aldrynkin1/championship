import { importVacancies, updateDecision, updateDraft } from "../lib/api";
import type { DraftDecision, VacancyInput } from "../types";
import type { DashboardState, PerformAction } from "./actionTypes";

export function useVacancyActions(
  state: DashboardState,
  perform: PerformAction,
) {
  const addVacancy = (vacancy: VacancyInput) =>
    perform("manual", async () => {
      await importVacancies([
        { ...vacancy, id_vacancy: `local-${crypto.randomUUID()}` },
      ]);
      if (!(await state.refresh(state.position, state.city, true))) return;
      state.setNotice({
        message: "Вакансия добавлена. Проверьте ссылку и статус зарплаты.",
      });
    });

  const decide = (id: string, decision: "accepted" | "rejected") =>
    perform("decision", async () => {
      await updateDecision(id, decision);
      await state.refresh(state.position, state.city);
    });

  const saveDraft = (decision: DraftDecision) =>
    perform("draft", async () => {
      const result = await updateDraft(
        state.position,
        state.city,
        state.dateFrom,
        state.dateTo,
        state.draftText,
        decision,
      );
      state.setDraftDecision(result.decision);
      state.setNotice({
        message:
          decision === "accepted"
            ? "Черновик принят и сохранён."
            : "Черновик отклонён и сохранён.",
      });
    });

  return { addVacancy, decide, saveDraft };
}
