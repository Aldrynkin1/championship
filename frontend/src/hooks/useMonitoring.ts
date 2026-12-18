import { useCallback, useRef, useState } from "react";
import { getAnalysis, getVacancies } from "../lib/api";
import { errorMessage } from "../lib/format";
import type { Analysis, DraftDecision, Notice, Vacancy } from "../types";
import { useInitialMonitoring } from "./useInitialMonitoring";

const DEFAULT_POSITION = "Продавец-кассир";
const DEFAULT_CITY = "Волгоград";

function dateInputValue(value: Date): string {
  const year = value.getFullYear();
  const month = String(value.getMonth() + 1).padStart(2, "0");
  const day = String(value.getDate()).padStart(2, "0");
  return `${year}-${month}-${day}`;
}

function defaultDateRange() {
  const dateTo = new Date();
  const dateFrom = new Date(dateTo);
  dateFrom.setDate(dateFrom.getDate() - 29);
  return {
    dateFrom: dateInputValue(dateFrom),
    dateTo: dateInputValue(dateTo),
  };
}

export function useMonitoring() {
  const [defaultDates] = useState(defaultDateRange);
  const [position, setPosition] = useState(DEFAULT_POSITION);
  const [city, setCity] = useState(DEFAULT_CITY);
  const [dateFrom, setDateFrom] = useState(defaultDates.dateFrom);
  const [dateTo, setDateTo] = useState(defaultDates.dateTo);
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
        getAnalysis(nextPosition, nextCity, dateFrom, dateTo),
        getVacancies(nextPosition, nextCity, dateFrom, dateTo),
      ]);
      setAnalysis(nextAnalysis);
      setVacancies(nextVacancies);
      if (resetDraft || !draftEdited.current) {
        draftEdited.current = false;
        setDraftText(nextAnalysis.draft.text);
        setDraftDecision(nextAnalysis.draft.decision);
      }
    },
    [dateFrom, dateTo],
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
    dateFrom: defaultDates.dateFrom,
    dateTo: defaultDates.dateTo,
  });

  return {
    position,
    setPosition,
    city,
    setCity,
    dateFrom,
    setDateFrom,
    dateTo,
    setDateTo,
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
