"use client";

import { Slider } from "@/components/ui/slider";
import { Input } from "@/components/ui/input";
import { getRangeHeatmap, heatmapSliderClass } from "./slider-heatmap";

interface PctSliderInputProps {
  min: number | null;
  max: number | null;
  domainMin: number;
  domainMax: number;
  onChange: (min: number | null, max: number | null) => void;
}

/**
 * Percentage slider [0, 100] with % suffix, step 0.1.
 * Clamped to [0, 100].
 */
export function PctSliderInput({
  min,
  max,
  domainMin,
  domainMax,
  onChange,
}: PctSliderInputProps) {
  const lo = Math.max(0, domainMin);
  const hi = Math.min(100, domainMax);
  const currentMin = min ?? lo;
  const currentMax = max ?? hi;
  const heatmap = getRangeHeatmap(currentMin, currentMax, lo, hi);

  return (
    <div className="space-y-1">
      <Slider
        value={[currentMin, currentMax]}
        min={lo}
        max={hi}
        step={0.1}
        onValueChange={([a, b]) => onChange(a, b)}
        className={`w-full ${heatmapSliderClass}`}
        style={heatmap.sliderStyle}
      />
      <div className="flex gap-1.5 items-center">
        <div className="relative flex-1">
          <Input
            type="number"
            value={min ?? ""}
            step={0.1}
            min={lo}
            max={hi}
            placeholder={`${lo}`}
            className="h-5 text-[10px] px-1.5 pr-5 transition-colors"
            style={heatmap.inputStyle}
            onChange={(e) => {
              const val = e.target.value === "" ? null : Math.max(lo, Math.min(hi, parseFloat(e.target.value)));
              onChange(val, max);
            }}
          />
          <span className="absolute right-1.5 top-1/2 -translate-y-1/2 text-[9px] text-muted-foreground pointer-events-none">
            %
          </span>
        </div>
        <span className="text-[10px] text-muted-foreground">–</span>
        <div className="relative flex-1">
          <Input
            type="number"
            value={max ?? ""}
            step={0.1}
            min={lo}
            max={hi}
            placeholder={`${hi}`}
            className="h-5 text-[10px] px-1.5 pr-5 transition-colors"
            style={heatmap.inputStyle}
            onChange={(e) => {
              const val = e.target.value === "" ? null : Math.max(lo, Math.min(hi, parseFloat(e.target.value)));
              onChange(min, val);
            }}
          />
          <span className="absolute right-1.5 top-1/2 -translate-y-1/2 text-[9px] text-muted-foreground pointer-events-none">
            %
          </span>
        </div>
      </div>
    </div>
  );
}
