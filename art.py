import random

import pygame

ROOM_SIZE = (1280, 620)

# Palette (noir: near-black, aged paper, brass/gold accents).
INK = (14, 14, 18)
PANEL = (24, 24, 30)
PAPER = (226, 214, 186)
GOLD = (212, 175, 55)
BLOOD = (150, 30, 30)
MUTED = (140, 140, 150)
WHITE = (235, 235, 235)

WITNESS_COLOURS = {
    "victoria": (201, 160, 220),
    "daniel": (127, 179, 160),
    "thomas": (232, 192, 112),
    "eleanor": (217, 140, 140),
}

# evidence id -> (room, clickable rect in room space, short hover label)
HOTSPOTS = {
    "E01": ("Study", (470, 470, 70, 60), "Something heavy on the floor"),
    "E02": ("Study", (610, 318, 56, 52), "The frame on the desk"),
    "E03": ("Study", (528, 352, 70, 26), "Marks in the dust"),
    "E10": ("Study", (690, 382, 90, 40), "The edge of the desk"),
    "E04": ("Study", (1010, 480, 90, 50), "Paper by the fireplace"),
    "E05": ("Photography room", (430, 360, 160, 60), "Negatives on the light table"),
    "E07": ("Photography room", (820, 250, 90, 170), "Thomas's camera"),
    "E11": ("Photography room", (180, 470, 150, 80), "A worn travel bag"),
    "E06": ("Library", (300, 420, 110, 50), "Notes on the side table"),
    "E09": ("Library", (860, 380, 140, 50), "A leather folder"),
    "E08": ("Archive room", (520, 300, 160, 70), "A ledger on the stand"),
    "E12": ("Archive room", (930, 430, 150, 90), "A box of old files"),
}


def vgradient(surf, rect, top, bottom):
    """Fill rect with a vertical colour gradient."""
    x, y, w, h = rect
    for i in range(h):
        k = i / max(1, h - 1)
        colour = [round(top[c] + (bottom[c] - top[c]) * k) for c in range(3)]
        pygame.draw.line(surf, colour, (x, y + i), (x + w - 1, y + i))


def shade(colour, amount):
    """Lighten (amount > 0) or darken (amount < 0) a colour."""
    return tuple(max(0, min(255, c + amount)) for c in colour)


def rain_window(surf, rect, seed):
    """A tall window at night with a storm outside."""
    x, y, w, h = rect
    pygame.draw.rect(surf, (40, 30, 22), (x - 10, y - 10, w + 20, h + 20))
    vgradient(surf, rect, (18, 24, 40), (34, 44, 64))
    rng = random.Random(seed)
    for _ in range(w * h // 260):
        rx, ry = x + rng.randrange(w), y + rng.randrange(h)
        pygame.draw.line(surf, (90, 110, 140), (rx, ry), (rx - 3, ry + 12))
    pygame.draw.line(surf, (40, 30, 22), (x + w // 2, y), (x + w // 2, y + h), 6)
    pygame.draw.line(surf, (40, 30, 22), (x, y + h // 2), (x + w, y + h // 2), 6)


def floorboards(surf, top, colour):
    w, h = ROOM_SIZE
    vgradient(surf, (0, top, w, h - top), colour, shade(colour, -30))
    for i in range(top + 18, h, 22):
        pygame.draw.line(surf, shade(colour, -40), (0, i), (w, i))


def bookshelf(surf, rect, seed):
    x, y, w, h = rect
    pygame.draw.rect(surf, (58, 36, 22), rect)
    rng = random.Random(seed)
    book_colours = [(110, 30, 30), (30, 60, 40), (40, 40, 80), (120, 90, 40), (70, 50, 70)]
    for shelf_y in range(y + 12, y + h - 20, 64):
        pygame.draw.rect(surf, (40, 24, 14), (x, shelf_y + 50, w, 8))
        bx = x + 8
        while bx < x + w - 20:
            bw, bh = rng.randint(10, 20), rng.randint(34, 48)
            pygame.draw.rect(surf, rng.choice(book_colours), (bx, shelf_y + 50 - bh, bw, bh))
            bx += bw + 2


def lamp_glow(surf, centre, radius, colour):
    glow = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    for r in range(radius, 0, -4):
        alpha = int(70 * (1 - r / radius))
        pygame.draw.circle(glow, (*colour, alpha), (radius, radius), r)
    surf.blit(glow, (centre[0] - radius, centre[1] - radius))


def draw_study(s):
    vgradient(s, (0, 0, 1280, 420), (30, 46, 38), (20, 32, 26))
    for x in range(0, 1280, 40):                      # wallpaper stripes
        pygame.draw.line(s, (36, 54, 44), (x, 0), (x, 420), 2)
    floorboards(s, 420, (78, 52, 34))
    rain_window(s, (560, 60, 180, 220), seed=1)
    bookshelf(s, (60, 60, 280, 380), seed=2)
    # fireplace
    pygame.draw.rect(s, (70, 64, 60), (960, 230, 220, 200))
    pygame.draw.rect(s, (20, 14, 12), (1000, 300, 140, 130))
    pygame.draw.rect(s, (90, 84, 80), (940, 220, 260, 20))
    for fx in range(1020, 1120, 18):
        pygame.draw.polygon(s, (200, 90, 30), [(fx, 430), (fx + 9, 380), (fx + 18, 430)])
    lamp_glow(s, (1070, 400), 120, (255, 140, 60))
    # desk
    pygame.draw.rect(s, (60, 38, 22), (480, 370, 320, 20))
    pygame.draw.rect(s, (48, 30, 18), (500, 390, 40, 120))
    pygame.draw.rect(s, (48, 30, 18), (740, 390, 40, 120))
    pygame.draw.rect(s, (54, 34, 20), (540, 390, 200, 50))
    # desk lamp
    pygame.draw.line(s, GOLD, (780, 370), (770, 300), 4)
    pygame.draw.polygon(s, (30, 80, 50), [(740, 300), (800, 300), (785, 275), (755, 275)])
    lamp_glow(s, (770, 330), 110, (255, 220, 140))
    # frame (empty), dust outline
    pygame.draw.rect(s, GOLD, (618, 322, 40, 48), 4)
    pygame.draw.rect(s, (30, 26, 22), (622, 326, 32, 40))
    pygame.draw.rect(s, (120, 100, 70), (540, 360, 48, 10), 1)
    # fallen bookend on the floor + blood
    pygame.draw.polygon(s, (150, 110, 50), [(480, 520), (530, 520), (520, 490), (490, 485)])
    pygame.draw.circle(s, BLOOD, (505, 527), 7)
    # envelope half under the grate
    pygame.draw.polygon(s, (200, 190, 160), [(1020, 510), (1090, 500), (1095, 525), (1025, 530)])
    pygame.draw.line(s, (120, 110, 90), (1050, 506), (1060, 527), 2)
    # chalk-free body outline hint: an overturned chair
    pygame.draw.line(s, (40, 26, 16), (380, 540), (450, 500), 8)
    pygame.draw.line(s, (40, 26, 16), (380, 500), (440, 560), 6)


def draw_photography(s):
    vgradient(s, (0, 0, 1280, 440), (60, 10, 12), (30, 6, 8))
    floorboards(s, 440, (40, 20, 20))
    lamp_glow(s, (640, 40), 260, (255, 40, 40))
    pygame.draw.circle(s, (255, 70, 60), (640, 40), 16)
    # drying lines with prints
    rng = random.Random(4)
    for line_y in (120, 190):
        pygame.draw.line(s, (90, 60, 60), (80, line_y), (1200, line_y), 2)
        for px in range(120, 1180, 110):
            if rng.random() < 0.8:
                pygame.draw.rect(s, (180, 170, 160), (px, line_y + 4, 60, 44))
                pygame.draw.rect(s, (60, 50, 50), (px + 6, line_y + 10, 48, 32))
                pygame.draw.circle(s, (120, 110, 100), (px + 30, line_y + 22), 8)
    # light table
    pygame.draw.rect(s, (50, 30, 30), (400, 400, 220, 120))
    pygame.draw.rect(s, (240, 235, 210), (420, 370, 180, 40))
    for nx in range(428, 590, 26):
        pygame.draw.rect(s, (60, 40, 30), (nx, 376, 20, 28))
        pygame.draw.rect(s, (200, 170, 130), (nx + 3, 380, 14, 20))
    # tripod + camera
    for dx in (-40, 0, 40):
        pygame.draw.line(s, (30, 30, 30), (865, 330), (865 + dx, 430), 5)
    pygame.draw.rect(s, (25, 25, 28), (830, 280, 70, 50))
    pygame.draw.circle(s, (70, 70, 80), (865, 305), 18)
    pygame.draw.circle(s, (20, 20, 24), (865, 305), 10)
    # travel bag with a letter sticking out
    pygame.draw.rect(s, (80, 54, 36), (190, 490, 130, 60), border_radius=10)
    pygame.draw.arc(s, (60, 40, 26), (220, 462, 70, 50), 0, 3.14, 5)
    pygame.draw.polygon(s, (220, 210, 180), [(250, 492), (290, 480), (296, 494), (256, 504)])


def draw_library(s):
    vgradient(s, (0, 0, 1280, 430), (44, 30, 24), (28, 18, 14))
    floorboards(s, 430, (90, 30, 30))   # red carpet
    for i, x in enumerate((20, 420, 820)):
        bookshelf(s, (x, 30, 300, 380), seed=10 + i)
    rain_window(s, (330, 70, 80, 200), seed=7)
    rain_window(s, (730, 70, 80, 200), seed=8)
    # armchair
    pygame.draw.rect(s, (90, 30, 34), (120, 400, 150, 130), border_radius=18)
    pygame.draw.rect(s, (110, 40, 44), (140, 440, 110, 60), border_radius=10)
    # side table with notes
    pygame.draw.rect(s, (60, 38, 22), (300, 460, 110, 14))
    pygame.draw.rect(s, (48, 30, 18), (345, 474, 20, 70))
    pygame.draw.rect(s, (230, 220, 190), (320, 440, 60, 22))
    for ly in (446, 452, 458):
        pygame.draw.line(s, (90, 80, 80), (326, ly), (372, ly))
    # reading desk with folder
    pygame.draw.rect(s, (60, 38, 22), (820, 420, 220, 18))
    pygame.draw.rect(s, (48, 30, 18), (840, 438, 20, 100))
    pygame.draw.rect(s, (48, 30, 18), (1000, 438, 20, 100))
    pygame.draw.rect(s, (90, 50, 30), (880, 396, 110, 26))
    pygame.draw.line(s, GOLD, (935, 396), (935, 422), 2)
    lamp_glow(s, (930, 380), 140, (255, 210, 130))


def draw_archive(s):
    vgradient(s, (0, 0, 1280, 440), (34, 40, 50), (22, 26, 34))
    floorboards(s, 440, (60, 62, 66))
    for x in range(40, 460, 110):                    # filing cabinets
        pygame.draw.rect(s, (70, 76, 84), (x, 180, 100, 280))
        for dy in range(195, 450, 66):
            pygame.draw.rect(s, (90, 96, 104), (x + 8, dy, 84, 56))
            pygame.draw.rect(s, (160, 160, 150), (x + 38, dy + 24, 24, 6))
    # ledger on a stand under a bare bulb
    pygame.draw.line(s, (60, 60, 60), (600, 0), (600, 90), 2)
    pygame.draw.circle(s, (250, 240, 200), (600, 100), 12)
    lamp_glow(s, (600, 120), 200, (250, 240, 200))
    pygame.draw.polygon(s, (50, 40, 30), [(560, 370), (640, 370), (620, 470), (580, 470)])
    pygame.draw.polygon(s, (120, 40, 40), [(520, 330), (680, 330), (660, 370), (540, 370)])
    pygame.draw.polygon(s, (220, 210, 180), [(530, 320), (600, 316), (600, 352), (540, 356)])
    pygame.draw.polygon(s, (230, 220, 190), [(600, 316), (670, 320), (660, 356), (600, 352)])
    # stacked boxes, one open with a police file
    for bx, by in ((900, 360), (1040, 360), (970, 280), (1100, 440)):
        pygame.draw.rect(s, (130, 100, 64), (bx, by, 130, 80))
        pygame.draw.rect(s, (100, 76, 48), (bx, by, 130, 80), 3)
    pygame.draw.rect(s, (130, 100, 64), (930, 440, 150, 80))
    pygame.draw.rect(s, (70, 90, 120), (950, 426, 100, 30))
    pygame.draw.rect(s, (200, 60, 50), (965, 434, 50, 8))


ROOM_PAINTERS = {
    "Study": draw_study,
    "Photography room": draw_photography,
    "Library": draw_library,
    "Archive room": draw_archive,
}


def room_surface(location):
    """Return a freshly painted Surface for a room."""
    if location not in ROOM_PAINTERS:
        raise ValueError(f"No picture for room {location!r}")
    surf = pygame.Surface(ROOM_SIZE)
    ROOM_PAINTERS[location](surf)
    return surf


# ---------------------------------------------------------------------------
# Portraits
# ---------------------------------------------------------------------------

PORTRAITS = {
    # skin, hair, clothing, extras
    "victoria": {"skin": (232, 196, 170), "hair": (40, 26, 20), "coat": (60, 30, 70), "style": "updo"},
    "daniel": {"skin": (220, 184, 150), "hair": (60, 50, 44), "coat": (30, 34, 44), "style": "neat"},
    "thomas": {"skin": (200, 160, 120), "hair": (110, 70, 36), "coat": (90, 70, 40), "style": "messy"},
    "eleanor": {"skin": (236, 206, 186), "hair": (200, 200, 205), "coat": (60, 70, 60), "style": "bun"},
    "detective": {"skin": (40, 40, 46), "hair": (20, 20, 24), "coat": (26, 26, 30), "style": "hat"},
}


def draw_portrait(surf, witness_id, rect, dim=False):
    """A stylised head-and-shoulders portrait inside rect."""
    p = PORTRAITS[witness_id]
    x, y, w, h = rect
    accent = WITNESS_COLOURS.get(witness_id, (90, 90, 100))
    old_clip = surf.get_clip()
    surf.set_clip(rect)
    vgradient(surf, rect, shade(accent, -110), shade(accent, -150))
    cx = x + w // 2
    head_w, head_h = int(w * 0.38), int(h * 0.42)
    head_top = y + int(h * 0.18)
    # shoulders / coat
    pygame.draw.ellipse(surf, p["coat"], (x + int(w * 0.08), y + int(h * 0.66), int(w * 0.84), int(h * 0.6)))
    pygame.draw.rect(surf, p["skin"], (cx - w // 14, head_top + head_h - 10, w // 7, int(h * 0.14)))
    if witness_id == "daniel":                       # shirt and tie
        pygame.draw.polygon(surf, (220, 220, 225), [(cx - w // 9, y + int(h * 0.7)), (cx + w // 9, y + int(h * 0.7)), (cx, y + int(h * 0.86))])
        pygame.draw.polygon(surf, (110, 20, 30), [(cx - 6, y + int(h * 0.71)), (cx + 6, y + int(h * 0.71)), (cx + 4, y + h), (cx - 4, y + h)])
    if witness_id == "thomas":                       # camera strap
        pygame.draw.line(surf, (30, 30, 30), (x + int(w * 0.25), y + int(h * 0.72)), (x + int(w * 0.7), y + h), 6)
    if witness_id == "eleanor":                      # shawl
        pygame.draw.arc(surf, (120, 60, 60), (x + int(w * 0.12), y + int(h * 0.66), int(w * 0.76), int(h * 0.4)), 0, 3.14, 10)
    # hair behind head
    if p["style"] in ("updo", "bun"):
        pygame.draw.circle(surf, p["hair"], (cx, head_top + 4), int(w * 0.11))
    head = (cx - head_w // 2, head_top, head_w, head_h)
    pygame.draw.ellipse(surf, p["skin"], head)
    # hair on top
    hair_rect = (head[0] - 4, head_top - 6, head_w + 8, int(head_h * 0.5))
    if p["style"] == "messy":
        for i in range(7):
            hx = head[0] + i * head_w // 6
            pygame.draw.circle(surf, p["hair"], (hx, head_top + 8), w // 18)
    elif p["style"] == "hat":
        pygame.draw.ellipse(surf, p["hair"], (cx - head_w, head_top + 10, head_w * 2, 24))
        pygame.draw.rect(surf, p["hair"], (cx - head_w // 2, head_top - 20, head_w, 44))
    else:
        pygame.draw.ellipse(surf, p["hair"], hair_rect)
        pygame.draw.rect(surf, p["skin"], (head[0] + 8, head_top + int(head_h * 0.3), head_w - 16, int(head_h * 0.2)))
    if witness_id != "detective":
        ey = head_top + int(head_h * 0.52)
        for side in (-1, 1):
            ex = cx + side * head_w // 5
            pygame.draw.ellipse(surf, (250, 250, 245), (ex - 7, ey - 4, 14, 8))
            pygame.draw.circle(surf, (40, 30, 30), (ex, ey), 3)
            pygame.draw.line(surf, shade(p["hair"], -10), (ex - 8, ey - 9), (ex + 8, ey - 10 + side), 2)
        pygame.draw.line(surf, shade(p["skin"], -40), (cx, ey + 4), (cx - 3, ey + 18), 2)
        mouth = (cx - 10, ey + 26, 20, 6)
        pygame.draw.arc(surf, (140, 70, 70), mouth, 3.4, 6.0, 2)
        if witness_id == "eleanor":                  # reading glasses
            for side in (-1, 1):
                pygame.draw.circle(surf, (40, 40, 40), (cx + side * head_w // 5, ey), 11, 2)
        if witness_id == "victoria":                 # earrings
            for side in (-1, 1):
                pygame.draw.circle(surf, GOLD, (cx + side * (head_w // 2 + 1), ey + 14), 4)
        if witness_id == "thomas":                   # stubble
            for i in range(14):
                pygame.draw.circle(surf, shade(p["skin"], -50), (cx - 18 + i * 3, ey + 36 + (i % 2) * 3), 1)
    else:
        pygame.draw.rect(surf, (200, 40, 40), (cx - head_w // 3, head_top + int(head_h * 0.5), 8, 4))
    if dim:
        veil = pygame.Surface((w, h), pygame.SRCALPHA)
        veil.fill((0, 0, 0, 140))
        surf.blit(veil, (x, y))
    surf.set_clip(old_clip)
    pygame.draw.rect(surf, accent, rect, 3)


# ---------------------------------------------------------------------------
# Evidence icons (small pictures on cards)
# ---------------------------------------------------------------------------

def draw_icon(surf, evidence_id, rect):
    x, y, w, h = rect
    pygame.draw.rect(surf, (36, 32, 28), rect)
    cx, cy = x + w // 2, y + h // 2
    u = min(w, h) // 10
    if evidence_id == "E01":
        pygame.draw.polygon(surf, (170, 125, 60), [(cx - 3 * u, cy + 3 * u), (cx + 3 * u, cy + 3 * u), (cx + 2 * u, cy - 3 * u), (cx - u, cy - 2 * u)])
        pygame.draw.circle(surf, BLOOD, (cx + 2 * u, cy - 2 * u), u)
    elif evidence_id in ("E02", "E03"):
        pygame.draw.rect(surf, GOLD, (cx - 2 * u, cy - 3 * u, 4 * u, 6 * u), max(2, u // 2))
        if evidence_id == "E03":
            pygame.draw.rect(surf, (150, 130, 100), (cx - 3 * u, cy + 3 * u, 6 * u, u), 1)
            for i in range(20):
                pygame.draw.circle(surf, (110, 100, 80), (x + (i * 37) % w, y + h - 10 - (i * 13) % 12), 1)
    elif evidence_id in ("E04", "E11"):
        pygame.draw.rect(surf, (220, 210, 180), (cx - 3 * u, cy - 2 * u, 6 * u, 4 * u))
        pygame.draw.lines(surf, (120, 110, 90), False, [(cx - 3 * u, cy - 2 * u), (cx, cy), (cx + 3 * u, cy - 2 * u)], 2)
        if evidence_id == "E04":
            pygame.draw.polygon(surf, (36, 32, 28), [(cx + 3 * u, cy + 2 * u), (cx + u, cy + 2 * u), (cx + 3 * u, cy)])
    elif evidence_id == "E05":
        pygame.draw.rect(surf, (40, 26, 20), (cx - 4 * u, cy - 2 * u, 8 * u, 4 * u))
        for i in range(3):
            pygame.draw.rect(surf, (200, 170, 130), (cx - 3 * u + i * 2 * u + i * u // 2, cy - u, 2 * u, 2 * u))
    elif evidence_id in ("E06", "E12"):
        colour = (230, 220, 190) if evidence_id == "E06" else (80, 100, 130)
        pygame.draw.rect(surf, colour, (cx - 3 * u, cy - 4 * u, 6 * u, 8 * u))
        for i in range(4):
            pygame.draw.line(surf, (60, 60, 70), (cx - 2 * u, cy - 2 * u + i * u * 3 // 2), (cx + 2 * u, cy - 2 * u + i * u * 3 // 2))
        if evidence_id == "E12":
            pygame.draw.rect(surf, (200, 60, 50), (cx - 2 * u, cy - 3 * u, 4 * u, u))
    elif evidence_id == "E07":
        pygame.draw.rect(surf, (30, 30, 34), (cx - 3 * u, cy - 2 * u, 6 * u, 4 * u))
        pygame.draw.circle(surf, (90, 90, 100), (cx, cy), int(1.5 * u))
        pygame.draw.circle(surf, (20, 20, 24), (cx, cy), u)
    elif evidence_id in ("E08", "E09"):
        colour = (120, 40, 40) if evidence_id == "E08" else (90, 50, 30)
        pygame.draw.rect(surf, colour, (cx - 3 * u, cy - 3 * u, 6 * u, 6 * u))
        pygame.draw.line(surf, GOLD, (cx - 2 * u, cy - 3 * u), (cx - 2 * u, cy + 3 * u), 2)
    elif evidence_id == "E10":
        for r in range(1, 5):
            pygame.draw.ellipse(surf, (170, 170, 190), (cx - r * u, cy - int(r * 1.3 * u), 2 * r * u, int(2.6 * r * u)), 1)
    pygame.draw.rect(surf, (90, 80, 60), rect, 2)
