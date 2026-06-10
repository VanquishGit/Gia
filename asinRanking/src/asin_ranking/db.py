from __future__ import annotations

from pathlib import Path
import sqlite3


SCHEMA_VERSION = 2


MIGRATIONS: dict[int, str] = {
    1: """
    CREATE TABLE IF NOT EXISTS reference_sets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        type TEXT NOT NULL,
        version TEXT NOT NULL,
        marketplace TEXT NOT NULL,
        source_file TEXT,
        checksum TEXT,
        effective_date TEXT,
        is_active INTEGER NOT NULL DEFAULT 0,
        created_at TEXT NOT NULL
    );

    CREATE UNIQUE INDEX IF NOT EXISTS idx_reference_sets_unique
        ON reference_sets(type, marketplace, version);

    CREATE TABLE IF NOT EXISTS reference_categories (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        reference_set_id INTEGER NOT NULL REFERENCES reference_sets(id) ON DELETE CASCADE,
        category_tree TEXT NOT NULL,
        keepa_category_id TEXT,
        canonical_category_name TEXT NOT NULL,
        product_count INTEGER,
        lowest_root_bsr INTEGER,
        avg_buy_box_price REAL,
        avg_buy_box_drop_pct_90d REAL,
        avg_reviews_count REAL,
        fba_buy_box_share_pct REAL,
        raw_payload_json TEXT NOT NULL
    );

    CREATE INDEX IF NOT EXISTS idx_reference_categories_lookup
        ON reference_categories(reference_set_id, canonical_category_name);

    CREATE TABLE IF NOT EXISTS category_aliases (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        marketplace TEXT NOT NULL,
        alias_name TEXT NOT NULL,
        canonical_category_name TEXT NOT NULL,
        confidence REAL NOT NULL DEFAULT 1.0,
        notes TEXT,
        created_at TEXT NOT NULL
    );

    CREATE UNIQUE INDEX IF NOT EXISTS idx_category_aliases_unique
        ON category_aliases(marketplace, alias_name);

    CREATE TABLE IF NOT EXISTS datasets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        marketplace TEXT,
        locale TEXT,
        source_type TEXT NOT NULL,
        checksum TEXT,
        source_file TEXT,
        imported_at TEXT NOT NULL,
        row_count INTEGER NOT NULL DEFAULT 0,
        query_payload_json TEXT,
        import_report_json TEXT
    );

    CREATE TABLE IF NOT EXISTS dataset_files (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        dataset_id INTEGER NOT NULL REFERENCES datasets(id) ON DELETE CASCADE,
        file_role TEXT NOT NULL,
        path TEXT NOT NULL,
        checksum TEXT,
        size_bytes INTEGER,
        created_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS products_raw (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        dataset_id INTEGER NOT NULL REFERENCES datasets(id) ON DELETE CASCADE,
        row_number INTEGER NOT NULL,
        raw_json TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS products_normalized (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        dataset_id INTEGER NOT NULL REFERENCES datasets(id) ON DELETE CASCADE,
        row_number INTEGER NOT NULL,
        locale TEXT,
        image TEXT,
        title TEXT,
        sales_rank_current INTEGER,
        sales_rank_90d_avg INTEGER,
        sales_rank_reference TEXT,
        sales_rank_drops_90d INTEGER,
        sales_rank_drop_pct_90d REAL,
        subcategory_ranks_json TEXT,
        monthly_sales INTEGER,
        sales_change_90d REAL,
        rating REAL,
        rating_count INTEGER,
        rating_count_drop_90d REAL,
        bb_price REAL,
        bb_price_90d REAL,
        bb_drop_pct_90d REAL,
        bb_lowest REAL,
        bb_stock INTEGER,
        bb_oos_90d REAL,
        bb_seller_raw TEXT,
        bb_seller_name TEXT,
        bb_seller_pct REAL,
        bb_std_dev_90d REAL,
        top_seller_pct REAL,
        winner_count REAL,
        flipability REAL,
        is_fba INTEGER,
        bb_unqualified INTEGER,
        bb_amazon_pct REAL,
        fba_fee REAL,
        referral_fee_pct REAL,
        referral_fee_amt REAL,
        new_oos_90d REAL,
        new_offer_count INTEGER,
        tracking_since TEXT,
        listed_since TEXT,
        url TEXT,
        root_category TEXT,
        sub_category TEXT,
        category_tree TEXT,
        website_display_group TEXT,
        asin TEXT,
        brand TEXT,
        brand_store TEXT,
        parent_asin TEXT,
        package_weight_g REAL,
        item_weight_g REAL,
        package_dimension REAL,
        is_heat_sensitive INTEGER,
        has_a_plus INTEGER,
        product_type TEXT,
        variation_attributes TEXT
    );

    CREATE INDEX IF NOT EXISTS idx_products_normalized_dataset
        ON products_normalized(dataset_id);

    CREATE TABLE IF NOT EXISTS scoring_runs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        dataset_id INTEGER NOT NULL REFERENCES datasets(id) ON DELETE CASCADE,
        reference_set_id INTEGER NOT NULL REFERENCES reference_sets(id),
        profile_name TEXT NOT NULL,
        status TEXT NOT NULL,
        created_at TEXT NOT NULL,
        completed_at TEXT,
        entity_count INTEGER,
        brand_count INTEGER,
        output_notes TEXT
    );

    CREATE TABLE IF NOT EXISTS entity_scores (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        run_id INTEGER NOT NULL REFERENCES scoring_runs(id) ON DELETE CASCADE,
        rank INTEGER NOT NULL,
        category_rank INTEGER,
        entity_asin TEXT,
        source_asin TEXT,
        title TEXT,
        brand TEXT,
        resolved_category TEXT,
        best_sub_name TEXT,
        final_score REAL,
        composite_score REAL,
        risk_multiplier REAL,
        demand_score REAL,
        competition_score REAL,
        economics_score REAL,
        listing_score REAL,
        root_bsr INTEGER,
        root_top_pct REAL,
        root_bsr_score REAL,
        best_sub_top_pct REAL,
        sub_bsr_score REAL,
        monthly_sales REAL,
        rank_drops_90d REAL,
        top_seller_pct REAL,
        winner_count REAL,
        flipability REAL,
        is_fba INTEGER,
        fee_ratio REAL,
        price_cv REAL,
        price_floor_risk REAL,
        weight_efficiency REAL,
        rating REAL,
        rating_count REAL,
        perceived_quality REAL,
        review_momentum REAL,
        has_a_plus INTEGER,
        brand_store TEXT,
        supply_risk INTEGER,
        pl_flag INTEGER,
        heat_flag INTEGER,
        unqualified_flag INTEGER,
        price_war_flag INTEGER,
        bb_monopoly_flag INTEGER,
        heavy_flag INTEGER,
        demand_class TEXT,
        bb_price REAL,
        est_revenue REAL,
        est_unit_cost REAL,
        max_affordable_units INTEGER,
        moq_pass INTEGER,
        cost_for_moq REAL,
        budget_remaining REAL,
        is_variation INTEGER,
        child_count INTEGER,
        child_asins_json TEXT,
        metrics_json TEXT
    );

    CREATE INDEX IF NOT EXISTS idx_entity_scores_run
        ON entity_scores(run_id, rank);

    CREATE TABLE IF NOT EXISTS brand_scores (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        run_id INTEGER NOT NULL REFERENCES scoring_runs(id) ON DELETE CASCADE,
        brand TEXT NOT NULL,
        brand_score REAL,
        confidence_lower REAL,
        confidence_upper REAL,
        product_count INTEGER,
        shrinkage REAL,
        score_stddev REAL,
        primary_category TEXT,
        total_revenue REAL,
        avg_revenue REAL,
        flag TEXT
    );

    CREATE INDEX IF NOT EXISTS idx_brand_scores_run
        ON brand_scores(run_id, brand);

    CREATE TABLE IF NOT EXISTS exports (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        run_id INTEGER NOT NULL REFERENCES scoring_runs(id) ON DELETE CASCADE,
        export_type TEXT NOT NULL,
        path TEXT NOT NULL,
        created_at TEXT NOT NULL
    );
    """,
    2: """
    ALTER TABLE entity_scores ADD COLUMN bb_price_90d_avg REAL;
    ALTER TABLE entity_scores ADD COLUMN est_cost_30pct REAL;
    ALTER TABLE entity_scores ADD COLUMN est_wholesale_cost_30pct REAL;

    ALTER TABLE brand_scores ADD COLUMN avg_bb_price REAL;
    ALTER TABLE brand_scores ADD COLUMN avg_bb_price_90d REAL;
    ALTER TABLE brand_scores ADD COLUMN avg_est_cost_30pct REAL;
    """,
}


def connect_db(path: str | Path) -> sqlite3.Connection:
    connection = sqlite3.connect(Path(path))
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON;")
    connection.execute("PRAGMA journal_mode = WAL;")
    return connection


def ensure_db(path: str | Path) -> sqlite3.Connection:
    db_path = Path(path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    connection = connect_db(db_path)
    apply_migrations(connection)
    return connection


def apply_migrations(connection: sqlite3.Connection) -> None:
    current_version = connection.execute("PRAGMA user_version").fetchone()[0]
    if current_version >= SCHEMA_VERSION:
        return

    for version in range(current_version + 1, SCHEMA_VERSION + 1):
        script = MIGRATIONS[version]
        connection.executescript(script)
        connection.execute(f"PRAGMA user_version = {version}")
    connection.commit()
