"use client";

import { useState, useMemo, useCallback, useEffect, useRef } from "react";
import { useFilter } from "@/contexts/FilterContext";
import { fetchFilterOptions } from "@/lib/api";
import { Badge } from "@/components/ui/badge";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";
import { Search, X, Check, Minus, XCircle } from "lucide-react";
import type { FilterTier } from "@/contexts/FilterContext";

interface AllowBlockListProps {
  tier: FilterTier;
  fieldId: string;
  label: string;
  /** Static items from option_fields (V1 backward compat) */
  staticItems?: string[];
  allowed: string[] | null;
  excluded: string[] | null;
  onChange: (allowed: string[] | null, excluded: string[] | null) => void;
}

const PAGE_SIZE = 50;

/**
 * Searchable paginated list with per-item Allow/Neutral/Block.
 * Lazy-loads options from backend filter-options endpoint.
 * Falls back to staticItems if provided.
 */
export function AllowBlockList({
  tier,
  fieldId,
  label,
  staticItems,
  allowed,
  excluded,
  onChange,
}: AllowBlockListProps) {
  const { state } = useFilter();
  const [dialogOpen, setDialogOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState("");
  const [visibleCount, setVisibleCount] = useState(PAGE_SIZE);
  const [dynamicItems, setDynamicItems] = useState<string[]>([]);
  const [totalOptions, setTotalOptions] = useState(0);
  const [loading, setLoading] = useState(false);
  const loadPageRef = useRef(0);

  // Merge static + dynamic items, deduplicate
  const allItems = useMemo(() => {
    const combined = new Set([...(staticItems || []), ...dynamicItems]);
    return Array.from(combined).sort();
  }, [staticItems, dynamicItems]);

  // Load first page when dialog opens
  useEffect(() => {
    if (!dialogOpen || !state.workbookId) return;
    if (staticItems && staticItems.length > 0) return; // already have items

    const page = ++loadPageRef.current;
    setLoading(true);
    fetchFilterOptions(state.workbookId, fieldId, undefined, 1)
      .then((resp) => {
        if (loadPageRef.current !== page) return;
        setDynamicItems(resp.options);
        setTotalOptions(resp.total);
      })
      .catch(() => {
        // silently fail
      })
      .finally(() => {
        if (loadPageRef.current === page) setLoading(false);
      });
  }, [dialogOpen, state.workbookId, fieldId, staticItems]);

  // Search from backend
  useEffect(() => {
    if (!dialogOpen || !state.workbookId || !searchQuery) return;
    if (staticItems && staticItems.length > 0) return; // search local only

    const workbookId = state.workbookId;
    if (!workbookId) return;

    const timer = setTimeout(() => {
      const page = ++loadPageRef.current;
      setLoading(true);
      fetchFilterOptions(workbookId, fieldId, searchQuery, 1)
        .then((resp) => {
          if (loadPageRef.current !== page) return;
          setDynamicItems(resp.options);
          setTotalOptions(resp.total);
          setVisibleCount(PAGE_SIZE);
        })
        .catch(() => {})
        .finally(() => {
          if (loadPageRef.current === page) setLoading(false);
        });
    }, 300);
    return () => clearTimeout(timer);
  }, [searchQuery, dialogOpen, state.workbookId, fieldId, staticItems]);

  // Filter items based on search (for static items)
  const filteredItems = useMemo(() => {
    if (!searchQuery) return allItems;
    if (!staticItems || staticItems.length === 0) return allItems; // already searched on backend
    const q = searchQuery.toLowerCase();
    return allItems.filter((item) => item.toLowerCase().includes(q));
  }, [allItems, searchQuery, staticItems]);

  const visibleItems = useMemo(
    () => filteredItems.slice(0, visibleCount),
    [filteredItems, visibleCount]
  );

  const hasMore = visibleCount < filteredItems.length;

  const handleScroll = useCallback(
    (e: React.UIEvent<HTMLDivElement>) => {
      const { scrollTop, scrollHeight, clientHeight } = e.currentTarget;
      if (scrollHeight - scrollTop <= clientHeight * 1.2 && hasMore) {
        setVisibleCount((prev) => Math.min(prev + PAGE_SIZE, filteredItems.length));
      }
    },
    [hasMore, filteredItems.length]
  );

  const allowedSet = useMemo(() => new Set(allowed || []), [allowed]);
  const excludedSet = useMemo(() => new Set(excluded || []), [excluded]);

  const getItemState = (item: string): "allowed" | "excluded" | "neutral" => {
    if (excludedSet.has(item)) return "excluded";
    if (allowedSet.has(item)) return "allowed";
    return "neutral";
  };

  const toggleItem = (item: string) => {
    const current = getItemState(item);
    const newAllowed = new Set(allowedSet);
    const newExcluded = new Set(excludedSet);

    if (current === "neutral") {
      newAllowed.add(item);
    } else if (current === "allowed") {
      newAllowed.delete(item);
      newExcluded.add(item);
    } else {
      newExcluded.delete(item);
    }

    onChange(
      newAllowed.size > 0 ? Array.from(newAllowed) : null,
      newExcluded.size > 0 ? Array.from(newExcluded) : null
    );
  };

  const resetAll = () => onChange(null, null);

  const activeCount = (allowed?.length || 0) + (excluded?.length || 0);
  const isFiltering = activeCount > 0;
  const summary = isFiltering
    ? `${allowed?.length || 0} allowed, ${excluded?.length || 0} excluded`
    : `All`;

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
            <span className="text-muted-foreground truncate">{label}</span>
          </button>
        </DialogTrigger>
        <DialogContent className="max-w-[500px] max-h-[80vh] flex flex-col">
          <DialogHeader>
            <DialogTitle className="text-sm">
              Filter {label} ({allowed?.length || 0} allowed, {excluded?.length || 0} excluded)
            </DialogTitle>
          </DialogHeader>

          {/* Search input */}
          <div className="relative">
            <Search className="absolute left-2 top-1/2 -translate-y-1/2 h-3.5 w-3.5 text-muted-foreground" />
            <input
              type="text"
              placeholder={`Search ${label.toLowerCase()}...`}
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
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
              Reset All
            </button>
          </div>

          {/* Scrollable list */}
          <div className="flex-1 overflow-y-auto border rounded-md" onScroll={handleScroll}>
            {loading && filteredItems.length === 0 ? (
              <div className="flex items-center justify-center py-8 text-xs text-muted-foreground">
                Loading...
              </div>
            ) : filteredItems.length === 0 ? (
              <div className="flex items-center justify-center py-8 text-xs text-muted-foreground">
                No matches found
              </div>
            ) : (
              <div className="p-1 space-y-0.5">
                {visibleItems.map((item: string) => {
                  const itemState = getItemState(item);
                  return (
                    <button
                      key={item}
                      type="button"
                      onClick={() => toggleItem(item)}
                      className={`w-full text-left px-2 py-1.5 text-xs rounded-sm transition-colors flex items-center gap-2 ${
                        itemState === "allowed"
                          ? "bg-primary/10 text-primary"
                          : itemState === "excluded"
                            ? "bg-destructive/10 text-destructive line-through opacity-60"
                            : "hover:bg-muted"
                      }`}
                    >
                      {itemState === "allowed" && <Check className="h-3 w-3 shrink-0" />}
                      {itemState === "excluded" && <XCircle className="h-3 w-3 shrink-0" />}
                      {itemState === "neutral" && <Minus className="h-3 w-3 shrink-0 text-muted-foreground" />}
                      <span className="truncate">{item}</span>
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

          {/* Footer */}
          <div className="flex items-center justify-between pt-2 border-t text-[10px] text-muted-foreground">
            <span>
              {filteredItems.length} shown
              {totalOptions > 0 && filteredItems.length !== totalOptions && ` (${totalOptions} total)`}
            </span>
            <span>{allowed?.length || 0} allowed, {excluded?.length || 0} excluded</span>
          </div>
        </DialogContent>
      </Dialog>
    </div>
  );
}
