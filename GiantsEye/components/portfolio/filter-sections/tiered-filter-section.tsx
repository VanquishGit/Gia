"use client";

import { useState } from "react";
import { useFilter, type FilterTier } from "@/contexts/FilterContext";
import { getFilterDefinition } from "@/lib/filter-metadata";
import type { FilterFieldDefinition } from "@/lib/types";
import { Badge } from "@/components/ui/badge";
import {
  Collapsible,
  CollapsibleContent,
  CollapsibleTrigger,
} from "@/components/ui/collapsible";
import { ChevronDown, type LucideIcon } from "lucide-react";
import { FilterFieldRow } from "@/components/portfolio/filter-inputs";

interface TieredFilterSectionProps {
  tier: FilterTier;
  groupKey: string;
  fields: FilterFieldDefinition[];
  title: string;
  icon: LucideIcon;
  defaultOpen?: boolean;
}

/**
 * Generic collapsible section for V2 filter fields.
 * Renders FilterFieldRow for each field, with active count badge.
 */
export function TieredFilterSection({
  tier,
  groupKey,
  fields,
  title,
  icon: Icon,
  defaultOpen = false,
}: TieredFilterSectionProps) {
  const [open, setOpen] = useState(defaultOpen);
  const { state } = useFilter();

  const tierFilters =
    tier === "asin" ? state.asinFilters : tier === "brand" ? state.brandFilters : state.categoryFilters;

  // Count active (non-default) filters in this group
  const activeCount = fields.filter((def) => {
    const f = tierFilters.find((filter) => filter.field_id === def.field_id);
    if (!f) return false;
    return (
      f.min !== null ||
      f.max !== null ||
      f.value !== null ||
      (f.allowed !== null && f.allowed.length > 0) ||
      (f.excluded !== null && f.excluded.length > 0)
    );
  }).length;

  if (fields.length === 0) return null;

  return (
    <Collapsible open={open} onOpenChange={setOpen}>
      <CollapsibleTrigger className="flex items-center gap-2 w-full py-2 text-xs font-semibold text-muted-foreground uppercase tracking-wider hover:text-foreground transition-colors">
        <Icon className="h-3.5 w-3.5" />
        <span className="flex-1 text-left">{title}</span>
        {activeCount > 0 && (
          <Badge variant="secondary" className="text-[10px] h-4 px-1.5">
            {activeCount}
          </Badge>
        )}
        <ChevronDown
          className={`h-3.5 w-3.5 transition-transform ${open ? "rotate-180" : ""}`}
        />
      </CollapsibleTrigger>
      <CollapsibleContent className="space-y-2 pb-3">
        {fields.map((def) => (
          <FilterFieldRow key={def.field_id} tier={tier} fieldId={def.field_id} />
        ))}
      </CollapsibleContent>
    </Collapsible>
  );
}
