#!/usr/bin/env python3
"""
Generate a UX critique PDF report from a JSON findings file.

Usage:
    python3 generate_report.py <input.json> <output.pdf>

See references/report-format.md in this skill for the exact JSON schema.
"""
import sys
import os
import json
import tempfile
from datetime import datetime

from reportlab.lib.pagesizes import LETTER
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable, Image
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT

try:
    from svglib.svglib import svg2rlg
    from reportlab.graphics import renderPM
    SVG_SUPPORT = True
except ImportError:
    SVG_SUPPORT = False

SEVERITY_COLORS = {
    0: colors.HexColor("#9CA3AF"),
    1: colors.HexColor("#60A5FA"),
    2: colors.HexColor("#FBBF24"),
    3: colors.HexColor("#FB923C"),
    4: colors.HexColor("#EF4444"),
}
SEVERITY_LABELS = {
    0: "0 · Not a problem",
    1: "1 · Cosmetic",
    2: "2 · Minor",
    3: "3 · Major",
    4: "4 · Catastrophe",
}


def build_styles():
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="ReportTitle", fontSize=20, leading=24, spaceAfter=4,
        fontName="Helvetica-Bold", textColor=colors.HexColor("#111827"),
    ))
    styles.add(ParagraphStyle(
        name="Meta", fontSize=9, leading=12,
        textColor=colors.HexColor("#6B7280"), spaceAfter=14,
    ))
    styles.add(ParagraphStyle(
        name="SummaryBody", fontSize=10.5, leading=15,
        textColor=colors.HexColor("#1F2937"), spaceAfter=18,
    ))
    styles.add(ParagraphStyle(
        name="ScreenHeading", fontSize=14, leading=18, spaceBefore=18,
        spaceAfter=8, fontName="Helvetica-Bold",
        textColor=colors.HexColor("#111827"),
    ))
    styles.add(ParagraphStyle(
        name="NoIssues", fontSize=10, leading=14,
        textColor=colors.HexColor("#6B7280"), fontName="Helvetica-Oblique",
    ))
    styles.add(ParagraphStyle(
        name="FindingHeuristic", fontSize=10.5, leading=14,
        fontName="Helvetica-Bold", textColor=colors.HexColor("#111827"),
    ))
    styles.add(ParagraphStyle(
        name="FindingBody", fontSize=10, leading=14.5,
        textColor=colors.HexColor("#374151"), alignment=TA_LEFT,
    ))
    styles.add(ParagraphStyle(
        name="FindingLabel", fontSize=9, leading=13,
        fontName="Helvetica-Bold", textColor=colors.HexColor("#6B7280"),
    ))
    return styles


def severity_chip(sev):
    sev = int(sev)
    color = SEVERITY_COLORS.get(sev, colors.HexColor("#9CA3AF"))
    label = SEVERITY_LABELS.get(sev, str(sev))
    t = Table([[label]], colWidths=[1.4 * inch])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), color),
        ("TEXTCOLOR", (0, 0), (-1, -1), colors.white),
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return t


def render_svg_to_png(svg_markup, tmp_dir):
    """Render an SVG string to a temp PNG, return the file path or None on failure.

    Re-serializes the SVG through ElementTree first: raw hand-written SVG can trip
    a renderPM clip-path bug (AttributeError: 'NoneType' object has no attribute
    'moveTo') that a normalized round-trip through the XML tree reliably avoids.
    """
    if not SVG_SUPPORT:
        return None
    import xml.etree.ElementTree as ET
    try:
        root = ET.fromstring(svg_markup)
        svg_markup = ET.tostring(root, encoding="unicode")
    except ET.ParseError:
        pass  # fall through and let svg2rlg raise a clearer error on truly bad XML

    fd, svg_path = tempfile.mkstemp(suffix=".svg", dir=tmp_dir)
    with os.fdopen(fd, "w") as f:
        f.write(svg_markup)
    png_path = svg_path.replace(".svg", ".png")
    drawing = svg2rlg(svg_path)
    if drawing is None:
        return None
    renderPM.drawToFile(drawing, png_path, fmt="PNG", dpi=150)
    return png_path


def palette_table(palette):
    rows = []
    cells_per_row = 3
    for i in range(0, len(palette), cells_per_row):
        chunk = palette[i:i + cells_per_row]
        row = []
        for sw in chunk:
            hexval = sw.get("hex", "#000000")
            try:
                swatch_color = colors.HexColor(hexval)
            except Exception:
                swatch_color = colors.grey
            label = f"<b>{sw.get('name', '')}</b><br/>{hexval}<br/><font size=8 color='#6B7280'>{sw.get('usage', '')}</font>"
            styles = getSampleStyleSheet()
            p_style = ParagraphStyle(name="SwatchLabel", fontSize=8.5, leading=11, fontName="Helvetica")
            cell_table = Table(
                [[""], [Paragraph(label, p_style)]],
                colWidths=[1.7 * inch], rowHeights=[0.32 * inch, None],
            )
            cell_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (0, 0), swatch_color),
                ("BOX", (0, 0), (0, 0), 0.5, colors.HexColor("#E5E7EB")),
                ("TOPPADDING", (0, 1), (0, 1), 4),
            ]))
            row.append(cell_table)
        while len(row) < cells_per_row:
            row.append("")
        rows.append(row)
    t = Table(rows, colWidths=[1.9 * inch] * cells_per_row)
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
    ]))
    return t


def build_pdf(data, output_path):
    styles = build_styles()
    render_tmp_dir = tempfile.mkdtemp(prefix="ux_critique_svg_")
    doc = SimpleDocTemplate(
        output_path, pagesize=LETTER,
        topMargin=0.75 * inch, bottomMargin=0.75 * inch,
        leftMargin=0.85 * inch, rightMargin=0.85 * inch,
    )
    story = []

    title = data.get("title", "UX Design Critique")
    story.append(Paragraph(title, styles["ReportTitle"]))
    story.append(Paragraph(
        f"Generated {datetime.now().strftime('%B %d, %Y')}",
        styles["Meta"],
    ))
    story.append(HRFlowable(width="100%", color=colors.HexColor("#E5E7EB"), thickness=1))
    story.append(Spacer(1, 12))

    summary = data.get("summary", "")
    if summary:
        story.append(Paragraph("Summary", styles["FindingHeuristic"]))
        story.append(Spacer(1, 4))
        story.append(Paragraph(summary, styles["SummaryBody"]))

    # severity counts across all screens
    counts = {0: 0, 1: 0, 2: 0, 3: 0, 4: 0}
    for screen in data.get("screens", []):
        for f in screen.get("findings", []):
            s = int(f.get("severity", 0))
            counts[s] = counts.get(s, 0) + 1
    count_row = [f"{SEVERITY_LABELS[s]}: {counts[s]}" for s in range(4, -1, -1) if counts[s] > 0]
    if count_row:
        story.append(Paragraph(" &nbsp;&nbsp;|&nbsp;&nbsp; ".join(count_row), styles["Meta"]))

    story.append(Spacer(1, 10))

    for screen in data.get("screens", []):
        story.append(Paragraph(screen.get("name", "Untitled screen"), styles["ScreenHeading"]))
        story.append(HRFlowable(width="100%", color=colors.HexColor("#F3F4F6"), thickness=1))
        story.append(Spacer(1, 8))

        findings = screen.get("findings", [])
        if not findings:
            story.append(Paragraph("No issues found on this screen.", styles["NoIssues"]))
            continue

        # sort worst first
        findings_sorted = sorted(findings, key=lambda f: -int(f.get("severity", 0)))

        for f in findings_sorted:
            row = Table(
                [[
                    Paragraph(f.get("heuristic", ""), styles["FindingHeuristic"]),
                    severity_chip(f.get("severity", 0)),
                ]],
                colWidths=[4.4 * inch, 1.4 * inch],
            )
            row.setStyle(TableStyle([
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("ALIGN", (1, 0), (1, 0), "RIGHT"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ]))
            story.append(row)
            story.append(Spacer(1, 4))

            if f.get("element"):
                story.append(Paragraph(f"Element: <i>{f['element']}</i>", styles["FindingLabel"]))
                story.append(Spacer(1, 2))

            if f.get("problem"):
                story.append(Paragraph(f"<b>Problem:</b> {f['problem']}", styles["FindingBody"]))
                story.append(Spacer(1, 3))

            if f.get("fix"):
                story.append(Paragraph(f"<b>Suggested fix:</b> {f['fix']}", styles["FindingBody"]))

            story.append(Spacer(1, 12))

        redesign = screen.get("redesign")
        if redesign and redesign.get("svg"):
            story.append(Spacer(1, 4))
            story.append(Paragraph("Redesigned mockup", styles["FindingHeuristic"]))
            story.append(Spacer(1, 6))

            png_path = None
            try:
                png_path = render_svg_to_png(redesign["svg"], render_tmp_dir)
            except Exception as e:
                story.append(Paragraph(
                    f"<i>Could not render mockup image ({e}).</i>", styles["NoIssues"]
                ))
            if png_path and os.path.exists(png_path):
                img = Image(png_path)
                max_width = 5.6 * inch
                if img.imageWidth > max_width:
                    ratio = max_width / img.imageWidth
                    img.drawWidth = max_width
                    img.drawHeight = img.imageHeight * ratio
                story.append(img)
                story.append(Spacer(1, 8))

            if redesign.get("notes"):
                story.append(Paragraph(f"<i>{redesign['notes']}</i>", styles["FindingBody"]))
                story.append(Spacer(1, 8))

            if redesign.get("palette"):
                story.append(Paragraph("Recommended palette", styles["FindingLabel"]))
                story.append(Spacer(1, 4))
                story.append(palette_table(redesign["palette"]))

            story.append(Spacer(1, 10))

    doc.build(story)

    import shutil
    shutil.rmtree(render_tmp_dir, ignore_errors=True)


def main():
    if len(sys.argv) != 3:
        print("Usage: python3 generate_report.py <input.json> <output.pdf>")
        sys.exit(1)

    input_path, output_path = sys.argv[1], sys.argv[2]
    with open(input_path, "r") as f:
        data = json.load(f)

    build_pdf(data, output_path)
    print(f"Report written to {output_path}")


if __name__ == "__main__":
    main()
