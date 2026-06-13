"use client";

import { useState, useEffect, useRef } from "react";
import { Input } from "@/components/ui/input";
import { Search, X } from "lucide-react";

interface SearchInputProps {
  value: string | null;
  matchMode: string | null;
  onChange: (query: string | null, matchMode: string) => void;
  placeholder?: string;
  debounceMs?: number;
  minChars?: number;
}

/**
 * Debounced text search input.
 * Fires onChange after `debounceMs` delay.
 * Requires min 2 chars before firing.
 * Supports match_mode: contains (default), exact, starts_with.
 */
export function SearchInput({
  value,
  matchMode,
  onChange,
  placeholder = "Search...",
  debounceMs = 300,
  minChars = 2,
}: SearchInputProps) {
  const [localValue, setLocalValue] = useState(value ?? "");
  const [localMode, setLocalMode] = useState(matchMode ?? "contains");
  const timerRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  useEffect(() => {
    setLocalValue(value ?? "");
  }, [value]);

  useEffect(() => {
    if (matchMode) setLocalMode(matchMode);
  }, [matchMode]);

  const scheduleUpdate = (query: string) => {
    if (timerRef.current) clearTimeout(timerRef.current);
    timerRef.current = setTimeout(() => {
      if (query.length >= minChars) {
        onChange(query, localMode);
      } else if (query.length === 0) {
        onChange(null, localMode);
      }
    }, debounceMs);
  };

  useEffect(() => {
    return () => {
      if (timerRef.current) clearTimeout(timerRef.current);
    };
  }, []);

  const modes: Array<{ key: string; label: string }> = [
    { key: "contains", label: "Contains" },
    { key: "starts_with", label: "Starts" },
    { key: "exact", label: "Exact" },
  ];

  return (
    <div className="space-y-1">
      <div className="relative">
        <Search className="absolute left-1.5 top-1/2 -translate-y-1/2 h-3 w-3 text-muted-foreground pointer-events-none" />
        <Input
          type="text"
          value={localValue}
          placeholder={placeholder}
          className="h-6 text-xs pl-6 pr-6"
          onChange={(e) => {
            setLocalValue(e.target.value);
            scheduleUpdate(e.target.value);
          }}
        />
        {localValue && (
          <button
            type="button"
            onClick={() => {
              setLocalValue("");
              onChange(null, localMode);
            }}
            className="absolute right-1.5 top-1/2 -translate-y-1/2 text-muted-foreground hover:text-foreground"
          >
            <X className="h-3 w-3" />
          </button>
        )}
      </div>
      <div className="flex gap-1">
        {modes.map((m) => (
          <button
            key={m.key}
            type="button"
            onClick={() => setLocalMode(m.key)}
            className={`px-1.5 py-0.5 text-[9px] rounded border transition-colors ${
              localMode === m.key
                ? "bg-primary/10 text-primary border-primary/30"
                : "text-muted-foreground border-border hover:bg-muted"
            }`}
          >
            {m.label}
          </button>
        ))}
      </div>
    </div>
  );
}
