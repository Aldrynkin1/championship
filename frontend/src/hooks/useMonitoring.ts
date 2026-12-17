import { useCallback, useRef, useState } from "react";
import { getAnalysis, getVacancies } from "../lib/api";
import { errorMessage } from "../lib/format";
import type { Analysis, DraftDecision, Notice, Vacancy } from "../types";
import { useInitialMonitoring } from "./useInitialMonitoring";

const DEFAULT_POSITION = "Продавец-кассир";
const DEFAULT_CITY = "Волгоград";

export function useMonitoring() {
  const [position, setPosition] = useState(DEFAULT_POSITION);
  const [city, setCity] = useState(DEFAULT_CITY);
  const [analysis, setAnalysis] = useState<Analysis | null>(null);
  const [vacancies, setVacancies] = useState<Vacancy[]>([]);
  const [draftText, setDraftText] = useState("");
  const [draftDecision, setDraftDecision] = useState<DraftDecision>("pending");
  const [notice, setNotice] = useState<Notice | null>(null);
  const [loading, setLoading] = useState(true);
  const draftEdited = useRef(false);

  const fetchData = useCallback(
    async (nextPosition: string, nextCity: string, resetDraft: boolean) => {
      const [nextAnalysis, nextVacancies] = await Promise.all([
        getAnalysis(nextPosition, nextCity),
        getVacancies(nextPosition, nextCity),
      ]);
      setAnalysis(nextAnalysis);
      setVacancies(nextVacancies);
      if (resetDraft || !draftEdited.current) {
        draftEdited.current = false;
        setDraftText(nextAnalysis.draft.text);
        setDraftDecision(nextAnalysis.draft.decision);
      }
    },
    [],
  );

  const refresh = useCallback(
    async (
      nextPosition: string,
      nextCity: string,
      resetDraft = false,
    ): Promise<boolean> => {
      if (!nextPosition.trim() || !nextCity.trim()) {
        setNotice({ message: "Укажите должность и город.", error: true });
        return false;
      }
      setLoading(true);
      try {
        await fetchData(nextPosition, nextCity, resetDraft);
        return true;
      } catch (error) {
        setNotice({ message: errorMessage(error), error: true });
        return false;
      } finally {
        setLoading(false);
      }
    },
    [fetchData],
  );

  const editDraft = (value: string) => {
    draftEdited.current = true;
    setDraftText(value);
  };

  useInitialMonitoring({
    setAnalysis,
    setVacancies,
    setDraftText,
    setDraftDecision,
    setNotice,
    setLoading,
    draftEdited,
  });

  return {
    position,
    setPosition,
    city,
    setCity,
    analysis,
    vacancies,
    draftText,
    draftDecision,
    setDraftDecision,
    editDraft,
    notice,
    setNotice,
    loading,
    refresh,
  };
}
