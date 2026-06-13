"use client";

import { useCallback } from "react";
import { useFilter } from "@/contexts/FilterContext";
import { parseWorkbook } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Upload, X, FileSpreadsheet } from "lucide-react";

export function FileUploadPanel() {
  const { state, dispatch } = useFilter();

  const handleFile = useCallback(
    async (file: File) => {
      const validExts = /\.(xlsx|xls|csv)$/i;
      if (!validExts.test(file.name)) {
        dispatch({
          type: "SET_VALIDATION_ERRORS",
          payload: ["Invalid file type. Please upload .xlsx, .xls, or .csv"],
        });
        return;
      }
      if (file.size > 50 * 1024 * 1024) {
        dispatch({
          type: "SET_VALIDATION_ERRORS",
          payload: ["File too large. Maximum size is 50MB."],
        });
        return;
      }

      dispatch({ type: "SET_LOADING", payload: true });
      dispatch({ type: "SET_VALIDATION_ERRORS", payload: [] });

      try {
        const meta = await parseWorkbook(file);
        dispatch({ type: "SET_FILE", payload: { file, meta } });
      } catch (err: unknown) {
        const msg = err instanceof Error ? err.message : "Failed to parse workbook";
        dispatch({ type: "SET_VALIDATION_ERRORS", payload: [msg] });
      } finally {
        dispatch({ type: "SET_LOADING", payload: false });
      }
    },
    [dispatch]
  );

  const handleChange = useCallback(
    (e: React.ChangeEvent<HTMLInputElement>) => {
      const file = e.target.files?.[0];
      if (file) handleFile(file);
    },
    [handleFile]
  );

  const handleDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      const file = e.dataTransfer.files[0];
      if (file) handleFile(file);
    },
    [handleFile]
  );

  return (
    <Card>
      <CardHeader className="pb-3">
        <CardTitle className="text-sm flex items-center gap-2">
          <FileSpreadsheet className="h-4 w-4" />
          Data Source
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-3">
        {!state.fileMetadata ? (
          <div
            onDrop={handleDrop}
            onDragOver={(e) => e.preventDefault()}
            className="border-2 border-dashed border-border rounded-lg p-6 text-center hover:border-primary/50 transition-colors cursor-pointer"
          >
            <input
              type="file"
              accept=".xlsx,.xls,.csv"
              onChange={handleChange}
              className="hidden"
              id="file-upload"
            />
            <label htmlFor="file-upload" className="cursor-pointer">
              <div className="flex flex-col items-center gap-2">
                <Upload className="h-8 w-8 text-muted-foreground" />
                <p className="text-sm font-medium">Drop workbook here or click to browse</p>
                <p className="text-xs text-muted-foreground">.xlsx, .xls, .csv — max 50MB</p>
              </div>
            </label>
          </div>
        ) : (
          <div className="space-y-2">
            <div className="flex items-center justify-between">
              <p className="text-sm font-medium truncate max-w-[200px]">
                {state.uploadedFile?.name || "Previously loaded workbook"}
              </p>
              <Button
                variant="ghost"
                size="icon"
                className="h-6 w-6"
                onClick={() => dispatch({ type: "CLEAR_FILE" })}
              >
                <X className="h-3.5 w-3.5" />
              </Button>
            </div>
            {!state.uploadedFile && (
              <p className="text-[10px] text-muted-foreground italic">
                Workbook loaded from previous session
              </p>
            )}
            <div className="grid grid-cols-3 gap-2 text-xs">
              <div className="bg-muted rounded p-2">
                <p className="text-muted-foreground">Products</p>
                <p className="font-semibold">{state.fileMetadata.total_products.toLocaleString()}</p>
              </div>
              <div className="bg-muted rounded p-2">
                <p className="text-muted-foreground">Brands</p>
                <p className="font-semibold">{state.fileMetadata.total_brands.toLocaleString()}</p>
              </div>
              <div className="bg-muted rounded p-2">
                <p className="text-muted-foreground">Metrics</p>
                <p className="font-semibold">{state.fileMetadata.numeric_columns.length}</p>
              </div>
            </div>
            {state.fileMetadata.warnings.length > 0 && (
              <div className="text-xs text-amber-600 dark:text-amber-400 space-y-0.5">
                {state.fileMetadata.warnings.map((w, i) => (
                  <p key={i}>⚠ {w}</p>
                ))}
              </div>
            )}
          </div>
        )}

        {state.isLoading && (
          <div className="flex items-center gap-2 text-sm text-muted-foreground">
            <div className="h-4 w-4 animate-spin rounded-full border-2 border-primary border-t-transparent" />
            Parsing workbook...
          </div>
        )}

        {state.validationErrors.length > 0 && (
          <div className="bg-destructive/10 border border-destructive/20 rounded-lg p-2.5">
            {state.validationErrors.map((err, i) => (
              <p key={i} className="text-xs text-destructive">{err}</p>
            ))}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
