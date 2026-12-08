
import streamlit as st
import hashlib
from pathlib import Path

from config import UPLOAD_DIR
from modules.ocr_engine import extract_text
from modules.data_extraction import extract_invoice_fields


def render():

    st.title("📄 Upload Financial Documents")

    st.write(
        "Upload invoices, purchase orders and financial documents "
        "for automatic verification."
    )

    st.divider()

    uploaded_file = st.file_uploader(
        "Choose a financial document",
        type=["pdf", "png", "jpg", "jpeg", "tiff", "bmp"],
        accept_multiple_files=False
    )

    if uploaded_file is not None:

        st.success("Document selected successfully!")

        st.write("Filename:", uploaded_file.name)
        st.write("File size:", f"{uploaded_file.size / 1024:.2f} KB")

        if st.button("Process Document", type="primary"):

            try:
                file_bytes = uploaded_file.getvalue()

                file_hash = hashlib.sha256(
                    file_bytes
                ).hexdigest()

                safe_name = Path(uploaded_file.name).name

                save_path = (
                    UPLOAD_DIR /
                    f"{file_hash[:12]}_{safe_name}"
                )

                save_path.write_bytes(file_bytes)

                st.info("Reading document...")

                extracted_text = extract_text(
                    str(save_path)
                )

                st.subheader("Extracted Document Text")

                st.text_area(
                    "Document contents",
                    extracted_text,
                    height=200
                )

                invoice_data = extract_invoice_fields(
                    extracted_text
                )

                st.subheader("Extracted Invoice Details")

                st.json(invoice_data)

                st.session_state["last_invoice_fields"] = invoice_data
                st.session_state["last_uploaded_path"] = str(save_path)
                st.session_state["last_file_hash"] = file_hash

                st.success(
                    "Document processed successfully!"
                )

                st.info(
                    "Go to Verification in the sidebar "
                    "to compare this invoice with its purchase order."
                )

            except Exception as error:

                st.error(f"Processing failed: {error}")

    else:

        st.info(
            "Please select a PDF or image file to begin."
        )
