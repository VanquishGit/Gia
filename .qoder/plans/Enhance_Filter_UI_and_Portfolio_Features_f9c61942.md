# Enhance Filter UI and Portfolio Features

## Completion Status

- [x] Task 1: Simplified include/exclude filter UI with product counts.
- [x] Task 2: Added selectivity heatmap styling to range, currency, percentage, and score sliders.
- [x] Task 3: Added backend/frontend dynamic numeric max value support.
- [x] Task 4: Confirmed brand competition metrics use averages.
- [x] Task 5: Added floating filter preview dock.
- [x] Task 6: Hid Heavy Item in brand presentation mode.
- [x] Task 7: Added brand-context identity tooltips/help.
- [x] Task 8: Set multi-step loader minimum duration to 5 seconds.
- [x] Task 9: Added reusable ASIN click-to-copy behavior.
- [x] Task 10: Exposed Winner Count as ASIN `max_sellers_90d`.
- [x] Task 11: Added export portfolio title support and title truncation.
- [x] Task 12: Displayed approval status in UI and XLSX export.
- [x] Task 13: Improved brand separation in XLSX export.

Verification:
- `npm.cmd exec tsc -- --noEmit` passes.
- Current-schema export smoke passes and produces a readable XLSX.
- `python -m pytest` still has pre-existing failures in schema-version compatibility, boolean missing handling, and greedy selection behavior.
- `npm.cmd run lint` still has pre-existing project lint errors outside this plan.

## Task 1: Simplify Include/Exclude Filter UI with Brand/Product Counts

**Goal**: Remove "include/exclude" toggle pattern. Start with all items included, users click to exclude. Show product counts next to brands.

### 1.1 Update FilterMultiSelect Component
**File**: `GiantsEye/components/portfolio/filter-multi-select.tsx`

- Remove the three-state toggle (neutral → allowed → excluded → neutral)
- Replace with two-state toggle (included → excluded → included)
- Remove `hasAllow` prop - all filters work as "exclude-only"
- Remove allow/exclude action buttons, keep only "Reset" (clears all exclusions)
- Add product count display next to each brand/item in the selector

**Changes**:
```typescript
// Remove allowField prop, rename excludeField to field
// getItemState becomes simpler: "excluded" or "included"
// toggleItem cycles: included → excluded → included

// For brand counts, need to pass a count map:
interface FilterMultiSelectProps {
  items: string[];
  excluded: Set<string>;
  field: SetField;
  label: string;
  itemCounts?: Record<string, number>; // brand → product count
}
```

**Dialog title**: Change from "Filter {label} ({allowed} allowed, {excluded} excluded)" to "Filter {label} ({excluded} excluded)"

**Summary badge**: Change from "X allowed, Y excluded" to "Y excluded" or "All {total}"

### 1.2 Update Parent Component
**File**: `GiantsEye/components/portfolio/filter-sections/allow-block-filters.tsx`

- Update FilterMultiSelect calls to remove `allowField`, `allowed`, `hasAllow` props
- Pass brand/product counts from `state.fileMetadata` option fields

### 1.3 Update FilterContext
**File**: `GiantsEye/contexts/FilterContext.tsx`

- Keep `allowCategories` and `allowBrands` for backward compatibility but stop using them in UI
- Default behavior: everything included unless explicitly in `exclude*` sets

---

## Task 2: Add Heatmap Visualization to Scoring & Ranking Sliders

**Goal**: Visual heat map on slider tracks and input fields showing selectivity level (red = very selective/restrictive).

### 2.1 Enhance GradientSlider with Heatmap
**File**: `GiantsEye/components/portfolio/filter-inputs/gradient-slider.tsx`

Add heatmap logic:
- Calculate selectivity: how far the range is from the full domain
- Narrower range = more selective = more red
- Apply heatmap color to:
  1. The selected range portion of the slider track
  2. The input field backgrounds
  
**Heatmap formula**:
```typescript
const rangeSpan = currentMax - currentMin;
const domainSpan = domainMax - domainMin;
const selectivity = 1 - (rangeSpan / domainSpan); // 0 = no selectivity, 1 = max selectivity
```

**Color mapping** (HSL):
- selectivity 0.0 → green (130, 60%, 45%)
- selectivity 0.5 → yellow (50, 90%, 55%)
- selectivity 1.0 → red (0, 80%, 55%)

**Apply to inputs**:
```typescript
const heatmapColor = `hsl(${130 - selectivity * 130}, ${60 + selectivity * 20}%, ${45 + selectivity * 10}%)`;
// Apply as background with opacity to input fields
```

### 2.2 Apply to Other Slider Components
**Files**:
- `GiantsEye/components/portfolio/filter-inputs/range-slider.tsx`
- `GiantsEye/components/portfolio/filter-inputs/currency-slider.tsx`
- `GiantsEye/components/portfolio/filter-inputs/pct-slider.tsx`

Add same heatmap logic to all range-based slider components.

---

## Task 3: Replace Hardcoded Max Values with Dataset Actuals

**Goal**: Use actual maximum values from the dataset instead of hardcoded values for demand metrics.

### 3.1 Backend: Include Max Values in Metadata
**File**: `pcmEngine/src/pcm_engine/api/routes_workbooks.py`

In the workbook parsing response, add actual max values for:
- `monthly_sales`: max value in dataset
- `sales_rank_drops_90d`: max value in dataset
- `rating_count`: max value in dataset

**Schema Update**:
**File**: `pcmEngine/src/pcm_engine/schemas/workbook.py`

```python
class ColumnMetadata(BaseModel):
    # ... existing fields ...
    numeric_max_values: dict[str, float] = {}  # field_id → max value
```

**Implementation**: During workbook parsing, compute max values for these specific fields and include in response.

### 3.2 Frontend: Use Dynamic Max Values
**File**: `GiantsEye/lib/filter-metadata.ts`

Update filter definitions to accept null domain max, which will be filled from metadata:

```typescript
def("monthly_sales", "Monthly Sales", "range_numeric", [0, null], ...),
def("rank_drops_90d", "Rank Drops 90d", "range_numeric", [0, null], ...),
```

**File**: `GiantsEye/contexts/FilterContext.tsx` or `GiantsEye/components/portfolio/filter-inputs/filter-field-row.tsx`

When rendering sliders, if `domainMax` is null, look up the actual max from `state.fileMetadata.numeric_max_values[field_id]`.

---

## Task 4: Confirm Brand Presentation Uses Averages in Competition

**Answer**: **YES**, brand presentation uses averages for competition metrics.

**Evidence** from `pcmEngine/src/pcm_engine/core/brand_scoring.py` line 62-64:
```python
comp_scores = [p.get("competition_score") for p in brand_products]
comp_scores_f = [float(x) for x in comp_scores if x is not None and str(x) != ""]
accessibility = mean(comp_scores_f) if comp_scores_f else 0.5
```

The `accessibility` factor (competition accessibility for brands) is computed as the **mean** of all product competition scores within the brand. This is correct and should remain as-is.

---

## Task 5: Add Floating Dock for ASIN & Brand Filter Preview

**Goal**: Sticky preview bar at bottom-center showing current filter counts, using floating-dock primitive.

### 5.1 Create FilterPreviewDock Component
**New File**: `GiantsEye/components/portfolio/filter-preview-dock.tsx`

Create a floating dock component that:
- Shows at bottom-center of page (fixed position)
- Displays current match counts (brands/ASINs)
- Has blurred/translucent background
- Uses `motion` animations from the existing floating-dock

**Implementation**:
```typescript
import { useFilter } from "@/contexts/FilterContext";
import { Package, Tags } from "lucide-react";

export function FilterPreviewDock() {
  const { matchCounts, matchCountsLoading, state } = useFilter();
  
  if (!state.fileMetadata) return null;
  
  return (
    <motion.div
      className="fixed bottom-6 left-1/2 -translate-x-1/2 z-50"
      // ... backdrop blur, rounded bg, shadow
    >
      <div className="flex items-center gap-4 px-4 py-2">
        <div className="flex items-center gap-2">
          <Package className="h-4 w-4" />
          <span className="text-sm font-medium">{matchCounts.brands}</span>
          <span className="text-xs text-muted-foreground">brands</span>
        </div>
        <Separator orientation="vertical" className="h-4" />
        <div className="flex items-center gap-2">
          <Tags className="h-4 w-4" />
          <span className="text-sm font-medium">{matchCounts.asins}</span>
          <span className="text-xs text-muted-foreground">ASINs</span>
        </div>
      </div>
    </motion.div>
  );
}
```

### 5.2 Integrate into Portfolio Page
**File**: `GiantsEye/app/portfolio/page.tsx`

Add `<FilterPreviewDock />` at the root level of the page (outside scrollable containers).

---

## Task 6: Hide Heavy Item Risk Flag in Brand Presentation

**Goal**: Hide "Heavy Item" filter when brand group mode is selected.

### 6.1 Conditional Filter Rendering
**File**: `GiantsEye/components/portfolio/filter-inputs/filter-field-row.tsx`

Add check for `heavy_item` field:
```typescript
// At the start of renderInput():
if (fieldId === "heavy_item" && state.groupMode === "brand") {
  return null; // Don't render heavy item filter for brand view
}
```

**Alternative**: Filter it out in `getAsinFilterGroups()` in `filter-metadata.ts` based on context, but component-level check is simpler.

---

## Task 7: Explain Product Identity Fields (Especially for Brand Presentation)

**Goal**: Add tooltips/explanations for product identity fields to clarify what they mean in brand context.

### 7.1 Update Filter Metadata with Better Tooltips
**File**: `GiantsEye/lib/filter-metadata.ts`

Update identity group tooltips (lines ~110-120):

```typescript
def("asin", "ASIN", "multiselect", ... , "Amazon Standard Identification Number. In brand view, shows all ASINs belonging to the brand"),
def("title", "Title", "text_search", ... , "Product title. In brand view, search filters products across all brand ASINs"),
def("brand", "Brand", "multiselect", ... , "Brand name. In brand view, this shows the parent brand being analyzed"),
def("category", "Categories", "multiselect", ... , "Root category. In brand view, shows all categories the brand operates in"),
def("subcategory", "Subcategories", "multiselect", ... , "Best subcategory per product. In brand view, shows brand's subcategory footprint"),
def("product_family", "Product Family", "multiselect", ... , "Product family grouping. In brand view, shows families within the brand"),
def("variation_family", "Variation Family", "multiselect", ... , "Variation parent ASIN. In brand view, shows variation families owned by the brand"),
```

### 7.2 Add Contextual Help Text in Filter Panel
**File**: `GiantsEye/components/portfolio/filter-panel.tsx`

When rendering identity section, add a small info banner:
```typescript
{state.groupMode === "brand" && (
  <div className="text-[10px] text-muted-foreground bg-muted/50 p-1.5 rounded mb-2">
    Showing identity fields aggregated across all products in each brand
  </div>
)}
```

---

## Task 8: Add 5-Second Minimum Delay to Multi-Step Loader

**Goal**: Ensure loader shows for at least 5 seconds for visual effect.

### 8.1 Update Build Loader
**File**: `GiantsEye/components/portfolio/build-loader.tsx`

```typescript
// Track when loading started
const loadingStartTime = useRef<number>(0);

// When triggering load:
loadingStartTime.current = Date.now();

// When checking if loading is complete:
const elapsed = Date.now() - loadingStartTime.current;
const minDuration = 5000; // 5 seconds
const shouldContinueLoading = elapsed < minDuration || actualLoading;

<MultiStepLoader
  loadingStates={steps}
  loading={shouldContinueLoading}
  duration={1500} // time per step
/>
```

**Alternative approach** (simpler): Add `minDuration` prop to MultiStepLoader:
**File**: `GiantsEye/components/ui/multi-step-loader.tsx`

```typescript
export const MultiStepLoader = ({
  loadingStates,
  loading,
  duration = 2000,
  loop = true,
  minDuration = 5000, // NEW
}: ...) => {
  const [effectiveLoading, setEffectiveLoading] = useState(false);
  const startTime = useRef<number>(0);
  
  useEffect(() => {
    if (loading && !startTime.current) {
      startTime.current = Date.now();
    }
    
    if (!loading && startTime.current) {
      const elapsed = Date.now() - startTime.current;
      if (elapsed < minDuration) {
        const timeout = setTimeout(() => {
          setEffectiveLoading(false);
          startTime.current = 0;
        }, minDuration - elapsed);
        return () => clearTimeout(timeout);
      } else {
        setEffectiveLoading(false);
        startTime.current = 0;
      }
    } else {
      setEffectiveLoading(loading);
    }
  }, [loading, minDuration]);
  
  // Use effectiveLoading instead of loading in the component
}
```

---

## Task 9: Make ASIN One-Click Copy (Reusable)

**Goal**: Click ASIN text to copy to clipboard (no button), highlight on hover.

### 9.1 Create Reusable CopyToClipboard Utility
**New File**: `GiantsEye/lib/clipboard.ts`

```typescript
export async function copyToClipboard(text: string): Promise<boolean> {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch (err) {
    console.error("Failed to copy:", err);
    return false;
  }
}

export function useCopyFeedback(duration = 2000) {
  const [copied, setCopied] = useState(false);
  
  const copy = async (text: string) => {
    const success = await copyToClipboard(text);
    if (success) {
      setCopied(true);
      setTimeout(() => setCopied(false), duration);
    }
    return success;
  };
  
  return { copied, copy };
}
```

### 9.2 Create ClickableASIN Component
**New File**: `GiantsEye/components/ui/clickable-asin.tsx`

```typescript
import { useCopyFeedback } from "@/lib/clipboard";
import { Check, Copy } from "lucide-react";

interface ClickableASINProps {
  asin: string;
  className?: string;
}

export function ClickableASIN({ asin, className }: ClickableASINProps) {
  const { copied, copy } = useCopyFeedback();
  
  return (
    <button
      onClick={() => copy(asin)}
      className={cn(
        "relative group cursor-pointer px-1.5 py-0.5 rounded transition-colors",
        "hover:bg-primary/10 hover:text-primary",
        copied && "bg-green-100 text-green-700 dark:bg-green-900 dark:text-green-300",
        className
      )}
      title="Click to copy ASIN"
    >
      <span className="font-mono text-xs">{asin}</span>
      {copied ? (
        <Check className="absolute -top-3 -right-3 h-3 w-3 text-green-600" />
      ) : (
        <Copy className="absolute -top-3 -right-3 h-3 w-3 opacity-0 group-hover:opacity-100 transition-opacity text-muted-foreground" />
      )}
    </button>
  );
}
```

### 9.3 Replace ASIN Displays in Results Panel
**File**: `GiantsEye/components/portfolio/results-panel.tsx`

Replace:
```typescript
<span className="text-xs font-mono w-[90px] shrink-0">{item.asin || "—"}</span>
```

With:
```typescript
<ClickableASIN asin={item.asin || ""} className="w-[90px] shrink-0" />
```

Apply to all ASIN displays in BrandRow, AsinRow, and AsinFlatRow components.

---

## Task 10: Add Max Sellers to ASIN Competition Data

**Goal**: Include "max sellers" metric in ASIN presentation (not brand). If not in Keepa exports, add to asinRanking.

### 10.1 Check if Data Exists
**File**: `asinRanking/src/asin_ranking/ingest.py`

Check Keepa export headers for max sellers field. Likely candidates:
- `new_offer_count`
- `winner_count`

**File**: `asinRanking/src/asin_ranking/export.py`

Verify if max sellers is already in export columns.

### 10.2 Add to PCM Schema if Missing
**File**: `pcmEngine/src/pcm_engine/schemas/portfolio.py`

Add to `ProductDetail` schema:
```python
class ProductDetail(BaseModel):
    # ... existing fields ...
    max_sellers_90d: int | None = None
```

### 10.3 Add to Export if Available
If data exists in Keepa exports but not in PCM:
- Ensure it's parsed in `workbook_parser.py`
- Include in API response
- Add to export in `xlsx_exporter.py`

If data doesn't exist in Keepa exports:
- Add field tracking to `asinRanking/src/asin_ranking/ingest.py`
- Update scoring and export pipelines

---

## Task 11: Fix Portfolio Export Title and Length

**Goal**: Add portfolio title to export (may need PCM update), truncate long titles.

### 11.1 Backend: Add Title to Export Request
**File**: `pcmEngine/src/pcm_engine/schemas/portfolio.py`

Add `title` field to `BuildRequest`:
```python
class BuildRequest(BaseModel):
    # ... existing fields ...
    portfolio_title: str | None = None  # Optional custom title
```

**File**: `pcmEngine/src/pcm_engine/services/xlsx_exporter.py`

Update title generation:
```python
def _write_portfolio_sheet(...):
    # Truncate title to first 50 characters or 8 words
    raw_title = portfolio.portfolio_name or "Untitled Portfolio"
    title_words = raw_title.split()[:8]
    title = " ".join(title_words)
    if len(title) > 50:
        title = title[:47] + "..."
    
    ws.merge_range(0, 0, 0, 5, title, fmts["title"])
```

### 11.2 Frontend: Pass Title in Build Request
**File**: `GiantsEye/lib/api.ts`

Add `portfolio_title` to build request payload if user provides it.

---

## Task 12: Show Approval Status in Portfolio Export and UI

**Goal**: Display approval status for each ASIN in both UI and export.

### 12.1 Backend: Include Approval Status in Response
**File**: `pcmEngine/src/pcm_engine/schemas/portfolio.py`

Ensure `ProductDetail` has:
```python
approval_status: str | None = None
```

**File**: `pcmEngine/src/pcm_engine/services/portfolio_engine.py`

Ensure approval_status is passed through from workbook data to response.

### 12.2 Frontend: Display Approval Status
**File**: `GiantsEye/components/portfolio/results-panel.tsx`

Add approval status badge to ASIN rows:
```typescript
<Badge variant={
  product.approval_status === "Approved" ? "default" :
  product.approval_status === "Restricted" ? "destructive" :
  "secondary"
}>
  {product.approval_status || "Unknown"}
</Badge>
```

### 12.3 Export: Add Approval Status Column
**File**: `pcmEngine/src/pcm_engine/services/xlsx_exporter.py`

Add "Approval Status" column to both brand view and ASIN view exports:
```python
# In _write_brand_view asin headers:
asin_headers = [..., "Approval Status"]

# In _write_asin_view headers:
headers = [..., "Status"]  # Already exists, ensure it's populated
```

---

## Task 13: Organize Export with Clear Brand Separation

**Goal**: Ensure ASINs are clearly grouped under their brands in export, with visual separation.

### 13.1 Enhance Brand View Export
**File**: `pcmEngine/src/pcm_engine/services/xlsx_exporter.py`

Update `_write_brand_view` to add clear visual separators:

```python
def _write_brand_view(ws, fmts, selected, start_row):
    row = start_row
    
    for item in selected:
        # Brand header row (bold, colored background)
        brand_header_fmt = fmts["section_header"].copy()
        ws.merge_range(row, 0, row, 5, f"Brand: {item.brand}", brand_header_fmt)
        row += 1
        
        # Brand summary
        ws.write(row, 0, "Rank", fmts["col_header"])
        ws.write(row, 1, str(item.rank), fmts["brand_row"])
        ws.write(row, 2, "Score", fmts["col_header"])
        ws.write(row, 3, f"{item.score:.3f}", _score_format(fmts, item.score))
        # ... etc
        row += 1
        
        # ASIN headers
        asin_headers = [...]
        for col, h in enumerate(asin_headers):
            ws.write(row, col, h, fmts["col_header"])
        row += 1
        
        # ASIN rows (indented)
        for p in item.products:
            ws.write(row, 0, "", fmts["data_cell"])
            # ... write ASIN data
            row += 1
        
        # Add blank row separator between brands
        row += 1
```

### 13.2 Add Brand Grouping to Summary Sheet
**File**: `pcmEngine/src/pcm_engine/services/xlsx_exporter.py`

In `_write_summary_sheet`, add a column for brand grouping indicator:
```python
headers = ["Portfolio", "Brand", "ASIN", "Score", ...]
```

Or keep brand-based sheets organized with clear naming.

---

## Implementation Order

1. **Task 1**: Simplify Include/Exclude UI (foundation for other changes)
2. **Task 9**: Create reusable copy utility (needed for results panel)
3. **Task 8**: Multi-step loader delay (quick win)
4. **Task 6**: Hide heavy flag (simple conditional)
5. **Task 7**: Product identity tooltips (metadata-only)
6. **Task 2**: Heatmap sliders (enhanced UX)
7. **Task 3**: Dynamic max values (requires backend + frontend)
8. **Task 5**: Floating dock preview (new component)
9. **Task 12**: Approval status (backend + frontend + export)
10. **Task 13**: Export brand separation (export enhancement)
11. **Task 11**: Export title fix (export enhancement)
12. **Task 10**: Max sellers (depends on data availability investigation)

**Task 4** is informational only (confirmed: averages ARE used for brand competition metrics).
