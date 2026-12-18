import { useEffect } from "react";
import type { Dispatch, MutableRefObject, SetStateAction } from "react";
import { getAnalysis, getVacancies } from "../lib/api";
import { errorMessage } from "../lib/format";
import type { Analysis, DraftDecision, Notice, Vacancy } from "../types";

interface Props {
  setAnalysis: Dispatch<SetStateAction<Analysis | null>>;
  setVacancies: Dispatch<SetStateAction<Vacancy[]>>;
  setDraftText: Dispatch<SetStateAction<string>>;
  setDraftDecision: Dispatch<SetStateAction<DraftDecision>>;
  setNotice: Dispatch<SetStateAction<Notice | null>>;
  setLoading: Dispatch<SetStateAction<boolean>>;
  draftEdited: MutableRefObject<boolean>;
  dateFrom: string;
  dateTo: string;
}

export function useInitialMonitoring(props: Props) {
  const {
    setAnalysis,
    setVacancies,
    setDraftText,
    setDraftDecision,
    setNotice,
    setLoading,
    draftEdited,
    dateFrom,
    dateTo,
  } = props;
  useEffect(() => {
    let active = true;
    Promise.all([
      getAnalysis("Продавец-кассир", "Волгоград", dateFrom, dateTo),
      getVacancies("Продавец-кассир", "Волгоград", dateFrom, dateTo),
    ])
      .then(([analysis, vacancies]) => {
        if (!active) return;
        setAnalysis(analysis);
        setVacancies(vacancies);
        if (!draftEdited.current) {
          setDraftText(analysis.draft.text);
          setDraftDecision(analysis.draft.decision);
        }
      })
      .catch((error: unknown) => {
        if (active) {
          setNotice({ message: errorMessage(error), error: true });
        }
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [
    setAnalysis,
    setVacancies,
    setDraftText,
    setDraftDecision,
    setNotice,
    setLoading,
    draftEdited,
    dateFrom,
    dateTo,
  ]);
}
