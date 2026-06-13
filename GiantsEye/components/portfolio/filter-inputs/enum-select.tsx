"use client";

interface EnumSelectProps {
  value: string | null;
  options: string[];
  onChange: (value: string | null) => void;
}

/**
 * Segmented button group for enum selection.
 * `null` value = "All" (no filter applied).
 */
export function EnumSelect({ value, options, onChange }: EnumSelectProps) {
  const allOptions = ["All", ...options];

  return (
    <div className="flex flex-wrap gap-1">
      {allOptions.map((opt) => {
        const isAll = opt === "All";
        const active = isAll ? value === null : value === opt;
        return (
          <button
            key={opt}
            type="button"
            onClick={() => onChange(isAll ? null : opt)}
            className={`px-2 py-0.5 text-[10px] font-medium rounded-md border transition-colors ${
              active
                ? "bg-primary text-primary-foreground border-primary"
                : "bg-background text-muted-foreground border-border hover:bg-muted"
            }`}
          >
            {opt}
          </button>
        );
      })}
    </div>
  );
}
