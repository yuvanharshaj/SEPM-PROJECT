"""Strict server-side input validation, sanitization, and output neutralization."""

import math
import re
import secrets
from typing import Any, Dict, List, Optional

from security.limits import MAX_RISKS_PER_PROJECT

WORKSPACE_TOKEN_RE = re.compile(r"^[A-Za-z0-9_-]{16,64}$")
CONTROL_CHARS_SINGLELINE_RE = re.compile(r"[\x00-\x1f\x7f]")
CONTROL_CHARS_MULTILINE_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")

VALID_LEVELS = {"High", "Medium", "Low"}
VALID_COCOMO_MODES = {"organic", "semi-detached", "embedded"}
CSV_INJECTION_PREFIXES = ("=", "+", "-", "@", "\t", "\r")
SAFE_NEGATIVE_LITERAL_RE = re.compile(r"^-[₹$€]?\s*\d[\d,]*(?:\.\d+)?%?$")


class ValidationError(ValueError):
    """Raised when incoming data violates structural, range, or length constraints."""


def validate_workspace_token(token: Optional[str]) -> Optional[str]:
    """Return stripped token if structurally valid, else None."""
    if not isinstance(token, str):
        return None
    cleaned = token.strip()
    if WORKSPACE_TOKEN_RE.fullmatch(cleaned):
        return cleaned
    return None


def ensure_workspace_token(token: Optional[str] = None) -> str:
    """Validate an existing token or mint a fresh 192-bit URL-safe capability token."""
    valid = validate_workspace_token(token)
    if valid is not None:
        return valid
    return secrets.token_urlsafe(24)


def sanitize_text(
    value: Any,
    field_name: str,
    max_len: int,
    min_len: int = 0,
    allow_newlines: bool = False,
) -> str:
    """Strip unsafe control chars and enforce min/max character limits."""
    raw = "" if value is None else str(value)
    pattern = CONTROL_CHARS_MULTILINE_RE if allow_newlines else CONTROL_CHARS_SINGLELINE_RE
    cleaned = pattern.sub("", raw).strip()
    if len(cleaned) < min_len:
        raise ValidationError(f"{field_name} must be at least {min_len} character(s).")
    if len(cleaned) > max_len:
        raise ValidationError(f"{field_name} exceeds maximum length of {max_len} characters.")
    return cleaned


def validate_int(value: Any, field_name: str, min_val: int, max_val: int) -> int:
    try:
        iv = int(value)
    except (TypeError, ValueError) as exc:
        raise ValidationError(f"{field_name} must be an integer.") from exc
    if iv < min_val or iv > max_val:
        raise ValidationError(f"{field_name} must be between {min_val} and {max_val}.")
    return iv


def validate_finite_float(value: Any, field_name: str, min_val: float, max_val: float) -> float:
    try:
        fv = float(value)
    except (TypeError, ValueError) as exc:
        raise ValidationError(f"{field_name} must be numeric.") from exc
    if not math.isfinite(fv):
        raise ValidationError(f"{field_name} must be a finite number.")
    if fv < min_val or fv > max_val:
        raise ValidationError(f"{field_name} must be between {min_val} and {max_val}.")
    return fv


def validate_project_payload(data: Dict[str, Any]) -> Dict[str, Any]:
    """Validate and normalize a complete project payload before DB persistence."""
    from core.risk import RISK_CATEGORIES
    from core.quality import ALL_FACTORS
    from core.function_points import FP_COMPLEXITY_WEIGHTS

    if not isinstance(data, dict):
        raise ValidationError("Project payload must be a dictionary.")

    cleaned: Dict[str, Any] = {}
    if "id" in data and data["id"] is not None:
        cleaned["id"] = validate_int(data["id"], "project id", 1, 10_000_000)

    cleaned["name"] = sanitize_text(data.get("name"), "Project name", max_len=120, min_len=1)
    cleaned["description"] = sanitize_text(
        data.get("description", ""), "Scope description", max_len=2000, min_len=0, allow_newlines=True
    )
    cleaned["team_size"] = validate_int(data.get("team_size", 5), "Team size", 1, 500)
    cleaned["duration"] = validate_int(data.get("duration", 6), "Duration (months)", 1, 120)
    cleaned["budget"] = validate_finite_float(data.get("budget", 50000.0), "Budget", 100.0, 1e12)
    cleaned["kloc"] = validate_finite_float(data.get("kloc", 20.0), "KLOC", 0.1, 5000.0)

    for drv in ("req_stability", "customer_involvement", "risk_level", "early_delivery", "team_experience"):
        val = str(data.get(drv, "Medium")).strip()
        if val not in VALID_LEVELS:
            raise ValidationError(f"Invalid value '{val}' for {drv}. Choose from {sorted(VALID_LEVELS)}.")
        cleaned[drv] = val

    mode = str(data.get("cocomo_mode", "organic")).strip().lower()
    if mode not in VALID_COCOMO_MODES:
        raise ValidationError(f"Invalid COCOMO mode '{mode}'.")
    cleaned["cocomo_mode"] = mode

    # Optional FP components
    if "fp_components" in data and data["fp_components"] is not None:
        fp_in = data["fp_components"]
        if not isinstance(fp_in, dict):
            raise ValidationError("fp_components must be a dict.")
        fp_out: Dict[str, Dict[str, int]] = {}
        for comp_key in FP_COMPLEXITY_WEIGHTS:
            sub = fp_in.get(comp_key, {})
            if not isinstance(sub, dict):
                raise ValidationError(f"Invalid complexity counts for {comp_key}.")
            fp_out[comp_key] = {
                c: validate_int(sub.get(c, 0), f"{comp_key}.{c}", 0, 10_000)
                for c in ("low", "average", "high")
            }
        cleaned["fp_components"] = fp_out

    if "gsc_ratings" in data and data["gsc_ratings"] is not None:
        gsc = data["gsc_ratings"]
        if not isinstance(gsc, list) or len(gsc) != 14:
            raise ValidationError("gsc_ratings must be a list of 14 integers.")
        cleaned["gsc_ratings"] = [validate_int(g, f"GSC #{i+1}", 0, 5) for i, g in enumerate(gsc)]

    # Optional Risks
    if "risks" in data and data["risks"] is not None:
        raw_risks = data["risks"]
        if not isinstance(raw_risks, list):
            raise ValidationError("risks must be a list.")
        if len(raw_risks) > MAX_RISKS_PER_PROJECT:
            raise ValidationError(f"A project cannot exceed {MAX_RISKS_PER_PROJECT} risks.")
        risks_out: List[Dict[str, Any]] = []
        valid_cats = set(RISK_CATEGORIES)
        for idx, r in enumerate(raw_risks, start=1):
            if not isinstance(r, dict):
                raise ValidationError("Each risk must be a dictionary.")
            cat = str(r.get("category", "Technical")).strip()
            if cat not in valid_cats:
                raise ValidationError(f"Invalid risk category: {cat}")
            risks_out.append({
                "id": sanitize_text(r.get("id") or f"R-{idx:02d}", "Risk ID", max_len=32, min_len=1),
                "category": cat,
                "description": sanitize_text(r.get("description", f"Risk {idx}"), "Risk description", max_len=500, min_len=1),
                "probability": validate_finite_float(r.get("probability", 0.3), "Risk probability", 0.0, 1.0),
                "impact_cost": validate_finite_float(r.get("impact_cost", 10000.0), "Risk impact", 0.0, 1e12),
                "mitigation": sanitize_text(r.get("mitigation", "Monitor"), "Mitigation plan", max_len=1000, min_len=0),
            })
        cleaned["risks"] = risks_out

    # Optional Business Case
    if "business_case" in data and data["business_case"] is not None:
        bc = data["business_case"]
        if not isinstance(bc, dict):
            raise ValidationError("business_case must be a dictionary.")
        bens = bc.get("annual_benefits", [])
        costs = bc.get("annual_costs", [])
        if not isinstance(bens, list) or not (1 <= len(bens) <= 20):
            raise ValidationError("annual_benefits must have between 1 and 20 entries.")
        if not isinstance(costs, list) or not (1 <= len(costs) <= 20):
            raise ValidationError("annual_costs must have between 1 and 20 entries.")
        cleaned["business_case"] = {
            "initial_investment": validate_finite_float(
                bc.get("initial_investment", cleaned["budget"]), "Initial investment", 1.0, 1e12
            ),
            "annual_benefits": [validate_finite_float(v, f"Benefit Y{i+1}", 0.0, 1e12) for i, v in enumerate(bens)],
            "annual_costs": [validate_finite_float(v, f"Cost Y{i+1}", 0.0, 1e12) for i, v in enumerate(costs)],
            "discount_rate_pct": validate_finite_float(
                bc.get("discount_rate_pct", 10.0), "Discount rate (%)", 0.0, 100.0
            ),
        }

    # Optional Quality Scores
    if "quality_scores" in data and data["quality_scores"] is not None:
        qs = data["quality_scores"]
        if not isinstance(qs, dict):
            raise ValidationError("quality_scores must be a dictionary.")
        valid_factors = set(ALL_FACTORS)
        qs_out: Dict[str, float] = {}
        for k, v in qs.items():
            if k not in valid_factors:
                raise ValidationError(f"Invalid quality factor '{k}'.")
            qs_out[k] = validate_finite_float(v, f"Quality rating ({k})", 1.0, 5.0)
        cleaned["quality_scores"] = qs_out

    return cleaned


def sanitize_csv_cell(value: Any) -> Any:
    """Neutralize spreadsheet formula injection while preserving literal negative numbers and currency values."""
    if isinstance(value, str) and len(value) > 0 and value[0] in CSV_INJECTION_PREFIXES:
        if SAFE_NEGATIVE_LITERAL_RE.fullmatch(value.strip()):
            return value
        return "'" + value
    return value


def slugify_filename(name: Any, fallback: str = "project") -> str:
    """Restrict download file names cleanly to safe alphanumeric slugs."""
    raw = "" if name is None else str(name)
    slug = re.sub(r"[^a-zA-Z0-9_-]+", "_", raw.lower()).strip("_")[:64]
    return slug or fallback
