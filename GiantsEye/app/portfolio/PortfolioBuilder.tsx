"use client";

import { useState, useCallback } from "react";
import { useFilter } from "@/contexts/FilterContext";
import { buildPortfolio, exportPortfolio, downloadBlob } from "@/lib/api";
import { SCHEMA_VERSION } from "@/lib/types";
import { buildFiltersFromState } from "@/lib/filter-request";
import type { BuildResponse, BuildRequest } from "@/lib/types";

import { FileUploadPanel } from "@/components/portfolio/file-upload-panel";
import { FilterPanel } from "@/components/portfolio/filter-panel";
import { ResultsPanel } from "@/components/portfolio/results-panel";
import { BuildLoader } from "@/components/portfolio/build-loader";
import { FilterPreviewDock } from "@/components/portfolio/filter-preview-dock";

import { Button } from "@/components/ui/button";
import { Play, Download, AlertCircle } from "lucide-react";

function portfolioTitleFromFile(file: File | null): string | null {
  if (!file?.name) return null;
  return file.name.replace(/\.[^.]+$/, "");
}

export function PortfolioBuilder() {
  const { state } = useFilter();
  const [results, setResults] = useState<BuildResponse | null>(null);
  const [building, setBuilding] = useState(false);
  const [buildError, setBuildError] = useState<string | null>(null);

  const handleBuild = useCallback(async () => {
    if (!state.workbookId) return;

    setBuilding(true);
    setBuildError(null);

    try {
      const req: BuildRequest = {
        schema_version: String(SCHEMA_VERSION),
        portfolio_title: portfolioTitleFromFile(state.uploadedFile),
        workbook_id: state.workbookId,
        filters: buildFiltersFromState(state),
        portfolio: {
          portfolio_level: state.groupBy === "sub" ? "subcategory" : "category",
          presentation_mode: state.groupMode === "asin" ? "asin" : "brand",
        },
        construction: {
          budget: state.budget,
          purchase_discount: state.purchaseDiscount,
          moq: state.moq,
          max_concentration_pct: state.maxConcentrationPct,
        },
      };

      const resp = await buildPortfolio(req);
      setResults(resp);
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : "Build failed";
      setBuildError(msg);
    } finally {
      setBuilding(false);
    }
  }, [state]);

  const handleExport = useCallback(async () => {
    if (!state.workbookId || !results) return;

    try {
      const blob = await exportPortfolio({
        schema_version: String(SCHEMA_VERSION),
        portfolio_title: results.request.portfolio_title || portfolioTitleFromFile(state.uploadedFile),
        workbook_id: state.workbookId,
        filters: results.request.filters || undefined,
        portfolio: results.request.portfolio,
        construction: results.request.construction,
        filename: `portfolio-${new Date().toISOString().slice(0, 10)}.xlsx`,
      });
      downloadBlob(blob, `portfolio-${new Date().toISOString().slice(0, 10)}.xlsx`);
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : "Export failed";
      setBuildError(msg);
    }
  }, [state.workbookId, state.uploadedFile, results]);

  return (
    <>
      <BuildLoader loading={building} />

      <div className="flex flex-1 overflow-hidden">
        {/* Left panel — Filters */}
        <div className="w-[380px] min-w-[320px] border-r overflow-y-auto p-4">
          <FilterPanel />
        </div>

        {/* Right panel — Upload + Actions + Results */}
        <div className="flex-1 overflow-y-auto p-6 space-y-6">
          <FileUploadPanel />

          {/* Action buttons */}
          {state.fileMetadata && (
            <div className="flex gap-3">
              <Button
                onClick={handleBuild}
                disabled={building}
                className="flex-1 gap-2"
              >
                <Play className="h-4 w-4" />
                {building ? "Building…" : "Build Portfolio"}
              </Button>

              {results && (
                <Button variant="outline" onClick={handleExport} className="gap-2">
                  <Download className="h-4 w-4" />
                  Export XLSX
                </Button>
              )}
            </div>
          )}

          {buildError && (
            <div className="flex items-center gap-2 text-sm text-destructive bg-destructive/10 border border-destructive/20 rounded-lg px-3 py-2">
              <AlertCircle className="h-4 w-4 shrink-0" />
              {buildError}
            </div>
          )}

          {/* Results */}
          <ResultsPanel results={results} />
        </div>
      </div>
      
      {/* Floating filter preview dock */}
      <FilterPreviewDock />
    </>
  );
}
