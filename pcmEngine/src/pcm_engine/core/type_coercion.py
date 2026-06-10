from __future__ import annotations

import math
import re
from typing import Any


_NUMERIC_CLEAN_RE = re.compile(r"[,£$\s]")


def _is_blank(v: Any) -> bool:
    if v is None:
        return True
    if isinstance(v, str) and v.strip() in {"", "-", "—", "–", "NaN", "nan"}:
        return True
    return False


def safe_float(v: Any, *, clamp_0_1: bool = False) -> float | None:
    """Coerce value to float; return None for blanks.

    - Accepts numeric types
    - Accepts numeric strings with currency symbols and commas
    - Accepts percentage strings like "12.3%" (returns 12.3; caller decides scaling)
    - If clamp_0_1=True, clamps to [0, 1]
    """
    if _is_blank(v):
        return None

    if isinstance(v, bool):
        return None

    if isinstance(v, (int, float)) and not isinstance(v, bool):
        out = float(v)
        if clamp_0_1:
            out = max(0.0, min(1.0, out))
        return out

    s = str(v).strip()
    s = _NUMERIC_CLEAN_RE.sub("", s)

    if s.endswith("%"):
        s = s[:-1]

    if s.startswith("(") and s.endswith(")"):
        s = "-" + s[1:-1]

    try:
        out = float(s)
    except ValueError:
        return None

    if clamp_0_1:
        out = max(0.0, min(1.0, out))
    return out


def safe_int(v: Any) -> int | None:
    """Coerce to int; return None for blanks."""
    if _is_blank(v):
        return None
    if isinstance(v, bool):
        return None

    if isinstance(v, int):
        return v

    if isinstance(v, float):
        if math.isnan(v):
            return None
        return int(v)

    s = str(v).strip()
    s = _NUMERIC_CLEAN_RE.sub("", s)

    try:
        if "." in s:
            return int(float(s))
        return int(s)
    except ValueError:
        return None


def parse_bool(v: Any, *, default: bool = False) -> bool:
    """Parse boolean-like values; return default for blanks/unrecognized."""
    if _is_blank(v):
        return default

    if isinstance(v, bool):
        return v

    if isinstance(v, (int, float)) and not isinstance(v, bool):
        if isinstance(v, float) and math.isnan(v):
            return default
        return bool(int(v))

    s = str(v).strip().lower()

    if s in {"yes", "y", "true", "t", "1"}:
        return True
    if s in {"no", "n", "false", "f", "0"}:
        return False

    return default


def parse_percentage(
    v: Any, *, default: float | None = None, divisor: float = 100.0
) -> float | None:
    """Parse percentage strings/numbers into fraction-like floats.

    - "12%" -> 0.12 (divisor=100)
    - 0.12 -> 0.12 (assumes already fraction-like)
    """
    if _is_blank(v):
        return default

    if isinstance(v, (int, float)) and not isinstance(v, bool):
        out = float(v)
        if 0.0 <= out <= 1.0:
            return out
        return out / divisor

    s = str(v).strip()
    has_pct = s.endswith("%")

    f = safe_float(s, clamp_0_1=False)
    if f is None:
        return default

    if has_pct:
        return f / divisor
    return f
