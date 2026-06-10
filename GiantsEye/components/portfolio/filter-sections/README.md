# Filter Sections Architecture

## Overview
This directory contains modular filter section components for the GiantsEye Portfolio Builder. The architecture is designed to be:
- **Modular**: Each filter section is in its own file
- **Composable**: Sections can be easily combined in the FilterPanel
- **Extensible**: Adding new filter sections is straightforward
- **AI-friendly**: Clear patterns and conventions

## File Structure

```
filter-sections/
├── index.ts                      # Exports all components
├── filter-section-gate.tsx       # Shared gating logic
└── allow-block-filters.tsx       # Allow/Block filters section
```

## Components

### FilterSectionGate
Wraps content with a gating mechanism. Shows placeholder when not configured.

```tsx
<FilterSectionGate isConfigured={isGroupingConfigured}>
  {/* Content shown only when configured */}
</FilterSectionGate>
```

### MetricsSectionGate
Simplified gate for parameter metrics sections with shorter placeholder text.

```tsx
<MetricsSectionGate isConfigured={isConfigured}>
  {/* Parameter inputs */}
</MetricsSectionGate>
```

### AllowBlockFiltersSection
Complete filter section for allow/block filters (categories, brands, ASINs, etc.).

```tsx
<AllowBlockFiltersSection
  isConfigured={isGroupingConfigured}
  FilterSection={FilterSection}
/>
```

## Adding a New Filter Section

### Step 1: Create the Section File
Create `filter-sections/your-new-filters.tsx`:

```tsx
"use client";

import { ReactNode } from "react";
import { useFilter } from "@/contexts/FilterContext";
import { LucideIcon, SomeIcon } from "lucide-react";
import { FilterSectionGate } from "./filter-section-gate";

interface YourNewFiltersSectionProps {
  isConfigured: boolean;
  FilterSection: React.ComponentType<{
    title: string;
    icon: LucideIcon;
    badge: number | undefined;
    children: ReactNode;
  }>;
}

export function YourNewFiltersSection({
  isConfigured,
  FilterSection,
}: YourNewFiltersSectionProps) {
  const { state } = useFilter();

  return (
    <FilterSection
      title="Your New Filters"
      icon={SomeIcon}
      badge={undefined}
    >
      <FilterSectionGate isConfigured={isConfigured}>
        {/* Your filter content here */}
      </FilterSectionGate>
    </FilterSection>
  );
}
```

### Step 2: Export from Index
Update `filter-sections/index.ts`:

```ts
export { YourNewFiltersSection } from "./your-new-filters";
```

### Step 3: Use in FilterPanel
Import and use in `filter-panel.tsx`:

```tsx
import { YourNewFiltersSection } from "@/components/portfolio/filter-sections";

// In the JSX:
<YourNewFiltersSection
  isConfigured={isGroupingConfigured}
  FilterSection={FilterSection}
/>
```

## Conventions

1. **Component Naming**: `{SectionName}Section` (e.g., `AllowBlockFiltersSection`)
2. **Props Interface**: Always accept `isConfigured` and `FilterSection` props
3. **Gating**: Use `FilterSectionGate` or `MetricsSectionGate` for conditional rendering
4. **Imports**: Import gate components from local directory, not from index
5. **Documentation**: Add JSDoc comments explaining the section's purpose

## Benefits

- ✅ **No Breaking Changes**: Existing functionality preserved
- ✅ **Single Responsibility**: Each file handles one filter section
- ✅ **Reusable Logic**: Gating logic extracted and shared
- ✅ **Easy to Extend**: Clear pattern for adding new sections
- ✅ **AI-Friendly**: Consistent structure and naming conventions
