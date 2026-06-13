"use client";

import { useState } from "react";
import { useFilter } from "@/contexts/FilterContext";
import { AllowBlockFiltersSection } from "@/components/portfolio/filter-sections";
import { TieredFilterSection } from "@/components/portfolio/filter-sections";
import {
  getAsinFilterGroups,
  getBrandFilterGroups,
  getCategoryFilterGroups,
} from "@/lib/filter-metadata";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { FilterLabel } from "@/components/ui/filter-label";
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
  Lock,
  Star,
  TrendingUp,
  Swords,
  Banknote,
  FileText,
  ShieldAlert,
  Fingerprint,
  Wallet,
  Globe,
  Award,
  PieChart,
  Layers,
  Target,
  BarChart3,
  Coins,
  Truck,
  Building2,
  CheckSquare,
} from "lucide-react";
import type { LucideIcon } from "lucide-react";

// ---------------------------------------------------------------------------
// Section group-to-icon mapping
// ---------------------------------------------------------------------------

const GROUP_ICONS: Record<string, LucideIcon> = {
  // ASIN groups
  scoring: Star,
  demand: TrendingUp,
  competition: Swords,
  economics: Banknote,
  listing: FileText,
  risk: ShieldAlert,
  identity: Fingerprint,
  budget: Wallet,
  context: Globe,
  // Brand groups
  brand_scoring: Award,
  brand_economics: Coins,
  brand_composition: PieChart,
  // Category groups
  cat_opportunity: Target,
  cat_volume: BarChart3,
  cat_economics: Coins,
  cat_fulfillment: Truck,
  cat_landscape: Building2,
  cat_selection: CheckSquare,
};

// Section title mapping
const GROUP_TITLES: Record<string, string> = {
  scoring: "Scoring & Ranking",
  demand: "Demand Metrics",
  competition: "Competition",
  economics: "Economics & Pricing",
  listing: "Listing Quality",
  risk: "Risk Flags",
  identity: "Product Identity",
  budget: "Budget & Unit Economics",
  context: "Dataset Context",
  brand_scoring: "Brand Scoring",
  brand_economics: "Brand Economics",
  brand_composition: "Brand Composition",
  cat_opportunity: "Category Opportunity",
  cat_volume: "Category Volume",
  cat_economics: "Category Economics",
  cat_fulfillment: "Category Fulfillment",
  cat_landscape: "Brand Landscape",
  cat_selection: "Category Selection",
};

// Group display order per tier
const ASIN_GROUP_ORDER = [
  "scoring", "demand", "competition", "economics", "listing",
  "risk", "identity", "budget", "context",
];
const BRAND_GROUP_ORDER = ["brand_scoring", "brand_economics", "brand_composition"];
const CATEGORY_GROUP_ORDER = [
  "cat_opportunity", "cat_volume", "cat_economics",
  "cat_fulfillment", "cat_landscape", "cat_selection",
];

// ---------------------------------------------------------------------------
// Sub-components (unchanged from V1)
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
// Collapsible Section (used for budget & grouping)
// ---------------------------------------------------------------------------

function FilterSection({
  title,
  icon: Icon,
  defaultOpen = false,
  badge,
  children,
}: {
  title: string;
  icon: LucideIcon;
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
// Tier tabs with active filter count
// ---------------------------------------------------------------------------

function countActiveFilters(
  filters: Array<{
    min: number | null;
    max: number | null;
    value: string | boolean | null;
    allowed: string[] | null;
    excluded: string[] | null;
  }>
): number {
  return filters.filter((f) => {
    if (f.min !== null || f.max !== null) return true;
    if (f.value !== null) return true;
    if (f.allowed && f.allowed.length > 0) return true;
    if (f.excluded && f.excluded.length > 0) return true;
    return false;
  }).length;
}

// ---------------------------------------------------------------------------
// Main FilterPanel
// ---------------------------------------------------------------------------

export function FilterPanel() {
  const { state, dispatch } = useFilter();
  const disabled = !state.fileMetadata;
  const [activeTier, setActiveTier] = useState<"asin" | "brand" | "category">("asin");

  const isGroupingConfigured = state.groupBy !== null && state.groupMode !== null;

  // Get filter group definitions from metadata registry
  const asinGroups = getAsinFilterGroups();
  const brandGroups = getBrandFilterGroups();
  const categoryGroups = getCategoryFilterGroups();

  // Count active filters per tier for tab badges
  const asinActive = countActiveFilters(state.asinFilters);
  const brandActive = countActiveFilters(state.brandFilters);
  const categoryActive = countActiveFilters(state.categoryFilters);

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
        <FilterLabel filterKey="displayMode" className="text-xs text-muted-foreground" />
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

      {/* ============ TIER TABS ============ */}
      <div className="flex border-b mb-1">
        {([
          { key: "asin" as const, label: "ASIN Filters", count: asinActive },
          { key: "brand" as const, label: "Brand Filters", count: brandActive },
          { key: "category" as const, label: "Category Filters", count: categoryActive },
        ]).map((tab) => (
          <button
            key={tab.key}
            type="button"
            onClick={() => setActiveTier(tab.key)}
            className={`flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium border-b-2 transition-colors ${
              activeTier === tab.key
                ? "border-primary text-primary"
                : "border-transparent text-muted-foreground hover:text-foreground"
            }`}
          >
            {tab.label}
            {tab.count > 0 && (
              <Badge variant="secondary" className="text-[10px] h-4 px-1.5">
                {tab.count}
              </Badge>
            )}
          </button>
        ))}
      </div>

      {/* ============ ASIN TIER ============ */}
      {activeTier === "asin" && (
        <div className="space-y-0">
          {/* Budget Filters */}
          <FilterSection title="Budget Filters" icon={DollarSign} defaultOpen={true}>
            <div className="grid grid-cols-2 gap-2">
              <div className="space-y-1">
                <FilterLabel filterKey="budget" className="text-xs" />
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
                <FilterLabel filterKey="moq" className="text-xs" />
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
                <FilterLabel filterKey="purchaseDiscount" className="text-xs" />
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
                <FilterLabel filterKey="maxConcentrationPct" className="text-xs" />
                <div className="relative">
                  <Input
                    type="number"
                    value={state.maxConcentrationPct}
                    min={0}
                    max={100}
                    step={5}
                    className={`h-7 text-xs transition-all ${
                      state.groupMode === null ? "blur-[1px] opacity-40 pointer-events-none" : ""
                    }`}
                    onChange={(e) =>
                      dispatch({
                        type: "SET_MAX_CONCENTRATION",
                        payload: parseFloat(e.target.value) || 0,
                      })
                    }
                  />
                  {state.groupMode === null && (
                    <div className="absolute top-1 right-1">
                      <Lock className="h-3 w-3 text-muted-foreground" />
                    </div>
                  )}
                </div>
              </div>
            </div>
          </FilterSection>

          <Separator />

          {/* Grouping & Presentation */}
          <FilterSection title="Grouping & Presentation" icon={SlidersHorizontal} defaultOpen={true}>
            <div className="grid grid-cols-2 gap-3">
              <div className="space-y-1">
                <FilterLabel filterKey="groupBy" className="text-xs" />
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
                <FilterLabel filterKey="groupMode" className="text-xs" />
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

          {/* Allow/Block Filters */}
          <AllowBlockFiltersSection
            isConfigured={isGroupingConfigured}
            FilterSection={FilterSection}
          />

          <Separator />

          {/* ASIN filter sections (9 groups) */}
          {!isGroupingConfigured ? (
            <div className="flex items-center justify-center py-8 text-center">
              <p className="text-xs text-muted-foreground">
                Set <strong>Grouping & Presentation</strong> to enable metric filters
              </p>
            </div>
          ) : (
            ASIN_GROUP_ORDER.map((groupKey) => {
              const fields = asinGroups[groupKey];
              if (!fields || fields.length === 0) return null;
              return (
                <div key={groupKey}>
                  <TieredFilterSection
                    tier="asin"
                    groupKey={groupKey}
                    fields={fields}
                    title={GROUP_TITLES[groupKey] || groupKey}
                    icon={GROUP_ICONS[groupKey] || SlidersHorizontal}
                  />
                  <Separator />
                </div>
              );
            })
          )}
        </div>
      )}

      {/* ============ BRAND TIER ============ */}
      {activeTier === "brand" && (
        <div className="space-y-0">
          {!isGroupingConfigured ? (
            <div className="flex items-center justify-center py-8 text-center">
              <p className="text-xs text-muted-foreground">
                Set <strong>Grouping & Presentation</strong> to enable brand filters
              </p>
            </div>
          ) : (
            BRAND_GROUP_ORDER.map((groupKey) => {
              const fields = brandGroups[groupKey];
              if (!fields || fields.length === 0) return null;
              return (
                <div key={groupKey}>
                  <TieredFilterSection
                    tier="brand"
                    groupKey={groupKey}
                    fields={fields}
                    title={GROUP_TITLES[groupKey] || groupKey}
                    icon={GROUP_ICONS[groupKey] || SlidersHorizontal}
                  />
                  <Separator />
                </div>
              );
            })
          )}
        </div>
      )}

      {/* ============ CATEGORY TIER ============ */}
      {activeTier === "category" && (
        <div className="space-y-0">
          {!isGroupingConfigured ? (
            <div className="flex items-center justify-center py-8 text-center">
              <p className="text-xs text-muted-foreground">
                Set <strong>Grouping & Presentation</strong> to enable category filters
              </p>
            </div>
          ) : (
            CATEGORY_GROUP_ORDER.map((groupKey) => {
              const fields = categoryGroups[groupKey];
              if (!fields || fields.length === 0) return null;
              return (
                <div key={groupKey}>
                  <TieredFilterSection
                    tier="category"
                    groupKey={groupKey}
                    fields={fields}
                    title={GROUP_TITLES[groupKey] || groupKey}
                    icon={GROUP_ICONS[groupKey] || SlidersHorizontal}
                  />
                  <Separator />
                </div>
              );
            })
          )}
        </div>
      )}
    </div>
  );
}
