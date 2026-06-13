/**
 * Centralized filter metadata registry
 * 
 * This file defines all filter labels and tooltips in one place.
 * To add a tooltip for a new filter, simply add an entry to FILTER_METADATA.
 * 
 * The system automatically falls back to plain labels if no tooltip is defined.
 */

export interface FilterMetadata {
  label: string;
  tooltip?: string;
}

export const FILTER_METADATA: Record<string, FilterMetadata> = {
  // ==========================================================================
  // Budget Filters
  // ==========================================================================
  budget: {
    label: "Budget (£)",
    tooltip: "Total budget available for portfolio construction",
  },
  moq: {
    label: "MOQ",
    tooltip: "Minimum Order Quantity - the number of units per product order",
  },
  purchaseDiscount: {
    label: "Discount Rate",
    tooltip:
      "Expected purchase discount as a decimal (0.30 = 30% off retail price)",
  },
  maxConcentrationPct: {
    label: "Max Concentration %",
    tooltip:
      "Maximum percentage of total budget that any single product can consume. In Brand mode, selects the best products that fit within this limit. Prevents over-concentration risk.",
  },

  // ==========================================================================
  // Grouping & Presentation
  // ==========================================================================
  groupBy: {
    label: "Portfolio Level",
    tooltip:
      "Group portfolios by root categories (top-level) or subcategories (nested)",
  },
  groupMode: {
    label: "Presentation",
    tooltip:
      "Display results grouped by brand (aggregated) or individual ASINs (granular)",
  },
  displayMode: {
    label: "Display",
    tooltip: "Show filter values as raw numbers or percentages",
  },

  // ==========================================================================
  // Allow/Block Filters
  // ==========================================================================
  allowCategories: {
    label: "Categories",
    tooltip: "Only include products from these selected categories",
  },
  excludeCategories: {
    label: "Exclude Categories",
    tooltip: "Remove all products from these selected categories",
  },
  allowBrands: {
    label: "Brands",
    tooltip: "Only include products from these selected brands",
  },
  excludeBrands: {
    label: "Exclude Brands",
    tooltip: "Remove all products from these selected brands",
  },
  allowASINs: {
    label: "ASINs",
    tooltip: "Only include these specific ASINs in the portfolio",
  },
  excludeASINs: {
    label: "ASINs",
    tooltip: "Remove these specific ASINs from consideration",
  },
  excludeVariationFamilies: {
    label: "Variation Families",
    tooltip: "Remove all products from these variation families",
  },
  excludeApprovalStatuses: {
    label: "Approval Status",
    tooltip: "Remove products with these approval statuses",
  },

  // ==========================================================================
  // Common ASIN Parameters (dynamically loaded from workbook)
  // ==========================================================================
  // Brand-level parameters
  brand_score: {
    label: "Brand Score",
    tooltip:
      "Overall brand opportunity score based on multiple ranking factors",
  },
  brand_consistency: {
    label: "Brand Consistency",
    tooltip: "How consistent the brand's product lineup is in this category",
  },
  brand_breadth: {
    label: "Brand Breadth",
    tooltip: "Number of products the brand has in this category",
  },
  brand_accessibility: {
    label: "Brand Accessibility",
    tooltip: "How easy it is to source products from this brand",
  },

  // Category-level parameters
  category_competition: {
    label: "Category Competition",
    tooltip: "Market competition intensity within this category",
  },
  category_concentration: {
    label: "Category Concentration",
    tooltip: "Market share concentration among top players in this category",
  },
  category_hhi: {
    label: "Category HHI",
    tooltip:
      "Herfindahl-Hirschman Index - measures market concentration (higher = less competitive)",
  },
  market_size: {
    label: "Market Size",
    tooltip: "Total addressable market size for this category",
  },

  // Product-level parameters
  final_score: {
    label: "Final Score",
    tooltip: "Composite opportunity score for this ASIN",
  },
  bb_price: {
    label: "Buy Box Price",
    tooltip: "Current Buy Box price on Amazon",
  },
  monthly_revenue: {
    label: "Monthly Revenue",
    tooltip: "Estimated monthly revenue for this ASIN",
  },
  review_count: {
    label: "Review Count",
    tooltip: "Total number of customer reviews",
  },
  rating: {
    label: "Rating",
    tooltip: "Average customer rating (1-5 stars)",
  },
};

/**
 * Get filter metadata by key with automatic fallback
 * 
 * @param key - The filter key to look up
 * @returns FilterMetadata with label and optional tooltip
 */
export function getFilterMetadata(key: string): FilterMetadata {
  return FILTER_METADATA[key] || { label: key, tooltip: undefined };
}
