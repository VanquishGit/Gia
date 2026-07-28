"use client";

import { useMemo } from "react";
import { useFilter, type FilterTier } from "@/contexts/FilterContext";
import { getFilterDefinition } from "@/lib/filter-metadata";
import type { SerializedParameterFilter } from "@/lib/types";
import { RotateCcw } from "lucide-react";
import {
  Tooltip,
  TooltipContent,
  TooltipProvider,
  TooltipTrigger,
} from "@/components/ui/tooltip";

import { GradientSlider } from "./gradient-slider";
import { RangeSliderInput } from "./range-slider-input";
import { CurrencySliderInput } from "./currency-slider-input";
import { PctSliderInput } from "./pct-slider-input";
import { RangeInput } from "./range-input";
import { CurrencyInput } from "./currency-input";
import { TriToggle } from "./tri-toggle";
import { AllowBlockList } from "./allow-block-list";
import { EnumSelect } from "./enum-select";
import { SearchInput } from "./search-input";

interface FilterFieldRowProps {
  tier: FilterTier;
  fieldId: string;
}

/**
 * Wrapper row for a single filter field.
 * Dispatches to the correct input control based on FilterFieldDefinition.uiControl.
 * Includes tooltip label and per-field reset button.
 */
export function FilterFieldRow({ tier, fieldId }: FilterFieldRowProps) {
  const { state, dispatch } = useFilter();
  
  // Get static items from option_fields (V1 backward compat)
  const staticItems = useMemo(() => {
    const opts = state.fileMetadata?.option_fields ?? {};
    return opts[fieldId] || undefined;
  }, [state.fileMetadata, fieldId]);

  const def = getFilterDefinition(fieldId);

  // ASIN-presentation-only fields should be hidden in brand presentation mode
  if (
    state.groupMode === "brand" &&
    (fieldId === "heavy_item" || fieldId === "approval_status")
  ) {
    return null;
  }

  // Get the current filter state for this field
  const tierFilters =
    tier === "asin" ? state.asinFilters : tier === "brand" ? state.brandFilters : state.categoryFilters;
  const filter = tierFilters.find((f) => f.field_id === fieldId);

  if (!def || !filter) return null;

  const setFilter = (updates: Partial<SerializedParameterFilter>) => {
    dispatch({
      type: "SET_V2_FILTER_VALUE",
      payload: { tier, field_id: fieldId, updates },
    });
  };

  const isModified =
    filter.min !== null ||
    filter.max !== null ||
    filter.value !== null ||
    (filter.allowed !== null && filter.allowed.length > 0) ||
    (filter.excluded !== null && filter.excluded.length > 0);

  const resetField = () => {
    setFilter({
      min: null,
      max: null,
      allowed: null,
      excluded: null,
      value: null,
      match_mode: null,
    });
  };

  const domainMin = def.domain[0] ?? 0;
  
  // Use actual dataset max if available, otherwise fall back to metadata definition
  const maxFromMap = state.fileMetadata?.numeric_max_values?.[fieldId];
  const datasetMax =
    typeof maxFromMap === "number"
      ? maxFromMap
      : state.fileMetadata?.numeric_columns?.find((c) => c.field_id === fieldId)?.max;
  
  const domainMax = def.domain[1] ?? datasetMax ?? 100;

  const renderInput = () => {
    switch (def.uiControl) {
      case "gradient_slider":
        return (
          <GradientSlider
            min={filter.min}
            max={filter.max}
            domainMin={def.domain[0] ?? 0}
            domainMax={def.domain[1] ?? 1}
            onChange={(min, max) => setFilter({ min, max })}
          />
        );

      case "range_slider":
        return (
          <RangeSliderInput
            min={filter.min}
            max={filter.max}
            domainMin={domainMin}
            domainMax={domainMax}
            step={domainMax - domainMin > 100 ? 1 : 0.1}
            onChange={(min, max) => setFilter({ min, max })}
          />
        );

      case "currency_slider":
        return (
          <CurrencySliderInput
            min={filter.min}
            max={filter.max}
            domainMin={Math.max(0, domainMin)}
            domainMax={domainMax}
            onChange={(min, max) => setFilter({ min, max })}
          />
        );

      case "pct_slider":
        return (
          <PctSliderInput
            min={filter.min}
            max={filter.max}
            domainMin={Math.max(0, domainMin)}
            domainMax={Math.min(100, domainMax)}
            onChange={(min, max) => setFilter({ min, max })}
          />
        );

      case "range_input":
        return (
          <RangeInput
            min={filter.min}
            max={filter.max}
            defaultMin={def.defaultMin}
            defaultMax={def.defaultMax}
            onChange={(min, max) => setFilter({ min, max })}
          />
        );

      case "currency_input":
        return (
          <CurrencyInput
            min={filter.min}
            max={filter.max}
            defaultMin={def.defaultMin}
            defaultMax={def.defaultMax}
            onChange={(min, max) => setFilter({ min, max })}
          />
        );

      case "tri_toggle":
        return (
          <TriToggle
            value={filter.value === null ? null : filter.value === true || filter.value === "true"}
            onChange={(val) => setFilter({ value: val })}
          />
        );

      case "allow_block_list":
        return (
          <AllowBlockList
            tier={tier}
            fieldId={fieldId}
            label={def.label}
            staticItems={staticItems}
            allowed={filter.allowed}
            excluded={filter.excluded}
            onChange={(allowed, excluded) => setFilter({ allowed, excluded })}
          />
        );

      case "button_group":
        return (
          <EnumSelect
            value={typeof filter.value === "string" ? filter.value : null}
            options={def.enumValues || staticItems || []}
            onChange={(val) => setFilter({ value: val })}
          />
        );

      case "search_input":
        return (
          <SearchInput
            value={typeof filter.value === "string" ? filter.value : null}
            matchMode={filter.match_mode}
            onChange={(query, matchMode) => setFilter({ value: query, match_mode: matchMode })}
            placeholder={`Search ${def.label.toLowerCase()}...`}
          />
        );

      default:
        return (
          <RangeInput
            min={filter.min}
            max={filter.max}
            defaultMin={def.defaultMin}
            defaultMax={def.defaultMax}
            onChange={(min, max) => setFilter({ min, max })}
          />
        );
    }
  };

  return (
    <div
      className={`rounded-md border p-2 space-y-1 ${
        isModified ? "border-primary/50 bg-primary/5" : "border-border"
      }`}
    >
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-1">
          {def.tooltip ? (
            <TooltipProvider>
              <Tooltip>
                <TooltipTrigger asChild>
                  <span className="text-xs font-medium truncate max-w-[180px] cursor-help">
                    {def.label}
                  </span>
                </TooltipTrigger>
                <TooltipContent side="top" className="max-w-[250px] text-[11px]">
                  {def.tooltip}
                </TooltipContent>
              </Tooltip>
            </TooltipProvider>
          ) : (
            <span className="text-xs font-medium truncate max-w-[180px]">
              {def.label}
            </span>
          )}
        </div>
        <div className="flex items-center gap-1">
          {def.domain[0] !== null && def.domain[1] !== null && (
            <span className="text-[10px] text-muted-foreground">
              [{def.domain[0]}, {def.domain[1]}]
            </span>
          )}
          {isModified && (
            <button
              type="button"
              onClick={resetField}
              className="text-muted-foreground hover:text-foreground transition-colors"
              title="Reset field"
            >
              <RotateCcw className="h-3 w-3" />
            </button>
          )}
        </div>
      </div>
      {renderInput()}
    </div>
  );
}
