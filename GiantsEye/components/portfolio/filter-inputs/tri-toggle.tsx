"use client";

import { Check, Minus, X } from "lucide-react";

interface TriToggleProps {
  value: boolean | null;
  onChange: (value: boolean | null) => void;
  labels?: { include: string; any: string; exclude: string };
}

/**
 * Tri-state toggle: Include / Any / Exclude.
 * - `true` = Include (primary green)
 * - `null` = Any (neutral)
 * - `false` = Exclude (destructive red)
 */
export function TriToggle({
  value,
  onChange,
  labels = { include: "Yes", any: "Any", exclude: "No" },
}: TriToggleProps) {
  const options: Array<{ val: boolean | null; label: string; icon: React.ReactNode }> = [
    { val: true, label: labels.include, icon: <Check className="h-3 w-3" /> },
    { val: null, label: labels.any, icon: <Minus className="h-3 w-3" /> },
    { val: false, label: labels.exclude, icon: <X className="h-3 w-3" /> },
  ];

  return (
    <div className="flex rounded-md border overflow-hidden">
      {options.map((opt) => {
        const active = value === opt.val;
        const colorClass =
          opt.val === true
            ? active
              ? "bg-emerald-600 text-white"
              : "bg-background text-muted-foreground hover:bg-muted"
            : opt.val === false
              ? active
                ? "bg-destructive text-white"
                : "bg-background text-muted-foreground hover:bg-muted"
              : active
                ? "bg-primary text-primary-foreground"
                : "bg-background text-muted-foreground hover:bg-muted";
        return (
          <button
            key={String(opt.val)}
            type="button"
            onClick={() => onChange(opt.val)}
            className={`flex items-center gap-1 px-2 py-1 text-[11px] font-medium transition-colors flex-1 justify-center ${colorClass}`}
          >
            {opt.icon}
            {opt.label}
          </button>
        );
      })}
    </div>
  );
}
