"use client";

import { Input } from "@/components/ui/input";

interface RangeInputProps {
  min: number | null;
  max: number | null;
  defaultMin: number | null;
  defaultMax: number | null;
  step?: number | "any";
  onChange: (min: number | null, max: number | null) => void;
  prefix?: string;
  suffix?: string;
}

/**
 * Paired min/max text inputs for numeric ranges.
 * Used when a slider is not appropriate (large/unbounded domains).
 */
export function RangeInput({
  min,
  max,
  defaultMin,
  defaultMax,
  step = "any",
  onChange,
  prefix,
  suffix,
}: RangeInputProps) {
  const displayMin = min ?? defaultMin ?? "";
  const displayMax = max ?? defaultMax ?? "";

  return (
    <div className="flex items-center gap-1.5">
      <div className="relative flex-1">
        {prefix && (
          <span className="absolute left-1.5 top-1/2 -translate-y-1/2 text-[10px] text-muted-foreground pointer-events-none">
            {prefix}
          </span>
        )}
        <Input
          type="number"
          value={displayMin}
          step={step}
          placeholder={defaultMin !== null ? String(defaultMin) : "Min"}
          className={`h-6 text-xs ${prefix ? "pl-4 pr-1" : "px-1.5"}`}
          onChange={(e) => {
            const val = e.target.value === "" ? null : parseFloat(e.target.value);
            onChange(val, max);
          }}
        />
        {suffix && (
          <span className="absolute right-1.5 top-1/2 -translate-y-1/2 text-[10px] text-muted-foreground pointer-events-none">
            {suffix}
          </span>
        )}
      </div>
      <span className="text-[10px] text-muted-foreground shrink-0">–</span>
      <div className="relative flex-1">
        {prefix && (
          <span className="absolute left-1.5 top-1/2 -translate-y-1/2 text-[10px] text-muted-foreground pointer-events-none">
            {prefix}
          </span>
        )}
        <Input
          type="number"
          value={displayMax}
          step={step}
          placeholder={defaultMax !== null ? String(defaultMax) : "Max"}
          className={`h-6 text-xs ${prefix ? "pl-4 pr-1" : "px-1.5"}`}
          onChange={(e) => {
            const val = e.target.value === "" ? null : parseFloat(e.target.value);
            onChange(min, val);
          }}
        />
        {suffix && (
          <span className="absolute right-1.5 top-1/2 -translate-y-1/2 text-[10px] text-muted-foreground pointer-events-none">
            {suffix}
          </span>
        )}
      </div>
    </div>
  );
}
