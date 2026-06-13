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
    ? state.allowCategories.size +
      state.excludeCategories.size +
      state.allowBrands.size +
      state.excludeBrands.size +
      state.excludeAsins.size +
      state.excludeVariationFamilies.size +
      state.excludeApprovalStatuses.size || undefined
    : undefined;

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
              allowed={state.allowCategories}
              excluded={state.excludeCategories}
              allowField="allowCategories"
              excludeField="excludeCategories"
              label="categories"
            />
          </div>
          <div>
            <FilterLabel filterKey="allowBrands" className="text-xs font-medium mb-1 block" />
            <FilterMultiSelect
              items={opts["brand"] || []}
              allowed={state.allowBrands}
              excluded={state.excludeBrands}
              allowField="allowBrands"
              excludeField="excludeBrands"
              label="brands"
            />
          </div>
          <div>
            <FilterLabel filterKey="excludeASINs" className="text-xs font-medium mb-1 block" />
            <FilterMultiSelect
              items={opts["asin"] || []}
              allowed={new Set()}
              excluded={state.excludeAsins}
              allowField="excludeAsins"
              excludeField="excludeAsins"
              label="ASINs"
              hasAllow={false}
            />
          </div>
          <div>
            <FilterLabel filterKey="excludeVariationFamilies" className="text-xs font-medium mb-1 block" />
            <FilterMultiSelect
              items={opts["variation_family"] || []}
              allowed={new Set()}
              excluded={state.excludeVariationFamilies}
              allowField="excludeVariationFamilies"
              excludeField="excludeVariationFamilies"
              label="variation families"
              hasAllow={false}
            />
          </div>
          <div>
            <FilterLabel filterKey="excludeApprovalStatuses" className="text-xs font-medium mb-1 block" />
            <FilterMultiSelect
              items={opts["approval_status"] || []}
              allowed={new Set()}
              excluded={state.excludeApprovalStatuses}
              allowField="excludeApprovalStatuses"
              excludeField="excludeApprovalStatuses"
              label="approval statuses"
              hasAllow={false}
            />
          </div>
        </div>
      </FilterSectionGate>
    </FilterSection>
  );
}

