from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import json
import math
import re


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def sha256_file(path: str | Path) -> str:
    digest = sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def safe_float(value: object, default: float | None = None) -> float | None:
    if value is None:
        return default
    text = str(value).strip()
    if text == "" or text == "-" or text.lower() == "n/a":
        return default
    text = text.replace(",", "").replace("%", "")
    text = re.sub(r"[^\d.\-]", "", text)
    if text in {"", "-", ".", "-."}:
        return default
    try:
        return float(text)
    except ValueError:
        return default


def safe_int(value: object, default: int | None = None) -> int | None:
    parsed = safe_float(value, default=None)
    if parsed is None:
        return default
    return int(parsed)


def parse_pct(value: object, default: float | None = None) -> float | None:
    return safe_float(value, default=default)


def parse_bool(value: object) -> bool:
    if value is None:
        return False
    return str(value).strip().lower() in {"1", "true", "yes", "y"}


def parse_subcategory_ranks(text: object) -> list[dict[str, object]]:
    if text is None:
        return []
    source = str(text).strip()
    if source == "" or source == "-" or source.lower() == "n/a":
        return []

    entries = re.split(r",\s*(?=#\s*\d)", source)
    parsed: list[dict[str, object]] = []
    for entry in entries:
        match = re.match(r"#\s*([\d,]+)\s*\|\s*Top\s*([\d.]+)\s*%\s*\|\s*(.+)", entry.strip())
        if not match:
            continue
        parsed.append(
            {
                "rank": int(match.group(1).replace(",", "")),
                "top_pct": float(match.group(2)),
                "subcategory": match.group(3).strip(),
            }
        )
    return parsed


def parse_seller_info(text: object) -> tuple[str, float | None]:
    if text is None:
        return ("", None)
    source = str(text).strip()
    if source == "" or source == "-":
        return ("", None)
    match = re.match(r"(.+?)\s*\(([\d.]+)\s*%\)\s*/\s*\S+", source)
    if not match:
        return (source, None)
    return (match.group(1).strip(), float(match.group(2)))


def json_dumps(data: object) -> str:
    return json.dumps(data, ensure_ascii=True, sort_keys=True)


def json_loads(text: str | None, default: object = None) -> object:
    if not text:
        return default
    return json.loads(text)


def weighted_average(values: list[tuple[float | None, float]]) -> float | None:
    filtered = [(value, weight) for value, weight in values if value is not None and weight > 0]
    if not filtered:
        return None
    total_weight = sum(weight for _, weight in filtered)
    if total_weight <= 0:
        return None
    return sum(value * weight for value, weight in filtered) / total_weight


def mean(values: list[float | None]) -> float | None:
    filtered = [value for value in values if value is not None]
    if not filtered:
        return None
    return sum(filtered) / len(filtered)


def strip_count_suffix(name: str) -> str:
    return re.sub(r"\s+\(\d+\)$", "", name.strip())


def clamp(value: float, lower: float = 0.0, upper: float = 1.0) -> float:
    return max(lower, min(upper, value))


def bsr_pct_to_score(top_pct: float | None) -> float:
    if top_pct is None or top_pct <= 0:
        return 1.0
    log_value = math.log10(max(top_pct, 0.001))
    return clamp(1.0 - (log_value + 3) / 5)


def flipability_score(flipability: float | None) -> float:
    if flipability is None:
        return 0.5
    if flipability <= 30:
        return clamp(flipability / 30)
    if flipability <= 70:
        return 1.0
    return clamp(1.0 - (flipability - 70) / 76.67, lower=0.3)
