"use client";

import { RangeInput } from "./range-input";

interface CurrencyInputProps {
  min: number | null;
  max: number | null;
  defaultMin: number | null;
  defaultMax: number | null;
  onChange: (min: number | null, max: number | null) => void;
}

/**
 * Currency range text inputs with £ prefix.
 * Values constrained to >= 0, max 2dp.
 */
export function CurrencyInput({
  min,
  max,
  defaultMin,
  defaultMax,
  onChange,
}: CurrencyInputProps) {
  return (
    <RangeInput
      min={min}
      max={max}
      defaultMin={defaultMin}
      defaultMax={defaultMax}
      step={0.01}
      prefix="£"
      onChange={(newMin, newMax) => {
        // Clamp to >= 0, round to 2dp
        const clampedMin = newMin !== null ? Math.max(0, Math.round(newMin * 100) / 100) : null;
        const clampedMax = newMax !== null ? Math.max(0, Math.round(newMax * 100) / 100) : null;
        onChange(clampedMin, clampedMax);
      }}
    />
  );
}
