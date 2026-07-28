"use client";

import { useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { ClickableASIN } from "@/components/ui/clickable-asin";
import {
  Collapsible,
  CollapsibleContent,
  CollapsibleTrigger,
} from "@/components/ui/collapsible";
import {
  ChevronDown,
  ChevronRight,
  TrendingUp,
  Package,
  DollarSign,
} from "lucide-react";
import type { BuildResponse, PortfolioResult, SelectedItem } from "@/lib/types";

// ---------------------------------------------------------------------------
// ASIN detail row
// ---------------------------------------------------------------------------

function AsinRow({
  product,
}: {
  product: {
    asin: string;
    title: string;
    brand: string;
    final_score: number;
    monthly_sales: number;
    max_sellers_90d?: number | null;
    est_revenue: number;
    bb_price: number | null;
    approval_status?: string;
    metrics: Record<string, unknown>;
  };
}) {
  const [expanded, setExpanded] = useState(false);
  const approvalStatus = product.approval_status || "Unknown";
  const approvalVariant =
    approvalStatus === "Approved"
      ? "default"
      : approvalStatus === "Restricted"
        ? "destructive"
        : "secondary";

  return (
    <div className="border-l-2 border-muted pl-3 ml-3">
      <button
        onClick={() => setExpanded(!expanded)}
        className="flex items-center gap-2 w-full text-left py-1 hover:bg-muted/50 rounded px-1"
      >
        {expanded ? (
          <ChevronDown className="h-3 w-3 text-muted-foreground shrink-0" />
        ) : (
          <ChevronRight className="h-3 w-3 text-muted-foreground shrink-0" />
        )}
        <ClickableASIN asin={product.asin} className="text-muted-foreground w-[90px] shrink-0" />
        <span className="text-xs truncate flex-1">{product.title}</span>
        <span className="text-xs font-medium w-16 text-right">
          {product.final_score.toFixed(2)}
        </span>
        <span className="text-xs text-muted-foreground w-20 text-right">
          £{product.est_revenue.toFixed(0)}
        </span>
        <Badge variant={approvalVariant} className="text-[10px] w-20 justify-center">
          {approvalStatus}
        </Badge>
      </button>
      {expanded && (
        <div className="ml-5 py-1 grid grid-cols-3 gap-1 text-[10px]">
          <div>
            <span className="text-muted-foreground">Monthly Sales: </span>
            <span className="font-medium">{product.monthly_sales.toFixed(0)}</span>
          </div>
          <div>
            <span className="text-muted-foreground">BB Price: </span>
            <span className="font-medium">
              {product.bb_price != null ? `£${product.bb_price.toFixed(2)}` : "—"}
            </span>
          </div>
          <div>
            <span className="text-muted-foreground">Brand: </span>
            <span className="font-medium">{product.brand}</span>
          </div>
          <div>
            <span className="text-muted-foreground">Max Sellers 90d: </span>
            <span className="font-medium">{product.max_sellers_90d ?? "-"}</span>
          </div>
          {Object.entries(product.metrics || {})
            .slice(0, 12)
            .map(([k, v]) => (
              <div key={k}>
                <span className="text-muted-foreground">{k}: </span>
                <span className="font-medium">
                  {typeof v === "number" ? v.toFixed(2) : String(v ?? "—")}
                </span>
              </div>
            ))}
        </div>
      )}
    </div>
  );
}

// ---------------------------------------------------------------------------
// Brand row (with expandable ASINs)
// ---------------------------------------------------------------------------

function BrandRow({ item }: { item: SelectedItem }) {
  const [expanded, setExpanded] = useState(false);
  const [showInPortfolio, setShowInPortfolio] = useState(true);
  const [showOutOfPortfolio, setShowOutOfPortfolio] = useState(false);

  return (
    <div className="border-b border-border last:border-0">
      <button
        onClick={() => setExpanded(!expanded)}
        className="flex items-center gap-2 w-full text-left px-3 py-2 hover:bg-muted/30 transition-colors"
      >
        {expanded ? (
          <ChevronDown className="h-3.5 w-3.5 text-muted-foreground shrink-0" />
        ) : (
          <ChevronRight className="h-3.5 w-3.5 text-muted-foreground shrink-0" />
        )}
        <span className="text-xs text-muted-foreground w-6">{item.rank}</span>
        <span className="text-sm font-medium flex-1">{item.brand}</span>
        <Badge variant="secondary" className="text-[10px]">
          {item.score.toFixed(3)}
        </Badge>
        <span className="text-xs text-muted-foreground w-24 text-right">
          £{item.estimated_revenue.toFixed(0)} rev
        </span>
        <Badge className="text-[10px] ml-1">{item.status}</Badge>
      </button>
      {expanded && (
        <div className="pb-2">
          {/* In Portfolio ASINs */}
          <Collapsible open={showInPortfolio} onOpenChange={setShowInPortfolio}>
            <CollapsibleTrigger asChild>
              <button className="flex items-center gap-2 w-full text-left px-4 py-1.5 bg-muted/30 hover:bg-muted/50 rounded text-xs font-medium">
                {showInPortfolio ? (
                  <ChevronDown className="h-3 w-3 text-muted-foreground" />
                ) : (
                  <ChevronRight className="h-3 w-3 text-muted-foreground" />
                )}
                <span>In Portfolio ({item.products.length})</span>
              </button>
            </CollapsibleTrigger>
            <CollapsibleContent>
              <div className="ml-2">
                {item.products.map((p) => (
                  <AsinRow key={p.asin} product={p} />
                ))}
              </div>
            </CollapsibleContent>
          </Collapsible>

          {/* Out of Portfolio ASINs */}
          {item.non_selected_products.length > 0 && (
            <Collapsible open={showOutOfPortfolio} onOpenChange={setShowOutOfPortfolio}>
              <CollapsibleTrigger asChild>
                <button className="flex items-center gap-2 w-full text-left px-4 py-1.5 bg-muted/20 hover:bg-muted/40 rounded text-xs font-medium mt-1">
                  {showOutOfPortfolio ? (
                    <ChevronDown className="h-3 w-3 text-muted-foreground" />
                  ) : (
                    <ChevronRight className="h-3 w-3 text-muted-foreground" />
                  )}
                  <span>Not in Portfolio ({item.non_selected_products.length})</span>
                </button>
              </CollapsibleTrigger>
              <CollapsibleContent>
                <div className="ml-2">
                  {item.non_selected_products.map((p) => (
                    <AsinRow key={`non-selected-${p.asin}`} product={p} />
                  ))}
                </div>
              </CollapsibleContent>
            </Collapsible>
          )}
        </div>
      )}
    </div>
  );
}

// ---------------------------------------------------------------------------
// ASIN-focused flat row
// ---------------------------------------------------------------------------

function AsinFlatRow({ item }: { item: SelectedItem }) {
  const [expanded, setExpanded] = useState(false);

  return (
    <div className="border-b border-border last:border-0">
      <button
        onClick={() => setExpanded(!expanded)}
        className="flex items-center gap-2 w-full text-left px-3 py-2 hover:bg-muted/30 transition-colors"
      >
        {expanded ? (
          <ChevronDown className="h-3.5 w-3.5 text-muted-foreground shrink-0" />
        ) : (
          <ChevronRight className="h-3.5 w-3.5 text-muted-foreground shrink-0" />
        )}
        <span className="text-xs text-muted-foreground w-6">{item.rank}</span>
        <ClickableASIN asin={item.asin || ""} className="w-[90px] shrink-0" />
        <span className="text-sm font-medium flex-1 truncate">{item.title || item.brand}</span>
        <span className="text-xs text-muted-foreground w-20">{item.brand}</span>
        <Badge variant="secondary" className="text-[10px]">
          {item.score.toFixed(3)}
        </Badge>
        <span className="text-xs text-muted-foreground w-20 text-right">
          £{item.estimated_revenue.toFixed(0)}
        </span>
      </button>
      {expanded && item.products.length > 0 && (
        <div className="pb-2">
          {item.products.map((p) => (
            <AsinRow key={p.asin} product={p} />
          ))}
        </div>
      )}
    </div>
  );
}

// ---------------------------------------------------------------------------
// Portfolio card
// ---------------------------------------------------------------------------

function PortfolioCard({
  portfolio,
  presentationMode,
}: {
  portfolio: PortfolioResult;
  presentationMode?: string;
}) {
  const [expanded, setExpanded] = useState(true);
  const isBrandView = presentationMode !== "asin";

  return (
    <Collapsible open={expanded} onOpenChange={setExpanded}>
      <Card>
        <CollapsibleTrigger asChild>
          <CardHeader className="pb-2 cursor-pointer hover:bg-muted/30 transition-colors">
            <div className="flex items-center justify-between">
              <CardTitle className="text-sm flex items-center gap-2">
                {expanded ? (
                  <ChevronDown className="h-4 w-4" />
                ) : (
                  <ChevronRight className="h-4 w-4" />
                )}
                {portfolio.portfolio_name}
              </CardTitle>
              <Badge className="text-xs">
                Score: {portfolio.summary.portfolio_score.toFixed(3)}
              </Badge>
            </div>
            <div className="flex gap-4 text-xs text-muted-foreground mt-1 ml-6">
              <span className="flex items-center gap-1">
                <Package className="h-3 w-3" />
                {portfolio.summary.brands_selected} brands
              </span>
              <span className="flex items-center gap-1">
                <TrendingUp className="h-3 w-3" />
                {portfolio.summary.products_covered} products
              </span>
              <span className="flex items-center gap-1">
                <DollarSign className="h-3 w-3" />£
                {portfolio.summary.total_estimated_cost.toFixed(0)} cost
              </span>
              <span>{portfolio.summary.budget_utilisation_pct.toFixed(1)}% budget</span>
            </div>
          </CardHeader>
        </CollapsibleTrigger>

        <CollapsibleContent>
          <CardContent className="pt-0">
            {portfolio.selected.length > 0 ? (
              <div className="border rounded-md overflow-hidden">
                {/* Header */}
                <div className="flex items-center gap-2 px-3 py-1.5 bg-muted text-[10px] font-semibold text-muted-foreground uppercase tracking-wider">
                  <span className="w-5" />
                  <span className="w-6">#</span>
                  {isBrandView ? (
                    <span className="flex-1">Brand</span>
                  ) : (
                    <>
                      <span className="w-[90px]">ASIN</span>
                      <span className="flex-1">Title</span>
                      <span className="w-20">Brand</span>
                    </>
                  )}
                  <span className="w-16 text-right">Score</span>
                  <span className="w-24 text-right">Revenue</span>
                  <span className="w-16">Status</span>
                </div>
                {/* Rows */}
                {portfolio.selected.map((item) =>
                  isBrandView ? (
                    <BrandRow key={item.rank} item={item} />
                  ) : (
                    <AsinFlatRow key={item.rank} item={item} />
                  )
                )}
              </div>
            ) : (
              <p className="text-sm text-muted-foreground text-center py-6">
                No brands selected. Try relaxing your filters.
              </p>
            )}
          </CardContent>
        </CollapsibleContent>
      </Card>
    </Collapsible>
  );
}

// ---------------------------------------------------------------------------
// Results Panel
// ---------------------------------------------------------------------------

export function ResultsPanel({ results }: { results: BuildResponse | null }) {
  if (!results) return null;

  const pMode = results.request?.portfolio?.presentation_mode;

  return (
    <div className="space-y-4">
      {/* Summary */}
      <Card>
        <CardHeader className="pb-2">
          <CardTitle className="text-sm">Filter Summary</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-3 gap-3 text-sm">
            <div>
              <p className="text-xs text-muted-foreground">Eligible Products</p>
              <p className="font-semibold">
                {results.filter_summary.eligible_products} / {results.filter_summary.total_products}
              </p>
            </div>
            <div>
              <p className="text-xs text-muted-foreground">Eligible Brands</p>
              <p className="font-semibold">
                {results.filter_summary.eligible_brands} / {results.filter_summary.total_brands}
              </p>
            </div>
            <div>
              <p className="text-xs text-muted-foreground">Categories</p>
              <p className="font-semibold">
                {results.filter_summary.eligible_categories} /{" "}
                {results.filter_summary.total_categories}
              </p>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Portfolios */}
      {results.portfolios.map((portfolio) => (
        <PortfolioCard
          key={portfolio.portfolio_name}
          portfolio={portfolio}
          presentationMode={pMode}
        />
      ))}
    </div>
  );
}
