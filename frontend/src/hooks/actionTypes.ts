import type { Dispatch, SetStateAction } from "react";
import type { DraftDecision, Notice, VacancyInput } from "../types";

export type BusyAction =
  | "hh"
  | "trudvsem"
  | "link"
  | "demo"
  | "csv"
  | "excel"
  | "manual"
  | "decision"
  | "draft"
  | null;

export interface DashboardState {
  position: string;
  city: string;
  dateFrom: string;
  dateTo: string;
  draftText: string;
  refresh: (
    position: string,
    city: string,
    resetDraft?: boolean,
  ) => Promise<boolean>;
  setNotice: Dispatch<SetStateAction<Notice | null>>;
  setDraftDecision: Dispatch<SetStateAction<DraftDecision>>;
}

export type PerformAction = (
  action: Exclude<BusyAction, null>,
  work: () => Promise<void>,
) => Promise<void>;

export type AddVacancy = (vacancy: VacancyInput) => void;
