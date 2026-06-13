// =============================================================================
// TypeScript types mirroring pcmEngine Pydantic schemas
// =============================================================================

// --- Enums ---

export type PortfolioLevel = "category" | "subcategory";
export type PresentationMode = "brand" | "asin";
export type DiagnosticSeverity = "info" | "warning" | "error";
export type DiagnosticScope = "product" | "brand" | "portfolio" | "workbook";

// --- Workbook schemas ---

export interface WorkbookSheetInfo {
  name: string;
  header_row: number | null;
  row_count: number;
  columns: string[];
}

export interface WorkbookInspection {
  filename: string;
  workbook_version: string;
  sheets: WorkbookSheetInfo[];
  ranked_products_sheet: string | null;
  brand_analysis_sheet: string | null;
  warnings: string[];
}

export interface ColumnMetadata {
  field_id: string;
  label: string;
  field_type: string;
  level: string;
  count: number;
  missing_count: number;
  min: number | null;
  max: number | null;
  mean: number | null;
  p5: number | null;
  p50: number | null;
  p95: number | null;
  cardinality: number | null;
}

export type MetricValue = number | string | boolean | null;

export interface RankedProduct {
  asin: string;
  title: string;
  brand: string;
  category: string;
  subcategory: string;
  product_family: string;
  variation_family: string;
  approval_status: string;
  final_score: number;
  monthly_sales: number;
  est_revenue: number;
  bb_price: number | null;
  bb_price_90d_avg: number | null;
  wholesale_cost: number | null;
  metrics: Record<string, MetricValue>;
  row_number: number;
}

export interface ParseWorkbookResponse {
  workbook_id: string;
  filename: string;
  total_products: number;
  total_brands: number;
  total_categories: number;
  numeric_columns: ColumnMetadata[];
  option_fields: Record<string, string[]>;
  warnings: string[];
}

// --- Filter schemas ---

export interface ParameterRange {
  field_id: string;
  min: number | null;
  max: number | null;
  level: "asin" | "brand" | "category";
  allow_missing: boolean;
}

export interface PortfolioFilterSet {
  include_categories?: string[] | null;
  exclude_categories?: string[] | null;
  include_brands?: string[] | null;
  exclude_brands?: string[] | null;
  include_asins?: string[] | null;
  exclude_asins?: string[] | null;
  exclude_variation_families?: string[] | null;
  exclude_approval_statuses?: string[] | null;
  parameter_ranges?: ParameterRange[];
}

// --- Portfolio schemas ---

export interface PortfolioConfig {
  portfolio_level: PortfolioLevel;
  presentation_mode: PresentationMode;
}

export interface ConstructionParameters {
  budget: number;
  purchase_discount: number;
  moq: number;
  max_concentration_pct: number;
  max_asins_per_brand?: number | null;
  min_brands?: number | null;
  max_asins_total?: number | null;
  min_asins_total?: number | null;
  max_categories?: number | null;
  min_categories?: number | null;
}

export interface PortfolioRequest {
  schema_version: string;
  filters?: PortfolioFilterSet | null;
  portfolio: PortfolioConfig;
  construction: ConstructionParameters;
}

export interface BuildRequest extends PortfolioRequest {
  workbook_id: string;
}

export interface PreviewRequest extends BuildRequest {}

export interface ExportRequest extends BuildRequest {
  filename?: string | null;
}

// --- Response schemas ---

export interface DiagnosticEntry {
  severity: DiagnosticSeverity;
  scope: DiagnosticScope;
  code: string;
  message: string;
  asin?: string | null;
  brand?: string | null;
  portfolio_name?: string | null;
  field_id?: string | null;
}

export interface SelectedItem {
  rank: number;
  asin: string | null;
  brand: string;
  title: string;
  score: number;
  estimated_cost: number;
  estimated_revenue: number;
  products: RankedProduct[];
  non_selected_products: RankedProduct[];
  status: string;
  explanation: string;
}

export interface PortfolioSummary {
  portfolio_name: string;
  level: PortfolioLevel;
  presentation_mode: PresentationMode;
  portfolio_score: number;
  brands_selected: number;
  products_covered: number;
  total_estimated_cost: number;
  estimated_monthly_revenue: number;
  budget_utilisation_pct: number;
  remaining_budget: number;
  avg_risk_multiplier: number | null;
  pct_stable_demand: number | null;
}

export interface PortfolioResult {
  portfolio_name: string;
  summary: PortfolioSummary;
  selected: SelectedItem[];
  rejected: DiagnosticEntry[];
  warnings: string[];
}

export interface FilterSummary {
  total_products: number;
  eligible_products: number;
  rejected_products: number;
  total_brands: number;
  eligible_brands: number;
  total_categories: number;
  eligible_categories: number;
}

export interface BuildResponse {
  workbook_id: string;
  request: PortfolioRequest;
  filter_summary: FilterSummary;
  portfolios: PortfolioResult[];
  diagnostics: DiagnosticEntry[];
}

export interface PreviewResponse extends BuildResponse {
  truncated: boolean;
}

// --- Health ---

export interface HealthResponse {
  status: string;
  version: string;
  cached_workbooks: number;
  cors_origins: string[];
}

// --- UI State ---

export interface ParameterFilter {
  key: string;
  label: string;
  unit?: string;
  min: number;
  max: number;
  defaultMin: number;
  defaultMax: number;
  dataType: "number";
}

/** Saved filter preset — serializable to localStorage */
export interface FilterPreset {
  id: string;
  name: string;
  createdAt: number;
  updatedAt: number;

  groupBy: "root" | "sub" | null;
  groupMode: "brand" | "asin" | null;
  displayMode: "percentage" | "raw";

  // Budget
  budget: number;
  moq: number;
  purchaseDiscount: number;
  maxConcentrationPct: number;

  // Unified allow/exclude filters
  allowCategories: string[];
  excludeCategories: string[];
  allowBrands: string[];
  excludeBrands: string[];
  excludeAsins: string[];
  excludeVariationFamilies: string[];
  excludeApprovalStatuses: string[];

  asinParameters: ParameterFilter[];
}

export interface PortfolioFilterState {
  uploadedFile: File | null;
  workbookId: string | null;
  fileMetadata: ParseWorkbookResponse | null;
  validationErrors: string[];

  groupBy: "root" | "sub" | null;
  groupMode: "brand" | "asin" | null;
  displayMode: "percentage" | "raw";

  // Budget filters (elevated)
  budget: number;
  moq: number;
  purchaseDiscount: number;
  maxConcentrationPct: number;

  // Unified allow/exclude filters
  allowCategories: Set<string>;
  excludeCategories: Set<string>;
  allowBrands: Set<string>;
  excludeBrands: Set<string>;
  excludeAsins: Set<string>;
  excludeVariationFamilies: Set<string>;
  excludeApprovalStatuses: Set<string>;

  brandParameters: ParameterFilter[];
  asinParameters: ParameterFilter[];

  // Preset management
  activePreset: FilterPreset | null;
  savedPresets: FilterPreset[];

  isLoading: boolean;
  lastUpdated: number;
}
