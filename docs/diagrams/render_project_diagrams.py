"""Render the checked-in UML diagram previews from the current project model.

Run with a Python environment that has Pillow installed:
  python render_project_diagrams.py

The adjacent .puml files are the editable textual UML source. This renderer
keeps the PNG previews legible in reports and repository browsers.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent
FONT = "/System/Library/Fonts/Supplemental/Arial.ttf"
BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
INK = "#19251f"
GREEN = "#287958"
MUTED = "#65736a"
PALE = "#edf5ef"
LINE = "#6d9180"
WHITE = "#ffffff"


def font(size, bold=False):
    return ImageFont.truetype(BOLD if bold else FONT, size)


def centered(draw, xy, text, f, fill=INK):
    x1, y1, x2, y2 = xy
    box = draw.textbbox((0, 0), text, font=f)
    draw.text((x1 + (x2 - x1 - box[2] + box[0]) / 2,
               y1 + (y2 - y1 - box[3] + box[1]) / 2), text, font=f, fill=fill)


def wrap(draw, text, f, max_width):
    words = text.split()
    lines, line = [], ""
    for word in words:
        candidate = f"{line} {word}".strip()
        if draw.textbbox((0, 0), candidate, font=f)[2] <= max_width or not line:
            line = candidate
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def title(draw, text, width):
    draw.text((55, 32), text, font=font(42, True), fill=GREEN)
    draw.line((55, 100, width - 55, 100), fill="#d9e7dd", width=2)


def class_card(draw, x, y, w, h, name, fields, operations=(), notes=()):
    draw.rounded_rectangle((x, y, x + w, y + h), radius=18, fill=WHITE, outline=GREEN, width=3)
    draw.rounded_rectangle((x, y, x + w, y + 68), radius=18, fill=PALE, outline=GREEN, width=3)
    draw.rectangle((x + 1, y + 48, x + w - 1, y + 68), fill=PALE)
    centered(draw, (x + 8, y + 4, x + w - 8, y + 62), name, font(30, True), GREEN)
    draw.line((x, y + 68, x + w, y + 68), fill=GREEN, width=2)
    yy = y + 82
    f = font(21)
    for item in fields:
        draw.text((x + 22, yy), item, font=f, fill=INK)
        yy += 34
    if operations:
        yy += 3
        draw.line((x, yy, x + w, yy), fill="#c5d9cb", width=2)
        yy += 10
        for item in operations:
            draw.text((x + 22, yy), item, font=f, fill=GREEN)
            yy += 33
    if notes:
        yy += 5
        draw.line((x, yy, x + w, yy), fill="#c5d9cb", width=2)
        yy += 10
        nf = font(17)
        for note in notes:
            for row in wrap(draw, note, nf, w - 44):
                draw.text((x + 22, yy), row, font=nf, fill=MUTED)
                yy += 24


def arrow(draw, start, end, label, label_pos=None, dashed=False, color=GREEN, width=3, head=True):
    x1, y1 = start
    x2, y2 = end
    if dashed:
        import math
        distance = math.hypot(x2 - x1, y2 - y1)
        ux, uy = (x2 - x1) / distance, (y2 - y1) / distance
        offset = 0
        while offset < distance - 12:
            end_offset = min(offset + 9, distance - 12)
            draw.line((x1 + ux * offset, y1 + uy * offset,
                       x1 + ux * end_offset, y1 + uy * end_offset), fill=color, width=width)
            offset += 15
    else:
        draw.line((x1, y1, x2, y2), fill=color, width=width)
    if head:
        import math
        angle = math.atan2(y2 - y1, x2 - x1)
        length = 15
        points = [(x2, y2),
                  (x2 - length * math.cos(angle - .45), y2 - length * math.sin(angle - .45)),
                  (x2 - length * math.cos(angle + .45), y2 - length * math.sin(angle + .45))]
        draw.polygon(points, fill=color)
    if label:
        if label_pos is None:
            label_pos = ((x1 + x2) // 2, (y1 + y2) // 2 - 27)
        draw.text(label_pos, label, font=font(17), fill=INK)


def class_diagram():
    width, height = 2500, 1570
    im = Image.new("RGB", (width, height), WHITE)
    d = ImageDraw.Draw(im)
    title(d, "Smart Refrigerator Manager — persistent domain classes", width)
    # Relationship lines are drawn behind the class boxes.
    # Plain associations (no navigability arrows); multiplicities are at both ends.
    arrow(d, (990, 750), (400, 890), "User: 0..*", (600, 735), color=LINE, head=False)
    d.text((365, 860), "Food: 0..1", font=font(17), fill=INK)
    arrow(d, (1200, 750), (1190, 890), "User: 0..*", (1215, 760), color=LINE, head=False)
    d.text((1220, 862), "WasteEvent: 1", font=font(17), fill=INK)
    arrow(d, (1435, 750), (1960, 890), "User: 0..*", (1600, 760), color=LINE, head=False)
    d.text((1930, 862), "ShoppingItem: 1", font=font(17), fill=INK)
    arrow(d, (1570, 330), (1790, 330), "owner role", (1610, 295), color=LINE, head=False)
    arrow(d, (1570, 465), (1790, 465), "member role", (1600, 480), color=LINE, head=False)
    d.text((1578, 302), "0..*", font=font(16), fill=INK)
    d.text((1760, 302), "1", font=font(16), fill=INK)
    d.text((1578, 475), "0..*", font=font(16), fill=INK)
    d.text((1760, 475), "1", font=font(16), fill=INK)

    class_card(d, 840, 130, 730, 610, "User", [
        "- id: Integer {PK}", "- username: String", "- email: String", "- displayName: String",
        '- preferredLanguage: String = "ja"', "- expiryReminderDays: Integer = 3",
        "- dietaryPreference: String", "- allergies: String", "- servings: Integer = 2",
        "- maxCookingMinutes: Integer = 60", "- resetCodeHash: String",
        "- resetCodeExpiresAt: LocalDateTime", "- password: String {BCrypt encoded}",
        "- enabled: boolean"])
    class_card(d, 1790, 185, 650, 380, "HouseholdShare", [
        "- id: Long {PK}", "- owner: User {FK, not null}", "- member: User {FK, not null}"],
        notes=["Unique constraint: (owner_id, member_id)",
               "Each share links two User roles; either User can occur in many shares."])
    class_card(d, 55, 890, 700, 510, "Food", [
        "- id: Long {PK}", "- name: String {required, max 50}", "- expiryDate: LocalDate {required}", "- category: String",
        "- quantity: BigDecimal(10,3)", '- unit: String = "piece"',
        '- storageType: String = "fresh"', "- needsRestock: Boolean = false", "- user: User {FK, optional}"],
        operations=["+ getStatus(): String", "+ getStatusMessage(): String"])
    class_card(d, 840, 890, 700, 370, "WasteEvent", [
        "- id: Long {PK}", "- foodName: String", "- category: String", "- quantity: BigDecimal(10,3)",
        "- unit: String", "- reason: String", "- recordedAt: LocalDateTime", "- user: User {FK, not null}"])
    class_card(d, 1625, 890, 700, 340, "ShoppingItem", [
        "- id: Long {PK}", "- name: String {NOT NULL, max 80}", "- quantity: BigDecimal(10,3) = 1", '- unit: String = "piece"',
        "- purchased: boolean", "- user: User {FK, not null}"])
    d.text((55, 1450), "Multiplicity reflects the JPA mapping: Food.user is optional; WasteEvent, ShoppingItem, and both HouseholdShare user references are mandatory.", font=font(19), fill=MUTED)
    im.save(OUT / "class-diagram.png")


def actor(draw, x, y, label):
    draw.ellipse((x - 22, y, x + 22, y + 44), outline=INK, width=4)
    draw.line((x, y + 44, x, y + 112), fill=INK, width=4)
    draw.line((x - 38, y + 65, x + 38, y + 65), fill=INK, width=4)
    draw.line((x, y + 112, x - 34, y + 160), fill=INK, width=4)
    draw.line((x, y + 112, x + 34, y + 160), fill=INK, width=4)
    box = draw.textbbox((0, 0), label, font=font(18, True))
    draw.text((x - (box[2] - box[0]) / 2, y + 166), label, font=font(18, True), fill=INK)


def use_case_diagram():
    width, height = 2700, 1830
    im = Image.new("RGB", (width, height), WHITE)
    d = ImageDraw.Draw(im)
    title(d, "Smart Refrigerator Manager — implemented use cases", width)
    boundary = (430, 145, 2040, 1645)
    d.rounded_rectangle(boundary, radius=25, fill="#fbfdfb", outline=GREEN, width=4)
    d.text((470, 162), "Smart Refrigerator Manager (web application)", font=font(26, True), fill=GREEN)
    rows = [
        ("Create account", "guest"),
        ("Sign in", "guest"),
        ("Request password reset and enter reset code", "guest"),
        ("Manage profile, language and preferences", "user"),
        ("Manage accessible inventory", "user"),
        ("Consume a measured quantity", "user"),
        ("Search, filter and sort inventory", "user"),
        ("View expiry reminders", "user"),
        ("Record food waste", "user"),
        ("View waste history and insights", "user"),
        ("Get menu suggestions", "user"),
        ("Manage shopping list", "user"),
        ("Share or revoke access for registered account", "owner"),
        ("Sign out", "user"),
    ]
    oval_x1, oval_x2 = 760, 1740
    first_y, step, oval_h = 220, 91, 72
    guest_x, user_x, owner_x = 145, 285, 2270
    guest_y, user_y, owner_y = first_y + 15, first_y + step * 7 + 15, first_y + step * 12 + 15
    actor(d, guest_x, guest_y, "Guest")
    actor(d, user_x, user_y, "Authenticated user")
    actor(d, owner_x, owner_y, "Household owner")
    # Association lines, first laid down so they stay behind the use-case ellipses.
    for i, (_, kind) in enumerate(rows):
        y = first_y + i * step + oval_h // 2
        if kind == "guest":
            start = (guest_x + 38, guest_y + 65)
            d.line((*start, oval_x1, y), fill=LINE, width=2)
        elif kind == "user":
            start = (user_x + 38, user_y + 65)
            d.line((*start, oval_x1, y), fill=LINE, width=2)
        else:
            start = (owner_x - 38, owner_y + 65)
            d.line((*start, oval_x2, y), fill=LINE, width=2)
        d.ellipse((oval_x1, first_y + i * step, oval_x2, first_y + i * step + oval_h), fill=PALE, outline=GREEN, width=3)
        centered(d, (oval_x1 + 8, first_y + i * step, oval_x2 - 8, first_y + i * step + oval_h), rows[i][0], font(22), INK)
    # Optional integrations are secondary actors connected only to relevant functions.
    actor(d, 2270, 270, "SMTP email service")
    d.line((2232, 335, oval_x2, first_y + 2 * step + oval_h // 2), fill=LINE, width=2)
    actor(d, 2270, 1010, "Optional AI provider")
    d.line((2232, 1075, oval_x2, first_y + 10 * step + oval_h // 2), fill=LINE, width=2)
    d.text((470, 1510), "Household owner is an authenticated user; only an owner can list or revoke their direct shares.", font=font(17), fill=MUTED)
    d.text((470, 1540), "Reset codes use SMTP when configured; development may use the logging fallback.", font=font(17), fill=MUTED)
    d.text((470, 1570), "Menu uses local matching with optional AI; profile language is en/ja; waste totals do not normalize units.", font=font(17), fill=MUTED)
    im.save(OUT / "use-case-diagram.png")


def sequence_diagram():
    width, height = 2800, 1840
    im = Image.new("RGB", (width, height), WHITE)
    d = ImageDraw.Draw(im)
    title(d, "Sequence — consume part or all of a food item", width)
    names = ["Browser", "Security\nfilter chain", "FoodController", "FoodService", "HouseholdService", "FoodRepository", "HouseholdShare\nRepository"]
    centers = [190, 540, 910, 1280, 1650, 2020, 2420]
    top = 150
    for name, x in zip(names, centers):
        rows = name.split("\n")
        h = 82 if len(rows) > 1 else 62
        d.rounded_rectangle((x - 145, top, x + 145, top + h), radius=12, fill=PALE, outline=GREEN, width=3)
        for j, row in enumerate(rows):
            centered(d, (x - 138, top + j * 30, x + 138, top + (j + 1) * 30), row, font(19, True))
        d.line((x, top + h, x, height - 85), fill="#aabeb0", width=2)

    def msg(y, a, b, text, response=False):
        if a == b:
            x = centers[a]
            d.line((x, y, x + 55, y, x + 55, y + 28, x, y + 28), fill=GREEN, width=2)
            d.polygon([(x, y + 28), (x + 12, y + 20), (x + 12, y + 36)], fill=GREEN)
            d.text((x + 68, y - 27), text, font=font(16), fill=INK)
            return
        start = (centers[a], y)
        end = (centers[b], y)
        arrow(d, start, end, text, (min(start[0], end[0]) + 15, y - 29), dashed=response, color=GREEN if not response else MUTED, width=2)

    msg(285, 0, 1, "POST /api/foods/{id}/consume {quantity}")
    msg(360, 1, 2, "authenticated request + principal")
    msg(435, 2, 3, "consumeFood(id, amount, currentUser)")
    msg(510, 3, 5, "findById(id)")
    msg(575, 5, 3, "Food")
    msg(650, 3, 4, "canAccess(food.user, currentUser)")
    msg(725, 4, 6, "findByOwnerOrMember(currentUser, currentUser)")
    msg(790, 6, 4, "matching shares", True)
    msg(855, 4, 3, "true: access allowed", True)
    msg(930, 3, 3, "validate amount > 0, <= stock, scale <= 3, precision <= 10")
    msg(1005, 3, 3, "remaining = stock - amount")
    d.rectangle((1090, 1060, 2670, 1235), outline=GREEN, width=2)
    d.rectangle((1090, 1060, 1550, 1105), fill=PALE, outline=GREEN, width=2)
    d.text((1105, 1070), "alt [remaining quantity]", font=font(18, True), fill=GREEN)
    d.line((1090, 1145, 2670, 1145), fill=GREEN, width=2)
    d.text((1110, 1115), "[zero] FoodService → FoodRepository: delete(food)", font=font(17), fill=INK)
    d.text((1110, 1160), "[positive] FoodService → FoodRepository: save(food with remainder)", font=font(17), fill=INK)
    msg(1280, 3, 2, "return", response=True)
    msg(1355, 2, 0, "HTTP 200 empty body", response=True)
    msg(1400, 0, 0, "reload inventory + success toast")
    # Alternative outcomes are separated from the successful sequence to avoid implying they all execute.
    d.rounded_rectangle((80, 1450, 2700, 1760), radius=14, fill="#fff8e9", outline="#bd8a28", width=2)
    d.text((105, 1470), "Alternative outcomes and implementation caveats", font=font(20, True), fill="#8c641b")
    rows = [
        "Unauthenticated: SecurityConfig form login can redirect to /login. fetch() follows redirects; the UI may mistake a login-page 200 for success.",
        "Food ID not found: FoodService throws RuntimeException; FoodController has no specific status mapping for this exception.",
        "Access denied: SecurityException is mapped to HTTP 403. Invalid amount: IllegalArgumentException is mapped to HTTP 400.",
        "On non-2xx responses the client shows a generic error toast. The redirect edge case above is a known implementation defect."
    ]
    yy = 1510
    for row in rows:
        for wrapped in wrap(d, "• " + row, font(16), 2540):
            d.text((105, yy), wrapped, font=font(16), fill=INK)
            yy += 24
        yy += 3
    im.save(OUT / "partial-consumption-sequence.png")


if __name__ == "__main__":
    class_diagram()
    use_case_diagram()
    sequence_diagram()
    print(f"Rendered UML previews to {OUT}")
