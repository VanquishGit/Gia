import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

const sections = [
  {
    title: "1. Getting Started",
    content: `Upload a ranked ASIN workbook (.xlsx) from the asinRanking pipeline via the Portfolio Builder page. The system automatically detects sheets (Ranked Products, Brand Analysis, Brand Drilldown, Category Metrics) and extracts all numeric parameters as filterable metrics.`,
  },
  {
    title: "2. Budget Filters",
    content: `Budget (£): Total investment budget per portfolio category. MOQ: Minimum order quantity per ASIN. Discount Rate: Expected wholesale discount (0-1). Max Concentration %: Maximum budget share any single brand can consume.`,
  },
  {
    title: "3. Grouping & Presentation",
    content: `Portfolio Level — Root Category groups products by top-level category; Subcategory creates finer-grained portfolios. Presentation — Brand mode nests ASINs under brands for brand-focused analysis; ASIN mode shows a flat ranked list with brand as a column.`,
  },
  {
    title: "4. Include/Exclude Filters",
    content: `Include filters are allowlists: only matching items pass through. Exclude filters are blocklists: matching items are removed. Excludes take priority if a value appears in both. Filters available: Categories, Brands, ASINs, Variation Families, Approval Status.`,
  },
  {
    title: "5. Parameter Range Filters",
    content: `Every numeric column from Ranked Products, Brand Analysis, Brand Drilldown, and Category Metrics is exposed as a min/max range filter. Parameters are auto-categorised into Product Metrics, Brand Metrics, and Category Metrics sections. Modified ranges are highlighted with a coloured border.`,
  },
  {
    title: "6. Live Counts",
    content: `The Brand Count and ASIN Count indicators in the filter toolbar update in real-time as filters change. Zero counts indicate contradictory or impossible filter combinations.`,
  },
  {
    title: "7. Save & Reset Filters",
    content: `Save: Opens a dialog to name and persist the current filter configuration to browser localStorage. Load: Select a saved preset from the dropdown. Reset with no preset: clears all filters to defaults. Reset with active preset: resets to the loaded preset values.`,
  },
  {
    title: "8. Building a Portfolio",
    content: `Click "Build Portfolio" to send the current filter/construction configuration to the PCM Engine. Progress is shown via a multi-step loader. The engine: 1) Applies exclusion filters, 2) Applies parameter ranges, 3) Groups into category universes, 4) Scores brands, 5) Greedy-selects optimal brands within budget constraints.`,
  },
  {
    title: "9. Portfolio Preview",
    content: `Results appear as collapsible portfolio cards. Each card shows summary metrics (score, brands, products, cost, budget utilisation). In Brand view, click a brand row to expand and see individual ASINs with their metrics. In ASIN view, ASINs appear as flat rows.`,
  },
  {
    title: "10. XLSX Export",
    content: `The export generates a styled workbook with: A Summary sheet with all portfolio summaries. Individual sheets per portfolio containing portfolio breakdown, selected brands/ASINs, and their metrics. Layout adapts to the selected presentation mode.`,
  },
  {
    title: "11. Dark Mode",
    content: `Toggle between Light, Dark, and System themes via the sidebar footer or Settings page. The theme preference persists across sessions.`,
  },
];

export default function DocsPage() {
  return (
    <div className="flex flex-1 flex-col p-8 max-w-3xl mx-auto w-full space-y-4">
      <h1 className="text-2xl font-bold">Documentation</h1>
      <p className="text-muted-foreground">
        Complete guide to using GiantsEye Portfolio Construction &amp; Market Analysis.
      </p>
      {sections.map((s) => (
        <Card key={s.title}>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm">{s.title}</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-sm text-muted-foreground whitespace-pre-line">{s.content}</p>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
