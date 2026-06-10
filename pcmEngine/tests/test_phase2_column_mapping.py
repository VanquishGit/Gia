from __future__ import annotations

from pcm_engine.core.column_mapping import (
    ASIN_INGESTION_ALIASES,
    ASIN_INGESTION_MAP,
    map_headers_to_canonical,
)


def test_case_insensitive_and_whitespace_tolerant_matching():
    headers = ["  score  ", "   Demand   ", "Other", "Rank Drops 90d"]
    result = map_headers_to_canonical(headers, ASIN_INGESTION_MAP)

    assert "final_score" in result.mapped
    assert "demand_score" in result.mapped
    assert "rank_drops_90d" in result.mapped

    assert result.mapped["final_score"] == 0
    assert result.mapped["demand_score"] == 1
    assert result.mapped["rank_drops_90d"] == 3


def test_emoji_prefix_stripping():
    headers = ["🏆 Score", "📈 Demand", "   BB Price"]
    result = map_headers_to_canonical(headers, ASIN_INGESTION_MAP)

    assert result.mapped["final_score"] == 0
    assert result.mapped["demand_score"] == 1
    assert "bb_price" in result.mapped
    assert result.mapped["bb_price"] == 2


def test_unmatched_headers_are_returned():
    headers = ["Score", "Unknown Column", "Demand"]
    result = map_headers_to_canonical(headers, ASIN_INGESTION_MAP)

    assert "Unknown Column" in result.unmatched_headers


def test_variation_family_maps_from_family_asin_and_aliases():
    headers = ["Family ASIN", "Score", "Demand"]
    result = map_headers_to_canonical(
        headers, ASIN_INGESTION_MAP, aliases=ASIN_INGESTION_ALIASES
    )
    assert result.mapped["variation_family"] == 0

    headers_alias = ["Parent ASIN", "Score", "Demand"]
    result_alias = map_headers_to_canonical(
        headers_alias, ASIN_INGESTION_MAP, aliases=ASIN_INGESTION_ALIASES
    )
    assert result_alias.mapped["variation_family"] == 0
