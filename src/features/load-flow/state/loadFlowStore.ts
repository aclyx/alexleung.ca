import { layoutDiagram } from "../diagram";
import type {
  Branch,
  Bus,
  Generator,
  Load,
  LoadFlowCase,
  ShuntDevice,
} from "../model/types";

export interface BusNode extends Bus {
  x: number;
  y: number;
}

export interface LineEdge extends Branch {
  bHalf: number;
}

export interface LoadFlowEditorState {
  baseMVA: number;
  busesById: Record<string, BusNode>;
  /**
   * Stable insertion/display order for buses independent of object key order.
   */
  busOrder: string[];
  branchesById: Record<string, LineEdge>;
  /**
   * Stable insertion/display order for branches independent of object key order.
   */
  branchOrder: string[];
  generators: Generator[];
  loads: Load[];
  shunts: ShuntDevice[];
  selectedElementId: string | null;
  selectedElementType: "BUS" | "BRANCH" | null;
}

const DEFAULT_BUS_BASE_KV = 230;

export const createInitialLoadFlowEditorState = (): LoadFlowEditorState => ({
  baseMVA: 100,
  busesById: {},
  busOrder: [],
  branchesById: {},
  branchOrder: [],
  generators: [],
  loads: [],
  shunts: [],
  selectedElementId: null,
  selectedElementType: null,
});

export const addBus = (
  state: LoadFlowEditorState,
  options?: { x?: number; y?: number }
): LoadFlowEditorState => {
  const id = `bus-${state.busOrder.length + 1}`;
  const name = `Bus ${state.busOrder.length + 1}`;

  return {
    ...state,
    busesById: {
      ...state.busesById,
      [id]: {
        id,
        name,
        baseKV: DEFAULT_BUS_BASE_KV,
        type: state.busOrder.length === 0 ? "SLACK" : "PQ",
        x: options?.x ?? 120 + state.busOrder.length * 120,
        y: options?.y ?? 120,
      },
    },
    busOrder: [...state.busOrder, id],
    selectedElementId: id,
    selectedElementType: "BUS",
  };
};

export const updateBus = (
  state: LoadFlowEditorState,
  busId: string,
  update: Partial<BusNode>
): LoadFlowEditorState => {
  const bus = state.busesById[busId];
  if (!bus) {
    return state;
  }

  return {
    ...state,
    busesById: {
      ...state.busesById,
      [busId]: {
        ...bus,
        ...update,
      },
    },
  };
};

export const addBranch = (
  state: LoadFlowEditorState,
  fromBusId: string,
  toBusId: string
): LoadFlowEditorState => {
  if (!state.busesById[fromBusId] || !state.busesById[toBusId]) {
    return state;
  }

  const id = `line-${state.branchOrder.length + 1}`;

  return {
    ...state,
    branchesById: {
      ...state.branchesById,
      [id]: {
        id,
        fromBusId,
        toBusId,
        r: 0.01,
        x: 0.1,
        bHalf: 0,
        status: "IN_SERVICE",
      },
    },
    branchOrder: [...state.branchOrder, id],
    selectedElementId: id,
    selectedElementType: "BRANCH",
  };
};

export const updateBranch = (
  state: LoadFlowEditorState,
  branchId: string,
  update: Partial<LineEdge>
): LoadFlowEditorState => {
  const branch = state.branchesById[branchId];
  if (!branch) {
    return state;
  }

  return {
    ...state,
    branchesById: {
      ...state.branchesById,
      [branchId]: {
        ...branch,
        ...update,
      },
    },
  };
};

export const selectElement = (
  state: LoadFlowEditorState,
  elementType: "BUS" | "BRANCH" | null,
  elementId: string | null
): LoadFlowEditorState => ({
  ...state,
  selectedElementType: elementType,
  selectedElementId: elementId,
});

export const replaceEditorStateFromLoadFlowCase = (
  loadFlowCase: LoadFlowCase
): LoadFlowEditorState => {
  const busOrder = loadFlowCase.buses.map((bus) => bus.id);
  const branchOrder = loadFlowCase.branches.map((branch) => branch.id);

  const busesById = Object.fromEntries(
    loadFlowCase.buses.map((bus) => [bus.id, bus])
  );
  const branchesById = Object.fromEntries(
    loadFlowCase.branches.map((branch) => [
      branch.id,
      { ...branch, bHalf: branch.bHalf ?? 0 },
    ])
  );

  const selectedElementId = busOrder[0] ?? branchOrder[0] ?? null;
  const selectedElementType: "BUS" | "BRANCH" | null = busOrder[0]
    ? "BUS"
    : branchOrder[0]
      ? "BRANCH"
      : null;

  return layoutDiagram({
    baseMVA: loadFlowCase.baseMVA,
    busesById,
    busOrder,
    branchesById,
    branchOrder,
    generators: loadFlowCase.generators.map((generator) => ({ ...generator })),
    loads: loadFlowCase.loads.map((load) => ({ ...load })),
    shunts: loadFlowCase.shunts.map((shunt) => ({ ...shunt })),
    selectedElementId,
    selectedElementType,
  });
};
