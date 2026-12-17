import { useCallback, useState } from "react";
import { errorMessage } from "../lib/format";
import type { BusyAction, DashboardState, PerformAction } from "./actionTypes";

export function useActionRunner(state: DashboardState) {
  const { setNotice } = state;
  const [busy, setBusy] = useState<BusyAction>(null);
  const perform: PerformAction = useCallback(
    async (action, work) => {
      setBusy(action);
      try {
        await work();
      } catch (error) {
        setNotice({ message: errorMessage(error), error: true });
      } finally {
        setBusy(null);
      }
    },
    [setNotice],
  );
  return { busy, perform };
}
