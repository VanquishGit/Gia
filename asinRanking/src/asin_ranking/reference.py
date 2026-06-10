from __future__ import annotations

from pathlib import Path
import sqlite3

import pandas as pd

from .helpers import json_dumps, now_iso, parse_pct, safe_float, safe_int, sha256_file, strip_count_suffix


REFERENCE_TYPE = "keepa_category_stats"


DEFAULT_CATEGORY_ALIASES: list[tuple[str, str, float, str]] = [
    ("Beauty", "Beauty", 1.0, "Exact alias"),
    ("Health and Beauty", "Beauty", 0.8, "Website display group alias"),
    ("Health & Beauty", "Beauty", 0.8, "Website display group alias"),
    ("Automotive", "Automotive", 1.0, "Exact alias"),
    ("Baby Products", "Baby Products", 1.0, "Exact alias"),
    ("Books", "Books", 1.0, "Exact alias"),
    ("Business, Industry & Science", "Business, Industry & Science", 1.0, "Exact alias"),
    ("Computers", "Computers & Accessories", 0.9, "Legacy alias"),
    ("Computers & Accessories", "Computers & Accessories", 1.0, "Exact alias"),
    ("DIY & Tools", "DIY & Tools", 1.0, "Exact alias"),
    ("Electronics", "Electronics & Photo", 0.9, "Legacy alias"),
    ("Electronics & Photo", "Electronics & Photo", 1.0, "Exact alias"),
    ("Fashion", "Fashion", 1.0, "Exact alias"),
    ("Garden", "Garden", 1.0, "Normalized suffix removal"),
    ("Garden (3)", "Garden", 1.0, "Reference row normalization"),
    ("Grocery", "Grocery", 1.0, "Exact alias"),
    ("Health & Personal Care", "Health & Personal Care", 1.0, "Exact alias"),
    ("Home", "Home & Garden", 0.8, "Legacy alias"),
    ("Home & Garden", "Home & Garden", 1.0, "Exact alias"),
    ("Home & Kitchen", "Home & Garden", 1.0, "Scoring reference mapping"),
    ("Home & Kitchen (2)", "Home & Kitchen", 1.0, "Reference row normalization"),
    ("Lighting", "Lighting", 1.0, "Exact alias"),
    ("Musical Instruments", "Musical Instruments & DJ", 0.9, "Legacy alias"),
    ("Musical Instruments & DJ", "Musical Instruments & DJ", 1.0, "Exact alias"),
    ("Office Products", "Stationery & Office Supplies", 0.8, "Legacy alias"),
    ("PC & Video Games", "PC & Video Games", 1.0, "Exact alias"),
    ("Pet Products", "Pet Supplies", 0.8, "Legacy alias"),
    ("Pet Supplies", "Pet Supplies", 1.0, "Exact alias"),
    ("Sports & Outdoors", "Sports & Outdoors", 1.0, "Exact alias"),
    ("Stationery & Office Supplies", "Stationery & Office Supplies", 1.0, "Exact alias"),
    ("Toys & Games", "Toys & Games", 1.0, "Exact alias"),
]


def canonicalize_reference_category(raw_name: str) -> str:
    cleaned = strip_count_suffix(raw_name)
    if cleaned == "Garden":
        return "Garden"
    return cleaned


def seed_default_aliases(connection: sqlite3.Connection, marketplace: str) -> None:
    timestamp = now_iso()
    connection.executemany(
        """
        INSERT INTO category_aliases (marketplace, alias_name, canonical_category_name, confidence, notes, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
        ON CONFLICT(marketplace, alias_name) DO UPDATE SET
            canonical_category_name = excluded.canonical_category_name,
            confidence = excluded.confidence,
            notes = excluded.notes
        """,
        [(marketplace, alias_name, canonical_name, confidence, notes, timestamp) for alias_name, canonical_name, confidence, notes in DEFAULT_CATEGORY_ALIASES],
    )
    connection.commit()


def list_reference_sets(connection: sqlite3.Connection, marketplace: str | None = None) -> list[sqlite3.Row]:
    if marketplace:
        return connection.execute(
            """
            SELECT rs.*, COUNT(rc.id) AS category_count
            FROM reference_sets rs
            LEFT JOIN reference_categories rc ON rc.reference_set_id = rs.id
            WHERE rs.marketplace = ?
            GROUP BY rs.id
            ORDER BY rs.is_active DESC, rs.id DESC
            """,
            (marketplace,),
        ).fetchall()
    return connection.execute(
        """
        SELECT rs.*, COUNT(rc.id) AS category_count
        FROM reference_sets rs
        LEFT JOIN reference_categories rc ON rc.reference_set_id = rs.id
        GROUP BY rs.id
        ORDER BY rs.is_active DESC, rs.id DESC
        """
    ).fetchall()


def activate_reference_set(connection: sqlite3.Connection, reference_set_id: int) -> None:
    row = connection.execute(
        "SELECT id, marketplace, type FROM reference_sets WHERE id = ?",
        (reference_set_id,),
    ).fetchone()
    if row is None:
        raise ValueError(f"Reference set {reference_set_id} was not found.")
    connection.execute(
        "UPDATE reference_sets SET is_active = 0 WHERE marketplace = ? AND type = ?",
        (row["marketplace"], row["type"]),
    )
    connection.execute("UPDATE reference_sets SET is_active = 1 WHERE id = ?", (reference_set_id,))
    connection.commit()


def get_active_reference_set(connection: sqlite3.Connection, marketplace: str = "co.uk") -> sqlite3.Row:
    row = connection.execute(
        """
        SELECT *
        FROM reference_sets
        WHERE marketplace = ? AND type = ? AND is_active = 1
        ORDER BY id DESC
        LIMIT 1
        """,
        (marketplace, REFERENCE_TYPE),
    ).fetchone()
    if row is None:
        raise ValueError(
            "No active Keepa category stats reference set is available. Seed one with "
            "'asin-ranking ref-seed-category-stats <xlsx>'."
        )
    return row


def load_category_aliases(connection: sqlite3.Connection, marketplace: str = "co.uk") -> dict[str, str]:
    rows = connection.execute(
        "SELECT alias_name, canonical_category_name FROM category_aliases WHERE marketplace = ?",
        (marketplace,),
    ).fetchall()
    aliases = {row["alias_name"]: row["canonical_category_name"] for row in rows}
    lower_case_aliases = {row["alias_name"].lower(): row["canonical_category_name"] for row in rows}
    aliases.update(lower_case_aliases)
    return aliases


def load_category_sizes(connection: sqlite3.Connection, reference_set_id: int) -> dict[str, int]:
    rows = connection.execute(
        """
        SELECT canonical_category_name, product_count
        FROM reference_categories
        WHERE reference_set_id = ?
        """,
        (reference_set_id,),
    ).fetchall()
    sizes: dict[str, int] = {}
    for row in rows:
        if row["product_count"] is None:
            continue
        name = row["canonical_category_name"]
        sizes[name] = max(sizes.get(name, 0), int(row["product_count"]))
    return sizes


def seed_category_stats(
    connection: sqlite3.Connection,
    workbook_path: str | Path,
    marketplace: str = "co.uk",
    name: str | None = None,
    version: str | None = None,
    activate: bool = True,
) -> int:
    workbook = Path(workbook_path).resolve()
    if not workbook.exists():
        raise FileNotFoundError(f"Category stats workbook not found: {workbook}")

    dataframe = pd.read_excel(workbook)
    checksum = sha256_file(workbook)
    reference_name = name or "Keepa category stats"
    reference_version = version or now_iso()
    existing = connection.execute(
        """
        SELECT id
        FROM reference_sets
        WHERE type = ? AND marketplace = ? AND version = ?
        """,
        (REFERENCE_TYPE, marketplace, reference_version),
    ).fetchone()

    if existing:
        reference_set_id = int(existing["id"])
        connection.execute(
            """
            UPDATE reference_sets
            SET name = ?, source_file = ?, checksum = ?, effective_date = ?
            WHERE id = ?
            """,
            (reference_name, str(workbook), checksum, reference_version, reference_set_id),
        )
        connection.execute("DELETE FROM reference_categories WHERE reference_set_id = ?", (reference_set_id,))
    else:
        cursor = connection.execute(
            """
            INSERT INTO reference_sets (name, type, version, marketplace, source_file, checksum, effective_date, is_active, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, 0, ?)
            """,
            (reference_name, REFERENCE_TYPE, reference_version, marketplace, str(workbook), checksum, reference_version, now_iso()),
        )
        reference_set_id = int(cursor.lastrowid)

    insert_rows: list[tuple[object, ...]] = []
    alias_rows: list[tuple[str, str, float, str]] = []
    for _, source_row in dataframe.iterrows():
        category_tree = str(source_row.get("Category Trees", "")).strip()
        if not category_tree:
            continue
        canonical_name = canonicalize_reference_category(category_tree)
        payload = {column: source_row[column] for column in dataframe.columns}
        insert_rows.append(
            (
                reference_set_id,
                category_tree,
                str(source_row.get("Category ID", "")).strip() or None,
                canonical_name,
                safe_int(source_row.get("NUmber of products")),
                safe_int(source_row.get("Lowest (root category) Sales Rank")),
                safe_float(source_row.get("Avg. Buy Box Price")),
                parse_pct(source_row.get("Avg. Buy Box Drop % (90 Days)")),
                safe_float(source_row.get("Avg. Reviews Count")),
                parse_pct(source_row.get("FBA Buy Box Share (%)")),
                json_dumps(payload),
            )
        )
        alias_rows.append((category_tree, canonical_name, 1.0, "Reference row self-alias"))
        alias_rows.append((canonical_name, canonical_name, 1.0, "Canonical self-alias"))

    connection.executemany(
        """
        INSERT INTO reference_categories (
            reference_set_id,
            category_tree,
            keepa_category_id,
            canonical_category_name,
            product_count,
            lowest_root_bsr,
            avg_buy_box_price,
            avg_buy_box_drop_pct_90d,
            avg_reviews_count,
            fba_buy_box_share_pct,
            raw_payload_json
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        insert_rows,
    )

    timestamp = now_iso()
    connection.executemany(
        """
        INSERT INTO category_aliases (marketplace, alias_name, canonical_category_name, confidence, notes, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
        ON CONFLICT(marketplace, alias_name) DO UPDATE SET
            canonical_category_name = excluded.canonical_category_name,
            confidence = excluded.confidence,
            notes = excluded.notes
        """,
        [(marketplace, alias_name, canonical_name, confidence, notes, timestamp) for alias_name, canonical_name, confidence, notes in alias_rows],
    )
    connection.commit()

    seed_default_aliases(connection, marketplace)
    if activate:
        activate_reference_set(connection, reference_set_id)

    return reference_set_id
