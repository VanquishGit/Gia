from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import csv
import json
import sqlite3

from .helpers import (
    json_dumps,
    now_iso,
    parse_bool,
    parse_pct,
    parse_seller_info,
    parse_subcategory_ranks,
    safe_float,
    safe_int,
    sha256_file,
)


def clean_text(value: object) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def int_bool(value: object) -> int:
    return 1 if parse_bool(value) else 0


@dataclass(frozen=True)
class FieldSpec:
    canonical_name: str
    source_names: tuple[str, ...]
    parser: object


FIELD_SPECS: tuple[FieldSpec, ...] = (
    FieldSpec("locale", ("Locale",), clean_text),
    FieldSpec("image", ("Image",), clean_text),
    FieldSpec("title", ("Title",), clean_text),
    FieldSpec("sales_rank_current", ("Sales Rank: Current",), safe_int),
    FieldSpec("sales_rank_90d_avg", ("Sales Rank: 90 days avg.",), safe_int),
    FieldSpec("sales_rank_reference", ("Sales Rank: Reference",), clean_text),
    FieldSpec("sales_rank_drops_90d", ("Sales Rank: Drops last 90 days",), safe_int),
    FieldSpec("sales_rank_drop_pct_90d", ("Sales Rank: 90 days drop %",), parse_pct),
    FieldSpec("subcategory_ranks_json", ("Sales Rank: Subcategory Sales Ranks",), parse_subcategory_ranks),
    FieldSpec("monthly_sales", ("Monthly Sales Trends: Bought in past month",), safe_int),
    FieldSpec("sales_change_90d", ("Monthly Sales Trends: 90 days change % monthly sold",), parse_pct),
    FieldSpec("rating", ("Reviews: Rating",), safe_float),
    FieldSpec("rating_count", ("Reviews: Rating Count",), safe_int),
    FieldSpec("rating_count_drop_90d", ("Reviews: Rating Count - 90 days drop %",), parse_pct),
    FieldSpec("bb_price", ("Buy Box: Current",), safe_float),
    FieldSpec("bb_price_90d", ("Buy Box: 90 days avg.",), safe_float),
    FieldSpec("bb_drop_pct_90d", ("Buy Box: 90 days drop %",), parse_pct),
    FieldSpec("bb_lowest", ("Buy Box: Lowest",), safe_float),
    FieldSpec("bb_stock", ("Buy Box: Stock",), safe_int),
    FieldSpec("bb_oos_90d", ("Buy Box: 90 days OOS",), parse_pct),
    FieldSpec("bb_seller_raw", ("Buy Box: Buy Box Seller",), clean_text),
    FieldSpec("bb_std_dev_90d", ("Buy Box: Standard Deviation 90 days",), safe_float),
    FieldSpec("top_seller_pct", ("Buy Box: % Top Seller 90 days",), parse_pct),
    FieldSpec("winner_count", ("Buy Box: Winner Count 90 days",), safe_float),
    FieldSpec("flipability", ("Buy Box: Flipability 90 days",), safe_float),
    FieldSpec("is_fba", ("Buy Box: Is FBA",), int_bool),
    FieldSpec("bb_unqualified", ("Buy Box: Unqualified",), int_bool),
    FieldSpec("bb_amazon_pct", ("Buy Box: % Amazon 90 days",), parse_pct),
    FieldSpec("fba_fee", ("FBA Pick&Pack Fee",), safe_float),
    FieldSpec("referral_fee_pct", ("Referral Fee %",), parse_pct),
    FieldSpec("referral_fee_amt", ("Referral Fee based on current Buy Box price",), safe_float),
    FieldSpec("new_oos_90d", ("New: 90 days OOS",), parse_pct),
    FieldSpec("new_offer_count", ("New Offer Count: Current",), safe_int),
    FieldSpec("tracking_since", ("Tracking since",), clean_text),
    FieldSpec("listed_since", ("Listed since",), clean_text),
    FieldSpec("url", ("URL: Amazon",), clean_text),
    FieldSpec("root_category", ("Categories: Root",), clean_text),
    FieldSpec("sub_category", ("Categories: Sub",), clean_text),
    FieldSpec("category_tree", ("Categories: Tree",), clean_text),
    FieldSpec("website_display_group", ("Website Display Group: Name",), clean_text),
    FieldSpec("asin", ("ASIN",), clean_text),
    FieldSpec("brand", ("Brand",), clean_text),
    FieldSpec("brand_store", ("Brand Store Name",), clean_text),
    FieldSpec("parent_asin", ("Parent ASIN",), clean_text),
    FieldSpec("package_weight_g", ("Package: Weight (g)",), safe_float),
    FieldSpec("item_weight_g", ("Item: Weight (g)",), safe_float),
    FieldSpec("package_dimension", ("Package: Dimension (cm³)", "Package: Dimension (cmÂ³)"), safe_float),
    FieldSpec("is_heat_sensitive", ("Is heat sensitive",), int_bool),
    FieldSpec("has_a_plus", ("A+ Content: Has A+ Content",), int_bool),
    FieldSpec("product_type", ("Type",), clean_text),
    FieldSpec("variation_attributes", ("Variation Attributes",), clean_text),
)


IMPORTANT_FIELDS = ("asin", "title", "sales_rank_current", "sales_rank_reference", "monthly_sales")


def build_column_mapping(headers: list[str]) -> dict[str, str]:
    header_lookup = {header: header for header in headers}
    mapping: dict[str, str] = {}
    for spec in FIELD_SPECS:
        for source_name in spec.source_names:
            if source_name in header_lookup:
                mapping[spec.canonical_name] = source_name
                break
    return mapping


def normalize_row(source_row: dict[str, str], mapping: dict[str, str]) -> dict[str, object]:
    normalized: dict[str, object] = {}
    for spec in FIELD_SPECS:
        source_name = mapping.get(spec.canonical_name)
        raw_value = source_row.get(source_name) if source_name else None
        parsed_value = spec.parser(raw_value) if spec.parser else raw_value
        if spec.canonical_name == "subcategory_ranks_json":
            normalized[spec.canonical_name] = json_dumps(parsed_value or [])
        else:
            normalized[spec.canonical_name] = parsed_value

    bb_seller_name, bb_seller_pct = parse_seller_info(normalized.get("bb_seller_raw"))
    normalized["bb_seller_name"] = bb_seller_name or None
    normalized["bb_seller_pct"] = bb_seller_pct
    return normalized


def parse_query_file(query_path: str | Path | None) -> str | None:
    if query_path is None:
        return None
    text = Path(query_path).read_text(encoding="utf-8")
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        return json_dumps({"raw_text": text})
    return json_dumps(parsed)


def import_keepa_dataset(
    connection: sqlite3.Connection,
    csv_path: str | Path,
    query_path: str | Path | None = None,
    name: str | None = None,
) -> int:
    source_file = Path(csv_path).resolve()
    if not source_file.exists():
        raise FileNotFoundError(f"Dataset file not found: {source_file}")

    query_payload = parse_query_file(query_path)
    dataset_name = name or source_file.stem
    csv_checksum = sha256_file(source_file)
    imported_at = now_iso()

    with source_file.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        headers = reader.fieldnames or []
        mapping = build_column_mapping(headers)
        missing_fields = sorted(field for field in IMPORTANT_FIELDS if field not in mapping)
        unmapped_columns = sorted(column for column in headers if column not in mapping.values())

        import_report = {
            "source_columns": headers,
            "mapped_fields": mapping,
            "missing_important_fields": missing_fields,
            "unmapped_source_columns": unmapped_columns,
        }

        dataset_cursor = connection.execute(
            """
            INSERT INTO datasets (name, marketplace, locale, source_type, checksum, source_file, imported_at, query_payload_json, import_report_json)
            VALUES (?, NULL, NULL, 'keepa_csv', ?, ?, ?, ?, ?)
            """,
            (dataset_name, csv_checksum, str(source_file), imported_at, query_payload, json_dumps(import_report)),
        )
        dataset_id = int(dataset_cursor.lastrowid)

        connection.execute(
            """
            INSERT INTO dataset_files (dataset_id, file_role, path, checksum, size_bytes, created_at)
            VALUES (?, 'dataset_csv', ?, ?, ?, ?)
            """,
            (dataset_id, str(source_file), csv_checksum, source_file.stat().st_size, imported_at),
        )
        if query_path is not None:
            query_file = Path(query_path).resolve()
            connection.execute(
                """
                INSERT INTO dataset_files (dataset_id, file_role, path, checksum, size_bytes, created_at)
                VALUES (?, 'query_file', ?, ?, ?, ?)
                """,
                (dataset_id, str(query_file), sha256_file(query_file), query_file.stat().st_size, imported_at),
            )

        row_count = 0
        dataset_locale: str | None = None
        for row_number, source_row in enumerate(reader, start=1):
            row_count += 1
            normalized = normalize_row(source_row, mapping)
            if dataset_locale is None and normalized.get("locale"):
                dataset_locale = str(normalized["locale"])

            connection.execute(
                "INSERT INTO products_raw (dataset_id, row_number, raw_json) VALUES (?, ?, ?)",
                (dataset_id, row_number, json_dumps(source_row)),
            )
            connection.execute(
                """
                INSERT INTO products_normalized (
                    dataset_id, row_number, locale, image, title, sales_rank_current, sales_rank_90d_avg,
                    sales_rank_reference, sales_rank_drops_90d, sales_rank_drop_pct_90d, subcategory_ranks_json,
                    monthly_sales, sales_change_90d, rating, rating_count, rating_count_drop_90d, bb_price,
                    bb_price_90d, bb_drop_pct_90d, bb_lowest, bb_stock, bb_oos_90d, bb_seller_raw, bb_seller_name,
                    bb_seller_pct, bb_std_dev_90d, top_seller_pct, winner_count, flipability, is_fba,
                    bb_unqualified, bb_amazon_pct, fba_fee, referral_fee_pct, referral_fee_amt, new_oos_90d,
                    new_offer_count, tracking_since, listed_since, url, root_category, sub_category, category_tree,
                    website_display_group, asin, brand, brand_store, parent_asin, package_weight_g, item_weight_g,
                    package_dimension, is_heat_sensitive, has_a_plus, product_type, variation_attributes
                ) VALUES (
                    :dataset_id, :row_number, :locale, :image, :title, :sales_rank_current, :sales_rank_90d_avg,
                    :sales_rank_reference, :sales_rank_drops_90d, :sales_rank_drop_pct_90d, :subcategory_ranks_json,
                    :monthly_sales, :sales_change_90d, :rating, :rating_count, :rating_count_drop_90d, :bb_price,
                    :bb_price_90d, :bb_drop_pct_90d, :bb_lowest, :bb_stock, :bb_oos_90d, :bb_seller_raw, :bb_seller_name,
                    :bb_seller_pct, :bb_std_dev_90d, :top_seller_pct, :winner_count, :flipability, :is_fba,
                    :bb_unqualified, :bb_amazon_pct, :fba_fee, :referral_fee_pct, :referral_fee_amt, :new_oos_90d,
                    :new_offer_count, :tracking_since, :listed_since, :url, :root_category, :sub_category, :category_tree,
                    :website_display_group, :asin, :brand, :brand_store, :parent_asin, :package_weight_g, :item_weight_g,
                    :package_dimension, :is_heat_sensitive, :has_a_plus, :product_type, :variation_attributes
                )
                """,
                {"dataset_id": dataset_id, "row_number": row_number, **normalized},
            )

        connection.execute(
            """
            UPDATE datasets
            SET row_count = ?, locale = ?, marketplace = ?
            WHERE id = ?
            """,
            (row_count, dataset_locale, dataset_locale, dataset_id),
        )
        connection.commit()
        return dataset_id


def fetch_normalized_products(connection: sqlite3.Connection, dataset_id: int) -> list[dict[str, object]]:
    rows = connection.execute(
        "SELECT * FROM products_normalized WHERE dataset_id = ? ORDER BY row_number",
        (dataset_id,),
    ).fetchall()
    return [dict(row) for row in rows]


def list_datasets(connection: sqlite3.Connection) -> list[sqlite3.Row]:
    return connection.execute(
        "SELECT * FROM datasets ORDER BY id DESC"
    ).fetchall()
