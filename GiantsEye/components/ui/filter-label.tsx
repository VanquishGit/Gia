"use client";

import { Label } from "@/components/ui/label";
import {
  Tooltip,
  TooltipContent,
  TooltipProvider,
  TooltipTrigger,
} from "@/components/ui/tooltip";
import { getFilterMetadata } from "@/lib/filter-metadata";
import { HelpCircle } from "lucide-react";

interface FilterLabelProps {
  /** The filter key to look up in the metadata registry */
  filterKey: string;
  /** Additional CSS classes */
  className?: string;
  /** Optional override for custom label content */
  children?: React.ReactNode;
}

/**
 * A reusable Label component that automatically adds tooltips when metadata is available.
 * 
 * Usage:
 * - <FilterLabel filterKey="budget" className="text-xs" />
 * - <FilterLabel filterKey="customKey">Custom Label</FilterLabel>
 * 
 * If the filterKey has a tooltip defined in filter-metadata.ts, it will render
 * with a help icon and tooltip on hover. Otherwise, it renders as a plain label.
 */
export function FilterLabel({
  filterKey,
  className,
  children,
}: FilterLabelProps) {
  const metadata = getFilterMetadata(filterKey);
  const labelText = children || metadata.label;

  // If no tooltip is defined, render as a plain label
  if (!metadata.tooltip) {
    return <Label className={className}>{labelText}</Label>;
  }

  // Render with tooltip
  return (
    <TooltipProvider delayDuration={200}>
      <Tooltip>
        <TooltipTrigger asChild>
          <Label
            className={`${className || ""} cursor-help inline-flex items-center gap-1`}
          >
            {labelText}
            <HelpCircle className="h-3 w-3 text-muted-foreground/50 shrink-0" />
          </Label>
        </TooltipTrigger>
        <TooltipContent side="top" className="max-w-[250px]">
          <p className="text-xs">{metadata.tooltip}</p>
        </TooltipContent>
      </Tooltip>
    </TooltipProvider>
  );
}
