"use client";

import { useFilter } from "@/contexts/FilterContext";
import { Package, Tags } from "lucide-react";
import { motion } from "motion/react";
import { Separator } from "@/components/ui/separator";

/**
 * Floating dock component that shows current filter match counts.
 * Positioned at bottom-center of the page with blurred background.
 */
export function FilterPreviewDock() {
  const { matchCounts, matchCountsLoading, state } = useFilter();
  
  if (!state.fileMetadata) return null;
  
  const brandLabel = matchCountsLoading ? "…" : matchCounts.brands;
  const asinLabel = matchCountsLoading ? "…" : matchCounts.asins;
  
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: 20 }}
      className="fixed bottom-6 left-1/2 -translate-x-1/2 z-50"
    >
      <div className="backdrop-blur-xl bg-background/80 dark:bg-background/60 border border-border/50 shadow-lg rounded-full px-6 py-3">
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-2">
            <Package className="h-4 w-4 text-muted-foreground" />
            <span className="text-sm font-semibold">{brandLabel}</span>
            <span className="text-xs text-muted-foreground">brands</span>
          </div>
          
          <Separator orientation="vertical" className="h-4" />
          
          <div className="flex items-center gap-2">
            <Tags className="h-4 w-4 text-muted-foreground" />
            <span className="text-sm font-semibold">{asinLabel}</span>
            <span className="text-xs text-muted-foreground">ASINs</span>
          </div>
        </div>
      </div>
    </motion.div>
  );
}
