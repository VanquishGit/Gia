from __future__ import annotations

from pcm_engine.core.type_coercion import (
    parse_bool,
    parse_percentage,
    safe_float,
    safe_int,
)


def test_safe_float_normal():
    assert safe_float(1) == 1.0
    assert safe_float(1.25) == 1.25


def test_safe_float_currency_symbols_and_commas():
    assert safe_float("£1,234.56") == 1234.56
    assert safe_float("$99") == 99.0


def test_safe_float_percentage_strips_percent_marker():
    assert safe_float("12.3%") == 12.3


def test_safe_float_blank_returns_none():
    assert safe_float("") is None
    assert safe_float("-") is None
    assert safe_float("—") is None
    assert safe_float(None) is None


def test_safe_int_from_float_string():
    assert safe_int("12.0") == 12
    assert safe_int("12") == 12


def test_parse_bool_yes_no_true_false():
    assert parse_bool("Yes") is True
    assert parse_bool("No") is False
    assert parse_bool("True") is True
    assert parse_bool("False") is False
    assert parse_bool(1) is True
    assert parse_bool(0) is False


def test_parse_bool_blank_uses_default():
    assert parse_bool(None, default=True) is True
    assert parse_bool("", default=False) is False


def test_parse_percentage_divides_by_100_when_percent_present():
    assert parse_percentage("12%") == 0.12
    assert parse_percentage("12.5%") == 0.125


def test_parse_percentage_fraction_is_unchanged():
    assert parse_percentage(0.12) == 0.12
