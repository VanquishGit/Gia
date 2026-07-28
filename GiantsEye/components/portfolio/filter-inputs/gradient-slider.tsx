"use client";

import type { CSSProperties } from "react";
import { Slider } from "@/components/ui/slider";
import { Input } from "@/components/ui/input";
import { heatmapSliderClass } from "./slider-heatmap";

interface GradientSliderProps {
  min: number | null;
  max: number | null;
  domainMin: number;
  domainMax: number;
  onChange: (min: number | null, max: number | null) => void;
}

/**
 * Dual-thumb slider with red-yellow-green gradient track for [0,1] scores.
 * Scores near 0 = red (bad), 0.5 = yellow (moderate), 1.0 = green (good).
 */
export function GradientSlider({
  min,
  max,
  domainMin,
  domainMax,
  onChange,
}: GradientSliderProps) {
  const lo = Math.max(0, domainMin);
  const hi = Math.min(1, domainMax);
  const currentMin = min ?? lo;
  const currentMax = max ?? hi;
  const step = 0.01;

  // Calculate selectivity for heatmap
  const rangeSpan = currentMax - currentMin;
  const domainSpan = hi - lo;
  const selectivity = domainSpan > 0 ? 1 - (rangeSpan / domainSpan) : 0;
  
  // Heatmap color: green (0) → yellow (0.5) → red (1.0)
  const heatmapHue = 130 - selectivity * 130;
  const heatmapSat = 60 + selectivity * 20;
  const heatmapLight = 45 + selectivity * 10;
  const heatmapColor = `hsla(${heatmapHue}, ${heatmapSat}%, ${heatmapLight}%, 0.15)`;
  const heatmapRangeColor = `hsl(${heatmapHue}, ${heatmapSat}%, ${heatmapLight}%)`;

  const fmt = (v: number) => v.toFixed(2);

  return (
    <div className="space-y-1">
      <div className="relative">
        {/* Gradient background behind slider track */}
        <div
          className="absolute inset-y-0 left-0 right-0 rounded-full opacity-30 pointer-events-none"
          style={{
            background: `linear-gradient(to right, 
              hsl(0, 80%, 55%) 0%, 
              hsl(30, 90%, 55%) 30%, 
              hsl(50, 90%, 55%) 50%, 
              hsl(80, 70%, 45%) 70%, 
              hsl(130, 60%, 45%) 100%)`,
            height: "4px",
            top: "50%",
            transform: "translateY(-50%)",
          }}
        />
        <Slider
          value={[currentMin, currentMax]}
          min={lo}
          max={hi}
          step={step}
          onValueChange={([a, b]) => onChange(a, b)}
          className={`w-full relative z-10 ${heatmapSliderClass}`}
          style={{ "--slider-heatmap": heatmapRangeColor } as CSSProperties}
        />
      </div>
      <div className="flex gap-1.5 items-center">
        <Input
          type="number"
          value={min ?? ""}
          step={step}
          min={lo}
          max={hi}
          placeholder={fmt(lo)}
          className="h-5 text-[10px] px-1.5 flex-1 transition-colors"
          style={{ backgroundColor: heatmapColor }}
          onChange={(e) => {
            const val = e.target.value === "" ? null : Math.max(lo, Math.min(hi, parseFloat(e.target.value)));
            onChange(val, max);
          }}
        />
        <span className="text-[10px] text-muted-foreground">–</span>
        <Input
          type="number"
          value={max ?? ""}
          step={step}
          min={lo}
          max={hi}
          placeholder={fmt(hi)}
          className="h-5 text-[10px] px-1.5 flex-1 transition-colors"
          style={{ backgroundColor: heatmapColor }}
          onChange={(e) => {
            const val = e.target.value === "" ? null : Math.max(lo, Math.min(hi, parseFloat(e.target.value)));
            onChange(min, val);
          }}
        />
      </div>
    </div>
  );
}
