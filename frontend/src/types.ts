export type Source =
  | "hh.ru"
  | "avito.ru"
  | "trudvsem.ru"
  | "manual"
  | "synthetic";
export type ContractType = "gross" | "net" | "unknown";
export type ReviewStatus = "accepted" | "rejected" | "requires_review";
export type DraftDecision = "pending" | "accepted" | "rejected";

export interface Vacancy {
  id_vacancy: string;
  source: Source;
  company: string;
  position: string;
  city: string;
  salary_range: string;
  contract_type: ContractType;
  salary_net_monthly: number | null;
  salary_status: ReviewStatus;
  salary_note: string;
  review_status: ReviewStatus;
  review_note: string;
  schedule_graph: string;
  working_conditions: string;
  link: string;
  fixation_date?: string | null;
  publication_date: string | null;
}

export type VacancyInput = Omit<
  Vacancy,
  | "id_vacancy"
  | "salary_net_monthly"
  | "salary_status"
  | "salary_note"
  | "review_status"
  | "review_note"
> & { id_vacancy?: string };

export interface TargetComparison {
  company: string;
  found: number;
  included: number;
  market_count: number;
  average_salary_net_monthly: number | null;
  market_average_salary_net_monthly: number | null;
  difference_net_monthly: number | null;
  difference_percent: number | null;
  reference_link: string | null;
  reference_salary_net_monthly: number | null;
}

export interface Analysis {
  date_from: string | null;
  date_to: string | null;
  total: number;
  included: number;
  requires_review: number;
  average_salary_net_monthly: number | null;
  median_salary_net_monthly: number | null;
  conditions: Array<{ name: string; count: number }>;
  salary_distribution: Array<{
    id_vacancy: string;
    company: string;
    salary: number;
  }>;
  target_comparison: TargetComparison;
  draft: { text: string; decision: DraftDecision };
}

export interface SearchResult {
  date_from: string | null;
  date_to: string | null;
  found: number;
  market_found: number;
  target_found: number;
  imported: number;
  updated: number;
  method: string;
  warnings: string[];
}

export interface Notice {
  message: string;
  error?: boolean;
}
