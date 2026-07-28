import type { CSSProperties } from "react";

export const heatmapSliderClass =
  "[&_[data-slot=slider-range]]:bg-[var(--slider-heatmap)]";

export function getRangeHeatmap(
  currentMin: number,
  currentMax: number,
  domainMin: number,
  domainMax: number,
) {
  const domainSpan = Math.max(0, domainMax - domainMin);
  const rangeSpan = Math.max(0, currentMax - currentMin);
  const rawSelectivity = domainSpan > 0 ? 1 - rangeSpan / domainSpan : 0;
  const selectivity = Math.max(0, Math.min(1, rawSelectivity));

  const hue = 130 - selectivity * 130;
  const saturation = 60 + selectivity * 20;
  const lightness = 45 + selectivity * 10;
  const solidColor = `hsl(${hue}, ${saturation}%, ${lightness}%)`;
  const softColor = `hsla(${hue}, ${saturation}%, ${lightness}%, 0.15)`;

  return {
    selectivity,
    sliderStyle: { "--slider-heatmap": solidColor } as CSSProperties,
    inputStyle: { backgroundColor: softColor } as CSSProperties,
  };
}
