
import re
from datetime import datetime


# --------------------------------------------------
# TEXT CLEANING
# --------------------------------------------------

def get_lines(text):
    return [
        re.sub(r"\s+", " ", line).strip()
        for line in (text or "").splitlines()
        if line.strip()
    ]


def clean_amount(value):
    """Convert formatted currency values into floats."""

    if value is None:
        return None

    value = str(value).strip()

    value = re.sub(
        r"(INR|Rs\.?|₹|\$)",
        "",
        value,
        flags=re.I
    )

    value = value.replace(",", "")
    value = re.sub(r"[^\d.\-]", "", value)

    try:
        return round(float(value), 2)
    except (ValueError, TypeError):
        return None


# --------------------------------------------------
# DATE EXTRACTION
# --------------------------------------------------

DATE_PATTERN = (
    r"\b("
    r"\d{1,2}[/-]\d{1,2}[/-]\d{2,4}"
    r"|\d{4}[/-]\d{1,2}[/-]\d{1,2}"
    r"|\d{1,2}[- ](?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*[- ,]+\d{2,4}"
    r"|(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2},?\s+\d{4}"
    r")\b"
)


def normalize_date(value):
    """Normalize supported date formats to YYYY-MM-DD."""

    if not value:
        return None

    value = value.strip()

    value = re.sub(
        r"(\d)(st|nd|rd|th)\b",
        r"\1",
        value,
        flags=re.I
    )

    formats = [
        "%d/%m/%Y",
        "%d-%m-%Y",
        "%d.%m.%Y",
        "%Y-%m-%d",
        "%Y/%m/%d",
        "%d/%m/%y",
        "%d-%m-%y",
        "%d-%b-%Y",
        "%d %b %Y",
        "%d-%B-%Y",
        "%d %B %Y",
        "%b %d, %Y",
        "%B %d, %Y",
        "%m/%d/%Y"
    ]

    for fmt in formats:
        try:
            return datetime.strptime(
                value,
                fmt
            ).strftime("%Y-%m-%d")
        except ValueError:
            continue

    return value


def find_date(text, labels):
    """Find a date on the same line or following line."""

    lines = get_lines(text)

    for index, line in enumerate(lines):
        for label in labels:

            match = re.search(
                r"\b(?:" + label + r")\b\s*[:#-]?\s*"
                + DATE_PATTERN,
                line,
                re.I
            )

            if match:
                return normalize_date(match.group(1))

            label_only = re.fullmatch(
                r"\s*(?:" + label + r")\s*[:#-]?\s*",
                line,
                re.I
            )

            if label_only and index + 1 < len(lines):
                date_match = re.search(
                    DATE_PATTERN,
                    lines[index + 1],
                    re.I
                )

                if date_match:
                    return normalize_date(
                        date_match.group(1)
                    )

    return None


# --------------------------------------------------
# FIELD EXTRACTION
# --------------------------------------------------

def find_field(text, labels):
    """Extract text following a labelled field."""

    lines = get_lines(text)

    for index, line in enumerate(lines):
        for label in labels:

            pattern = (
                r"^\s*(?:" + label
                + r")\s*[:#-]?\s*(.*?)\s*$"
            )

            match = re.match(pattern, line, re.I)

            if match:
                value = match.group(1).strip()

                if value:
                    return value

                if index + 1 < len(lines):
                    return lines[index + 1]

    return None


# --------------------------------------------------
# AMOUNT EXTRACTION
# --------------------------------------------------

AMOUNT_PATTERN = re.compile(
    r"(?:(?:INR|Rs\.?|₹|\$)\s*)?"
    r"(-?\d[\d,]*(?:\.\d{1,2})?)",
    re.I
)


def extract_amount_from_line(line):
    """
    Extract a monetary amount.

    Percentage values such as 9% are ignored.
    If multiple amounts exist, the last monetary
    amount on the line is preferred.
    """

    matches = list(AMOUNT_PATTERN.finditer(line))

    for match in reversed(matches):

        end = match.end()

        remainder = line[end:].lstrip()

        # Ignore percentage values.
        if remainder.startswith("%"):
            continue

        value = clean_amount(match.group(1))

        if value is not None:
            return value

    return None


def find_amount(text, labels):
    """Find monetary values associated with labels."""

    lines = get_lines(text)

    for index, line in enumerate(lines):
        for label in labels:

            match = re.search(
                r"\b(?:" + label + r")\b"
                r"\s*(?:\([^)]*\))?\s*[:#-]?\s*(.*)$",
                line,
                re.I
            )

            if match:

                remainder = match.group(1).strip()

                if remainder:
                    amount = extract_amount_from_line(
                        remainder
                    )

                    if amount is not None:
                        return amount

                # Label and amount may be on separate lines.
                if index + 1 < len(lines):
                    amount = extract_amount_from_line(
                        lines[index + 1]
                    )

                    if amount is not None:
                        return amount

    return None


# --------------------------------------------------
# VENDOR EXTRACTION
# --------------------------------------------------

def extract_vendor(text):
    lines = get_lines(text)

    vendor = find_field(text, [
        r"Vendor(?:\s+Name)?",
        r"Supplier(?:\s+Name)?",
        r"Seller(?:\s+Name)?",
        r"Merchant(?:\s+Name)?",
        r"From"
    ])

    if vendor:
        vendor = re.split(
            r"\s+(?:GSTIN|GST|Invoice|Date|Address)\s*:",
            vendor,
            flags=re.I
        )[0].strip()

        if vendor.lower() not in {
            "vendor",
            "supplier",
            "seller",
            "invoice",
            "tax invoice",
            "customer",
            "from"
        }:
            return vendor

    # Fallback: inspect the beginning of the document.
    ignored = [
        "TAX INVOICE",
        "INVOICE COPY",
        "ORIGINAL",
        "DUPLICATE",
        "GSTIN",
        "INVOICE NUMBER",
        "INVOICE NO",
        "BILL TO",
        "SHIP TO",
        "CUSTOMER DETAILS"
    ]

    for line in lines[:10]:

        upper = line.upper()

        if any(word in upper for word in ignored):
            continue

        if re.match(
            r"^(invoice|date|bill|customer|gstin)\b",
            line,
            re.I
        ):
            continue

        if (
            len(line) > 2
            and not re.search(r"\d{5,}", line)
        ):
            return line

    return None


# --------------------------------------------------
# INVOICE NUMBER EXTRACTION
# --------------------------------------------------

def extract_invoice_number(text):
    lines = get_lines(text)

    labels = [
        r"Invoice\s*(?:Number|No\.?|#)",
        r"Bill\s*(?:Number|No\.?)",
        r"Invoice\s*ID",
        r"Document\s*(?:Number|No\.?)"
    ]

    for index, line in enumerate(lines):

        for label in labels:

            match = re.search(
                r"\b(?:" + label + r")\b"
                r"\s*[:#-]?\s*(.*)$",
                line,
                re.I
            )

            if not match:
                continue

            candidate = match.group(1).strip(" :#-")

            if not candidate and index + 1 < len(lines):
                candidate = lines[index + 1].strip()

            # Remove other field labels accidentally captured.
            candidate = re.split(
                r"\s+(?:Invoice Date|Due Date|Date|Vendor|"
                r"Supplier|GSTIN|Amount|Total)\b",
                candidate,
                flags=re.I
            )[0].strip(" :#-")

            candidate = candidate.split("|")[0].strip()

            if candidate.lower() in {
                "vendor",
                "customer",
                "date",
                "number",
                "invoice",
                "no"
            }:
                continue

            if re.fullmatch(
                r"[A-Z0-9][A-Z0-9/_-]{1,40}",
                candidate,
                re.I
            ):
                return candidate.upper()

    return None


# --------------------------------------------------
# LINE ITEM EXTRACTION
# --------------------------------------------------

def extract_line_items(text):
    """
    Extract common invoice line-item layouts.

    Supports:
    Description Quantity Unit Price Total
    Description Quantity Total
    """

    lines = get_lines(text)
    items = []

    for line in lines:

        if re.search(
            r"subtotal|grand total|tax amount|"
            r"invoice total|quantity|description|"
            r"amount payable",
            line,
            re.I
        ):
            continue

        # Description, quantity, unit price, line total.
        match = re.match(
            r"^(.+?)\s+"
            r"(\d+(?:\.\d+)?)\s+"
            r"([0-9,]+\.\d{2})\s+"
            r"([0-9,]+\.\d{2})$",
            line
        )

        if match:
            items.append({
                "description": match.group(1).strip(),
                "quantity": float(match.group(2)),
                "unit_price": clean_amount(match.group(3)),
                "line_total": clean_amount(match.group(4))
            })
            continue

        # Description, quantity, line total.
        match = re.match(
            r"^(.+?)\s+"
            r"(\d+(?:\.\d+)?)\s+"
            r"([0-9,]+\.\d{2})$",
            line
        )

        if match:
            items.append({
                "description": match.group(1).strip(),
                "quantity": float(match.group(2)),
                "unit_price": None,
                "line_total": clean_amount(match.group(3))
            })

    return items


# --------------------------------------------------
# FIELD CONFIDENCE ESTIMATION
# --------------------------------------------------

def estimate_field_confidence(invoice):
    """
    Estimate extraction confidence from available
    field values and their formats.

    These are heuristic extraction estimates,
    not calibrated OCR probabilities.
    """

    confidence = {}

    confidence["vendor"] = (
        0.90 if invoice.get("vendor") else 0.0
    )

    confidence["invoice_number"] = (
        0.95 if invoice.get("invoice_number") else 0.0
    )

    confidence["invoice_date"] = (
        0.95
        if invoice.get("invoice_date")
        and re.fullmatch(
            r"\d{4}-\d{2}-\d{2}",
            str(invoice["invoice_date"])
        )
        else 0.0
    )

    confidence["due_date"] = (
        0.95
        if invoice.get("due_date")
        and re.fullmatch(
            r"\d{4}-\d{2}-\d{2}",
            str(invoice["due_date"])
        )
        else 0.0
    )

    confidence["subtotal"] = (
        0.90 if invoice.get("subtotal") is not None else 0.0
    )

    confidence["tax"] = (
        0.90 if invoice.get("tax") is not None else 0.0
    )

    confidence["total"] = (
        0.95 if invoice.get("total") is not None else 0.0
    )

    confidence["po_number"] = (
        0.90 if invoice.get("po_number") else 0.0
    )

    confidence["line_items"] = (
        0.85 if invoice.get("line_items") else 0.0
    )

    return confidence


# --------------------------------------------------
# MAIN INVOICE EXTRACTION
# --------------------------------------------------

def extract_invoice(text):

    text = text or ""

    vendor = extract_vendor(text)

    invoice_number = extract_invoice_number(text)

    invoice_date = find_date(text, [
        r"Invoice\s+Date",
        r"Bill\s+Date",
        r"Date\s+of\s+Invoice"
    ])

    due_date = find_date(text, [
        r"Due\s+Date",
        r"Payment\s+Due",
        r"Due\s+By",
        r"Pay\s+By"
    ])

    po_number = find_field(text, [
        r"Purchase\s+Order\s*(?:Number|No\.?)?",
        r"PO\s+Number",
        r"PO\s+No\.?"
    ])

    if po_number and po_number.lower().strip() in {
        "not provided",
        "none",
        "n/a",
        "na",
        "-"
    }:
        po_number = None

    subtotal = find_amount(text, [
        r"Subtotal",
        r"Sub\s+Total"
    ])

    cgst = find_amount(text, [
        r"CGST"
    ])

    sgst = find_amount(text, [
        r"SGST"
    ])

    igst = find_amount(text, [
        r"IGST"
    ])

    generic_tax = find_amount(text, [
        r"Total\s+Tax",
        r"Tax\s+Amount",
        r"GST\s+Amount",
        r"Total\s+GST",
        r"GST"
    ])

    tax_components = [
        value
        for value in (cgst, sgst, igst)
        if value is not None
    ]

    if tax_components:
        tax = round(sum(tax_components), 2)
    else:
        tax = generic_tax

    total = find_amount(text, [
        r"Grand\s+Total",
        r"Invoice\s+Total",
        r"Total\s+Amount",
        r"Net\s+Payable",
        r"Amount\s+Payable"
    ])

    if total is None:
        total = find_amount(text, [
            r"Total"
        ])

    currency = find_field(text, [
        r"Currency"
    ]) or "INR"

    invoice = {
        "vendor": vendor,
        "invoice_number": invoice_number,
        "invoice_date": invoice_date,
        "due_date": due_date,
        "po_number": po_number,
        "currency": currency,
        "subtotal": subtotal,
        "tax": tax,
        "cgst": cgst,
        "sgst": sgst,
        "igst": igst,
        "total": total,
        "line_items": extract_line_items(text),
        "raw_text": text
    }

    # Add field-level extraction estimates.
    invoice["field_confidence"] = (
        estimate_field_confidence(invoice)
    )

    # Identify fields that need manual verification.
    invoice["extraction_warnings"] = [
        field.replace("_", " ").title()
        for field, score in invoice["field_confidence"].items()
        if score == 0
    ]

    return invoice
