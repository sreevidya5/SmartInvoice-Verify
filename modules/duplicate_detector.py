
import json
import re
from datetime import datetime

from modules.database import get_history


def _normalise(value):
    """Normalise text for reliable comparisons."""
    if value is None:
        return ""

    value = str(value).strip().lower()
    value = re.sub(r"\s+", "", value)
    value = re.sub(r"[^a-z0-9]", "", value)

    return value


def compare_text(first, second):
    """Return True when two non-empty values match."""
    first_value = _normalise(first)
    second_value = _normalise(second)

    return bool(first_value and second_value and first_value == second_value)


def _to_amount(value):
    """Convert an invoice amount to a float safely."""
    if value is None or value == "":
        return None

    try:
        cleaned = re.sub(r"[^\d.\-]", "", str(value).replace(",", ""))

        if not cleaned:
            return None

        return float(cleaned)
    except (TypeError, ValueError):
        return None


def _parse_date(value):
    """Parse common invoice date formats."""
    if not value:
        return None

    value = str(value).strip()

    formats = [
        "%Y-%m-%d",
        "%d-%m-%Y",
        "%d/%m/%Y",
        "%m/%d/%Y",
        "%d-%b-%Y",
        "%d %b %Y",
        "%d %B %Y",
        "%Y/%m/%d",
    ]

    for date_format in formats:
        try:
            return datetime.strptime(value, date_format).date()
        except ValueError:
            continue

    return None


def _get_previous_invoice(record):
    """Read saved invoice fields, including fields stored in extracted_json."""
    extracted = {}

    raw_json = record.get("extracted_json")

    if isinstance(raw_json, dict):
        extracted = raw_json
    elif raw_json:
        try:
            extracted = json.loads(raw_json)
        except (ValueError, TypeError):
            extracted = {}

    return {
        "id": record.get("id"),
        "vendor": record.get("vendor") or extracted.get("vendor"),
        "invoice_number": (
            record.get("invoice_number")
            or extracted.get("invoice_number")
        ),
        "invoice_date": (
            record.get("invoice_date")
            or extracted.get("invoice_date")
        ),
        "po_number": (
            record.get("po_number")
            or extracted.get("po_number")
        ),
        "total": (
            record.get("total_amount")
            if record.get("total_amount") is not None
            else extracted.get("total")
        ),
        "risk_level": record.get("risk_level", "Unknown"),
        "decision": record.get("decision", "Pending review"),
        "created_at": record.get("created_at"),
        "filename": record.get("filename", "Unknown file"),
    }


def is_duplicate(invoice: dict) -> bool:
    """
    Check whether the current invoice has an exact duplicate
    among previously saved invoices.

    Exact duplicate means matching vendor AND invoice number.
    """
    if not isinstance(invoice, dict):
        return False

    vendor = invoice.get("vendor")
    invoice_number = invoice.get("invoice_number")

    if not vendor or not invoice_number:
        return False

    current_vendor = _normalise(vendor)
    current_number = _normalise(invoice_number)

    for record in get_history():
        previous = _get_previous_invoice(record)

        if (
            _normalise(previous.get("vendor")) == current_vendor
            and _normalise(previous.get("invoice_number")) == current_number
        ):
            return True

    return False


def find_possible_duplicates(invoice: dict):
    """
    Find exact and possible duplicate invoices.

    Match categories:
    - Exact duplicate: same vendor and invoice number.
    - Strong possible match: same vendor and amount, plus matching
      invoice date or purchase order.
    - Possible match: same vendor and amount, but supporting details
      are unavailable or do not match.

    This is a screening aid, not proof of fraud.
    """
    if not isinstance(invoice, dict):
        return []

    current_vendor = invoice.get("vendor")
    current_number = invoice.get("invoice_number")
    current_total = _to_amount(invoice.get("total"))
    current_date = _parse_date(invoice.get("invoice_date"))
    current_po = invoice.get("po_number")

    if not current_vendor:
        return []

    matches = []

    for record in get_history():
        previous = _get_previous_invoice(record)

        previous_vendor = previous.get("vendor")
        previous_number = previous.get("invoice_number")
        previous_total = _to_amount(previous.get("total"))
        previous_date = _parse_date(previous.get("invoice_date"))
        previous_po = previous.get("po_number")

        same_vendor = compare_text(current_vendor, previous_vendor)

        if not same_vendor:
            continue

        same_number = compare_text(current_number, previous_number)

        same_amount = (
            current_total is not None
            and previous_total is not None
            and abs(current_total - previous_total) <= 0.02
        )

        same_date = (
            current_date is not None
            and previous_date is not None
            and current_date == previous_date
        )

        dates_close = False

        if current_date and previous_date:
            dates_close = abs((current_date - previous_date).days) <= 7

        same_po = compare_text(current_po, previous_po)

        exact_match = bool(current_number and same_number)

        reasons = []

        if exact_match:
            match_type = "Exact duplicate"
            match_strength = "Very high"
            reasons.append("Vendor and invoice number match.")

            if same_amount:
                reasons.append("Invoice amount also matches.")

            if same_date:
                reasons.append("Invoice date also matches.")

            if same_po:
                reasons.append("Purchase order number also matches.")

        elif same_amount and (same_date or dates_close or same_po):
            match_type = "Strong possible match"
            match_strength = "High"
            reasons.append("Vendor and invoice amount match.")

            if same_date:
                reasons.append("Invoice date matches.")
            elif dates_close:
                reasons.append("Invoice dates are within 7 days.")

            if same_po:
                reasons.append("Purchase order number matches.")

            if current_number and previous_number:
                reasons.append("Invoice numbers are different.")

        elif same_amount:
            match_type = "Possible match"
            match_strength = "Moderate"
            reasons.append("Vendor and invoice amount match.")
            reasons.append(
                "Date and purchase order details do not provide "
                "enough evidence for a stronger match."
            )

        else:
            continue

        matches.append({
            "id": previous.get("id"),
            "filename": previous.get("filename"),
            "vendor": previous.get("vendor"),
            "invoice_number": previous.get("invoice_number"),
            "invoice_date": previous.get("invoice_date"),
            "po_number": previous.get("po_number"),
            "total": previous.get("total"),
            "risk_level": previous.get("risk_level"),
            "decision": previous.get("decision"),
            "created_at": previous.get("created_at"),
            "match_type": match_type,
            "match_strength": match_strength,
            "match_reason": " ".join(reasons),
        })

    priority = {
        "Exact duplicate": 0,
        "Strong possible match": 1,
        "Possible match": 2,
    }

    matches.sort(
        key=lambda item: (
            priority.get(item["match_type"], 9),
            str(item.get("created_at") or ""),
        )
    )

    return matches
