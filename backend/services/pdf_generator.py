import os
import urllib.request
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image,
    HRFlowable, Table, TableStyle, KeepTogether
)
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY

# ── Brand colours ──────────────────────────────────────────────────────────────
INDIGO      = colors.HexColor("#6366f1")
INDIGO_DARK = colors.HexColor("#4f46e5")
CYAN        = colors.HexColor("#06b6d4")
EMERALD     = colors.HexColor("#10b981")
SLATE_DARK  = colors.HexColor("#0f172a")
SLATE_MID   = colors.HexColor("#1e293b")
SLATE_LIGHT = colors.HexColor("#334155")
TEXT_MAIN   = colors.HexColor("#f1f5f9")
TEXT_MUTED  = colors.HexColor("#94a3b8")
USER_BG     = colors.HexColor("#e0f2fe")
AI_BG       = colors.HexColor("#ede9fe")
USER_BORDER = colors.HexColor("#0ea5e9")
AI_BORDER   = colors.HexColor("#8b5cf6")
WHITE       = colors.white


def _styles():
    base = getSampleStyleSheet()

    def ps(name, **kw):
        return ParagraphStyle(name, parent=base["Normal"], **kw)

    return {
        "report_title": ps("ReportTitle",
            fontSize=26, leading=32, textColor=WHITE,
            fontName="Helvetica-Bold", alignment=TA_CENTER, spaceAfter=4),

        "report_sub": ps("ReportSub",
            fontSize=11, leading=14, textColor=colors.HexColor("#c7d2fe"),
            fontName="Helvetica", alignment=TA_CENTER, spaceAfter=2),

        "meta_label": ps("MetaLabel",
            fontSize=8, leading=10, textColor=TEXT_MUTED,
            fontName="Helvetica-Bold", spaceAfter=1),

        "meta_value": ps("MetaValue",
            fontSize=9, leading=12, textColor=TEXT_MAIN,
            fontName="Helvetica", spaceAfter=6),

        "section_heading": ps("SectionHeading",
            fontSize=14, leading=18, textColor=INDIGO,
            fontName="Helvetica-Bold", spaceBefore=14, spaceAfter=6),

        "body": ps("Body",
            fontSize=10, leading=15, textColor=colors.HexColor("#1e293b"),
            fontName="Helvetica", alignment=TA_JUSTIFY, spaceAfter=6),

        "bullet": ps("Bullet",
            fontSize=10, leading=15, textColor=colors.HexColor("#1e293b"),
            fontName="Helvetica", leftIndent=14, spaceAfter=4),

        "user_msg": ps("UserMsg",
            fontSize=10, leading=14, textColor=colors.HexColor("#0c4a6e"),
            fontName="Helvetica-Bold", spaceAfter=2),

        "ai_msg": ps("AiMsg",
            fontSize=10, leading=14, textColor=colors.HexColor("#3b0764"),
            fontName="Helvetica", spaceAfter=2),

        "footer": ps("Footer",
            fontSize=8, leading=10, textColor=TEXT_MUTED,
            fontName="Helvetica", alignment=TA_CENTER),
    }


def _divider(color=INDIGO, thickness=1):
    return HRFlowable(width="100%", thickness=thickness, color=color, spaceAfter=8, spaceBefore=4)


def _fetch_thumbnail(video_url, save_dir):
    """Download YouTube thumbnail; return local path or None."""
    try:
        if not video_url:
            return None
        import re
        m = re.search(r'(?:v=|youtu\.be/)([a-zA-Z0-9_-]{11})', video_url)
        if not m:
            return None
        vid_id = m.group(1)
        thumb_url = f"https://img.youtube.com/vi/{vid_id}/hqdefault.jpg"
        thumb_path = os.path.join(save_dir, "thumbnail.jpg")
        if not os.path.exists(thumb_path):
            urllib.request.urlretrieve(thumb_url, thumb_path)
        return thumb_path
    except Exception:
        return None


def _header_block(story, s, metadata):
    """Dark hero banner with thumbnail + metadata table."""
    title      = metadata.get("title", "Video AI Report")
    source_url = metadata.get("source_url", "")
    source_type= metadata.get("source_type", "upload").upper()
    created_at = metadata.get("created_at", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    save_dir   = metadata.get("save_dir", "")

    # Parse & format date/time
    try:
        dt = datetime.strptime(created_at, "%Y-%m-%d %H:%M:%S")
        date_str = dt.strftime("%B %d, %Y")
        time_str = dt.strftime("%I:%M %p")
    except Exception:
        date_str = created_at
        time_str = ""

    # ── Thumbnail ──────────────────────────────────────────────────────────────
    thumb_path = _fetch_thumbnail(source_url, save_dir) if save_dir else None
    thumb_img  = None
    if thumb_path and os.path.exists(thumb_path):
        thumb_img = Image(thumb_path, width=2.2 * inch, height=1.65 * inch)
        thumb_img.hAlign = "CENTER"

    # ── Metadata rows ──────────────────────────────────────────────────────────
    def meta_row(label, value):
        return [
            Paragraph(label, s["meta_label"]),
            Paragraph(str(value) if value else "—", s["meta_value"]),
        ]

    meta_rows = [
        meta_row("SOURCE TYPE", source_type),
        meta_row("DATE", date_str),
        meta_row("TIME", time_str),
    ]
    if source_url:
        meta_rows.insert(0, meta_row("VIDEO URL", f'<link href="{source_url}" color="#06b6d4">{source_url}</link>'))

    meta_table = Table(meta_rows, colWidths=[1.1 * inch, 3.8 * inch])
    meta_table.setStyle(TableStyle([
        ("VALIGN",      (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING",(0, 0), (-1, -1), 4),
        ("BOTTOMPADDING",(0,0), (-1, -1), 2),
    ]))

    # ── Hero banner table (thumbnail | meta) ──────────────────────────────────
    if thumb_img:
        hero_data = [[thumb_img, meta_table]]
        col_widths = [2.4 * inch, 4.6 * inch]
    else:
        hero_data = [[meta_table]]
        col_widths = [7.0 * inch]

    hero_table = Table(hero_data, colWidths=col_widths)
    hero_table.setStyle(TableStyle([
        ("BACKGROUND",  (0, 0), (-1, -1), SLATE_MID),
        ("VALIGN",      (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 14),
        ("RIGHTPADDING",(0, 0), (-1, -1), 14),
        ("TOPPADDING",  (0, 0), (-1, -1), 14),
        ("BOTTOMPADDING",(0,0), (-1, -1), 14),
        ("ROUNDEDCORNERS", [8]),
    ]))

    # ── Title banner ──────────────────────────────────────────────────────────
    title_table = Table(
        [[Paragraph("🎥  YouTube AI Knowledge Hub", s["report_title"])],
         [Paragraph(title, s["report_sub"])]],
        colWidths=[7.0 * inch]
    )
    title_table.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0), (-1, -1), SLATE_DARK),
        ("LEFTPADDING",  (0, 0), (-1, -1), 16),
        ("RIGHTPADDING", (0, 0), (-1, -1), 16),
        ("TOPPADDING",   (0, 0), (-1, -1), 18),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 18),
        ("ROUNDEDCORNERS", [8]),
    ]))

    story.append(title_table)
    story.append(Spacer(1, 0.15 * inch))
    story.append(hero_table)
    story.append(Spacer(1, 0.2 * inch))
    story.append(_divider(INDIGO, 2))


def _summary_block(story, s, summary):
    story.append(Paragraph("✨  Executive Summary", s["section_heading"]))
    story.append(_divider(CYAN, 0.5))

    for line in summary.split("\n"):
        line = line.strip()
        if not line:
            story.append(Spacer(1, 0.05 * inch))
            continue
        if line.startswith(("- ", "• ", "* ")):
            story.append(Paragraph(f"• {line[2:]}", s["bullet"]))
        else:
            story.append(Paragraph(line, s["body"]))

    story.append(Spacer(1, 0.1 * inch))


def _transcript_block(story, s, transcript):
    story.append(Paragraph("📝  Full Transcript", s["section_heading"]))
    story.append(_divider(CYAN, 0.5))

    for line in transcript.split("\n"):
        line = line.strip()
        if not line:
            story.append(Spacer(1, 0.04 * inch))
            continue
        story.append(Paragraph(line, s["body"]))

    story.append(Spacer(1, 0.1 * inch))


def _chat_block(story, s, chat_history):
    """Render Q&A chat bubbles."""
    if not chat_history:
        return

    story.append(Paragraph("💬  AI Chat Session", s["section_heading"]))
    story.append(_divider(CYAN, 0.5))

    for entry in chat_history:
        role    = entry.get("role", "user")
        message = entry.get("message", "").strip()
        if not message:
            continue

        if role == "user":
            label   = "You"
            bg      = USER_BG
            border  = USER_BORDER
            style   = s["user_msg"]
            prefix  = "🧑  "
        else:
            label   = "AI Assistant"
            bg      = AI_BG
            border  = AI_BORDER
            style   = s["ai_msg"]
            prefix  = "🤖  "

        # Bubble table
        bubble = Table(
            [[Paragraph(f"{prefix}<b>{label}:</b>  {message}", style)]],
            colWidths=[6.8 * inch]
        )
        bubble.setStyle(TableStyle([
            ("BACKGROUND",   (0, 0), (-1, -1), bg),
            ("LEFTPADDING",  (0, 0), (-1, -1), 10),
            ("RIGHTPADDING", (0, 0), (-1, -1), 10),
            ("TOPPADDING",   (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING",(0, 0), (-1, -1), 8),
            ("LINEAFTER",    (0, 0), (0, -1), 3, border),
            ("ROUNDEDCORNERS", [6]),
        ]))

        story.append(KeepTogether([bubble, Spacer(1, 0.1 * inch)]))


def _on_page(canvas, doc):
    """Footer on every page."""
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(TEXT_MUTED)
    canvas.drawCentredString(
        letter[0] / 2, 0.4 * inch,
        f"YouTube AI Knowledge Hub  •  Page {doc.page}"
    )
    canvas.restoreState()


def generate_pdf(transcript, summary, output_path, metadata=None, chat_history=None):
    """
    Build a styled PDF report.

    Args:
        transcript   : full transcript string
        summary      : AI summary string
        output_path  : destination .pdf path
        metadata     : dict with keys: title, source_url, source_type,
                       created_at, save_dir
        chat_history : list of {"role": "user"|"ai", "message": "..."}
    """
    metadata     = metadata or {}
    chat_history = chat_history or []

    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        leftMargin=0.75 * inch,
        rightMargin=0.75 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.75 * inch,
    )

    s     = _styles()
    story = []

    _header_block(story, s, metadata)
    _summary_block(story, s, summary)
    _transcript_block(story, s, transcript)
    _chat_block(story, s, chat_history)

    doc.build(story, onFirstPage=_on_page, onLaterPages=_on_page)
