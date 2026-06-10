Project: PCM Portfolio Builder (Next.js + TypeScript)

Overview
- Goal: build a strict-TypeScript Next.js UI and light backend that ingests an `asinRanking` XLSX export (e.g. run-6.xlsx), lets a user filter/tune parameters in an interactive UI, constructs portfolio definitions (grouped by root or sub-category, then by brand or product), and produces a styled XLSX output with the constructed portfolios.
- Input: exported ranked workbook such as [exports/run-6.xlsx](exports/run-6.xlsx)
- Output: exports/<run>-portfolios.xlsx (styled to match existing outputs)

High-level architecture
- Frontend: Next.js (app/router) + TypeScript (strict mode) + shadcn UI primitives and Tailwind.
- Backend/API: Next.js API routes (or small serverless functions) that implement the PCM engine and XLSX import/export endpoints.
- XLSX engine: use `exceljs` (recommended) or `sheetjs` (`xlsx`) to read existing styles, parse data, and write styled output.
- Storage: ephemeral workspace files (uploads) and output files saved under `exports/`.

Data model (TypeScript types)
- Keep types strict and shared between server and client where possible.

Example types (concise):

- `RankedProduct`
  - `asin: string`
  - `title: string`
  - `brand?: string`
  - `rootCategory: string`
  - `subCategory?: string`
  - `score: number`
  - `metrics: Record<string, number | string>` (all other numeric/features present in the Ranked Products sheet)

- `ParameterSpec`
  - `key: string` (metric key)
  - `min?: number`
  - `max?: number`
  - `weight?: number` (for ranking within allowed set)

- `PortfolioDefinition`
  - `groupBy: 'root' | 'sub'`
  - `withinGroup: 'brand' | 'product'`
  - `includeAsins?: string[]`
  - `excludeAsins?: string[]`
  - `parameters: ParameterSpec[]`
  - `perGroupLimits?: { budget?: number; maxProducts?: number }

UI features
- Upload / select a run XLSX (show basic preview: number rows, sample columns).
- Global controls:
  - Choose grouping level: `Root` or `Sub` category.
  - Choose inside-group aggregator: `Brand` or `Product`.
  - Global min/max parameter constraints and per-parameter weight sliders.
- Per-group controls (collapsible):
  - Override min/max for parameters for that group.
  - Include/Exclude specific ASINs or Brands.
  - Quick actions: auto-pick top N brands/products by chosen metric.
- Table view: paginated, sortable table of Ranked Products with inline include/exclude toggles and parameter tuning columns.
- Live-preview: estimated portfolio metrics (count, expected sales, spend, etc.) as tuning changes.

PCM engine responsibilities
- Parse the `RankedProducts` sheet into `RankedProduct[]` using strict parsing and validation.
- For each group (root/sub):
  - Filter products by parameter constraints and include/exclude lists.
  - Rank remaining items by a composite score (user-specified weights or default `score` field).
  - Select top brand/products subject to per-group limits (budget, item counts).
  - Produce portfolio rows: group header, brand/product rows, and selected ASIN rows.
- Compute aggregate metrics for each portfolio (sums, averages, coverage percentages).

XLSX output and styling
- Use `exceljs` to write XLSX with styling that follows the existing outputs in [exports/](exports/).
- Keep sheets similar: `Portfolio Summary`, `Portfolio Details` (per ASIN), and an optional `Diagnostics` sheet.
- Apply highlight color for blocked or manually excluded ASINs to match current `Not Eligible` fill used in `approval.py`.

Integration points with current repo
- Read exports from `asinRanking/exports` (e.g. [exports/run-6.xlsx](exports/run-6.xlsx)).
- Write output into `asinRanking/exports/run-6-portfolios.xlsx` with consistent naming.
- Share parsing code and types with existing Python pipeline by agreeing on a JSON exchange format if needed.

Developer workflow and strict typing
- Create a shared `types/` folder with TypeScript interfaces used by both client components and API routes.
- Enable `tsconfig.json` strict options: `strict: true`, `noImplicitAny`, `exactOptionalPropertyTypes`.
- Use `zod` or `superstruct` for runtime validation of uploaded XLSX rows before casting into typed structures.

Tooling and libs (suggested)
- Next.js (latest stable) with `app` router and `typescript` template.
- `exceljs` for XLSX read/write (preserves styles better than sheetjs for writing).
- `shadcn/ui` + Tailwind CSS for UI primitives.
- `zod` for data validation.
- `react-query` or `swr` for server state.
- `vitest` + `@testing-library/react` for frontend tests; `jest` or `vitest` for API tests.

Example folder layout (inside the folder you described)
- `web/` (Next.js app)
  - `app/` (pages and layout)
  - `components/` (shadcn components and custom controls)
  - `types/` (shared TS types)
  - `lib/xlsx.ts` (Excel read/write helpers using exceljs)
  - `app/api/portfolio/route.ts` (API route implementing PCM engine)
- `server/` (optional, if you want separate Node service)
- `scripts/` (helpers: convert-run-to-json, sample-run-loader)

Next steps I can take for you
- Scaffold `web/` Next.js TypeScript project with `tsconfig` strict settings and `shadcn` integration.
- Implement the `types/` and a small `lib/xlsx.ts` that reads `Ranked Products` and returns typed `RankedProduct[]`.
- Build a minimal UI page with a file upload, column preview, and a parameter slider control connected to a mock PCM API.

If you'd like, I can scaffold the project files now (Next.js app + `types/` + basic XLSX parser) and implement a small demo that reads `asinRanking/exports/run-6.xlsx` and shows a preview table. Tell me which step you want me to start with.
