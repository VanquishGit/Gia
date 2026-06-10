from __future__ import annotations

from collections import Counter
import math
import re
import statistics


ASIN_PATTERN = re.compile(r"^[A-Z0-9]{10}$")


def clamp01(value: float) -> float:
    return max(0.0, min(1.0, value))


def safe_divide(numerator: float, denominator: float, default: float = 0.0) -> float:
    if denominator == 0:
        return default
    return numerator / denominator


def share_pct(part: float, whole: float) -> float:
    return safe_divide(part, whole) * 100.0


def valid_asin(value: object) -> bool:
    if value is None:
        return False
    return bool(ASIN_PATTERN.fullmatch(str(value).strip().upper()))


def default_amazon_url(asin: str | None, marketplace: str | None = None) -> str | None:
    if not valid_asin(asin):
        return None
    domain = (marketplace or "co.uk").strip().lower()
    domain = domain.removeprefix("amazon.")
    return f"https://www.amazon.{domain}/dp/{str(asin).strip().upper()}"


def numeric_values(values: list[float | int | None]) -> list[float]:
    return [float(value) for value in values if value is not None]


def safe_mean(values: list[float | int | None]) -> float | None:
    numbers = numeric_values(values)
    if not numbers:
        return None
    return statistics.mean(numbers)


def safe_median(values: list[float | int | None]) -> float | None:
    numbers = numeric_values(values)
    if not numbers:
        return None
    return statistics.median(numbers)


def safe_variance(values: list[float | int | None]) -> float | None:
    numbers = numeric_values(values)
    if len(numbers) < 2:
        return None
    return statistics.variance(numbers)


def safe_stdev(values: list[float | int | None]) -> float | None:
    numbers = numeric_values(values)
    if len(numbers) < 2:
        return None
    return statistics.stdev(numbers)


def quantile(values: list[float | int | None], percentile: float) -> float | None:
    numbers = sorted(numeric_values(values))
    if not numbers:
        return None
    if len(numbers) == 1:
        return numbers[0]

    pct = clamp01(percentile)
    position = pct * (len(numbers) - 1)
    lower_index = math.floor(position)
    upper_index = math.ceil(position)
    if lower_index == upper_index:
        return numbers[lower_index]

    lower_value = numbers[lower_index]
    upper_value = numbers[upper_index]
    weight = position - lower_index
    return lower_value + (upper_value - lower_value) * weight


def coefficient_of_variation(values: list[float | int | None]) -> float | None:
    mean_value = safe_mean(values)
    std_value = safe_stdev(values)
    if mean_value in (None, 0) or std_value is None:
        return None
    return std_value / abs(mean_value)


def distribution_stats(values: list[float | int | None]) -> dict[str, float | int | None]:
    numbers = sorted(numeric_values(values))
    if not numbers:
        return {
            "count": 0,
            "min": None,
            "p10": None,
            "p25": None,
            "p50": None,
            "p75": None,
            "p90": None,
            "p95": None,
            "p99": None,
            "max": None,
            "mean": None,
            "variance": None,
            "std_dev": None,
            "cv": None,
            "iqr": None,
        }

    variance_value = safe_variance(numbers)
    std_value = safe_stdev(numbers)
    p25 = quantile(numbers, 0.25)
    p75 = quantile(numbers, 0.75)
    return {
        "count": len(numbers),
        "min": numbers[0],
        "p10": quantile(numbers, 0.10),
        "p25": p25,
        "p50": quantile(numbers, 0.50),
        "p75": p75,
        "p90": quantile(numbers, 0.90),
        "p95": quantile(numbers, 0.95),
        "p99": quantile(numbers, 0.99),
        "max": numbers[-1],
        "mean": statistics.mean(numbers),
        "variance": variance_value,
        "std_dev": std_value,
        "cv": coefficient_of_variation(numbers),
        "iqr": (p75 - p25) if p25 is not None and p75 is not None else None,
    }


def normalized_shares(values: list[float | int | None]) -> list[float]:
    numbers = [max(0.0, float(value)) for value in values if value is not None and float(value) >= 0]
    total = sum(numbers)
    if total <= 0:
        return []
    return [value / total for value in numbers]


def hhi_from_shares(shares: list[float]) -> float | None:
    if not shares:
        return None
    return sum(share * share for share in shares)


def entropy_from_shares(shares: list[float]) -> float | None:
    if not shares:
        return None
    return -sum(share * math.log2(share) for share in shares if share > 0)


def concentration_stats(values: list[float | int | None]) -> dict[str, float | None]:
    shares = normalized_shares(values)
    ordered = sorted(shares, reverse=True)
    return {
        "top1_share_pct": sum(ordered[:1]) * 100.0 if ordered else None,
        "top3_share_pct": sum(ordered[:3]) * 100.0 if ordered else None,
        "top5_share_pct": sum(ordered[:5]) * 100.0 if ordered else None,
        "hhi": hhi_from_shares(shares),
        "entropy": entropy_from_shares(shares),
    }


def concentration_from_labels(labels: list[str]) -> dict[str, float | None]:
    counts = list(Counter(label for label in labels if label).values())
    return concentration_stats(counts)


def rank_band(percentile: float | None) -> str:
    if percentile is None:
        return "Unknown"
    if percentile >= 0.99:
        return "Top 1%"
    if percentile >= 0.95:
        return "Top 5%"
    if percentile >= 0.90:
        return "Top 10%"
    if percentile >= 0.75:
        return "Top 25%"
    if percentile >= 0.50:
        return "Upper Half"
    if percentile >= 0.25:
        return "Lower Half"
    return "Bottom Quartile"
