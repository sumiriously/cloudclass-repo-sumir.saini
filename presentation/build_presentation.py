"""Build the five-slide final presentation as PowerPoint and PDF."""

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.oxml.ns import qn
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Emu, Inches, Pt
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parents[1]
SHOT = ROOT / "ecommerce_app" / "screenshots" / "01-monitor.png"
PPTX = ROOT / "PRESENTATION.pptx"
PDF = ROOT / "PRESENTATION.pdf"

W, H = 13.333, 7.5
DEEP = (0x0F, 0x3D, 0x3A)
SAND = (0xF4, 0xF1, 0xE8)
CORAL = (0xD4, 0x6A, 0x3A)
INK = (0x1A, 0x2E, 0x2C)
WHITE = (0xFF, 0xFF, 0xFF)
MUTED = (0x5C, 0x6B, 0x68)
CARD = (0xFF, 0xFC, 0xF7)
TEAL = (0x1F, 0x6F, 0x68)


def rgb(value):
    return RGBColor(*value)


def set_run(run, size, color, bold=False):
    run.font.name = "Calibri"
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = rgb(color)


def add_text(slide, left, top, width, height, lines, size=16, color=INK, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, space_after=4):
    shape = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    frame = shape.text_frame
    frame.word_wrap = True
    frame.auto_size = None
    frame.margin_left = Emu(0)
    frame.margin_right = Emu(0)
    frame.margin_top = Emu(0)
    frame.margin_bottom = Emu(0)
    try:
        frame._txBody.bodyPr.set("anchor", {MSO_ANCHOR.TOP: "t", MSO_ANCHOR.MIDDLE: "ctr", MSO_ANCHOR.BOTTOM: "b"}[anchor])
    except Exception:
        pass
    for index, line in enumerate(lines):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.alignment = align
        paragraph.space_after = Pt(space_after)
        run = paragraph.add_run()
        run.text = line
        set_run(run, size, color, bold)
    return shape


def arrow(slide, x1, y1, x2, y2):
    shape = slide.shapes.add_connector(
        MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2)
    )
    shape.line.color.rgb = rgb(INK)
    shape.line.width = Pt(1.75)
    line = shape.line._get_or_add_ln()
    tail = line.makeelement(qn("a:tailEnd"))
    tail.set("type", "triangle")
    tail.set("w", "med")
    tail.set("len", "med")
    line.append(tail)
    return shape


def rect(slide, left, top, width, height, fill, radius=True):
    kind = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(kind, Inches(left), Inches(top), Inches(width), Inches(height))
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(fill)
    shape.line.fill.background()
    if radius:
        shape.adjustments[0] = 0.08
    return shape


def chrome(slide, number, title):
    rect(slide, 0, 0, W, H, SAND, radius=False)
    rect(slide, 0, 0, W, 0.18, DEEP, radius=False)
    rect(slide, 0, 7.22, W, 0.28, DEEP, radius=False)
    add_text(slide, 0.45, 0.32, 10, 0.28, ["TIKI SURF SHOP"], 12, CORAL, True)
    add_text(slide, 0.45, 0.58, 12, 0.55, [title], 28, DEEP, True)
    add_text(slide, 11.4, 7.24, 1.5, 0.22, [f"{number}  /  5"], 11, WHITE, False, PP_ALIGN.RIGHT)
    add_text(slide, 0.45, 7.24, 6, 0.22, ["Final project  ·  Sumir Saini"], 11, WHITE)


def as_bullets(items):
    return [f"•  {item}" for item in items]


def bullet_card(slide, left, top, width, height, heading, items, space_after=4):
    rect(slide, left, top, width, height, CARD)
    add_text(slide, left + 0.22, top + 0.16, width - 0.4, 0.36, [heading], 16, TEAL, True)
    add_text(slide, left + 0.22, top + 0.55, width - 0.4, height - 0.7, items, 13, INK, space_after=space_after)


def build_pptx():
    deck = Presentation()
    deck.slide_width = Inches(W)
    deck.slide_height = Inches(H)
    blank = deck.slide_layouts[6]
    deck.slides.add_slide(blank)
    deck.slides.add_slide(blank)
    deck.slides.add_slide(blank)
    deck.slides.add_slide(blank)
    deck.slides.add_slide(blank)
    slide1, slide2, slide3, slide4, slide5 = list(deck.slides)

    chrome(slide1, 1, "Fast, reliable, and secure")
    bullet_card(
        slide1, 0.4, 1.4, 4.05, 5.45, "Problem",
        as_bullets([
            "A cart can take the sale and then forget it when the session ends.",
            "One process is a single point of failure, with no view of the running site.",
            "Staff get no warning when someone keeps trying the wrong password.",
        ]),
        space_after=14,
    )
    bullet_card(
        slide1, 4.65, 1.4, 4.05, 5.45, "Ideal customer",
        as_bullets([
            "An independent surf shop owner, with one employee.",
            "They sell boards and accessories to local surfers.",
            "Fast: the pages have to answer quickly during the day.",
            "Reliable: a sale has to stay even if one process stops.",
            "Secure: passwords stay hashed, and only staff see every order.",
            "A one-time buyer can purchase without logging in.",
            "A repeat customer can return with the same email and see past orders.",
        ]),
        space_after=14,
    )
    bullet_card(
        slide1, 8.9, 1.4, 4.0, 5.45, "Value",
        as_bullets([
            "Fast: small server-rendered pages load quickly.",
            "Reliable: the order and receipt stay, and another copy can take traffic.",
            "Secure: passwords are hashed. Only staff see every order and the monitor.",
        ]),
        space_after=14,
    )

    chrome(slide2, 2, "Methods and features")
    bullet_card(
        slide2, 0.4, 1.4, 6.2, 5.45, "How it is built",
        as_bullets([
            "The app factory builds Flask. Blueprints group the routes. The cart lives in the session.",
            "Passwords are hashes. HTTP-only cookies and security headers go out with every response.",
            "SQLite is local. DATABASE_URL points the same models at hosted Postgres.",
            "GitHub Actions runs the tests on Python 3.11 and builds the Docker image. The image is not published.",
            "The image starts with python run.py, the same command a Droplet or App Platform would run.",
            "Spaces stores a private receipt when the keys are set. Otherwise the file stays on the server.",
        ]),
        space_after=14,
    )
    bullet_card(
        slide2, 6.85, 1.4, 6.05, 5.45, "What a shopper and the staff get",
        as_bullets([
            "Catalog, filters, and a cart capped at 20. A quantity of 0 is refused.",
            "A guest can check out. The order follows that email after they sign in.",
            "Checkout saves the order, then redirects, so a refresh does not order twice.",
            "Staff set the status. The receipt download is limited to that order.",
            "/health is public. The monitor is staff-only and does not store the password.",
            "A load balancer sends each visit to the next of four page copies.",
        ]),
        space_after=14,
    )

    chrome(slide3, 3, "Review, challenges, and fixes")
    bullet_card(
        slide3, 0.4, 1.4, 4.15, 5.45, "What holds up in review",
        [
            "A failed sign-in is counted. The password is not stored.",
            "",
            "Status changes and the monitor require the staff account in ADMIN_EMAIL.",
            "",
            "A failed Spaces upload still saves the order and writes the receipt locally.",
        ],
    )
    rows = [
        ("Checkout forgot the sale", "Save the order, then redirect"),
        ("Two product lists", "Storefront works on an empty database"),
        ("Guests can check out", "The order follows the email they type"),
        ("Port 5000 is shared", "Stop the demo before the shop"),
        ("Counts reset on exit", "Memory only, so paths stay local"),
        ("Balancer is hand-started", "It shows round-robin, not new machines"),
    ]
    rect(slide3, 4.75, 1.4, 8.15, 5.45, CARD)
    add_text(slide3, 4.97, 1.55, 7.7, 0.34, ["Challenge  →  what I changed"], 16, TEAL, True)
    top = 2.05
    for challenge, fix in rows:
        add_text(slide3, 4.97, top, 3.5, 0.55, [challenge], 14, INK, True)
        add_text(slide3, 8.5, top, 4.1, 0.55, [fix], 14, MUTED)
        top += 0.72

    chrome(slide4, 4, "Cloud integration and the test run")
    bullet_card(
        slide4, 0.4, 1.4, 6.15, 5.45, "What connects to the cloud",
        as_bullets([
            "Spaces keeps a private receipt. Blank keys, or a failed upload, leave the file on the server.",
            "DATABASE_URL points the same models at Postgres. Local runs and tests stay on SQLite.",
            "Actions builds the Docker image on every push and does not publish it.",
            "/health returns status, uptime, and the request total. Paths stay off that response.",
            "28 tests passed. There is no public URL, and checkout does not charge a card.",
        ]),
        space_after=12,
    )
    if SHOT.exists():
        slide4.shapes.add_picture(str(SHOT), Inches(6.8), Inches(1.5), Inches(6.05), Inches(5.2))

    chrome(slide5, 5, "How a request moves")
    box_w, box_h = 1.85, 0.7
    nodes = [
        (0.4, 1.72, "Shopper", DEEP),
        (2.7, 1.72, "Flask shop", TEAL),
        (5.05, 1.42, "Session cart", CORAL),
        (5.05, 2.48, "Saved order", CORAL),
        (7.45, 1.42, "SQLite / Postgres", DEEP),
        (7.45, 2.48, "Receipt file", DEEP),
        (10.15, 2.48, "Spaces or disk", TEAL),
        (0.4, 4.15, "Staff", DEEP),
        (2.7, 4.15, "Monitor", TEAL),
        (6.15, 5.35, "Balancer :8000", CORAL),
        (8.85, 5.35, "app1 … app4", DEEP),
    ]
    mid = box_h / 2
    links = [
        ((0.4 + box_w, 1.72 + mid), (2.7, 1.72 + mid)),
        ((2.7 + box_w, 1.72 + 0.22), (5.05, 1.42 + mid)),
        ((2.7 + box_w, 1.72 + 0.48), (5.05, 2.48 + mid)),
        ((5.05 + box_w, 1.42 + mid), (7.45, 1.42 + mid)),
        ((5.05 + box_w, 2.48 + mid), (7.45, 2.48 + mid)),
        ((7.45 + box_w, 2.48 + mid), (10.15, 2.48 + mid)),
        ((0.4 + box_w, 4.15 + mid), (2.7, 4.15 + mid)),
        ((6.15 + box_w, 5.35 + mid), (8.85, 5.35 + mid)),
    ]
    for (x1, y1), (x2, y2) in links:
        arrow(slide5, x1, y1, x2, y2)
    for left, top, label, fill in nodes:
        rect(slide5, left, top, box_w, box_h, fill)
        add_text(slide5, left, top + 0.16, box_w, 0.4, [label], 13, WHITE, True, PP_ALIGN.CENTER)
    add_text(
        slide5, 0.5, 6.35, 12.3, 0.7,
        ["The shop is the product. The balancer is a separate lesson: one entry point, four copies, next healthy target. They do not share a database."],
        15, INK,
    )

    deck.save(PPTX)


def pdf_color(value):
    return tuple(channel / 255 for channel in value)


def build_pdf():
    page_w, page_h = W * 72, H * 72
    pdf = canvas.Canvas(str(PDF), pagesize=(page_w, page_h))

    def ty(top, height=0):
        return page_h - (top + height) * 72

    def fill_rect(left, top, width, height, color, radius=10):
        pdf.setFillColorRGB(*pdf_color(color))
        pdf.roundRect(left * 72, ty(top, height), width * 72, height * 72, radius, fill=1, stroke=0)

    def text(left, top, value, size, color, font="Helvetica"):
        pdf.setFillColorRGB(*pdf_color(color))
        pdf.setFont(font, size)
        pdf.drawString(left * 72, ty(top) - size, value)

    def wrap(left, top, width, lines, size, color, leading=18, font="Helvetica"):
        pdf.setFillColorRGB(*pdf_color(color))
        pdf.setFont(font, size)
        y = ty(top) - size
        for line in lines:
            pdf.drawString(left * 72, y, line)
            y -= leading

    def frame(number, title):
        fill_rect(0, 0, W, H, SAND, 0)
        fill_rect(0, 0, W, 0.16, DEEP, 0)
        fill_rect(0, 7.22, W, 0.28, DEEP, 0)
        text(0.45, 0.32, "TIKI SURF SHOP", 12, CORAL, "Helvetica-Bold")
        text(0.45, 0.62, title, 26, DEEP, "Helvetica-Bold")
        pdf.setFillColorRGB(*pdf_color(WHITE))
        pdf.setFont("Helvetica", 11)
        pdf.drawRightString((W - 0.4) * 72, ty(7.28) - 8, f"{number}  /  5")
        text(0.45, 7.28, "Final project  ·  Sumir Saini", 11, WHITE)

    def card(left, top, width, height, heading, lines):
        fill_rect(left, top, width, height, CARD, 12)
        text(left + 0.22, top + 0.18, heading, 15, TEAL, "Helvetica-Bold")
        wrap(left + 0.22, top + 0.62, width - 0.4, lines, 12, INK, 16)

    frame(1, "Fast, reliable, and secure")
    card(0.4, 1.45, 4.05, 5.4, "Problem", [
        "•  A cart can take the sale and",
        "   then forget it.",
        "",
        "•  One process is a single point",
        "   of failure.",
        "",
        "•  No warning when someone keeps",
        "   trying the wrong password.",
    ])
    card(4.65, 1.45, 4.05, 5.4, "Ideal customer", [
        "•  An independent surf shop",
        "   owner and one employee.",
        "",
        "•  Boards and accessories for",
        "   local surfers.",
        "",
        "•  Fast: pages answer quickly.",
        "",
        "•  Reliable: the sale stays if",
        "   one process stops.",
        "",
        "•  Secure: passwords are hashed.",
        "   Only staff see every order.",
        "",
        "•  A one-time buyer can purchase",
        "   without logging in.",
        "",
        "•  A repeat customer returns with",
        "   the same email and past orders.",
    ])
    card(8.9, 1.45, 4.0, 5.4, "Value", [
        "•  Fast: small pages load quickly.",
        "",
        "•  Reliable: the order stays, and",
        "   another copy can take traffic.",
        "",
        "•  Secure: passwords are hashed.",
        "   Only staff see every order.",
    ])
    pdf.showPage()

    frame(2, "Methods and features")
    card(0.4, 1.45, 6.2, 5.4, "How it is built", [
        "•  The app factory builds Flask.",
        "   Blueprints group the routes.",
        "",
        "•  Hashes, HTTP-only cookies, and",
        "   security headers on each response.",
        "",
        "•  SQLite locally. DATABASE_URL points",
        "   the same models at Postgres.",
        "",
        "•  Actions runs the tests and builds",
        "   the image. It does not publish it.",
        "",
        "•  The image starts with python run.py,",
        "   the command a host would run.",
        "",
        "•  Spaces stores a private receipt when",
        "   the keys are set. Otherwise, disk.",
    ])
    card(6.85, 1.45, 6.05, 5.4, "What a shopper and the staff get", [
        "•  Catalog, filters, and a cart capped at 20.",
        "",
        "•  A guest can check out. The order",
        "   follows that email.",
        "",
        "•  Checkout saves, then redirects, so a",
        "   refresh does not order twice.",
        "",
        "•  Staff set the status. The receipt",
        "   download is limited to that order.",
        "",
        "•  /health is public. The monitor is",
        "   staff-only.",
        "",
        "•  A load balancer sends each visit to",
        "   the next of four page copies.",
    ])
    pdf.showPage()

    frame(3, "Review, challenges, and fixes")
    card(0.4, 1.45, 4.2, 5.4, "What holds up in review", [
        "A failed sign-in is counted.",
        "The password is not stored.",
        "",
        "Status changes and the monitor",
        "require the ADMIN_EMAIL account.",
        "",
        "A failed Spaces upload still saves",
        "the order and writes the receipt",
        "locally.",
    ])
    fill_rect(4.8, 1.45, 8.1, 5.4, CARD, 12)
    text(5.05, 1.65, "Challenge  and  what I changed", 15, TEAL, "Helvetica-Bold")
    pairs = [
        ("Checkout forgot the sale", "Save the order, then redirect"),
        ("Two product lists", "Storefront works on an empty database"),
        ("Guests can check out", "The order follows the typed email"),
        ("Port 5000 is shared", "Stop the demo before the shop"),
        ("Counts reset on exit", "Memory only, so paths stay local"),
        ("Balancer is hand-started", "Round-robin, not new machines"),
    ]
    top = 2.2
    for challenge, fix in pairs:
        text(5.05, top, challenge, 12, INK, "Helvetica-Bold")
        text(8.7, top, fix, 12, MUTED)
        top += 0.7
    pdf.showPage()

    frame(4, "Cloud integration and the test run")
    card(0.4, 1.45, 6.2, 5.4, "What connects to the cloud", [
        "•  Spaces keeps a private receipt.",
        "   Blank keys stay on the server.",
        "",
        "•  DATABASE_URL points the same models",
        "   at Postgres. Tests stay on SQLite.",
        "",
        "•  Actions builds the Docker image on",
        "   each push and does not publish it.",
        "",
        "•  /health reports status, uptime, and",
        "   the request total. Paths stay off it.",
        "",
        "•  28 tests passed. No public URL, and",
        "   checkout does not charge a card.",
    ])
    if SHOT.exists():
        pdf.drawImage(
            ImageReader(str(SHOT)),
            6.85 * 72, ty(1.55, 5.15),
            width=6.0 * 72, height=5.15 * 72,
            preserveAspectRatio=True, anchor="c", mask="auto",
        )
    pdf.showPage()

    frame(5, "How a request moves")
    import math

    def pdf_arrow(x1, y1, x2, y2):
        pdf.setStrokeColorRGB(*pdf_color(INK))
        pdf.setFillColorRGB(*pdf_color(INK))
        pdf.setLineWidth(1.6)
        start_x, start_y = x1 * 72, ty(y1)
        end_x, end_y = x2 * 72, ty(y2)
        angle = math.atan2(end_y - start_y, end_x - start_x)
        head = 9
        line_x = end_x - head * math.cos(angle)
        line_y = end_y - head * math.sin(angle)
        pdf.line(start_x, start_y, line_x, line_y)
        wing = 4.5
        path = pdf.beginPath()
        path.moveTo(end_x, end_y)
        path.lineTo(
            end_x - head * math.cos(angle) + wing * math.sin(angle),
            end_y - head * math.sin(angle) - wing * math.cos(angle),
        )
        path.lineTo(
            end_x - head * math.cos(angle) - wing * math.sin(angle),
            end_y - head * math.sin(angle) + wing * math.cos(angle),
        )
        path.close()
        pdf.drawPath(path, fill=1, stroke=0)

    box_w, box_h = 1.9, 0.68
    nodes = [
        (0.4, 1.72, "Shopper", DEEP),
        (2.75, 1.72, "Flask shop", TEAL),
        (5.15, 1.42, "Session cart", CORAL),
        (5.15, 2.5, "Saved order", CORAL),
        (7.55, 1.42, "Database", DEEP),
        (7.55, 2.5, "Receipt file", DEEP),
        (10.15, 2.5, "Spaces or disk", TEAL),
        (0.4, 4.15, "Staff", DEEP),
        (2.75, 4.15, "Monitor", TEAL),
        (6.15, 5.35, "Balancer :8000", CORAL),
        (8.9, 5.35, "app1 to app4", DEEP),
    ]
    mid = box_h / 2
    links = [
        ((0.4 + box_w, 1.72 + mid), (2.75, 1.72 + mid)),
        ((2.75 + box_w, 1.72 + 0.2), (5.15, 1.42 + mid)),
        ((2.75 + box_w, 1.72 + 0.48), (5.15, 2.5 + mid)),
        ((5.15 + box_w, 1.42 + mid), (7.55, 1.42 + mid)),
        ((5.15 + box_w, 2.5 + mid), (7.55, 2.5 + mid)),
        ((7.55 + box_w, 2.5 + mid), (10.15, 2.5 + mid)),
        ((0.4 + box_w, 4.15 + mid), (2.75, 4.15 + mid)),
        ((6.15 + box_w, 5.35 + mid), (8.9, 5.35 + mid)),
    ]
    for (x1, y1), (x2, y2) in links:
        pdf_arrow(x1, y1, x2, y2)
    for left, top, label, fill in nodes:
        fill_rect(left, top, box_w, box_h, fill, 8)
        pdf.setFillColorRGB(*pdf_color(WHITE))
        pdf.setFont("Helvetica-Bold", 11)
        pdf.drawCentredString((left + box_w / 2) * 72, ty(top + 0.26) - 4, label)
    wrap(0.5, 6.45, 12, [
        "The shop is the product. The balancer is a separate lesson: one entry point,",
        "four copies, next healthy target. They do not share a database.",
    ], 13, INK, 18)
    pdf.save()


if __name__ == "__main__":
    build_pptx()
    build_pdf()
    print(PPTX)
    print(PDF)
