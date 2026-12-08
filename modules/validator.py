
def validate_invoice(inv: dict) -> list[dict]:
    checks = []

    required_fields = [
        ("vendor", "Vendor"),
        ("invoice_number", "Invoice number"),
        ("invoice_date", "Invoice date"),
        ("total", "Grand total")
    ]

    for field, label in required_fields:
        value = inv.get(field)
        passed = value is not None and str(value).strip() != ""

        checks.append({
            "passed": passed,
            "message": (
                f"{label} present"
                if passed
                else f"{label} missing - human review required"
            )
        })

    subtotal = inv.get("subtotal")
    tax = inv.get("tax")
    total = inv.get("total")

    for label, value in [
        ("Subtotal", subtotal),
        ("Tax", tax)
    ]:
        checks.append({
            "passed": value is not None,
            "message": (
                f"{label} extracted: {value:.2f}"
                if value is not None
                else f"{label} not extracted - human review required"
            )
        })

    cgst = inv.get("cgst")
    sgst = inv.get("sgst")
    igst = inv.get("igst")

    components = [
        value for value in (cgst, sgst, igst)
        if value is not None
    ]

    if components and tax is not None:
        component_total = round(sum(components), 2)
        passed = abs(component_total - tax) <= 0.02

        checks.append({
            "passed": passed,
            "message": (
                "Tax components match total tax"
                if passed
                else (
                    f"Tax component mismatch: components = "
                    f"{component_total:.2f}, tax = {tax:.2f}"
                )
            )
        })

    if subtotal is not None and tax is not None and total is not None:
        expected_total = round(subtotal + tax, 2)
        difference = round(abs(expected_total - total), 2)
        passed = difference <= 0.02

        checks.append({
            "passed": passed,
            "message": (
                "Subtotal + tax matches grand total"
                if passed
                else (
                    f"Arithmetic mismatch: subtotal + tax = "
                    f"{expected_total:.2f}, "
                    f"grand total = {total:.2f}"
                )
            )
        })
    else:
        checks.append({
            "passed": False,
            "message": (
                "Arithmetic could not be verified because "
                "subtotal, tax or grand total is missing"
            )
        })

    return checks
