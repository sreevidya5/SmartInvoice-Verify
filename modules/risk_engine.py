
def assess_risk(invoice, checks, duplicate, ocr_note=None):
    reasons = []

    vendor_missing = not invoice.get("vendor")
    number_missing = not invoice.get("invoice_number")
    date_missing = not invoice.get("invoice_date")
    total_missing = invoice.get("total") is None

    critical_missing = (
        vendor_missing or number_missing or total_missing
    )

    if duplicate:
        reasons.append(
            "Possible duplicate invoice detected"
        )

    if vendor_missing:
        reasons.append("Vendor name is missing")

    if number_missing:
        reasons.append("Invoice number is missing")

    if date_missing:
        reasons.append("Invoice date is missing")

    if total_missing:
        reasons.append("Grand total is missing")

    arithmetic_mismatch = any(
        "arithmetic mismatch" in check.get("message", "").lower()
        for check in checks
    )

    component_mismatch = any(
        "component mismatch" in check.get("message", "").lower()
        for check in checks
    )

    if arithmetic_mismatch:
        reasons.append(
            "Subtotal plus tax does not match grand total"
        )

    if component_mismatch:
        reasons.append(
            "GST tax components do not match total tax"
        )

    if not invoice.get("po_number"):
        reasons.append(
            "Purchase order reference not found"
        )

    failed_checks = [
        check for check in checks
        if not check.get("passed", False)
    ]

    if duplicate or critical_missing or arithmetic_mismatch or component_mismatch:
        risk = "High"

    elif failed_checks or not invoice.get("po_number"):
        risk = "Medium"

    else:
        risk = "Low"

    if not reasons:
        reasons.append(
            "Required fields are present and available validation checks passed"
        )

    return risk, reasons
