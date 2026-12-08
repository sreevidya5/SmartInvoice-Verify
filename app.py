
import json
import pandas as pd
import streamlit as st

from config import (
    APP_NAME,
    APP_VERSION,
    MAX_UPLOAD_SIZE_MB,
    ALLOWED_EXTENSIONS,
)

from modules.ocr_engine import extract_text
from modules.invoice_extractor import extract_invoice
from modules.validator import validate_invoice

from modules.duplicate_detector import (
    is_duplicate,
    find_possible_duplicates,
)

from modules.risk_engine import assess_risk

from modules.database import (
    init_db,
    save_invoice,
    get_history,
    get_audit_logs,
    log_action,
    update_decision,
)

from modules.reporting import (
    dataframe_to_csv_bytes,
    dataframe_to_excel_bytes,
    dataframe_to_pdf_bytes,
)

from modules.storage import (
    save_encrypted_file,
    delete_encrypted_file,
    get_storage_info,
)


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title=APP_NAME,
    page_icon="🧾",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_db()


# =========================================================
# CUSTOM DESIGN
# =========================================================

st.markdown(
    """
    <style>
    @import url(
        'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap'
    );

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background-color: #F4F7FB;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(
            180deg,
            #10233F 0%,
            #183D68 100%
        );
    }

    [data-testid="stSidebar"] * {
        color: white !important;
    }

    [data-testid="stSidebar"] .stRadio label {
        font-weight: 600;
    }

    .main-title {
        font-size: 30px;
        font-weight: 800;
        color: #142D4E;
        margin-bottom: 2px;
    }

    .subtitle {
        color: #718096;
        font-size: 14px;
        margin-bottom: 24px;
    }

    .section-title {
        font-size: 20px;
        font-weight: 750;
        color: #19395F;
        margin-top: 12px;
        margin-bottom: 12px;
    }

    .metric-card {
        background: white;
        padding: 20px;
        border-radius: 14px;
        border: 1px solid #E4EAF2;
        box-shadow: 0 3px 12px rgba(20,45,78,0.05);
        min-height: 120px;
    }

    .metric-label {
        font-size: 13px;
        color: #738197;
        font-weight: 600;
    }

    .metric-value {
        font-size: 28px;
        color: #17365D;
        font-weight: 800;
        margin-top: 7px;
    }

    .metric-note {
        font-size: 12px;
        color: #8794A8;
        margin-top: 5px;
    }

    .panel {
        background: white;
        border: 1px solid #E4EAF2;
        border-radius: 14px;
        padding: 20px;
        margin-bottom: 16px;
    }

    .risk-high {
        background: #FDECEC;
        color: #B42318;
        border: 1px solid #F6CACA;
        padding: 7px 12px;
        border-radius: 8px;
        font-weight: 700;
    }

    .risk-medium {
        background: #FFF4DB;
        color: #9A6700;
        border: 1px solid #F5DDA1;
        padding: 7px 12px;
        border-radius: 8px;
        font-weight: 700;
    }

    .risk-low {
        background: #E7F7EF;
        color: #137547;
        border: 1px solid #B8E7CD;
        padding: 7px 12px;
        border-radius: 8px;
        font-weight: 700;
    }

    .small-muted {
        color: #718096;
        font-size: 12px;
    }

    .risk-bar-row {
        display: flex;
        align-items: center;
        gap: 12px;
        margin: 13px 0;
    }

    .risk-bar-label {
        width: 75px;
        font-size: 13px;
        font-weight: 700;
        color: #42536A;
    }

    .risk-bar-track {
        flex: 1;
        background: #EDF1F6;
        height: 13px;
        border-radius: 20px;
        overflow: hidden;
    }

    .risk-bar-fill {
        height: 13px;
        border-radius: 20px;
    }

    .risk-bar-value {
        width: 35px;
        text-align: right;
        font-size: 13px;
        font-weight: 700;
        color: #42536A;
    }

    div.stButton > button {
        border-radius: 9px;
        font-weight: 650;
        min-height: 40px;
    }

    div[data-testid="stMetric"] {
        background: white;
        padding: 15px;
        border-radius: 12px;
        border: 1px solid #E4EAF2;
    }

    [data-testid="stDataFrame"] {
        border-radius: 10px;
    }

    hr {
        border-color: #E5EAF1;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# GENERAL HELPERS
# =========================================================

def money(value, currency="INR"):
    try:
        if value is None or value == "":
            return "Not available"

        return f"{currency} {float(value):,.2f}"

    except (ValueError, TypeError):
        return "Not available"


def risk_badge(risk):
    risk = str(risk or "MEDIUM").upper()

    if risk == "HIGH":
        css = "risk-high"
    elif risk == "MEDIUM":
        css = "risk-medium"
    else:
        css = "risk-low"

    st.markdown(
        f'<span class="{css}">{risk} RISK</span>',
        unsafe_allow_html=True,
    )


def metric_card(label, value, note=""):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def safe_history():
    try:
        records = get_history()

        if records is None:
            return []

        return [dict(record) for record in records]

    except Exception as error:
        st.error(f"Could not load invoice history: {error}")
        return []


def history_dataframe():
    records = safe_history()

    if not records:
        return pd.DataFrame()

    return pd.DataFrame(records)


def format_invoice_dataframe(df):
    if df.empty:
        return df

    columns = [
        "id",
        "filename",
        "vendor",
        "invoice_number",
        "invoice_date",
        "due_date",
        "total_amount",
        "currency",
        "risk_level",
        "decision",
        "reviewer",
        "created_at",
    ]

    available = [
        column for column in columns
        if column in df.columns
    ]

    return df[available].copy()


def get_risk_counts(df):
    if df.empty or "risk_level" not in df.columns:
        return pd.Series(
            {"Low": 0, "Medium": 0, "High": 0}
        )

    counts = (
        df["risk_level"]
        .fillna("Medium")
        .astype(str)
        .str.title()
        .value_counts()
    )

    return pd.Series({
        "Low": int(counts.get("Low", 0)),
        "Medium": int(counts.get("Medium", 0)),
        "High": int(counts.get("High", 0)),
    })


def get_issue_list(draft):
    reasons = draft.get("reasons", [])
    return reasons if isinstance(reasons, list) else []


def clear_draft():
    draft = st.session_state.get("draft")

    if draft:
        encrypted_path = draft.get("encrypted_path")

        if encrypted_path:
            try:
                delete_encrypted_file(encrypted_path)
            except Exception:
                pass

    st.session_state.draft = None
    st.session_state.last_saved = None


def go_to_page(page):
    st.session_state.current_page = page


def show_risk_distribution(df):
    counts = get_risk_counts(df)
    maximum = max(counts.values) if len(counts) else 0

    colors = {
        "Low": "#239B65",
        "Medium": "#E5A323",
        "High": "#D9534F",
    }

    for label in ["Low", "Medium", "High"]:
        value = int(counts.get(label, 0))

        percentage = (
            (value / maximum) * 100
            if maximum > 0
            else 0
        )

        st.markdown(
            f"""
            <div class="risk-bar-row">
                <div class="risk-bar-label">{label}</div>
                <div class="risk-bar-track">
                    <div class="risk-bar-fill"
                         style="width:{percentage}%;
                                background:{colors[label]};">
                    </div>
                </div>
                <div class="risk-bar-value">{value}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def record_audit(action, invoice_id=None, details=""):
    """
    Keep audit logging compatible with the database function
    used by this application.
    """
    try:
        if invoice_id is None:
            log_action(action, details=details)
        else:
            log_action(
                action,
                username="Reviewer",
                invoice_id=invoice_id,
                details=details,
            )
    except Exception as error:
        st.warning(f"Audit event could not be recorded: {error}")


def safe_json(value):
    if isinstance(value, dict):
        return value

    try:
        return json.loads(value or "{}")
    except (ValueError, TypeError):
        return {}


def get_record_value(record, key, default=""):
    value = record.get(key, default)

    if value is None:
        return default

    return value


# =========================================================
# SESSION STATE
# =========================================================

if "draft" not in st.session_state:
    st.session_state.draft = None

if "last_saved" not in st.session_state:
    st.session_state.last_saved = None

if "current_page" not in st.session_state:
    st.session_state.current_page = "Dashboard"


# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:

    st.markdown(
        """
        <div style="padding:12px 4px 22px 4px;">
            <div style="font-size:32px;">🧾</div>
            <div style="font-size:22px;font-weight:800;">
                SmartInvoice
            </div>
            <div style="font-size:13px;opacity:0.8;">
                VERIFY • INTELLIGENT FINANCE
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("---")

    pages = [
        "Dashboard",
        "Smart Document Extraction",
        "Risk Analysis",
        "Duplicate Detection",
        "Invoice Review",
        "Audit Trail",
        "Reports",
        "Settings",
    ]

    current = st.session_state.current_page

    if current not in pages:
        current = "Dashboard"

    selected_page = st.radio(
        "NAVIGATION",
        pages,
        index=pages.index(current),
    )

    st.session_state.current_page = selected_page

    st.markdown("---")

    st.caption(f"Version {APP_VERSION}")
    st.caption("Local document processing")


# =========================================================
# PAGE HEADER
# =========================================================

page = st.session_state.current_page

st.markdown(
    f'<div class="main-title">{page}</div>',
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="subtitle">'
    'Intelligent invoice verification and payment-risk management'
    '</div>',
    unsafe_allow_html=True,
)


# =========================================================
# DASHBOARD
# =========================================================

if page == "Dashboard":

    df = history_dataframe()

    total_invoices = len(df)

    if not df.empty:
        risks = (
            df["risk_level"]
            .fillna("Medium")
            .astype(str)
            .str.title()
        )

        high_count = int((risks == "High").sum())
        medium_count = int((risks == "Medium").sum())
        low_count = int((risks == "Low").sum())

        decisions = (
            df["decision"]
            .fillna("Pending review")
            .astype(str)
        )

        pending_count = int(
            (decisions == "Pending review").sum()
        )

        total_value = pd.to_numeric(
            df["total_amount"],
            errors="coerce",
        ).fillna(0).sum()

    else:
        high_count = medium_count = low_count = 0
        pending_count = 0
        total_value = 0

    st.markdown("### Business overview")

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        metric_card(
            "TOTAL INVOICES",
            total_invoices,
            "All processed invoices",
        )

    with c2:
        metric_card(
            "TOTAL VALUE",
            f"₹{total_value:,.0f}",
            "Recorded invoice value",
        )

    with c3:
        metric_card(
            "PENDING REVIEW",
            pending_count,
            "Awaiting a reviewer decision",
        )

    with c4:
        metric_card(
            "HIGH RISK",
            high_count,
            "Requires priority review",
        )

    st.markdown("---")

    left, right = st.columns([1, 1])

    with left:
        st.markdown("### Risk distribution")

        if not df.empty:
            show_risk_distribution(df)
        else:
            st.info("No risk records are available yet.")

        st.caption(
            "Risk categories are calculated from invoice verification checks."
        )

    with right:
        st.markdown("### Review status")

        if not df.empty and "decision" in df.columns:
            decision_counts = (
                df["decision"]
                .fillna("Pending review")
                .value_counts()
            )

            st.bar_chart(
                decision_counts,
                color="#3478B9",
                height=270,
            )
        else:
            st.info("No review records available yet.")

    st.markdown("---")
    st.markdown("### Invoice activity")

    if not df.empty:
        recent = df.head(8)

        display_columns = [
            col for col in [
                "id",
                "vendor",
                "invoice_number",
                "total_amount",
                "risk_level",
                "decision",
                "created_at",
            ]
            if col in recent.columns
        ]

        st.dataframe(
            recent[display_columns],
            use_container_width=True,
            hide_index=True,
        )

    else:
        st.info(
            "No invoices have been processed. "
            "Start by uploading an invoice."
        )

    if st.button(
        "＋ Upload a new invoice",
        type="primary",
    ):
        go_to_page("Smart Document Extraction")
        st.rerun()


# =========================================================
# SMART DOCUMENT EXTRACTION
# =========================================================

elif page == "Smart Document Extraction":

    st.markdown("### Upload invoice document")

    st.write(
        "Upload a PDF or image. The application extracts invoice "
        "information and performs automated verification."
    )

    uploaded_file = st.file_uploader(
        "Choose invoice document",
        type=ALLOWED_EXTENSIONS,
        help=f"Maximum upload size: {MAX_UPLOAD_SIZE_MB} MB",
    )

    if uploaded_file:

        file_bytes = uploaded_file.getvalue()

        if len(file_bytes) > MAX_UPLOAD_SIZE_MB * 1024 * 1024:
            st.error(
                f"File exceeds the {MAX_UPLOAD_SIZE_MB} MB limit."
            )

        elif st.button(
            "Process invoice",
            type="primary",
            use_container_width=True,
        ):

            encrypted_path = None

            try:
                with st.spinner(
                    "Securing document and extracting invoice information..."
                ):

                    # Store original document encrypted.
                    encrypted_path = save_encrypted_file(
                        uploaded_file.name,
                        file_bytes,
                    )

                    # OCR
                    extracted_text, ocr_note = extract_text(
                        file_bytes,
                        uploaded_file.name,
                    )

                    if not extracted_text or not extracted_text.strip():
                        raise ValueError(
                            "No readable text was found."
                        )

                    # Field extraction
                    invoice = extract_invoice(extracted_text)

                    # Validation
                    checks = validate_invoice(invoice)

                    # Duplicate detection
                    exact_duplicate = is_duplicate(invoice)

                    possible_duplicates = find_possible_duplicates(
                        invoice
                    )

                    # Risk analysis
                    risk, reasons = assess_risk(
                        invoice,
                        checks,
                        exact_duplicate,
                        ocr_note,
                    )

                    st.session_state.draft = {
                        "filename": uploaded_file.name,
                        "invoice": invoice,
                        "checks": checks,
                        "risk": risk,
                        "reasons": reasons,
                        "duplicate": exact_duplicate,
                        "possible_duplicates": possible_duplicates,
                        "ocr_note": ocr_note,
                        "raw_text": extracted_text,
                        "encrypted_path": encrypted_path,
                    }

                    st.session_state.last_saved = None

                record_audit(
                    "INVOICE_PROCESSED",
                    details=f"File: {uploaded_file.name}; Risk: {risk}",
                )

                st.success(
                    "Document processed successfully. "
                    "Review the extracted information before saving."
                )

                st.rerun()

            except Exception as error:

                if encrypted_path:
                    try:
                        delete_encrypted_file(encrypted_path)
                    except Exception:
                        pass

                st.error(
                    f"Document processing failed: {error}"
                )

    draft = st.session_state.draft

    if draft:

        st.markdown("---")
        st.markdown("### Extraction result")

        st.caption(draft["filename"])

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**OCR quality information**")
            st.info(draft["ocr_note"])

        with col2:
            st.markdown("**Automated risk assessment**")
            risk_badge(draft["risk"])

            for reason in draft["reasons"]:
                st.write("•", reason)

        st.markdown("---")
        st.markdown("### Extracted invoice fields")

        invoice = draft["invoice"]

        field1, field2, field3 = st.columns(3)

        with field1:
            vendor = st.text_input(
                "Vendor",
                value=str(invoice.get("vendor") or ""),
                key="extract_vendor",
            )

            invoice_number = st.text_input(
                "Invoice number",
                value=str(invoice.get("invoice_number") or ""),
                key="extract_number",
            )

        with field2:
            invoice_date = st.text_input(
                "Invoice date",
                value=str(invoice.get("invoice_date") or ""),
                key="extract_date",
            )

            due_date = st.text_input(
                "Due date",
                value=str(invoice.get("due_date") or ""),
                key="extract_due",
            )

        with field3:
            po_number = st.text_input(
                "Purchase order number",
                value=str(invoice.get("po_number") or ""),
                key="extract_po",
            )

            currency = st.text_input(
                "Currency",
                value=str(invoice.get("currency") or "INR"),
                key="extract_currency",
            )

        st.markdown("### Financial details")

        a, b, c, d = st.columns(4)

        def number_input(label, key, value):
            try:
                number = float(value) if value is not None else 0.0
            except (ValueError, TypeError):
                number = 0.0

            return st.number_input(
                label,
                min_value=0.0,
                value=number,
                step=0.01,
                format="%.2f",
                key=key,
            )

        with a:
            subtotal = number_input(
                "Subtotal",
                "extract_subtotal",
                invoice.get("subtotal"),
            )

        with b:
            tax = number_input(
                "Total tax",
                "extract_tax",
                invoice.get("tax"),
            )

        with c:
            total = number_input(
                "Grand total",
                "extract_total",
                invoice.get("total"),
            )

        with d:
            st.metric(
                "Tax components",
                "GST",
                "CGST / SGST / IGST",
            )

        st.markdown("### Line items")

        items = invoice.get("line_items", [])

        if items:
            items_df = pd.DataFrame(items)

            edited_items = st.data_editor(
                items_df,
                use_container_width=True,
                num_rows="dynamic",
                key="extracted_line_items",
            )

        else:
            st.warning(
                "No line items were confidently extracted. "
                "You can enter them manually."
            )

            edited_items = st.data_editor(
                pd.DataFrame(
                    columns=[
                        "description",
                        "quantity",
                        "unit_price",
                        "line_total",
                    ]
                ),
                use_container_width=True,
                num_rows="dynamic",
                key="manual_line_items",
            )

        updated_items = edited_items.to_dict(orient="records")

        st.markdown("### Verification checklist")

        for check in draft["checks"]:
            if check.get("passed"):
                st.success("✓ " + check.get("message", "Check passed"))
            else:
                st.warning("! " + check.get("message", "Check failed"))

        with st.expander("View original extracted OCR text"):
            st.text_area(
                "OCR output",
                value=draft["raw_text"],
                height=250,
                disabled=True,
            )

        st.markdown("---")

        if st.button(
            "Recalculate verification",
            type="primary",
        ):

            updated_invoice = {
                **invoice,
                "vendor": vendor.strip() or None,
                "invoice_number": invoice_number.strip() or None,
                "invoice_date": invoice_date.strip() or None,
                "due_date": due_date.strip() or None,
                "po_number": po_number.strip() or None,
                "currency": currency.strip() or "INR",
                "subtotal": subtotal,
                "tax": tax,
                "total": total,
                "line_items": updated_items,
            }

            checks = validate_invoice(updated_invoice)

            duplicate = is_duplicate(updated_invoice)

            possible_duplicates = find_possible_duplicates(
                updated_invoice
            )

            risk, reasons = assess_risk(
                updated_invoice,
                checks,
                duplicate,
                draft["ocr_note"],
            )

            draft.update({
                "invoice": updated_invoice,
                "checks": checks,
                "risk": risk,
                "reasons": reasons,
                "duplicate": duplicate,
                "possible_duplicates": possible_duplicates,
            })

            st.session_state.draft = draft

            st.success("Verification recalculated.")
            st.rerun()

        st.caption(
            "Save only after checking the extracted values against the source document."
        )

        if st.button(
            "Save invoice for review",
            type="primary",
            use_container_width=True,
        ):

            try:
                current = st.session_state.draft

                invoice_to_save = current["invoice"]

                issues_text = " | ".join(
                    str(reason)
                    for reason in current.get("reasons", [])
                )

                invoice_id = save_invoice(
                    current["filename"],
                    invoice_to_save,
                    current["risk"],
                    issues_text,
                    "Pending review",
                )

                record_audit(
                    "INVOICE_REVIEW_QUEUED",
                    invoice_id=invoice_id,
                    details="Invoice submitted for human review",
                )

                encrypted_path = current.get("encrypted_path")

                if encrypted_path:
                    try:
                        delete_encrypted_file(encrypted_path)
                    except Exception as storage_error:
                        st.warning(
                            "Invoice saved, but temporary encrypted-file "
                            f"cleanup failed: {storage_error}"
                        )

                st.session_state.last_saved = invoice_id
                st.session_state.draft = None

                st.success(
                    f"Invoice #{invoice_id} saved successfully."
                )

                st.rerun()

            except Exception as error:
                st.error(
                    f"Could not save invoice: {error}"
                )

        if st.button("Discard current invoice"):
            clear_draft()
            st.rerun()


# =========================================================
# RISK ANALYSIS
# =========================================================

elif page == "Risk Analysis":

    draft = st.session_state.draft

    if draft:

        st.markdown("### Current invoice risk assessment")

        risk_badge(draft["risk"])

        st.markdown("#### Risk explanation")

        for reason in draft["reasons"]:
            st.write("•", reason)

        st.markdown("#### Validation checks")

        for check in draft["checks"]:
            if check.get("passed"):
                st.success(check.get("message", "Check passed"))
            else:
                st.error(check.get("message", "Check failed"))

        st.markdown("#### Recommended action")

        if str(draft["risk"]).upper() == "HIGH":
            st.error(
                "Do not approve automatically. "
                "Resolve critical issues and complete human review."
            )

        elif str(draft["risk"]).upper() == "MEDIUM":
            st.warning(
                "Manual verification is required before approval."
            )

        else:
            st.success(
                "Available checks passed. "
                "Final clerk approval is still required."
            )

    else:
        st.info(
            "Process an invoice first to see its detailed risk analysis."
        )

    st.markdown("---")
    st.markdown("### Historical risk distribution")

    df = history_dataframe()

    if not df.empty:
        counts = get_risk_counts(df)

        show_risk_distribution(df)

        display_columns = [
            column for column in [
                "id",
                "vendor",
                "invoice_number",
                "risk_level",
                "issues",
            ]
            if column in df.columns
        ]

        st.dataframe(
            df[display_columns],
            use_container_width=True,
            hide_index=True,
        )

    else:
        st.info("No historical risk records available.")


# =========================================================
# DUPLICATE DETECTION
# =========================================================

elif page == "Duplicate Detection":

    st.markdown("### Duplicate invoice investigation")

    draft = st.session_state.draft

    if draft:

        inv = draft["invoice"]

        st.markdown("#### Current invoice")

        st.write("Vendor:", inv.get("vendor") or "Not extracted")

        st.write(
            "Invoice number:",
            inv.get("invoice_number") or "Not extracted",
        )

        st.write(
            "Amount:",
            money(
                inv.get("total"),
                inv.get("currency", "INR"),
            ),
        )

        # Refresh comparisons against the current saved history.
        matches = find_possible_duplicates(inv)

        exact_matches = [
            item for item in matches
            if str(item.get("match_type", "")).lower() == "exact"
        ]

        strong_matches = [
            item for item in matches
            if "strong" in str(
                item.get("match_strength", "")
            ).lower()
        ]

        possible_matches = [
            item for item in matches
            if item not in exact_matches
            and item not in strong_matches
        ]

        m1, m2, m3 = st.columns(3)

        with m1:
            metric_card("EXACT MATCHES", len(exact_matches))

        with m2:
            metric_card("STRONG POSSIBLE", len(strong_matches))

        with m3:
            metric_card("POSSIBLE MATCHES", len(possible_matches))

        if exact_matches or draft.get("duplicate"):
            st.error(
                "Exact duplicate detected. The vendor and invoice number "
                "match a previous saved record. Investigate before approval."
            )

        elif strong_matches:
            st.warning(
                "A strong possible duplicate was found. "
                "A reviewer should investigate it."
            )

        elif possible_matches:
            st.warning(
                "Similar saved invoices were found. "
                "These are possible matches, not confirmed duplicates."
            )

        else:
            st.success("No matching saved invoices were found.")

        st.markdown("#### Matching previous records")

        if matches:
            matches_df = pd.DataFrame(matches)

            display_columns = [
                "match_type",
                "match_strength",
                "vendor",
                "invoice_number",
                "invoice_date",
                "po_number",
                "total",
                "risk_level",
                "decision",
                "created_at",
            ]

            available_columns = [
                column for column in display_columns
                if column in matches_df.columns
            ]

            st.dataframe(
                matches_df[available_columns],
                use_container_width=True,
                hide_index=True,
            )

            for index, match in enumerate(matches):
                with st.expander(
                    f"Match {index + 1}: "
                    f"{match.get('vendor', 'Unknown vendor')} — "
                    f"{match.get('invoice_number', 'Unknown number')}"
                ):
                    st.write(
                        match.get(
                            "match_reason",
                            "Similarity detected.",
                        )
                    )

                    st.json(match)

        else:
            st.info("No matching previous invoices were found.")

    else:
        st.info(
            "Process an invoice to investigate possible duplicates."
        )

    st.markdown("---")
    st.markdown("### Search saved invoices")

    df = history_dataframe()

    if not df.empty:

        search = st.text_input(
            "Search by vendor, invoice number, PO number or filename",
            key="duplicate_search",
        )

        risk_filter = st.selectbox(
            "Filter by risk level",
            ["All", "Low", "Medium", "High"],
            key="duplicate_risk_filter",
        )

        filtered = df.copy()

        if search:
            searchable_columns = [
                column for column in [
                    "vendor",
                    "invoice_number",
                    "po_number",
                    "filename",
                ]
                if column in filtered.columns
            ]

            mask = pd.Series(False, index=filtered.index)

            for column in searchable_columns:
                mask |= (
                    filtered[column]
                    .fillna("")
                    .astype(str)
                    .str.contains(
                        search,
                        case=False,
                        na=False,
                    )
                )

            filtered = filtered[mask]

        if risk_filter != "All" and "risk_level" in filtered.columns:
            filtered = filtered[
                filtered["risk_level"]
                .fillna("")
                .astype(str)
                .str.lower()
                == risk_filter.lower()
            ]

        st.dataframe(
            format_invoice_dataframe(filtered),
            use_container_width=True,
            hide_index=True,
        )

    else:
        st.info("No saved invoices available.")

    st.caption(
        "A possible match is not proof of fraud. "
        "Always verify the original invoice and supporting documents."
    )


# =========================================================
# INVOICE REVIEW
# =========================================================

elif page == "Invoice Review":

    st.markdown("### Human review workspace")

    df = history_dataframe()

    if df.empty:

        st.info("No saved invoices are available for review.")

    else:

        if "decision" in df.columns:
            pending = df[
                df["decision"]
                .fillna("Pending review")
                .astype(str)
                .str.lower()
                == "pending review"
            ]
        else:
            pending = df.copy()

        st.metric(
            "Invoices awaiting review",
            len(pending),
        )

        st.markdown("#### Pending invoices")

        if not pending.empty:
            st.dataframe(
                format_invoice_dataframe(pending),
                use_container_width=True,
                hide_index=True,
            )

        st.markdown("#### Select an invoice")

        if "id" not in pending.columns or pending.empty:
            st.success(
                "There are no pending invoices. "
                "All saved invoices have a decision."
            )

        else:

            options = {
                (
                    f"#{row['id']} | "
                    f"{row.get('vendor') or 'Unknown vendor'} | "
                    f"{row.get('invoice_number') or 'No number'}"
                ): row["id"]
                for _, row in pending.iterrows()
            }

            selected_label = st.selectbox(
                "Pending invoices",
                list(options.keys()),
            )

            selected_id = options[selected_label]

            selected_records = [
                item for item in safe_history()
                if str(item.get("id")) == str(selected_id)
            ]

            if not selected_records:
                st.error("Could not find the selected invoice.")
            else:

                selected = selected_records[0]

                extracted = safe_json(
                    selected.get("extracted_json")
                )

                st.markdown("---")

                left, right = st.columns(2)

                with left:
                    st.markdown("#### Invoice details")

                    st.write(
                        "Vendor:",
                        selected.get("vendor"),
                    )

                    st.write(
                        "Invoice number:",
                        selected.get("invoice_number"),
                    )

                    st.write(
                        "Invoice date:",
                        selected.get("invoice_date"),
                    )

                    st.write(
                        "Due date:",
                        selected.get("due_date"),
                    )

                    st.write(
                        "PO number:",
                        selected.get("po_number"),
                    )

                with right:
                    st.markdown("#### Financial details")

                    st.write(
                        "Subtotal:",
                        money(extracted.get("subtotal")),
                    )

                    st.write(
                        "Tax:",
                        money(extracted.get("tax")),
                    )

                    st.write(
                        "Total:",
                        money(selected.get("total_amount")),
                    )

                    risk_badge(selected.get("risk_level"))

                st.markdown("#### Verification issues")

                issues = selected.get("issues") or ""

                if isinstance(issues, list):
                    issue_list = issues
                else:
                    issue_list = str(issues).split(" | ")

                if issues:
                    for issue in issue_list:
                        if str(issue).strip():
                            st.warning(str(issue))
                else:
                    st.success("No recorded verification issues.")

                reviewer = st.text_input(
                    "Reviewer name",
                    value="Reviewer",
                    key="review_reviewer",
                )

                comments = st.text_area(
                    "Review comments",
                    key="review_comments",
                )

                st.markdown("#### Record decision")

                c1, c2, c3 = st.columns(3)

                with c1:
                    approve = st.button(
                        "Approve",
                        type="primary",
                        use_container_width=True,
                    )

                with c2:
                    reject = st.button(
                        "Reject",
                        use_container_width=True,
                    )

                with c3:
                    clarify = st.button(
                        "Needs clarification",
                        use_container_width=True,
                    )

                if approve or reject or clarify:

                    decision = (
                        "Approved" if approve
                        else "Rejected" if reject
                        else "Needs clarification"
                    )

                    try:
                        update_decision(
                            selected_id,
                            decision,
                            reviewer.strip() or "Reviewer",
                            comments,
                        )

                        record_audit(
                            "INVOICE_REVIEW_DECISION",
                            invoice_id=selected_id,
                            details=(
                                f"Decision: {decision}; "
                                f"Reviewer: {reviewer}"
                            ),
                        )

                        st.success(
                            f"Invoice #{selected_id}: {decision}"
                        )

                        st.rerun()

                    except Exception as error:
                        st.error(
                            f"Could not record decision: {error}"
                        )


# =========================================================
# AUDIT TRAIL
# =========================================================

elif page == "Audit Trail":

    st.markdown("### Invoice activity and audit history")

    try:
        logs = get_audit_logs()
        audit_df = pd.DataFrame(
            [dict(record) for record in logs]
        )

    except Exception as error:
        audit_df = pd.DataFrame()
        st.error(f"Could not load audit history: {error}")

    if audit_df.empty:

        st.info("No audit activities have been recorded.")

    else:

        c1, c2, c3 = st.columns(3)

        with c1:
            st.metric("Total activities", len(audit_df))

        with c2:
            if "invoice_id" in audit_df.columns:
                affected = audit_df["invoice_id"].nunique()
            else:
                affected = 0

            st.metric("Invoices affected", affected)

        with c3:
            if "action" in audit_df.columns:
                activity_types = audit_df["action"].nunique()
            else:
                activity_types = 0

            st.metric("Activity types", activity_types)

        st.markdown("---")

        if "action" in audit_df.columns:
            action_filter = st.multiselect(
                "Filter activity type",
                sorted(
                    audit_df["action"]
                    .dropna()
                    .unique()
                    .tolist()
                ),
            )

            if action_filter:
                audit_df = audit_df[
                    audit_df["action"].isin(action_filter)
                ]

        st.dataframe(
            audit_df,
            use_container_width=True,
            hide_index=True,
        )

        st.download_button(
            "Download audit CSV",
            dataframe_to_csv_bytes(audit_df),
            file_name="smartinvoice_audit_trail.csv",
            mime="text/csv",
        )


# =========================================================
# REPORTS
# =========================================================

elif page == "Reports":

    st.markdown("### Invoice reporting centre")

    df = history_dataframe()

    if df.empty:

        st.info(
            "No invoice records are available for reporting yet."
        )

    else:

        report_df = format_invoice_dataframe(df)

        total = len(report_df)

        if "total_amount" in df.columns:
            total_amount = pd.to_numeric(
                df["total_amount"],
                errors="coerce",
            ).fillna(0).sum()
        else:
            total_amount = 0

        if "risk_level" in df.columns:
            high = int(
                (
                    df["risk_level"]
                    .fillna("")
                    .astype(str)
                    .str.lower()
                    == "high"
                ).sum()
            )
        else:
            high = 0

        if "decision" in df.columns:
            approved = int(
                (
                    df["decision"]
                    .fillna("")
                    .astype(str)
                    .str.lower()
                    == "approved"
                ).sum()
            )
        else:
            approved = 0

        a, b, c, d = st.columns(4)

        with a:
            st.metric("Invoices", total)

        with b:
            st.metric(
                "Invoice value",
                f"₹{total_amount:,.2f}",
            )

        with c:
            st.metric("High risk", high)

        with d:
            st.metric("Approved", approved)

        st.markdown("---")
        st.markdown("### Filter report")

        risk_options = [
            "Low",
            "Medium",
            "High",
        ]

        selected_risks = st.multiselect(
            "Risk levels",
            risk_options,
            default=risk_options,
        )

        if "risk_level" in report_df.columns:
            if selected_risks:
                filtered = report_df[
                    report_df["risk_level"]
                    .fillna("")
                    .astype(str)
                    .str.title()
                    .isin(selected_risks)
                ]
            else:
                filtered = report_df.iloc[0:0]
        else:
            filtered = report_df

        st.dataframe(
            filtered,
            use_container_width=True,
            hide_index=True,
        )

        st.markdown("---")
        st.markdown("### Export reports")

        x, y, z = st.columns(3)

        with x:
            st.download_button(
                "Download CSV",
                dataframe_to_csv_bytes(filtered),
                file_name="smartinvoice_report.csv",
                mime="text/csv",
                use_container_width=True,
            )

        with y:
            st.download_button(
                "Download Excel",
                dataframe_to_excel_bytes(filtered),
                file_name="smartinvoice_report.xlsx",
                mime=(
                    "application/vnd.openxmlformats-officedocument."
                    "spreadsheetml.sheet"
                ),
                use_container_width=True,
            )

        with z:
            st.download_button(
                "Download PDF",
                dataframe_to_pdf_bytes(filtered),
                file_name="smartinvoice_report.pdf",
                mime="application/pdf",
                use_container_width=True,
            )


# =========================================================
# SETTINGS
# =========================================================

elif page == "Settings":

    st.markdown("### Application configuration")

    st.markdown("#### Application")

    st.write("Application:", APP_NAME)
    st.write("Version:", APP_VERSION)
    st.write("Processing mode: Local")
    st.write("External APIs:", "Disabled")

    st.markdown("---")
    st.markdown("#### Document security")

    st.write("Encryption: Fernet")
    st.write("Original document storage: Local encrypted storage")
    st.write("Allowed formats:", ", ".join(ALLOWED_EXTENSIONS))
    st.write("Maximum upload size:", f"{MAX_UPLOAD_SIZE_MB} MB")

    try:
        storage = get_storage_info()

        a, b = st.columns(2)

        with a:
            st.metric(
                "Encrypted files",
                storage["file_count"],
            )

        with b:
            st.metric(
                "Encrypted storage size",
                f"{storage['total_size_bytes'] / 1024:.2f} KB",
            )

    except Exception as error:
        st.warning(
            f"Storage information unavailable: {error}"
        )

    st.markdown("---")
    st.markdown("#### Database")

    st.write("Database: SQLite")
    st.write("Location: database/smartinvoice.sqlite3")
    st.write("Audit logging: Enabled")

    st.markdown("---")

    st.warning(
        "Security note: Original uploaded files are encrypted at rest "
        "when stored through the secure storage module. Extracted invoice "
        "fields, OCR text and audit metadata are stored separately in the "
        "local SQLite database. This local application is not a certified "
        "production security system. Restrict access to the computer, "
        "protect the encryption key and database backups, and avoid using "
        "real confidential invoices in an unapproved environment."
    )


# =========================================================
# FOOTER
# =========================================================

st.markdown("---")

st.markdown(
    """
    <div style="
        text-align:center;
        color:#8492A6;
        font-size:12px;
        padding:8px;
    ">
        SmartInvoice Verify · Intelligent Invoice Verification
        <br>
        Local processing · Human review · Explainable risk assessment
    </div>
    """,
    unsafe_allow_html=True,
)
