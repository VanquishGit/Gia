"use client";

import { useState } from "react";
import { useFilter } from "@/contexts/FilterContext";
import { FilterMultiSelect } from "@/components/portfolio/filter-multi-select";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Badge } from "@/components/ui/badge";
import { Separator } from "@/components/ui/separator";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";
import {
  Collapsible,
  CollapsibleContent,
  CollapsibleTrigger,
} from "@/components/ui/collapsible";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import {
  RotateCcw,
  Save,
  ChevronDown,
  Package,
  Tags,
  DollarSign,
  SlidersHorizontal,
  Filter,
  Trash2,
} from "lucide-react";
import type { FilterPreset } from "@/lib/types";

// ---------------------------------------------------------------------------
// Sub-components
// ---------------------------------------------------------------------------

function CountIndicator() {
  const { matchCounts, matchCountsLoading, state } = useFilter();
  if (!state.fileMetadata) return null;

  const brandLabel = matchCountsLoading ? "…" : matchCounts.brands;
  const asinLabel = matchCountsLoading ? "…" : matchCounts.asins;

  return (
    <div className="flex items-center gap-3 text-xs">
      <div className="flex items-center gap-1">
        <Package className="h-3 w-3 text-muted-foreground" />
        <span className="font-medium">{brandLabel}</span>
        <span className="text-muted-foreground">brands</span>
      </div>
      <div className="flex items-center gap-1">
        <Tags className="h-3 w-3 text-muted-foreground" />
        <span className="font-medium">{asinLabel}</span>
        <span className="text-muted-foreground">ASINs</span>
      </div>
    </div>
  );
}

function SavePresetDialog() {
  const { state, dispatch, createPreset } = useFilter();
  const [open, setOpen] = useState(false);
  const [name, setName] = useState("");

  const handleSave = () => {
    if (name.trim().length < 3) return;
    const preset = createPreset(name.trim());
    dispatch({ type: "SAVE_PRESET", payload: preset });
    setOpen(false);
    setName("");
  };

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button variant="outline" size="sm" className="h-7 text-xs gap-1" disabled={!state.fileMetadata}>
          <Save className="h-3 w-3" /> Save
        </Button>
      </DialogTrigger>
      <DialogContent className="sm:max-w-[400px]">
        <DialogHeader>
          <DialogTitle>Save Filter Preset</DialogTitle>
          <DialogDescription>
            Save your current filter configuration for quick access later.
          </DialogDescription>
        </DialogHeader>
        <div className="space-y-3 py-4">
          <div className="space-y-2">
            <Label htmlFor="preset-name">Preset Name</Label>
            <Input
              id="preset-name"
              placeholder="e.g. Toys UK High-Score"
              value={name}
              onChange={(e) => setName(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && handleSave()}
            />
            {name.length > 0 && name.trim().length < 3 && (
              <p className="text-xs text-destructive">Name must be at least 3 characters</p>
            )}
          </div>
        </div>
        <DialogFooter>
          <Button variant="outline" onClick={() => setOpen(false)}>Cancel</Button>
          <Button onClick={handleSave} disabled={name.trim().length < 3}>
            Save Preset
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}

function PresetSelector() {
  const { state, dispatch } = useFilter();

  if (state.savedPresets.length === 0) return null;

  return (
    <div className="flex items-center gap-2">
      <Select
        value={state.activePreset?.id || "none"}
        onValueChange={(val) => {
          if (val === "none") {
            dispatch({ type: "CLEAR_PRESET" });
            return;
          }
          const preset = state.savedPresets.find((p) => p.id === val);
          if (preset) dispatch({ type: "LOAD_PRESET", payload: preset });
        }}
      >
        <SelectTrigger className="h-7 text-xs w-[140px]">
          <SelectValue placeholder="Load preset…" />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value="none">No Preset</SelectItem>
          {state.savedPresets.map((p) => (
            <SelectItem key={p.id} value={p.id}>
              {p.name}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
      {state.activePreset && (
        <Button
          variant="ghost"
          size="icon"
          className="h-7 w-7"
          onClick={() => dispatch({ type: "DELETE_PRESET", payload: state.activePreset!.id })}
        >
          <Trash2 className="h-3 w-3 text-destructive" />
        </Button>
      )}
    </div>
  );
}

// ---------------------------------------------------------------------------
// Collapsible Section wrapper
// ---------------------------------------------------------------------------

function FilterSection({
  title,
  icon: Icon,
  defaultOpen = false,
  badge,
  children,
}: {
  title: string;
  icon: React.ElementType;
  defaultOpen?: boolean;
  badge?: string | number;
  children: React.ReactNode;
}) {
  const [open, setOpen] = useState(defaultOpen);

  return (
    <Collapsible open={open} onOpenChange={setOpen}>
      <CollapsibleTrigger className="flex items-center gap-2 w-full py-2 text-xs font-semibold text-muted-foreground uppercase tracking-wider hover:text-foreground transition-colors">
        <Icon className="h-3.5 w-3.5" />
        <span className="flex-1 text-left">{title}</span>
        {badge !== undefined && (
          <Badge variant="secondary" className="text-[10px] h-4 px-1.5">
            {badge}
          </Badge>
        )}
        <ChevronDown
          className={`h-3.5 w-3.5 transition-transform ${open ? "rotate-180" : ""}`}
        />
      </CollapsibleTrigger>
      <CollapsibleContent className="space-y-3 pb-3">{children}</CollapsibleContent>
    </Collapsible>
  );
}

// ---------------------------------------------------------------------------
// Parameter range input
// ---------------------------------------------------------------------------

function ParameterRangeInput({
  param,
}: {
  param: {
    key: string;
    label: string;
    min: number;
    max: number;
    defaultMin: number;
    defaultMax: number;
  };
}) {
  const { dispatch } = useFilter();
  const isModified = param.min !== param.defaultMin || param.max !== param.defaultMax;

  return (
    <div
      className={`rounded-md border p-2 space-y-1 ${
        isModified ? "border-primary/50 bg-primary/5" : "border-border"
      }`}
    >
      <div className="flex items-center justify-between">
        <span className="text-xs font-medium truncate max-w-[180px]">{param.label}</span>
        <span className="text-[10px] text-muted-foreground">
          {param.defaultMin.toFixed(1)}–{param.defaultMax.toFixed(1)}
        </span>
      </div>
      <div className="flex gap-1.5">
        <Input
          type="number"
          value={param.min}
          step="any"
          className="h-6 text-xs px-1.5"
          onChange={(e) =>
            dispatch({
              type: "SET_PARAM_RANGE",
              payload: {
                key: param.key,
                min: parseFloat(e.target.value) || param.defaultMin,
                max: param.max,
              },
            })
          }
        />
        <span className="text-xs text-muted-foreground self-center">—</span>
        <Input
          type="number"
          value={param.max}
          step="any"
          className="h-6 text-xs px-1.5"
          onChange={(e) =>
            dispatch({
              type: "SET_PARAM_RANGE",
              payload: {
                key: param.key,
                min: param.min,
                max: parseFloat(e.target.value) || param.defaultMax,
              },
            })
          }
        />
      </div>
    </div>
  );
}

// ---------------------------------------------------------------------------
// Categorize parameters by source sheet (heuristic)
// ---------------------------------------------------------------------------

const BRAND_KEYWORDS = [
  "brand_",
  "brand ",
  "brands",
  "b_",
  "portfolio_fit",
  "consistency",
  "breadth",
  "accessibility",
];

const CATEGORY_KEYWORDS = [
  "category_",
  "cat_",
  "market_",
  "hhi",
  "concentration",
];

function categorizeParam(key: string): "brand" | "category" | "product" {
  const lower = key.toLowerCase();
  if (BRAND_KEYWORDS.some((kw) => lower.includes(kw))) return "brand";
  if (CATEGORY_KEYWORDS.some((kw) => lower.includes(kw))) return "category";
  return "product";
}

// ---------------------------------------------------------------------------
// Main FilterPanel
// ---------------------------------------------------------------------------

export function FilterPanel() {
  const { state, dispatch, matchCounts } = useFilter();
  const disabled = !state.fileMetadata;
  const opts = state.fileMetadata?.option_fields ?? {};

  // Categorize ASIN parameters
  const productParams = state.asinParameters.filter((p) => categorizeParam(p.key) === "product");
  const brandParams = state.asinParameters.filter((p) => categorizeParam(p.key) === "brand");
  const categoryParams = state.asinParameters.filter((p) => categorizeParam(p.key) === "category");

  return (
    <div className={`flex flex-col gap-1 ${disabled ? "opacity-40 pointer-events-none" : ""}`}>
      {/* Toolbar */}
      <div className="flex items-center gap-2 sticky top-0 bg-background z-10 py-2 border-b mb-2">
        <Button
          variant="outline"
          size="sm"
          className="h-7 text-xs gap-1"
          onClick={() => dispatch({ type: "RESET_FILTERS" })}
          disabled={!state.fileMetadata}
        >
          <RotateCcw className="h-3 w-3" />
          {state.activePreset ? "Reset to Preset" : "Reset"}
        </Button>
        <SavePresetDialog />
        <PresetSelector />
        <div className="flex-1" />
        <CountIndicator />
      </div>

      {state.activePreset && (
        <div className="flex items-center gap-2 text-xs text-primary bg-primary/5 border border-primary/20 rounded-md px-2 py-1.5 mb-1">
          <Filter className="h-3 w-3" />
          <span>Active: <strong>{state.activePreset.name}</strong></span>
          <Button
            variant="ghost"
            size="sm"
            className="h-5 text-[10px] ml-auto"
            onClick={() => dispatch({ type: "CLEAR_PRESET" })}
          >
            Detach
          </Button>
        </div>
      )}

      {/* Display mode */}
      <div className="flex items-center gap-2 mb-1">
        <Label className="text-xs text-muted-foreground">Display</Label>
        <div className="flex rounded-md border overflow-hidden">
          {(["raw", "percentage"] as const).map((val) => (
            <button
              key={val}
              onClick={() => dispatch({ type: "SET_DISPLAY_MODE", payload: val })}
              className={`px-3 py-1 text-xs font-medium transition-colors ${
                state.displayMode === val
                  ? "bg-primary text-primary-foreground"
                  : "bg-background text-muted-foreground hover:bg-muted"
              }`}
            >
              {val === "raw" ? "Raw" : "%"}
            </button>
          ))}
        </div>
      </div>

      <Separator />

      {/* ============ BUDGET FILTERS ============ */}
      <FilterSection title="Budget Filters" icon={DollarSign} defaultOpen={true}>
        <div className="grid grid-cols-2 gap-2">
          <div className="space-y-1">
            <Label className="text-xs">Budget (£)</Label>
            <Input
              type="number"
              value={state.budget}
              min={0}
              step={100}
              className="h-7 text-xs"
              onChange={(e) =>
                dispatch({ type: "SET_BUDGET", payload: parseFloat(e.target.value) || 0 })
              }
            />
          </div>
          <div className="space-y-1">
            <Label className="text-xs">MOQ</Label>
            <Input
              type="number"
              value={state.moq}
              min={1}
              step={1}
              className="h-7 text-xs"
              onChange={(e) =>
                dispatch({ type: "SET_MOQ", payload: parseInt(e.target.value) || 1 })
              }
            />
          </div>
          <div className="space-y-1">
            <Label className="text-xs">Discount Rate</Label>
            <Input
              type="number"
              value={state.purchaseDiscount}
              min={0}
              max={1}
              step={0.05}
              className="h-7 text-xs"
              onChange={(e) =>
                dispatch({
                  type: "SET_PURCHASE_DISCOUNT",
                  payload: parseFloat(e.target.value) || 0,
                })
              }
            />
          </div>
          <div className="space-y-1">
            <Label className="text-xs">Max Concentration %</Label>
            <Input
              type="number"
              value={state.maxConcentrationPct}
              min={0}
              max={100}
              step={5}
              className="h-7 text-xs"
              onChange={(e) =>
                dispatch({
                  type: "SET_MAX_CONCENTRATION",
                  payload: parseFloat(e.target.value) || 0,
                })
              }
            />
          </div>
        </div>
      </FilterSection>

      <Separator />

      {/* ============ GROUPING ============ */}
      <FilterSection title="Grouping & Presentation" icon={SlidersHorizontal} defaultOpen={true}>
        <div className="grid grid-cols-2 gap-3">
          <div className="space-y-1">
            <Label className="text-xs">Portfolio Level</Label>
            <div className="flex rounded-md border overflow-hidden">
              {(["root", "sub"] as const).map((val) => (
                <button
                  key={val}
                  onClick={() => dispatch({ type: "SET_GROUP_BY", payload: val })}
                  className={`flex-1 px-2 py-1.5 text-xs font-medium transition-colors ${
                    state.groupBy === val
                      ? "bg-primary text-primary-foreground"
                      : "bg-background text-muted-foreground hover:bg-muted"
                  }`}
                >
                  {val === "root" ? "Root" : "Sub"}
                </button>
              ))}
            </div>
          </div>
          <div className="space-y-1">
            <Label className="text-xs">Presentation</Label>
            <div className="flex rounded-md border overflow-hidden">
              {(["brand", "asin"] as const).map((val) => (
                <button
                  key={val}
                  onClick={() => dispatch({ type: "SET_GROUP_MODE", payload: val })}
                  className={`flex-1 px-2 py-1.5 text-xs font-medium transition-colors ${
                    state.groupMode === val
                      ? "bg-primary text-primary-foreground"
                      : "bg-background text-muted-foreground hover:bg-muted"
                  }`}
                >
                  {val === "brand" ? "Brand" : "ASIN"}
                </button>
              ))}
            </div>
          </div>
        </div>
      </FilterSection>

      <Separator />

      {/* ============ INCLUDE FILTERS ============ */}
      <FilterSection
        title="Include Filters"
        icon={Filter}
        badge={state.includeCategories.size + state.includeBrands.size || undefined}
      >
        <div className="space-y-3">
          <div>
            <Label className="text-xs font-medium mb-1 block">Include Categories</Label>
            <FilterMultiSelect
              items={opts["category"] || []}
              selected={state.includeCategories}
              field="includeCategories"
              mode="include"
              label="categories"
            />
          </div>
          <div>
            <Label className="text-xs font-medium mb-1 block">Include Brands</Label>
            <FilterMultiSelect
              items={opts["brand"] || []}
              selected={state.includeBrands}
              field="includeBrands"
              mode="include"
              label="brands"
            />
          </div>
        </div>
      </FilterSection>

      <Separator />

      {/* ============ EXCLUDE FILTERS ============ */}
      <FilterSection
        title="Exclude Filters"
        icon={Filter}
        badge={
          state.excludeCategories.size +
            state.excludeBrands.size +
            state.excludeAsins.size +
            state.excludeVariationFamilies.size +
            state.excludeApprovalStatuses.size || undefined
        }
      >
        <div className="space-y-3">
          <div>
            <Label className="text-xs font-medium mb-1 block">Exclude Categories</Label>
            <FilterMultiSelect
              items={opts["category"] || []}
              selected={state.excludeCategories}
              field="excludeCategories"
              mode="exclude"
              label="categories"
            />
          </div>
          <div>
            <Label className="text-xs font-medium mb-1 block">Exclude Brands</Label>
            <FilterMultiSelect
              items={opts["brand"] || []}
              selected={state.excludeBrands}
              field="excludeBrands"
              mode="exclude"
              label="brands"
            />
          </div>
          <div>
            <Label className="text-xs font-medium mb-1 block">Exclude ASINs</Label>
            <FilterMultiSelect
              items={opts["asin"] || []}
              selected={state.excludeAsins}
              field="excludeAsins"
              mode="exclude"
              label="ASINs"
            />
          </div>
          <div>
            <Label className="text-xs font-medium mb-1 block">Exclude Variation Families</Label>
            <FilterMultiSelect
              items={opts["variation_family"] || []}
              selected={state.excludeVariationFamilies}
              field="excludeVariationFamilies"
              mode="exclude"
              label="variation families"
            />
          </div>
          <div>
            <Label className="text-xs font-medium mb-1 block">Exclude Approval Status</Label>
            <FilterMultiSelect
              items={opts["approval_status"] || []}
              selected={state.excludeApprovalStatuses}
              field="excludeApprovalStatuses"
              mode="exclude"
              label="approval statuses"
            />
          </div>
        </div>
      </FilterSection>

      <Separator />

      {/* ============ PRODUCT METRICS ============ */}
      {productParams.length > 0 && (
        <>
          <FilterSection
            title="Ranked Products Metrics"
            icon={SlidersHorizontal}
            badge={productParams.length}
          >
            <div className="space-y-2 max-h-80 overflow-y-auto pr-1">
              {productParams.map((p) => (
                <ParameterRangeInput key={p.key} param={p} />
              ))}
            </div>
          </FilterSection>
          <Separator />
        </>
      )}

      {/* ============ BRAND METRICS ============ */}
      {brandParams.length > 0 && (
        <>
          <FilterSection
            title="Brand Analysis Metrics"
            icon={SlidersHorizontal}
            badge={brandParams.length}
          >
            <div className="space-y-2 max-h-80 overflow-y-auto pr-1">
              {brandParams.map((p) => (
                <ParameterRangeInput key={p.key} param={p} />
              ))}
            </div>
          </FilterSection>
          <Separator />
        </>
      )}

      {/* ============ CATEGORY METRICS ============ */}
      {categoryParams.length > 0 && (
        <FilterSection
          title="Category Metrics"
          icon={SlidersHorizontal}
          badge={categoryParams.length}
        >
          <div className="space-y-2 max-h-80 overflow-y-auto pr-1">
            {categoryParams.map((p) => (
              <ParameterRangeInput key={p.key} param={p} />
            ))}
          </div>
        </FilterSection>
      )}

      {/* Fallback for all params when categorization yields only product */}
      {brandParams.length === 0 && categoryParams.length === 0 && productParams.length === 0 && state.asinParameters.length > 0 && (
        <FilterSection
          title="All Parameters"
          icon={SlidersHorizontal}
          badge={state.asinParameters.length}
        >
          <div className="space-y-2 max-h-96 overflow-y-auto pr-1">
            {state.asinParameters.map((p) => (
              <ParameterRangeInput key={p.key} param={p} />
            ))}
          </div>
        </FilterSection>
      )}
    </div>
  );
}
