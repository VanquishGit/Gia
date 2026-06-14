"use client";

import { useState, useMemo, useCallback } from "react";
import { useFilter, type SetField } from "@/contexts/FilterContext";
import { Badge } from "@/components/ui/badge";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";
import { Search, X, Check, Minus, XCircle } from "lucide-react";

interface FilterMultiSelectProps {
  items: string[];
  excluded: Set<string>;
  field: SetField;
  label: string;
  itemCounts?: Record<string, number>; // item → count (e.g., brand → product count)
}

const PAGE_SIZE = 50;

export function FilterMultiSelect({
  items,
  excluded,
  field,
  label,
  itemCounts,
}: FilterMultiSelectProps) {
  const { dispatch } = useFilter();
  const [dialogOpen, setDialogOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState("");
  const [visibleCount, setVisibleCount] = useState(PAGE_SIZE);

  // Filter items based on search query
  const filteredItems = useMemo(() => {
    if (!searchQuery) return items;
    const query = searchQuery.toLowerCase();
    return items.filter((item) => item.toLowerCase().includes(query));
  }, [items, searchQuery]);

  // Paginated items for lazy loading
  const visibleItems = useMemo(() => {
    return filteredItems.slice(0, visibleCount);
  }, [filteredItems, visibleCount]);

  const hasMore = visibleCount < filteredItems.length;

  const handleScroll = useCallback(
    (e: React.UIEvent<HTMLDivElement>) => {
      const { scrollTop, scrollHeight, clientHeight } = e.currentTarget;
      // Load more when scrolled to 80% of the way down
      if (scrollHeight - scrollTop <= clientHeight * 1.2 && hasMore) {
        setVisibleCount((prev) => Math.min(prev + PAGE_SIZE, filteredItems.length));
      }
    },
    [hasMore, filteredItems.length]
  );

  // Get item state: "excluded" | "included"
  const getItemState = (item: string): "excluded" | "included" => {
    if (excluded.has(item)) return "excluded";
    return "included";
  };

  // Toggle cycles through: included → excluded → included
  const toggleItem = (item: string) => {
    const currentState = getItemState(item);
    
    if (currentState === "included") {
      // Include → Exclude
      const newExcluded = new Set(excluded);
      newExcluded.add(item);
      dispatch({ type: "SET_SET_VALUES", payload: { field, values: newExcluded } });
    } else {
      // Exclude → Include (remove from excluded)
      const newExcluded = new Set(excluded);
      newExcluded.delete(item);
      dispatch({ type: "SET_SET_VALUES", payload: { field, values: newExcluded } });
    }
  };

  if (items.length === 0) {
    return (
      <p className="text-xs text-muted-foreground italic">No options available</p>
    );
  }

  // Calculate counts
  const excludedCount = excluded.size;
  const isFiltering = excludedCount > 0;
  
  const summary = isFiltering
    ? `${excludedCount} excluded`
    : `All ${items.length}`;

  // Action handlers
  const resetAll = () => {
    dispatch({ type: "SET_SET_VALUES", payload: { field, values: new Set() } });
  };

  const excludeAll = () => {
    dispatch({ type: "SET_SET_VALUES", payload: { field, values: new Set(items) } });
  };

  return (
    <div className="space-y-1">
      <Dialog open={dialogOpen} onOpenChange={setDialogOpen}>
        <DialogTrigger asChild>
          <button
            type="button"
            className={`flex items-center gap-2 w-full px-2 py-1.5 text-xs border rounded-md hover:bg-muted/50 transition-colors ${
              isFiltering ? "border-primary/50 bg-primary/5" : ""
            }`}
          >
            <Badge 
              variant={isFiltering ? "default" : "secondary"} 
              className="text-[10px] px-1.5 py-0.5 min-w-[20px]"
            >
              {summary}
            </Badge>
            <span className="text-muted-foreground truncate">
              {label}
            </span>
          </button>
        </DialogTrigger>
        <DialogContent className="max-w-[500px] max-h-[80vh] flex flex-col">
          <DialogHeader>
            <DialogTitle className="text-sm">
              Filter {label} ({excludedCount} excluded)
            </DialogTitle>
          </DialogHeader>

          {/* Search input */}
          <div className="relative">
            <Search className="absolute left-2 top-1/2 -translate-y-1/2 h-3.5 w-3.5 text-muted-foreground" />
            <input
              type="text"
              placeholder={`Search ${label.toLowerCase()}...`}
              value={searchQuery}
              onChange={(e) => {
                setSearchQuery(e.target.value);
                setVisibleCount(PAGE_SIZE); // Reset pagination on search
              }}
              className="w-full pl-7 pr-8 py-1.5 text-xs border rounded-md focus:outline-none focus:ring-2 focus:ring-ring"
            />
            {searchQuery && (
              <button
                type="button"
                onClick={() => setSearchQuery("")}
                className="absolute right-2 top-1/2 -translate-y-1/2 text-muted-foreground hover:text-foreground"
              >
                <X className="h-3.5 w-3.5" />
              </button>
            )}
          </div>

          {/* Action buttons */}
          <div className="flex items-center gap-1 border-b pb-2">
            <button
              type="button"
              onClick={resetAll}
              className="h-6 text-[10px] px-2 rounded hover:bg-muted transition-colors"
            >
              <Minus className="inline h-3 w-3 mr-1" />
              Reset (Include All)
            </button>
            <button
              type="button"
              onClick={excludeAll}
              className="h-6 text-[10px] px-2 rounded hover:bg-muted transition-colors ml-auto text-destructive"
            >
              <XCircle className="inline h-3 w-3 mr-1" />
              Exclude All
            </button>
          </div>

          {/* Scrollable selection list with lazy loading */}
          <div
            className="flex-1 overflow-y-auto border rounded-md"
            onScroll={handleScroll}
          >
            {filteredItems.length === 0 ? (
              <div className="flex items-center justify-center py-8 text-xs text-muted-foreground">
                No matches found
              </div>
            ) : (
              <div className="p-1 space-y-0.5">
                {visibleItems.map((item: string) => {
                  const state = getItemState(item);
                  const count = itemCounts?.[item];
                  return (
                    <button
                      key={item}
                      type="button"
                      onClick={() => toggleItem(item)}
                      className={`w-full text-left px-2 py-1.5 text-xs rounded-sm transition-colors flex items-center gap-2 ${
                        state === "excluded"
                          ? "bg-destructive/10 text-destructive line-through opacity-60"
                          : "hover:bg-muted"
                      }`}
                    >
                      {state === "excluded" && <XCircle className="h-3 w-3 shrink-0" />}
                      {state === "included" && <Check className="h-3 w-3 shrink-0 text-green-600" />}
                      <span className="truncate flex-1">{item}</span>
                      {count !== undefined && (
                        <span className="text-[10px] text-muted-foreground">({count})</span>
                      )}
                    </button>
                  );
                })}
                {hasMore && (
                  <div className="text-center py-2 text-[10px] text-muted-foreground">
                    Loading more... ({filteredItems.length - visibleCount} remaining)
                  </div>
                )}
              </div>
            )}
          </div>

          {/* Footer with count */}
          <div className="flex items-center justify-between pt-2 border-t text-[10px] text-muted-foreground">
            <span>
              {filteredItems.length} {label.toLowerCase()} shown
              {filteredItems.length !== items.length && ` (${items.length} total)`}
            </span>
            <span>{excludedCount} excluded</span>
          </div>
        </DialogContent>
      </Dialog>
    </div>
  );
}
