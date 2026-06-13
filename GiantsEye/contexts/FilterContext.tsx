"use client";

import {
  createContext,
  useContext,
  useReducer,
  useEffect,
  useRef,
  useState,
  type Dispatch,
  type ReactNode,
} from "react";
import { previewPortfolio } from "@/lib/api";
import { buildPreviewRequest, defaultIncludeSet } from "@/lib/filter-request";
import type {
  ColumnMetadata,
  FilterPreset,
  ParameterFilter,
  ParseWorkbookResponse,
  PortfolioFilterState,
} from "@/lib/types";

// ---------------------------------------------------------------------------
// Initial state
// ---------------------------------------------------------------------------

const initialState: PortfolioFilterState = {
  uploadedFile: null,
  workbookId: null,
  fileMetadata: null,
  validationErrors: [],

  groupBy: null,
  groupMode: null,
  displayMode: "raw",

  budget: 2000,
  moq: 10,
  purchaseDiscount: 0.3,
  maxConcentrationPct: 40,

  allowCategories: new Set(),
  allowBrands: new Set(),
  excludeCategories: new Set(),
  excludeBrands: new Set(),
  excludeAsins: new Set(),
  excludeVariationFamilies: new Set(),
  excludeApprovalStatuses: new Set(),

  brandParameters: [],
  asinParameters: [],

  activePreset: null,
  savedPresets: [],

  isLoading: false,
  lastUpdated: 0,
};

// ---------------------------------------------------------------------------
// Actions
// ---------------------------------------------------------------------------

type SetField =
  | "allowCategories"
  | "allowBrands"
  | "excludeCategories"
  | "excludeBrands"
  | "excludeAsins"
  | "excludeVariationFamilies"
  | "excludeApprovalStatuses";

type FilterAction =
  | { type: "SET_LOADING"; payload: boolean }
  | { type: "SET_FILE"; payload: { file: File; meta: ParseWorkbookResponse } }
  | { type: "CLEAR_FILE" }
  | { type: "RESTORE_SESSION"; payload: SessionState }
  | { type: "SET_GROUP_BY"; payload: "root" | "sub" }
  | { type: "SET_GROUP_MODE"; payload: "brand" | "asin" }
  | { type: "SET_DISPLAY_MODE"; payload: "percentage" | "raw" }
  | { type: "SET_BUDGET"; payload: number }
  | { type: "SET_MOQ"; payload: number }
  | { type: "SET_PURCHASE_DISCOUNT"; payload: number }
  | { type: "SET_MAX_CONCENTRATION"; payload: number }
  | { type: "TOGGLE_SET_ITEM"; payload: { field: SetField; value: string } }
  | { type: "SET_SET_VALUES"; payload: { field: SetField; values: Set<string> } }
  | { type: "SET_PARAM_RANGE"; payload: { key: string; min: number; max: number } }
  | { type: "RESET_FILTERS" }
  | { type: "SET_VALIDATION_ERRORS"; payload: string[] }
  | { type: "SAVE_PRESET"; payload: FilterPreset }
  | { type: "LOAD_PRESET"; payload: FilterPreset }
  | { type: "DELETE_PRESET"; payload: string }
  | { type: "CLEAR_PRESET" }
  | { type: "HYDRATE_PRESETS"; payload: FilterPreset[] };

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------

function buildParameterFilters(columns: ColumnMetadata[]): ParameterFilter[] {
  return columns
    .filter((c) => c.min !== null && c.max !== null && c.field_type === "numeric")
    .map((c) => ({
      key: c.field_id,
      label: c.label,
      min: c.min!,
      max: c.max!,
      defaultMin: c.min!,
      defaultMax: c.max!,
      dataType: "number" as const,
    }));
}

function stateToPreset(
  state: PortfolioFilterState,
  name: string,
  id?: string
): FilterPreset {
  const now = Date.now();
  return {
    id: id || crypto.randomUUID(),
    name,
    createdAt: now,
    updatedAt: now,
    groupBy: state.groupBy,
    groupMode: state.groupMode,
    displayMode: state.displayMode,
    budget: state.budget,
    moq: state.moq,
    purchaseDiscount: state.purchaseDiscount,
    maxConcentrationPct: state.maxConcentrationPct,
    excludeCategories: Array.from(state.excludeCategories),
    excludeBrands: Array.from(state.excludeBrands),
    excludeAsins: Array.from(state.excludeAsins),
    excludeVariationFamilies: Array.from(state.excludeVariationFamilies),
    excludeApprovalStatuses: Array.from(state.excludeApprovalStatuses),
    allowCategories: Array.from(state.allowCategories),
    allowBrands: Array.from(state.allowBrands),
    asinParameters: state.asinParameters.map((p) => ({ ...p })),
  };
}

function applyPresetToState(
  state: PortfolioFilterState,
  preset: FilterPreset
): PortfolioFilterState {
  return {
    ...state,
    groupBy: preset.groupBy,
    groupMode: preset.groupMode,
    displayMode: preset.displayMode,
    budget: preset.budget,
    moq: preset.moq,
    purchaseDiscount: preset.purchaseDiscount,
    maxConcentrationPct: preset.maxConcentrationPct,
    excludeCategories: new Set(preset.excludeCategories),
    excludeBrands: new Set(preset.excludeBrands),
    excludeAsins: new Set(preset.excludeAsins),
    excludeVariationFamilies: new Set(preset.excludeVariationFamilies),
    excludeApprovalStatuses: new Set(preset.excludeApprovalStatuses),
    allowCategories: new Set(preset.allowCategories),
    allowBrands: new Set(preset.allowBrands),
    asinParameters: preset.asinParameters.map((p) => ({ ...p })),
    activePreset: preset,
    lastUpdated: Date.now(),
  };
}

// ---------------------------------------------------------------------------
// Persistence
// ---------------------------------------------------------------------------

const PRESETS_KEY = "giantseye_filter_presets";
const SESSION_KEY = "giantseye_session_state";

function loadPresetsFromStorage(): FilterPreset[] {
  if (typeof window === "undefined") return [];
  try {
    const raw = localStorage.getItem(PRESETS_KEY);
    return raw ? JSON.parse(raw) : [];
  } catch {
    return [];
  }
}

function savePresetsToStorage(presets: FilterPreset[]) {
  if (typeof window === "undefined") return;
  try {
    localStorage.setItem(PRESETS_KEY, JSON.stringify(presets));
  } catch {
    // storage full or unavailable
  }
}

// Session state persistence (survives page refresh, cleared on tab close)
interface SessionState {
  workbookId: string;
  fileMetadata: ParseWorkbookResponse;
}

function saveSessionToStorage(state: PortfolioFilterState) {
  if (typeof window === "undefined") return;
  if (!state.workbookId || !state.fileMetadata) {
    sessionStorage.removeItem(SESSION_KEY);
    return;
  }
  try {
    const sessionData: SessionState = {
      workbookId: state.workbookId,
      fileMetadata: state.fileMetadata,
    };
    sessionStorage.setItem(SESSION_KEY, JSON.stringify(sessionData));
  } catch {
    // storage full or unavailable
  }
}

function loadSessionFromStorage(): SessionState | null {
  if (typeof window === "undefined") return null;
  try {
    const raw = sessionStorage.getItem(SESSION_KEY);
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}

// ---------------------------------------------------------------------------
// Reducer
// ---------------------------------------------------------------------------

function filterReducer(
  state: PortfolioFilterState,
  action: FilterAction
): PortfolioFilterState {
  switch (action.type) {
    case "SET_LOADING":
      return { ...state, isLoading: action.payload };

    case "SET_FILE": {
      const meta = action.payload.meta;
      const asinParams = buildParameterFilters(meta.numeric_columns);
      const opts = meta.option_fields ?? {};
      const newState: PortfolioFilterState = {
        ...initialState,
        uploadedFile: action.payload.file,
        workbookId: meta.workbook_id,
        fileMetadata: meta,
        asinParameters: asinParams,
        allowCategories: new Set<string>(),  // empty = all allowed
        allowBrands: new Set<string>(),      // empty = all allowed
        displayMode: state.displayMode,
        savedPresets: state.savedPresets,
        lastUpdated: Date.now(),
      };
      // Save to session storage
      saveSessionToStorage(newState);
      return newState;
    }

    case "RESTORE_SESSION": {
      const session = action.payload;
      const asinParams = buildParameterFilters(session.fileMetadata.numeric_columns);
      return {
        ...state,
        workbookId: session.workbookId,
        fileMetadata: session.fileMetadata,
        asinParameters: asinParams,
        lastUpdated: Date.now(),
      };
    }

    case "CLEAR_FILE": {
      const newState = {
        ...initialState,
        displayMode: state.displayMode,
        savedPresets: state.savedPresets,
      };
      // Clear session storage
      saveSessionToStorage(newState);
      return newState;
    }

    case "SET_GROUP_BY":
      return { ...state, groupBy: action.payload, lastUpdated: Date.now() };

    case "SET_GROUP_MODE":
      return { ...state, groupMode: action.payload, lastUpdated: Date.now() };

    case "SET_DISPLAY_MODE":
      return { ...state, displayMode: action.payload, lastUpdated: Date.now() };

    case "SET_BUDGET":
      return { ...state, budget: action.payload, lastUpdated: Date.now() };

    case "SET_MOQ":
      return { ...state, moq: action.payload, lastUpdated: Date.now() };

    case "SET_PURCHASE_DISCOUNT":
      return { ...state, purchaseDiscount: action.payload, lastUpdated: Date.now() };

    case "SET_MAX_CONCENTRATION":
      return { ...state, maxConcentrationPct: action.payload, lastUpdated: Date.now() };

    case "TOGGLE_SET_ITEM": {
      const set = new Set(state[action.payload.field]);
      if (set.has(action.payload.value)) {
        set.delete(action.payload.value);
      } else {
        set.add(action.payload.value);
      }
      return { ...state, [action.payload.field]: set, lastUpdated: Date.now() };
    }

    case "SET_SET_VALUES":
      return {
        ...state,
        [action.payload.field]: action.payload.values,
        lastUpdated: Date.now(),
      };

    case "SET_PARAM_RANGE": {
      const updated = state.asinParameters.map((p) =>
        p.key === action.payload.key
          ? { ...p, min: action.payload.min, max: action.payload.max }
          : p
      );
      return { ...state, asinParameters: updated, lastUpdated: Date.now() };
    }

    case "RESET_FILTERS": {
      // If a preset is active, reset to preset values
      if (state.activePreset) {
        return applyPresetToState(state, state.activePreset);
      }
      // Otherwise clear all
      if (!state.fileMetadata) return state;
      const opts = state.fileMetadata.option_fields ?? {};
      return {
        ...state,
        groupBy: null,
        groupMode: null,
        budget: 2000,
        moq: 10,
        purchaseDiscount: 0.3,
        maxConcentrationPct: 40,
        allowCategories: new Set(),
        allowBrands: new Set(),
        excludeCategories: new Set(),
        excludeBrands: new Set(),
        excludeAsins: new Set(),
        excludeVariationFamilies: new Set(),
        excludeApprovalStatuses: new Set(),
        asinParameters: buildParameterFilters(state.fileMetadata.numeric_columns),
        activePreset: null,
        lastUpdated: Date.now(),
      };
    }

    case "SET_VALIDATION_ERRORS":
      return { ...state, validationErrors: action.payload };

    case "SAVE_PRESET": {
      const existing = state.savedPresets.filter((p) => p.id !== action.payload.id);
      const updated = [...existing, action.payload];
      savePresetsToStorage(updated);
      return {
        ...state,
        savedPresets: updated,
        activePreset: action.payload,
        lastUpdated: Date.now(),
      };
    }

    case "LOAD_PRESET":
      return applyPresetToState(state, action.payload);

    case "DELETE_PRESET": {
      const filtered = state.savedPresets.filter((p) => p.id !== action.payload);
      savePresetsToStorage(filtered);
      return {
        ...state,
        savedPresets: filtered,
        activePreset:
          state.activePreset?.id === action.payload ? null : state.activePreset,
        lastUpdated: Date.now(),
      };
    }

    case "CLEAR_PRESET":
      return { ...state, activePreset: null, lastUpdated: Date.now() };

    case "HYDRATE_PRESETS":
      return { ...state, savedPresets: action.payload };

    default:
      return state;
  }
}

// ---------------------------------------------------------------------------
// Context
// ---------------------------------------------------------------------------

interface FilterContextValue {
  state: PortfolioFilterState;
  dispatch: Dispatch<FilterAction>;
  /** Create a preset from the current state */
  createPreset: (name: string) => FilterPreset;
  /** Live counts from pcmEngine preview API */
  matchCounts: { brands: number; asins: number };
  matchCountsLoading: boolean;
}

const FilterContext = createContext<FilterContextValue | null>(null);

export function FilterProvider({ children }: { children: ReactNode }) {
  const [state, dispatch] = useReducer(filterReducer, initialState);
  const [previewCounts, setPreviewCounts] = useState<{
    brands: number;
    asins: number;
  } | null>(null);
  const [matchCountsLoading, setMatchCountsLoading] = useState(false);
  const previewRequestId = useRef(0);

  const matchCounts = previewCounts ?? {
    brands: state.fileMetadata?.total_brands ?? 0,
    asins: state.fileMetadata?.total_products ?? 0,
  };

  // Hydrate presets from localStorage on mount
  useEffect(() => {
    const saved = loadPresetsFromStorage();
    if (saved.length > 0) {
      dispatch({ type: "HYDRATE_PRESETS", payload: saved });
    }
  }, []);

  // Restore session state from sessionStorage on mount (survives page refresh)
  useEffect(() => {
    const session = loadSessionFromStorage();
    if (session) {
      dispatch({ type: "RESTORE_SESSION", payload: session });
    }
  }, []);

  // Live filter counts via pcmEngine preview API
  useEffect(() => {
    if (!state.workbookId || !state.fileMetadata) return;
    // Don't call preview API until grouping is configured
    if (state.groupBy === null || state.groupMode === null) return;

    const requestId = ++previewRequestId.current;
    const fallback = {
      brands: state.fileMetadata.total_brands,
      asins: state.fileMetadata.total_products,
    };

    const timer = setTimeout(async () => {
      const req = buildPreviewRequest(state);
      if (!req) return;

      setMatchCountsLoading(true);
      try {
        const resp = await previewPortfolio(req);
        if (previewRequestId.current !== requestId) return;
        setPreviewCounts({
          brands: resp.filter_summary.eligible_brands,
          asins: resp.filter_summary.eligible_products,
        });
      } catch {
        if (previewRequestId.current !== requestId) return;
        setPreviewCounts(fallback);
      } finally {
        if (previewRequestId.current === requestId) {
          setMatchCountsLoading(false);
        }
      }
    }, 350);

    return () => clearTimeout(timer);
  }, [state.workbookId, state.lastUpdated, state.fileMetadata, state.groupBy, state.groupMode]);

  const createPreset = (name: string) => {
    return stateToPreset(state, name);
  };

  return (
    <FilterContext.Provider
      value={{ state, dispatch, createPreset, matchCounts, matchCountsLoading }}
    >
      {children}
    </FilterContext.Provider>
  );
}

export function useFilter() {
  const ctx = useContext(FilterContext);
  if (!ctx) {
    throw new Error("useFilter must be used within a FilterProvider");
  }
  return ctx;
}

export type { FilterAction, SetField };
