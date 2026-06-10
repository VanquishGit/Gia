"use client";

import { useFilter, type SetField } from "@/contexts/FilterContext";
import { Button } from "@/components/ui/button";
import {
  Combobox,
  ComboboxChip,
  ComboboxChips,
  ComboboxChipsInput,
  ComboboxCollection,
  ComboboxContent,
  ComboboxEmpty,
  ComboboxItem,
  ComboboxList,
  useComboboxAnchor,
} from "@/components/ui/combobox";
import { defaultIncludeSet } from "@/lib/filter-request";

interface FilterMultiSelectProps {
  items: string[];
  selected: Set<string>;
  field: SetField;
  mode: "include" | "exclude";
  label: string;
}

const INCLUDE_FIELDS = new Set<SetField>([
  "includeCategories",
  "includeBrands",
]);

function defaultSelection(
  field: SetField,
  items: string[]
): Set<string> {
  return INCLUDE_FIELDS.has(field) ? defaultIncludeSet(items) : new Set();
}

export function FilterMultiSelect({
  items,
  selected,
  field,
  mode,
  label,
}: FilterMultiSelectProps) {
  const { dispatch } = useFilter();
  const anchor = useComboboxAnchor();
  const selectedValues = Array.from(selected);

  const setValues = (values: Set<string>) => {
    dispatch({ type: "SET_SET_VALUES", payload: { field, values } });
  };

  if (items.length === 0) {
    return (
      <p className="text-xs text-muted-foreground italic">No options available</p>
    );
  }

  const summary =
    mode === "include" && selected.size === items.length
      ? `All ${items.length} selected`
      : `${selected.size} of ${items.length} selected`;

  return (
    <div className="space-y-1">
      <Combobox
        multiple
        items={items}
        value={selectedValues}
        onValueChange={(values) => setValues(new Set(values))}
      >
        <ComboboxChips ref={anchor} className="w-full min-h-8">
          <span className="text-[10px] text-muted-foreground shrink-0">
            {summary}
          </span>
          {selectedValues.slice(0, 2).map((value) => (
            <ComboboxChip key={value} showRemove>
              {value}
            </ComboboxChip>
          ))}
          {selectedValues.length > 2 && (
            <span className="text-[10px] text-muted-foreground">
              +{selectedValues.length - 2} more
            </span>
          )}
          <ComboboxChipsInput
            placeholder={`Search ${label.toLowerCase()}…`}
            className="text-xs"
          />
        </ComboboxChips>

        <ComboboxContent anchor={anchor} className="min-w-[280px]">
          <div className="flex items-center gap-0.5 border-b px-1.5 py-1">
            <Button
              type="button"
              variant="ghost"
              size="sm"
              className="h-6 text-[10px] px-2"
              onMouseDown={(e) => e.preventDefault()}
              onClick={() => setValues(new Set(items))}
            >
              Select all
            </Button>
            <Button
              type="button"
              variant="ghost"
              size="sm"
              className="h-6 text-[10px] px-2"
              onMouseDown={(e) => e.preventDefault()}
              onClick={() => setValues(new Set())}
            >
              Unselect all
            </Button>
            <Button
              type="button"
              variant="ghost"
              size="sm"
              className="h-6 text-[10px] px-2 ml-auto text-muted-foreground"
              onMouseDown={(e) => e.preventDefault()}
              onClick={() => setValues(defaultSelection(field, items))}
            >
              Clear
            </Button>
          </div>

          <ComboboxList className="max-h-48">
            <ComboboxCollection>
              {(item: string) => (
                <ComboboxItem key={item} value={item} className="text-xs">
                  {item}
                </ComboboxItem>
              )}
            </ComboboxCollection>
          </ComboboxList>
          <ComboboxEmpty className="text-xs py-3">No matches found</ComboboxEmpty>
        </ComboboxContent>
      </Combobox>
    </div>
  );
}
