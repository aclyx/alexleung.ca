import { LoadFlowCase } from "@/features/load-flow/model/types";
import { validateLoadFlowCase } from "@/features/load-flow/model/validation";

import { solveWithNewtonRaphson } from "./newtonRaphsonSolver";
import { DEFAULT_SOLVE_OPTIONS, LoadFlowResult, SolveOptions } from "./types";

export const runLoadFlow = (
  loadFlowCase: LoadFlowCase,
  options?: Partial<SolveOptions>
): LoadFlowResult => {
  const resolvedOptions: SolveOptions = {
    ...DEFAULT_SOLVE_OPTIONS,
    ...options,
  };

  const { algorithm, initialization, enforceReactiveLimits } = resolvedOptions;
  const { errors } = validateLoadFlowCase(loadFlowCase);
  if (errors.length === 0 && !enforceReactiveLimits) {
    return solveWithNewtonRaphson(loadFlowCase, resolvedOptions);
  }

  return {
    diagnostics: {
      converged: false,
      algorithm,
      initialization,
      message: errors.length
        ? errors.join(" ")
        : "Reactive generator limit enforcement is not implemented for this solver yet.",
      iterationsCompleted: 0,
      maxMismatchPu: null,
      iterationMaxMismatchPu: [],
    },
  };
};
