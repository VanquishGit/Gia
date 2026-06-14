/**
 * Centralized filter metadata registry — V2 (111 fields)
 *
 * Authoritative source for all filter labels, tooltips, types, domains,
 * defaults, groups, and UI controls. Built from V2 spec §4–§6.
 *
 * Corrections applied:
 * - active_risk_flag_count: domain [0, 8] (not [0, 7])
 * - price_cv_pct: range_numeric + range_input (not percentage + pct_slider)
 */

import type { FilterFieldDefinition, FilterType } from "./types";

// ---------------------------------------------------------------------------
// Budget & grouping metadata (non-field, UI controls)
// ---------------------------------------------------------------------------

export interface SimpleMetadata {
  label: string;
  tooltip?: string;
}

export const SIMPLE_METADATA: Record<string, SimpleMetadata> = {
  budget: { label: "Budget (£)", tooltip: "Total budget available for portfolio construction" },
  moq: { label: "MOQ", tooltip: "Minimum Order Quantity - the number of units per product order" },
  purchaseDiscount: { label: "Discount Rate", tooltip: "Expected purchase discount as a decimal (0.30 = 30% off retail)" },
  maxConcentrationPct: { label: "Max Concentration %", tooltip: "Maximum percentage of total budget that any single product can consume" },
  groupBy: { label: "Portfolio Level", tooltip: "Group portfolios by root categories or subcategories" },
  groupMode: { label: "Presentation", tooltip: "Display results grouped by brand (aggregated) or individual ASINs (granular)" },
  displayMode: { label: "Display", tooltip: "Show filter values as raw numbers or percentages" },
  allowCategories: { label: "Categories", tooltip: "Only include products from these selected categories" },
  excludeCategories: { label: "Exclude Categories", tooltip: "Remove all products from these selected categories" },
  allowBrands: { label: "Brands", tooltip: "Only include products from these selected brands" },
  excludeBrands: { label: "Exclude Brands", tooltip: "Remove all products from these selected brands" },
  allowASINs: { label: "ASINs", tooltip: "Only include these specific ASINs" },
  excludeASINs: { label: "ASINs", tooltip: "Remove these specific ASINs" },
  excludeVariationFamilies: { label: "Variation Families", tooltip: "Remove all products from these variation families" },
  excludeApprovalStatuses: { label: "Approval Status", tooltip: "Remove products with these approval statuses" },
};

// ---------------------------------------------------------------------------
// Helper to create definitions concisely
// ---------------------------------------------------------------------------

function def(
  field_id: string,
  label: string,
  type: FilterType,
  domain: [number | null, number | null],
  defaultMin: number | null,
  defaultMax: number | null,
  group: string,
  uiControl: string,
  tooltip?: string,
  enumValues?: string[],
): FilterFieldDefinition {
  return { field_id, label, type, domain, defaultMin, defaultMax, group, uiControl, tooltip, enumValues };
}

// ---------------------------------------------------------------------------
// ASIN filter definitions (67 fields across 9 groups) — §4
// ---------------------------------------------------------------------------

const ASIN_FILTERS: FilterFieldDefinition[] = [
  // Group 1: Scoring & Ranking (9)
  def("final_score", "Final Score", "range_score", [0, 1], null, null, "scoring", "gradient_slider", "Risk-adjusted composite score combining all four pillars"),
  def("score_percentile", "Score Percentile", "range_percentage", [0, 100], 0, 100, "scoring", "pct_slider", "Percentile rank of final score within the dataset"),
  def("demand_score", "Demand Score", "range_score", [0, 1], null, null, "scoring", "gradient_slider", "Weighted combination of BSR, monthly sales, and rank drops"),
  def("competition_score", "Competition Score", "range_score", [0, 1], null, null, "scoring", "gradient_slider", "Weighted measure of competitive landscape difficulty"),
  def("economics_score", "Economics Score", "range_score", [0, 1], null, null, "scoring", "gradient_slider", "Fee efficiency, price stability, and weight economics"),
  def("listing_score", "Listing Score", "range_score", [0, 1], null, null, "scoring", "gradient_slider", "Product quality perception, reviews, and content"),
  def("composite_score", "Composite Score", "range_score", [0, 1], null, null, "scoring", "gradient_slider", "Pre-risk weighted sum of all four pillar scores"),
  def("risk_multiplier", "Risk Multiplier", "range_score", [0.40, 1.0], null, null, "scoring", "gradient_slider", "Multiplicative risk penalty (1.0 = no risk flags active)"),
  def("rank", "Rank", "range_numeric", [1, null], null, null, "scoring", "range_input", "Position in descending final_score order"),

  // Group 2: Demand Metrics (9)
  def("monthly_sales", "Monthly Sales", "range_numeric", [0, null], null, null, "demand", "range_slider", "Estimated monthly unit sales from Keepa"),
  def("root_bsr", "Root BSR", "range_numeric", [1, null], null, null, "demand", "range_input", "Current Best Seller Rank in root category"),
  def("root_top_pct", "Root Top %", "range_percentage", [0, 100], null, null, "demand", "pct_slider", "Percentile position within root category (lower = better)"),
  def("sub_top_pct", "Sub Top %", "range_percentage", [0, 100], null, null, "demand", "pct_slider", "Percentile position within best subcategory"),
  def("rank_drops_90d", "Rank Drops 90d", "range_numeric", [0, null], null, null, "demand", "range_slider", "Count of BSR drops in last 90 days (sales velocity proxy)"),
  def("monthly_sales_percentile", "Monthly Sales Pctile", "range_percentage", [0, 100], null, null, "demand", "pct_slider", "Dataset-relative sales percentile"),
  def("sales_change_90d_pct", "Sales Change 90d %", "range_percentage", [-100, null], null, null, "demand", "range_input", "Percentage change in sales volume over 90 days"),
  def("bb_oos_90d", "BB OOS 90d", "range_numeric", [0, 90], null, null, "demand", "range_slider", "Days out of stock in last 90 days"),
  def("demand_class", "Demand Class", "enum_select", [null, null], null, null, "demand", "button_group", "Classification of demand pattern stability", ["STABLE", "VOLATILE", "CYCLICAL", "STEADY"]),

  // Group 3: Competition Metrics (3)
  def("top_seller_pct", "Top Seller %", "range_percentage", [0, 100], null, null, "competition", "pct_slider", "Buy Box winner's share of total sales (lower = less dominant)"),
  def("winner_count", "Winner Count", "range_numeric", [0, null], null, null, "competition", "range_slider", "Number of distinct Buy Box winners (more = more competition)"),
  def("flipability", "Flipability", "range_numeric", [0, 100], null, null, "competition", "range_slider", "Price volatility/flipping score (>85 = price war risk)"),

  // Group 4: Economics & Pricing (9)
  def("bb_price", "BB Price", "range_currency", [0, null], null, null, "economics", "currency_slider", "Current Buy Box price"),
  def("bb_price_90d_avg", "BB Price 90d Avg", "range_currency", [0, null], null, null, "economics", "currency_slider", "90-day average Buy Box price"),
  def("bb_lowest", "BB Lowest", "range_currency", [0, null], null, null, "economics", "currency_input", "Lowest price seen in 90 days"),
  def("wholesale_cost", "Wholesale Cost", "range_currency", [0, null], null, null, "economics", "currency_slider", "Estimated cost at 30% below 90d avg price"),
  def("fee_ratio_pct", "Fee Ratio %", "range_percentage", [0, 100], null, null, "economics", "pct_slider", "(FBA fee + referral fee) / BB price × 100"),
  def("price_cv_pct", "Price CV %", "range_numeric", [0, null], null, null, "economics", "range_input", "Coefficient of variation of price (volatility measure)"),
  def("price_floor_risk_pct", "Price Floor Risk %", "range_percentage", [0, 100], null, null, "economics", "pct_slider", "(current - lowest) / current × 100 (downside risk)"),
  def("weight_efficiency", "Weight Efficiency", "range_numeric", [0, null], null, null, "economics", "range_slider", "Price-to-weight ratio (higher = better shipping economics)"),
  def("est_revenue", "Est Revenue", "range_currency", [0, null], null, null, "economics", "currency_slider", "bb_price × monthly_sales (monthly revenue estimate)"),

  // Group 5: Listing Quality (6)
  def("rating", "Rating", "range_numeric", [1.0, 5.0], null, null, "listing", "range_slider", "Product star rating"),
  def("rating_count", "Rating Count", "range_numeric", [0, null], null, null, "listing", "range_slider", "Total number of reviews"),
  def("perceived_quality", "Perceived Quality", "range_numeric", [0, null], null, null, "listing", "range_slider", "rating × log10(rating_count) — quality signal"),
  def("review_momentum", "Review Momentum", "range_numeric", [null, null], null, null, "listing", "range_input", "Negative of rating_count_drop_90d (positive = growing)"),
  def("a_plus_content", "A+ Content", "boolean_tristate", [null, null], null, null, "listing", "tri_toggle", "Whether listing has A+ enhanced content"),
  def("brand_store", "Brand Store", "boolean_tristate", [null, null], null, null, "listing", "tri_toggle", "Whether brand has an Amazon Brand Store"),

  // Group 6: Risk Flags (9)
  def("supply_risk", "Supply Risk", "boolean_tristate", [null, null], null, null, "risk", "tri_toggle", "OOS >10 days OR new_oos >5 OR stock=0"),
  def("pl_flag", "Private Label", "boolean_tristate", [null, null], null, null, "risk", "tri_toggle", "Brand name appears in seller name (private label indicator)"),
  def("heat_sensitive", "Heat Sensitive", "boolean_tristate", [null, null], null, null, "risk", "tri_toggle", "Product is heat-sensitive (storage restrictions)"),
  def("unqualified_bb", "Unqualified BB", "boolean_tristate", [null, null], null, null, "risk", "tri_toggle", "Seller is unqualified for Buy Box (×0.50 penalty)"),
  def("price_war", "Price War", "boolean_tristate", [null, null], null, null, "risk", "tri_toggle", "Flipability >85 indicates active price war"),
  def("bb_monopoly", "BB Monopoly", "boolean_tristate", [null, null], null, null, "risk", "tri_toggle", "Top seller holds ≥90% of Buy Box (×0.80 penalty)"),
  def("heavy_item", "Heavy Item", "boolean_tristate", [null, null], null, null, "risk", "tri_toggle", "Package weight >5000g (higher shipping costs)"),
  def("ip_concern", "IP Concern", "boolean_tristate", [null, null], null, null, "risk", "tri_toggle", "Intellectual property risk flagged"),
  def("active_risk_flag_count", "Active Risk Flags", "range_numeric", [0, 8], null, null, "risk", "range_slider", "Count of active boolean risk flags"),

  // Group 7: Product Identity (11)
  def("asin", "ASIN", "multiselect", [null, null], null, null, "identity", "allow_block_list", "Amazon Standard Identification Number. In brand view, shows all ASINs belonging to the brand"),
  def("category", "Category", "multiselect", [null, null], null, null, "identity", "allow_block_list", "Root product category. In brand view, shows all categories the brand operates in"),
  def("subcategory", "Subcategory", "multiselect", [null, null], null, null, "identity", "allow_block_list", "Product subcategory. In brand view, shows brand's subcategory footprint across all products"),
  def("product_family", "Product Family", "multiselect", [null, null], null, null, "identity", "allow_block_list", "Product family grouping. In brand view, shows families within the brand portfolio"),
  def("brand", "Brand", "multiselect", [null, null], null, null, "identity", "allow_block_list", "Product brand name. In brand view, this shows the parent brand being analyzed"),
  def("brand_search", "Brand Search", "text_search", [null, null], null, null, "identity", "search_input", "Free-text brand name search. In brand view, searches within the current brand"),
  def("title_search", "Title Search", "text_search", [null, null], null, null, "identity", "search_input", "Free-text product title search. In brand view, searches across all brand product titles"),
  def("bb_fulfillment_type", "Fulfillment Type", "enum_select", [null, null], null, null, "identity", "button_group", "Buy Box fulfillment method", ["FBA", "FBM", "AMZ"]),
  def("aggregation_type", "Aggregation Type", "enum_select", [null, null], null, null, "identity", "button_group", "Whether product is standalone or variation family", ["single", "variation"]),
  def("child_count", "Child Count", "range_numeric", [0, null], null, null, "identity", "range_slider", "Number of child ASINs in variation family"),
  def("approval_status", "Approval Status", "multiselect", [null, null], null, null, "identity", "allow_block_list", "Amazon approval/restriction status"),
  def("category_rank", "Category Rank", "range_numeric", [1, null], null, null, "identity", "range_input", "Rank position within category"),

  // Group 8: Budget & Unit Economics (6)
  def("est_unit_cost", "Est Unit Cost", "range_currency", [0, null], null, null, "budget", "currency_slider", "bb_price × purchase_discount"),
  def("max_units", "Max Units", "range_numeric", [0, null], null, null, "budget", "range_input", "Maximum units purchasable within budget"),
  def("moq_pass", "MOQ Pass", "boolean_tristate", [null, null], null, null, "budget", "tri_toggle", "Whether product meets minimum order quantity"),
  def("cost_for_moq", "Cost for MOQ", "range_currency", [0, null], null, null, "budget", "currency_slider", "bb_price × discount × moq (total cost for minimum order)"),
  def("budget_remaining_pct", "Budget Remaining %", "range_percentage", [0, 100], null, null, "budget", "pct_slider", "% of budget left after this product"),
  def("variation_count", "Variation Count", "range_numeric", [0, null], null, null, "budget", "range_slider", "Number of variations in family"),

  // Group 9: Dataset Context (5)
  def("dataset_sales_share_pct", "Sales Share %", "range_percentage", [0, 100], null, null, "context", "pct_slider", "Product's monthly sales / total dataset sales"),
  def("dataset_revenue_share_pct", "Revenue Share %", "range_percentage", [0, 100], null, null, "context", "pct_slider", "Product's est_revenue / total dataset revenue"),
  def("category_avg_score", "Category Avg Score", "range_score", [0, 1], null, null, "context", "gradient_slider", "Mean final_score of all products in same category"),
  def("brand_avg_score", "Brand Avg Score", "range_score", [0, 1], null, null, "context", "gradient_slider", "Mean final_score of all products in same brand"),
  def("category_score_delta", "Category Score Delta", "range_numeric", [-1, 1], null, null, "context", "range_input", "product_score - category_avg_score (outperformance)"),
];

// ---------------------------------------------------------------------------
// Brand filter definitions (19 fields across 3 groups) — §5
// ---------------------------------------------------------------------------

const BRAND_FILTERS: FilterFieldDefinition[] = [
  // Group 1: Brand Scoring (5)
  def("brand_score", "Brand Score", "range_score", [0, 1], null, null, "brand_scoring", "gradient_slider", "Bayesian-shrinkage adjusted brand quality"),
  def("avg_product_score", "Avg Product Score", "range_score", [0, 1], null, null, "brand_scoring", "gradient_slider", "Arithmetic mean of constituent product final_scores"),
  def("constituent_std_dev", "Score Std Dev", "range_numeric", [0, 0.5], null, null, "brand_scoring", "range_slider", "Standard deviation of product scores (lower = more consistent)"),
  def("best_product_score", "Best Product Score", "range_score", [0, 1], null, null, "brand_scoring", "gradient_slider", "Highest-scoring product within brand"),
  def("brand_rank", "Brand Rank", "range_numeric", [1, null], null, null, "brand_scoring", "range_input", "Position by portfolio_fit_score (descending)"),

  // Group 2: Brand Economics (4)
  def("avg_bb_price", "Avg BB Price", "range_currency", [0, null], null, null, "brand_economics", "currency_slider", "Mean Buy Box price across brand's products"),
  def("avf_price", "AVF Price", "range_currency", [0, null], null, null, "brand_economics", "currency_slider", "Average fulfillment price (= avg_bb_price_90d)"),
  def("avg_est_cost", "Avg Est Cost", "range_currency", [0, null], null, null, "brand_economics", "currency_slider", "Mean estimated wholesale cost"),
  def("brand_revenue_share_pct", "Revenue Share %", "range_percentage", [0, 100], null, null, "brand_economics", "pct_slider", "Brand's total revenue / dataset total revenue"),

  // Group 3: Brand Composition (10)
  def("products_in_dataset", "Products in Dataset", "range_numeric", [1, null], null, null, "brand_composition", "range_slider", "Total ASINs belonging to brand in dataset"),
  def("dataset_product_share_pct", "Product Share %", "range_percentage", [0, 100], null, null, "brand_composition", "pct_slider", "Brand product count / total products"),
  def("primary_category", "Primary Category", "multiselect", [null, null], null, null, "brand_composition", "allow_block_list", "Category with most brand products"),
  def("primary_category_share_pct", "Primary Cat Share %", "range_percentage", [0, 100], null, null, "brand_composition", "pct_slider", "% of brand products in primary category"),
  def("top_subcategory", "Top Subcategory", "multiselect", [null, null], null, null, "brand_composition", "allow_block_list", "Subcategory with most brand products"),
  def("top_subcategory_share_pct", "Top Sub Share %", "range_percentage", [0, 100], null, null, "brand_composition", "pct_slider", "% of brand products in top subcategory"),
  def("not_eligible_count", "Not Eligible Count", "range_numeric", [0, null], null, null, "brand_composition", "range_slider", "Products failing eligibility checks"),
  def("ip_concern_count", "IP Concern Count", "range_numeric", [0, null], null, null, "brand_composition", "range_slider", "Products with IP concerns"),
  def("restricted_count", "Restricted Count", "range_numeric", [0, null], null, null, "brand_composition", "range_slider", "Products with restricted approval status"),
  def("brand_note", "Brand Note", "multiselect", [null, null], null, null, "brand_composition", "allow_block_list", "Analyst notes attached to brand"),
];

// ---------------------------------------------------------------------------
// Category filter definitions (25 fields across 6 groups) — §6
// ---------------------------------------------------------------------------

const CATEGORY_FILTERS: FilterFieldDefinition[] = [
  // Group 1: Category Opportunity (5)
  def("opportunity_score", "Opportunity Score", "range_score", [0, 1], null, null, "cat_opportunity", "gradient_slider", "Mean final_score of all products in category"),
  def("median_score", "Median Score", "range_score", [0, 1], null, null, "cat_opportunity", "gradient_slider", "Median (p50) of product scores in category"),
  def("score_std_dev", "Score Std Dev", "range_numeric", [0, 0.5], null, null, "cat_opportunity", "range_slider", "Standard deviation of scores (diversity measure)"),
  def("score_variance", "Score Variance", "range_numeric", [0, 0.25], null, null, "cat_opportunity", "range_slider", "Variance of product scores"),
  def("score_iqr", "Score IQR", "range_numeric", [0, 1], null, null, "cat_opportunity", "range_slider", "Interquartile range (p75 - p25) of scores"),

  // Group 2: Category Volume (5)
  def("cat_products_in_dataset", "Products in Dataset", "range_numeric", [1, null], null, null, "cat_volume", "range_slider", "Product count in category"),
  def("cat_product_share_pct", "Product Share %", "range_percentage", [0, 100], null, null, "cat_volume", "pct_slider", "Category products / total products"),
  def("avg_monthly_sales", "Avg Monthly Sales", "range_numeric", [0, null], null, null, "cat_volume", "range_slider", "Mean monthly sales across category products"),
  def("total_revenue", "Total Revenue", "range_currency", [0, null], null, null, "cat_volume", "currency_slider", "Sum of est_revenue for all products in category"),
  def("cat_revenue_share_pct", "Revenue Share %", "range_percentage", [0, 100], null, null, "cat_volume", "pct_slider", "Category revenue / total dataset revenue"),

  // Group 3: Category Economics (1)
  def("avg_fee_ratio_pct", "Avg Fee Ratio %", "range_percentage", [0, 100], null, null, "cat_economics", "pct_slider", "Mean fee ratio across category products"),

  // Group 4: Category Fulfillment (4)
  def("fba_count_pct", "FBA Count %", "range_percentage", [0, 100], null, null, "cat_fulfillment", "pct_slider", "% of products fulfilled by Amazon"),
  def("fbm_count_pct", "FBM Count %", "range_percentage", [0, 100], null, null, "cat_fulfillment", "pct_slider", "% of products fulfilled by merchant"),
  def("fba_sales_pct", "FBA Sales %", "range_percentage", [0, 100], null, null, "cat_fulfillment", "pct_slider", "% of sales going through FBA"),
  def("fbm_sales_pct", "FBM Sales %", "range_percentage", [0, 100], null, null, "cat_fulfillment", "pct_slider", "% of sales going through FBM"),

  // Group 5: Category Brand Landscape (8)
  def("brand_count", "Brand Count", "range_numeric", [1, null], null, null, "cat_landscape", "range_slider", "Distinct brands in category"),
  def("avg_brand_score", "Avg Brand Score", "range_score", [0, 1], null, null, "cat_landscape", "gradient_slider", "Mean brand_score across category brands"),
  def("dominant_brand", "Dominant Brand", "multiselect", [null, null], null, null, "cat_landscape", "allow_block_list", "Brand with highest revenue share in category"),
  def("leading_product_family", "Leading Family", "multiselect", [null, null], null, null, "cat_landscape", "allow_block_list", "Product family with most products"),
  def("leading_subcategory", "Leading Subcategory", "multiselect", [null, null], null, null, "cat_landscape", "allow_block_list", "Most populated subcategory"),
  def("cat_not_eligible_count", "Not Eligible Count", "range_numeric", [0, null], null, null, "cat_landscape", "range_slider", "Products failing eligibility in category"),
  def("cat_ip_concern_count", "IP Concern Count", "range_numeric", [0, null], null, null, "cat_landscape", "range_slider", "Products with IP concerns in category"),
  def("cat_restricted_count", "Restricted Count", "range_numeric", [0, null], null, null, "cat_landscape", "range_slider", "Products with restricted status in category"),

  // Group 6: Category Selection (2)
  def("category_include", "Include Categories", "multiselect", [null, null], null, null, "cat_selection", "allow_block_list", "Explicitly allowed categories (empty = all)"),
  def("category_exclude", "Exclude Categories", "multiselect", [null, null], null, null, "cat_selection", "allow_block_list", "Explicitly blocked categories"),
];

// ---------------------------------------------------------------------------
// Build lookup maps and grouped exports
// ---------------------------------------------------------------------------

const ALL_FIELDS: FilterFieldDefinition[] = [...ASIN_FILTERS, ...BRAND_FILTERS, ...CATEGORY_FILTERS];

const FIELD_MAP: Record<string, FilterFieldDefinition> = Object.fromEntries(
  ALL_FIELDS.map((f) => [f.field_id, f]),
);

function groupBy(fields: FilterFieldDefinition[]): Record<string, FilterFieldDefinition[]> {
  const groups: Record<string, FilterFieldDefinition[]> = {};
  for (const f of fields) {
    if (!groups[f.group]) groups[f.group] = [];
    groups[f.group].push(f);
  }
  return groups;
}

// ---------------------------------------------------------------------------
// Public API
// ---------------------------------------------------------------------------

export const FILTER_METADATA: Record<string, FilterFieldDefinition> = FIELD_MAP;

export function getAsinFilterGroups(): Record<string, FilterFieldDefinition[]> {
  return groupBy(ASIN_FILTERS);
}

export function getBrandFilterGroups(): Record<string, FilterFieldDefinition[]> {
  return groupBy(BRAND_FILTERS);
}

export function getCategoryFilterGroups(): Record<string, FilterFieldDefinition[]> {
  return groupBy(CATEGORY_FILTERS);
}

export function getFilterDefinition(fieldId: string): FilterFieldDefinition | undefined {
  return FIELD_MAP[fieldId];
}

export function getAllFilterFields(): FilterFieldDefinition[] {
  return ALL_FIELDS;
}

/** Backward-compat: look up simple metadata (budget/grouping/allow-block labels) */
export function getSimpleMetadata(key: string): SimpleMetadata {
  return SIMPLE_METADATA[key] || { label: key, tooltip: undefined };
}

/** @deprecated Use getFilterDefinition or getSimpleMetadata instead */
export function getFilterMetadata(key: string): SimpleMetadata {
  const field = FIELD_MAP[key];
  if (field) return { label: field.label, tooltip: field.tooltip };
  return getSimpleMetadata(key);
}
