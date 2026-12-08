
from io import BytesIO

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer
)
from reportlab.lib.styles import getSampleStyleSheet


def dataframe_to_csv_bytes(dataframe):
    if dataframe is None:
        dataframe = pd.DataFrame()

    return dataframe.to_csv(
        index=False
    ).encode("utf-8-sig")


def dataframe_to_excel_bytes(dataframe):
    if dataframe is None:
        dataframe = pd.DataFrame()

    output = BytesIO()

    with pd.ExcelWriter(
        output,
        engine="openpyxl"
    ) as writer:
        dataframe.to_excel(
            writer,
            index=False,
            sheet_name="Invoice Report"
        )

    output.seek(0)
    return output.getvalue()


def dataframe_to_pdf_bytes(dataframe):
    if dataframe is None:
        dataframe = pd.DataFrame()

    output = BytesIO()

    document = SimpleDocTemplate(
        output,
        pagesize=landscape(A4)
    )

    styles = getSampleStyleSheet()

    elements = [
        Paragraph(
            "SmartInvoice Verify - Invoice Report",
            styles["Title"]
        ),
        Spacer(1, 16)
    ]

    if dataframe.empty:
        elements.append(
            Paragraph("No invoice records available.", styles["Normal"])
        )
    else:
        clean_df = dataframe.fillna("")

        data = [
            [str(column) for column in clean_df.columns]
        ]

        for row in clean_df.astype(str).values.tolist():
            data.append(row)

        table = Table(
            data,
            repeatRows=1
        )

        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
            ("FONTSIZE", (0, 0), (-1, -1), 7),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
                colors.white,
                colors.HexColor("#EFF4FA")
            ])
        ]))

        elements.append(table)

    document.build(elements)

    output.seek(0)
    return output.getvalue()
