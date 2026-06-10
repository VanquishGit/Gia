"use client";

import { ReactNode } from "react";
import { Filter } from "lucide-react";

interface FilterSectionGateProps {
  isConfigured: boolean;
  children: ReactNode;
  placeholderMessage?: string;
}

/**
 * Wraps filter section content with a gating mechanism.
 * When not configured, shows a placeholder message instead of the content.
 * 
 * This prevents users from interacting with filters that depend on
 * prerequisite settings (e.g., Grouping & Presentation).
 */
export function FilterSectionGate({
  isConfigured,
  children,
  placeholderMessage = "Set Grouping & Presentation above to enable filters",
}: FilterSectionGateProps) {
  if (!isConfigured) {
    return (
      <div className="flex items-center justify-center py-8 text-center">
        <div className="space-y-2">
          <Filter className="h-8 w-8 mx-auto text-muted-foreground/50" />
          <p className="text-sm text-muted-foreground">{placeholderMessage}</p>
        </div>
      </div>
    );
  }

  return <>{children}</>;
}

/**
 * Simplified gate for parameter metrics sections with shorter message.
 */
export function MetricsSectionGate({
  isConfigured,
  children,
}: FilterSectionGateProps) {
  return (
    <FilterSectionGate
      isConfigured={isConfigured}
      placeholderMessage="Set Grouping & Presentation to enable"
    >
      {children}
    </FilterSectionGate>
  );
}
