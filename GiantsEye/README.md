# GiantsEye — Portfolio Construction & Market Analysis

GiantsEye is the frontend interface for the PCM (Portfolio Construction Model) Engine. It provides a complete workflow for Amazon wholesale FBA portfolio analysis: uploading ranked ASIN workbooks, applying granular filters, building optimal brand portfolios, and exporting styled reports.

## Quick Start

```bash
# 1. Start the PCM Engine backend
cd ../pcmEngine
pip install -e .
uvicorn pcm_engine.main:app --reload --port 8000

# 2. Start GiantsEye
cd ../GiantsEye
npm install
npm run dev
# → http://localhost:3000
```

## Architecture

```
GiantsEye/
├── app/                      # Next.js App Router pages
│   ├── layout.tsx            # Root layout with sidebar + dark mode
│   ├── page.tsx              # Dashboard home
│   ├── portfolio/            # Portfolio builder (main feature)
│   │   ├── page.tsx          # FilterProvider wrapper
│   │   └── PortfolioBuilder.tsx  # Main orchestrator
│   ├── docs/                 # In-app documentation
│   ├── exports/              # Export history
│   └── settings/             # Application settings
├── components/
│   ├── portfolio/            # Portfolio-specific components
│   │   ├── file-upload-panel.tsx   # Drag-and-drop file upload
│   │   ├── filter-panel.tsx        # Full filter UI with collapsible sections
│   │   ├── results-panel.tsx       # Collapsible portfolio preview + drill-down
│   │   └── build-loader.tsx        # Multi-step progress indicator
│   ├── app-sidebar.tsx       # shadcn Sidebar with navigation
│   ├── theme-provider.tsx    # next-themes dark mode provider
│   ├── theme-toggle.tsx      # Light/Dark/System theme toggle
│   └── ui/                   # shadcn component library
├── contexts/
│   └── FilterContext.tsx     # Global filter state management (useReducer)
├── lib/
│   ├── api.ts                # Typed API client for pcmEngine
│   ├── types.ts              # TypeScript types mirroring Pydantic schemas
│   ├── nav-links.ts          # Sidebar navigation configuration
│   └── utils.ts              # Utility functions (cn, etc.)
└── hooks/
    └── use-mobile.ts         # Mobile detection hook
```

## Features

### Filter Panel
Every available parameter from the PCM Engine is exposed as a filter:

- **Budget Filters** (elevated section): Budget, MOQ, Discount Rate, Max Concentration %
- **Grouping & Presentation**: Portfolio Level (Root/Sub), Presentation Mode (Brand/ASIN)
- **Include Filters**: Allowlist categories and brands
- **Exclude Filters**: Blocklist categories, brands, ASINs, variation families, approval statuses
- **Ranked Products Metrics**: All numeric columns from the workbook (min/max ranges)
- **Brand Analysis Metrics**: Brand-level scoring parameters
- **Category Metrics**: Market/category-level parameters

### Live Counts
Brand Count and ASIN Count indicators update immediately as filters change, showing how many items remain after applying current filter configuration.

### Save/Load Presets
- **Save**: Opens a dialog to name and persist filter configuration to localStorage
- **Load**: Select from saved presets via dropdown
- **Delete**: Remove a saved preset

### Reset Behaviour
- **No active preset**: Clears all filters to default values
- **Active preset loaded**: Resets back to the preset's saved values

### Portfolio Building
Uses `MultiStepLoader` to show real-time progress through:
1. Filter validation
2. Hard exclusion filtering
3. Parameter range filtering
4. Category universe grouping
5. Brand scoring
6. Brand ranking
7. Greedy portfolio selection
8. Budget calculation
9. Summary generation

### Portfolio Preview
- Collapsible/expandable portfolio cards
- **Brand view**: Brands with expandable ASIN rows showing individual metrics
- **ASIN view**: Flat ASIN list with Brand as a data column
- Drill into individual ASINs to see all metrics

### XLSX Export
Styled workbook with:
1. **Summary sheet**: All portfolio summaries with conditional score formatting
2. **Per-portfolio sheets**: Breakdown section + selected brands/ASINs
3. Layout adapts to presentation mode (brand-nested vs ASIN-flat)

### Dark Mode
Toggle between Light, Dark, and System themes. Implemented via `next-themes` following the shadcn guide. Theme persists across sessions.

### Sidebar Navigation
shadcn `Sidebar` component with collapsible navigation. Links configured in `lib/nav-links.ts` for easy maintenance.

## Development Rules

1. **Components**: Use shadcn/ui components exclusively. Do not install alternative component libraries.
2. **State**: All filter state lives in `FilterContext.tsx`. No prop drilling.
3. **Types**: Mirror pcmEngine Pydantic schemas in `lib/types.ts`. Keep in sync.
4. **API**: All backend calls go through `lib/api.ts` via the Next.js rewrite proxy.
5. **Styling**: Tailwind CSS with shadcn design tokens. Use `cn()` for conditional classes.
6. **Dark mode**: Use `bg-background`, `text-foreground`, `text-muted-foreground` etc. — never hardcode colours.
7. **Navigation**: Add new pages by adding entries to `lib/nav-links.ts`.
8. **File size**: Keep components under 300 lines. Split into sub-components when approaching this limit.

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `PCM_ENGINE_URL` | `http://localhost:8000` | Backend API URL |

## Tech Stack

- Next.js 16 (App Router, Turbopack)
- React 19
- TypeScript 5
- Tailwind CSS 4
- shadcn/ui (radix-nova style)
- next-themes (dark mode)
- motion (animations)
- lucide-react (icons)
