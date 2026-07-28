"use client";

import { Slider } from "@/components/ui/slider";
import { Input } from "@/components/ui/input";
import { getRangeHeatmap, heatmapSliderClass } from "./slider-heatmap";

interface CurrencySliderInputProps {
  min: number | null;
  max: number | null;
  domainMin: number;
  domainMax: number;
  onChange: (min: number | null, max: number | null) => void;
}

/**
 * Dual-thumb slider with £-prefixed inputs, 2dp precision.
 */
export function CurrencySliderInput({
  min,
  max,
  domainMin,
  domainMax,
  onChange,
}: CurrencySliderInputProps) {
  const currentMin = min ?? domainMin;
  const currentMax = max ?? domainMax;
  const range = domainMax - domainMin;
  const step = range > 0 ? Math.max(0.01, range / 200) : 0.01;
  const heatmap = getRangeHeatmap(currentMin, currentMax, domainMin, domainMax);

  return (
    <div className="space-y-1">
      <Slider
        value={[currentMin, currentMax]}
        min={domainMin}
        max={domainMax}
        step={step}
        onValueChange={([lo, hi]) =>
          onChange(Math.round(lo * 100) / 100, Math.round(hi * 100) / 100)
        }
        className={`w-full ${heatmapSliderClass}`}
        style={heatmap.sliderStyle}
      />
      <div className="flex gap-1.5 items-center">
        <div className="relative flex-1">
          <span className="absolute left-1 top-1/2 -translate-y-1/2 text-[9px] text-muted-foreground pointer-events-none">
            £
          </span>
          <Input
            type="number"
            value={min ?? ""}
            step={0.01}
            min={0}
            placeholder={domainMin.toFixed(2)}
            className="h-5 text-[10px] pl-3.5 pr-1 transition-colors"
            style={heatmap.inputStyle}
            onChange={(e) => {
              const val = e.target.value === "" ? null : Math.max(0, parseFloat(e.target.value));
              onChange(val !== null ? Math.round(val * 100) / 100 : null, max);
            }}
          />
        </div>
        <span className="text-[10px] text-muted-foreground">–</span>
        <div className="relative flex-1">
          <span className="absolute left-1 top-1/2 -translate-y-1/2 text-[9px] text-muted-foreground pointer-events-none">
            £
          </span>
          <Input
            type="number"
            value={max ?? ""}
            step={0.01}
            min={0}
            placeholder={domainMax.toFixed(2)}
            className="h-5 text-[10px] pl-3.5 pr-1 transition-colors"
            style={heatmap.inputStyle}
            onChange={(e) => {
              const val = e.target.value === "" ? null : Math.max(0, parseFloat(e.target.value));
              onChange(min, val !== null ? Math.round(val * 100) / 100 : null);
            }}
          />
        </div>
      </div>
    </div>
  );
}
