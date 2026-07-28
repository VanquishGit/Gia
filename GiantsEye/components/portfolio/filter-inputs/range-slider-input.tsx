"use client";

import { Slider } from "@/components/ui/slider";
import { Input } from "@/components/ui/input";
import { getRangeHeatmap, heatmapSliderClass } from "./slider-heatmap";

interface RangeSliderInputProps {
  min: number | null;
  max: number | null;
  domainMin: number;
  domainMax: number;
  step?: number;
  onChange: (min: number | null, max: number | null) => void;
}

/**
 * Standard dual-thumb range slider with min/max text inputs.
 * Used for bounded numeric ranges.
 */
export function RangeSliderInput({
  min,
  max,
  domainMin,
  domainMax,
  step = 1,
  onChange,
}: RangeSliderInputProps) {
  const currentMin = min ?? domainMin;
  const currentMax = max ?? domainMax;
  const range = domainMax - domainMin;
  const effectiveStep = step > 0 ? step : range / 100;
  const heatmap = getRangeHeatmap(currentMin, currentMax, domainMin, domainMax);

  return (
    <div className="space-y-1">
      <Slider
        value={[currentMin, currentMax]}
        min={domainMin}
        max={domainMax}
        step={effectiveStep}
        onValueChange={([lo, hi]) => onChange(lo, hi)}
        className={`w-full ${heatmapSliderClass}`}
        style={heatmap.sliderStyle}
      />
      <div className="flex gap-1.5 items-center">
        <Input
          type="number"
          value={min ?? ""}
          step={effectiveStep}
          placeholder={String(domainMin)}
          className="h-5 text-[10px] px-1.5 flex-1 transition-colors"
          style={heatmap.inputStyle}
          onChange={(e) => {
            const val = e.target.value === "" ? null : parseFloat(e.target.value);
            onChange(val, max);
          }}
        />
        <span className="text-[10px] text-muted-foreground">–</span>
        <Input
          type="number"
          value={max ?? ""}
          step={effectiveStep}
          placeholder={String(domainMax)}
          className="h-5 text-[10px] px-1.5 flex-1 transition-colors"
          style={heatmap.inputStyle}
          onChange={(e) => {
            const val = e.target.value === "" ? null : parseFloat(e.target.value);
            onChange(min, val);
          }}
        />
      </div>
    </div>
  );
}
