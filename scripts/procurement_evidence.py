"""Field-specific evidence. Empty cells remain unavailable, including in denominators."""
from datetime import date
from decimal import Decimal

FIELDS = ["protestEvidenceSource",
          "firewallEvidenceSource", "exclusionEvidenceSource", "exclusionCoverageFrom",
          "exclusionCoverageThrough", "exclusionEvidenceStatus"]


def price_only(basis):
    basis = basis.strip().upper()
    if basis in ("PRICE ONLY", "PRICE_ONLY"):
        return "true"
    if basis in ("TRADEOFF", "TO"):
        return "false"
    return ""


def documented(row, field, source):
    value = row.get(field, "").strip().lower()
    if not row.get(source, "").strip() or not value:
        return ""
    if value in ("1", "yes", "y", "true"):
        return "true"
    if value in ("0", "no", "n", "false"):
        return "false"
    raise ValueError("Invalid documented " + field)


def exclusion(row):
    status = row.get("exclusionEvidenceStatus")
    if status is None or status == "legacy_competition_proxy":
        return ""
    if status == "not_observed_in_contract_awards":
        if row.get("exclusionFlag", "").lower() in ("1", "yes", "true", "y"):
            raise ValueError("Procurement exclusion flag contradicts unobserved evidence status")
        return ""
    if status != "dated_vendor_coverage":
        raise ValueError("Unsupported procurement exclusion evidence status")
    if not row.get("uei", "").strip() or row.get("dateBasis") != "signed_action":
        return ""
    signed = date.fromisoformat(row.get("actionDate", "")[:10])
    if date.fromisoformat(row["exclusionCoverageFrom"]) <= signed <= date.fromisoformat(row["exclusionCoverageThrough"]):
        return documented(row, "exclusionFlag", "exclusionEvidenceSource")
    return ""


def offers(row):
    value = str(row.get("numberOfOffers", "")).strip()
    if not value:
        return ""
    n = Decimal(value)
    if not n.is_finite() or n < 0 or n != n.to_integral_value():
        raise ValueError("Invalid offer count")
    return value if n > 0 or row.get("offersEvidenceStatus") == "reported" else ""


def observations(row):
    return dict(row, priceOnlyAward=price_only(row.get("selectionBasis", "")), numberOfOffers=offers(row),
                exclusionFlag=exclusion(row), protestFiled=documented(row, "protestFiled", "protestEvidenceSource"),
                firewallCovered=documented(row, "firewallCovered", "firewallEvidenceSource"))
