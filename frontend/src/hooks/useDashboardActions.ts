import type { DashboardState } from "./actionTypes";
import { useActionRunner } from "./useActionRunner";
import { useMarketActions } from "./useMarketActions";
import { useVacancyActions } from "./useVacancyActions";

export function useDashboardActions(state: DashboardState) {
  const runner = useActionRunner(state);
  const market = useMarketActions(state, runner.perform);
  const vacancy = useVacancyActions(state, runner.perform);
  return { ...runner, ...market, ...vacancy };
}
