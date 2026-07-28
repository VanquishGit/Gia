"use client";

import { ReactNode } from "react";
import { useFilter } from "@/contexts/FilterContext";
import { FilterMultiSelect } from "@/components/portfolio/filter-multi-select";
import { FilterLabel } from "@/components/ui/filter-label";
import { Filter, LucideIcon } from "lucide-react";
import { FilterSectionGate } from "./filter-section-gate";

interface AllowBlockFiltersSectionProps {
  isConfigured: boolean;
  FilterSection: React.ComponentType<{
    title: string;
    icon: LucideIcon;
    badge: number | undefined;
    children: ReactNode;
  }>;
}

/**
 * Allow/Block Filters section component.
 * 
 * Provides multi-select filters for categories, brands, ASINs,
 * variation families, and approval statuses.
 * 
 * This section is gated behind Grouping & Presentation configuration.
 */
export function AllowBlockFiltersSection({
  isConfigured,
  FilterSection,
}: AllowBlockFiltersSectionProps) {
  const { state } = useFilter();
  const opts = state.fileMetadata?.option_fields ?? {};

  // Calculate badge count only when configured
  const badgeCount = isConfigured
    ? state.excludeCategories.size +
      state.excludeBrands.size +
      state.excludeAsins.size +
      state.excludeVariationFamilies.size +
      (state.groupMode === "asin" ? state.excludeApprovalStatuses.size : 0) || undefined
    : undefined;

  // Build brand/product count map
  const brandCounts: Record<string, number> = {};
  if (state.fileMetadata?.option_fields?.brand) {
    // Count products per brand from the dataset
    // This would need to come from metadata - for now using placeholder
  }

  return (
    <FilterSection
      title="Allow/Block Filters"
      icon={Filter}
      badge={badgeCount}
    >
      <FilterSectionGate isConfigured={isConfigured}>
        <div className="space-y-3">
          <div>
            <FilterLabel filterKey="allowCategories" className="text-xs font-medium mb-1 block" />
            <FilterMultiSelect
              items={opts["category"] || []}
              excluded={state.excludeCategories}
              field="excludeCategories"
              label="categories"
            />
          </div>
          <div>
            <FilterLabel filterKey="allowBrands" className="text-xs font-medium mb-1 block" />
            <FilterMultiSelect
              items={opts["brand"] || []}
              excluded={state.excludeBrands}
              field="excludeBrands"
              label="brands"
              itemCounts={brandCounts}
            />
          </div>
          <div>
            <FilterLabel filterKey="excludeASINs" className="text-xs font-medium mb-1 block" />
            <FilterMultiSelect
              items={opts["asin"] || []}
              excluded={state.excludeAsins}
              field="excludeAsins"
              label="ASINs"
            />
          </div>
          <div>
            <FilterLabel filterKey="excludeVariationFamilies" className="text-xs font-medium mb-1 block" />
            <FilterMultiSelect
              items={opts["variation_family"] || []}
              excluded={state.excludeVariationFamilies}
              field="excludeVariationFamilies"
              label="variation families"
            />
          </div>
          {state.groupMode === "asin" && (
            <div>
              <FilterLabel filterKey="excludeApprovalStatuses" className="text-xs font-medium mb-1 block" />
              <FilterMultiSelect
                items={opts["approval_status"] || []}
                excluded={state.excludeApprovalStatuses}
                field="excludeApprovalStatuses"
                label="approval statuses"
              />
            </div>
          )}
        </div>
      </FilterSectionGate>
    </FilterSection>
  );
}


