from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph,
    Spacer, Image, HRFlowable
)
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from datetime import datetime
import os

pdfmetrics.registerFont(TTFont('Arial', 'arial.ttf'))
pdfmetrics.registerFont(TTFont('Arial-Bold', 'arialbd.ttf'))

def save_pdf(data, filename="akt.pdf", logo_path=None):
    doc = SimpleDocTemplate(filename, pagesize=A4,
                            rightMargin=40, leftMargin=40,
                            topMargin=40, bottomMargin=40)

    styles = getSampleStyleSheet()
    styleN = styles["Normal"]
    styleN.fontName = "Arial"
    styleN.fontSize = 10
    styleN.alignment = 0

    styleH = ParagraphStyle(
        "Heading",
        parent=styleN,
        alignment=1,
        fontName="Arial-Bold",
        fontSize=14,
        spaceAfter=10
    )

    style_center = ParagraphStyle(
        name="Center",
        parent=styleN,
        alignment=1,
        fontName="Arial",
        fontSize=10
    )

    story = []

    header_data = [
        [
            Paragraph("ОсОО АвтоТех<br/>ИНН: 02305022310394<br/>г. Бишкек, ул. Л. Толстого, д. 74, 4а<br/>Тел: 0509999499", styleN),
            Image(logo_path, width=100, height=100) if logo_path and os.path.exists(logo_path) else Paragraph("", styleN),
            Paragraph("ЖЧК ОсОО АвтоТех<br/>ИНН: 02305022310394<br/>Бишкек шаары, Л. Толстой, дом № 74, 4а<br/>Тел: 0509999499", styleN)
        ]
    ]
    header_table = Table(header_data, colWidths=[180, 80, 180])
    header_table.setStyle(TableStyle([
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("ALIGN", (0,0), (-1,-1), "CENTER"),
        ("FONTNAME", (0,0), (-1,-1), "Arial"),
        ("FONTSIZE", (0,0), (-1,-1), 10),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 10))
    story.append(HRFlowable(width="100%", thickness=2, color=colors.black, spaceBefore=5, spaceAfter=15))

    story.append(Paragraph("АКТ", styleH))
    story.append(Paragraph("передачи на хранение под таможенным контролем", style_center))
    story.append(Spacer(1, 20))

    table_data = []
    field_names = [
        ("№ п/п", "id"),
        ("Дата помещения товара на склад (ч.м.г.)", "date_in"),
        ("Лицо, поместившее товар под код ОКПО, ИНН", "person_info"),
        ("Справочный № ДТ (Груз.сопр документ)", "declaration_in"),
        ("Наименование товара", "product_name"),
        ("Кол-во товара", "item_count"),
        ("Дополнительная единица измерения (шт., кг и др.)", "unit"),
        ("Дата окончания хранения на таможенном складе", "date_end"),
        ("Справочный № декларации (при завершении)", "declaration_out"),
        ("Дата и время выдачи товаров со склада", "date_out"),
        ("Остаток товаров на складе", "balance"),
        ("Примечание", "note"),
    ]

    for i, (label, key) in enumerate(field_names, start=1):
        value = data.get(key, "")
        if value is None:
            value = ""
        if key == "index":
            value = "1"
        table_data.append([Paragraph(f"<b>{label}</b>", styleN), Paragraph(str(value), styleN)])

    table = Table(table_data, colWidths=[260, 180])
    table.setStyle(TableStyle([
        ("GRID", (0,0), (-1,-1), 0.7, colors.black),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("ALIGN", (0,0), (-1,-1), "LEFT"),
        ("FONTNAME", (0,0), (-1,-1), "Arial"),
        ("FONTSIZE", (0,0), (-1,-1), 9),
    ]))
    story.append(table)
    story.append(Spacer(1, 25))

    sign_table1 = Table([
        ["Сдал: _______________________", f"Принял: {data.get('accepted', '')}"]
    ], colWidths=[220, 220])
    sign_table1.setStyle(TableStyle([
        ("FONTNAME", (0,0), (-1,-1), "Arial"),
        ("FONTSIZE", (0,0), (-1,-1), 10),
        ("ALIGN", (0,0), (-1,-1), "LEFT")
    ]))
    story.append(sign_table1)
    story.append(Spacer(1, 10))

    sign_table2 = Table([
        [f"Сдал: {data.get('passed', '')}", "Принял: _______________________"]
    ], colWidths=[220, 220])
    sign_table2.setStyle(TableStyle([
        ("FONTNAME", (0,0), (-1,-1), "Arial"),
        ("FONTSIZE", (0,0), (-1,-1), 10),
        ("ALIGN", (0,0), (-1,-1), "LEFT")
    ]))
    story.append(sign_table2)

    story.append(Spacer(1, 20))
    now = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
    story.append(Paragraph(f"Дата составления Акта: {now}", styleN))

    doc.build(story)
    return filename