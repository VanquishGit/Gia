"use client";

interface PercentileButtonsProps {
  onSetMin: (value: number) => void;
  onSetMax: (value: number) => void;
  p5?: number | null;
  p25?: number | null;
  p50?: number | null;
  p75?: number | null;
  p95?: number | null;
}

/**
 * Quick-set buttons for percentile values [p5] [p25] [p50] [p75] [p95].
 * Clicking sets the min or max of the range to the percentile value.
 */
export function PercentileButtons({
  onSetMin,
  onSetMax,
  p5,
  p25,
  p50,
  p75,
  p95,
}: PercentileButtonsProps) {
  const buttons: Array<{ label: string; value: number | null | undefined; position: "min" | "max" }> = [
    { label: "p5", value: p5, position: "min" },
    { label: "p25", value: p25, position: "min" },
    { label: "p50", value: p50, position: "min" },
    { label: "p75", value: p75, position: "max" },
    { label: "p95", value: p95, position: "max" },
  ];

  const available = buttons.filter((b) => b.value !== null && b.value !== undefined);
  if (available.length === 0) return null;

  return (
    <div className="flex gap-1 flex-wrap">
      {available.map((b) => (
        <button
          key={b.label}
          type="button"
          onClick={() => {
            if (b.value === null || b.value === undefined) return;
            if (b.position === "min") onSetMin(b.value);
            else onSetMax(b.value);
          }}
          className="px-1.5 py-0.5 text-[9px] font-medium rounded border border-border bg-background text-muted-foreground hover:bg-muted hover:text-foreground transition-colors"
          title={`Set ${b.position} to ${b.label} = ${b.value?.toFixed(2)}`}
        >
          {b.label}
        </button>
      ))}
    </div>
  );
}
