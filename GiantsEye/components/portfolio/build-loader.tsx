"use client";

import { MultiStepLoader } from "@/components/ui/multi-step-loader";

const PORTFOLIO_BUILD_STEPS = [
  { text: "Validating filter configuration…" },
  { text: "Applying hard exclusion filters…" },
  { text: "Applying parameter range filters…" },
  { text: "Grouping products into category universes…" },
  { text: "Computing brand scores…" },
  { text: "Ranking brands within each portfolio…" },
  { text: "Running greedy portfolio selection…" },
  { text: "Calculating budget utilisation…" },
  { text: "Generating portfolio summaries…" },
  { text: "Finalising results…" },
];

export function BuildLoader({ loading }: { loading: boolean }) {
  return (
    <MultiStepLoader
      loadingStates={PORTFOLIO_BUILD_STEPS}
      loading={loading}
      duration={1200}
      loop={false}
    />
  );
}
