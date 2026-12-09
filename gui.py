import sys

import pygame

import art
import audio
import case_data
import voice
import scoring_mine as scoring   # my own scoring code
from art import GOLD, INK, MUTED, PANEL, PAPER, WHITE
from models import Case

W, H = 1280, 720
TOP = 50                     # height of the top bar
GREEN = (120, 200, 130)
RED = (220, 90, 80)
TYPE_SPEED = 70              # characters per second for dialogue

_fonts = {}


def font(size, serif=True, bold=False, italic=False):
    """Cached font. Georgia on Windows/macOS, falls back to pygame's default."""
    key = (size, serif, bold, italic)
    if key not in _fonts:
        name = "georgia,timesnewroman,dejavuserif" if serif else "segoeui,arial,dejavusans"
        _fonts[key] = pygame.font.SysFont(name, size, bold=bold, italic=italic)
    return _fonts[key]


def wrap(text, fnt, width):
    """Split text into lines that fit within width pixels."""
    lines = []
    for paragraph in text.split("\n"):
        line = ""
        for word in paragraph.split(" "):
            test = word if not line else line + " " + word
            if fnt.size(test)[0] <= width:
                line = test
            else:
                if line:
                    lines.append(line)
                line = word
        lines.append(line)
    return lines


def draw_text(surf, text, fnt, colour, pos, width=None, gap=4, max_lines=None, start_ms=None, cps=40):
    """Draw (wrapped) text; return the y below the last line.
    If start_ms is given, reveal text over time at cps chars/second."""
    if start_ms is not None:
        elapsed = pygame.time.get_ticks() - start_ms   # ms since line began
        shown = int(elapsed / 1000 * cps)              # chars to show so far
        text = text[:shown]
    x, y = pos
    lines = wrap(text, fnt, width) if width else [text]
    if max_lines and len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1].rstrip(".,") + "..."
    for line in lines:
        surf.blit(fnt.render(line, True, colour), (x, y))
        y += fnt.get_height() + gap
    return y


def panel(surf, rect, colour=PANEL, alpha=235, border=(70, 64, 50)):
    box = pygame.Surface(rect[2:], pygame.SRCALPHA)
    box.fill((*colour, alpha))
    surf.blit(box, rect[:2])
    pygame.draw.rect(surf, border, rect, 1)


class Button:
    sound = None                      # set by App: every click makes a soft sound

    def __init__(self, rect, label, action, enabled=True, size=20, painter=None, align="center"):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.action = action
        self.enabled = enabled
        self.size = size
        self.painter = painter        # optional function(surf, rect, hover)
        self.align = align

    def draw(self, surf, mouse):
        hover = self.enabled and self.rect.collidepoint(mouse)
        if self.painter:
            self.painter(surf, self.rect, hover)
            return
        fill = (52, 46, 34) if hover else (32, 30, 34)
        pygame.draw.rect(surf, fill, self.rect, border_radius=4)
        pygame.draw.rect(surf, GOLD if hover else (90, 80, 60), self.rect, 1, border_radius=4)
        colour = WHITE if self.enabled else (90, 90, 95)
        fnt = font(self.size, serif=False)
        lines = wrap(self.label, fnt, self.rect.w - 24)
        y = self.rect.centery - len(lines) * fnt.get_height() // 2
        for line in lines:
            img = fnt.render(line, True, colour)
            x = self.rect.x + 12 if self.align == "left" else self.rect.centerx - img.get_width() // 2
            surf.blit(img, (x, y))
            y += fnt.get_height()

    def click(self, pos):
        if self.enabled and self.rect.collidepoint(pos):
            if Button.sound:
                Button.sound.play("click", 0.5)
            self.action()
            return True
        return False


class Scene:
    show_bar = True

    def __init__(self, app):
        self.app = app
        self.case = app.case
        self.buttons = []

    def handle(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for b in list(self.buttons):
                if b.click(event.pos):
                    return
            self.click(event.pos)
        elif event.type == pygame.MOUSEWHEEL:
            self.scroll(event.y)
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.back()

    def click(self, pos):
        pass

    def scroll(self, dy):
        pass

    def back(self):
        self.app.go(HallScene(self.app))

    def update(self, dt):
        pass

    def draw(self, surf):
        pass

    def draw_buttons(self, surf):
        mouse = pygame.mouse.get_pos()
        for b in self.buttons:
            b.draw(surf, mouse)


# ---------------------------------------------------------------------------
# Title and hall
# ---------------------------------------------------------------------------

class TitleScene(Scene):
    show_bar = False

    def __init__(self, app):
        super().__init__(app)
        self.bg = app.room_images["Study"].copy()
        veil = pygame.Surface(self.bg.get_size(), pygame.SRCALPHA)
        veil.fill((0, 0, 0, 170))
        self.bg.blit(veil, (0, 0))
        self.buttons = [
            Button((490, 600, 300, 50), "Begin the investigation", lambda: app.go(HallScene(app)), size=22),
            Button((540, 662, 200, 38), "Quit", app.quit),
        ]

    def back(self):
        self.app.quit()

    def draw(self, surf):
        surf.fill(INK)
        surf.blit(self.bg, (0, 60))

        info = self.case.info
        title = font(64, bold=True).render("THE LAST PHOTOGRAPH", True, GOLD)
        surf.blit(title, (W // 2 - title.get_width() // 2, 60))
        sub = font(22, italic=True).render(f"{info['subtitle']}  -  {info['setting']}  -  {info['date']}", True, MUTED)
        surf.blit(sub, (W // 2 - sub.get_width() // 2, 145))
        panel(surf, (240, 200, 800, 370), alpha=200)
        y = draw_text(surf, info["intro"], font(21), WHITE, (270, 222), width=740, gap=6)
        how = ("How to play: search the rooms by clicking objects, interview the four guests, "
               "catch lies with evidence, confront the suspect, then make your final accusation.")
        draw_text(surf, how, font(17, serif=False), GOLD, (270, y + 12), width=740)
        draw_text(surf, f"You are {info['detective']}.", font(18, italic=True), MUTED, (270, 535))
        self.draw_buttons(surf)


class HallScene(Scene):
    """The hub: rooms on the left, witnesses on the right, actions below."""

    def __init__(self, app):
        super().__init__(app)
        for i, loc in enumerate(self.case.locations):
            rect = (30 + (i % 2) * 320, 110 + (i // 2) * 200, 300, 150)
            self.buttons.append(Button(rect, loc, self.goto_room(loc), painter=self.room_painter(loc)))
        for i, wid in enumerate(self.case.witnesses):
            rect = (690 + i * 145, 110, 130, 175)
            self.buttons.append(Button(rect, wid, self.goto_witness(wid), painter=self.witness_painter(wid)))
        actions = [
            ("Notebook", NotebookScene), ("Evidence board", BoardScene),
            ("Flag a contradiction", ContradictionScene), ("Confront a suspect", ConfrontScene),
            ("Final accusation", AccuseScene),
        ]
        for i, (label, scene) in enumerate(actions):
            self.buttons.append(Button((30 + i * 245, 600, 230, 48), label, self.open(scene)))
        self.buttons.append(Button((1155, 660, 100, 36), "Quit", app.quit, size=16))

    def open(self, scene_class):
        return lambda: self.app.go(scene_class(self.app))

    def goto_room(self, loc):
        return lambda: self.app.go(RoomScene(self.app, loc))

    def goto_witness(self, wid):
        return lambda: self.app.go(InterviewScene(self.app, wid))

    def room_painter(self, loc):
        def paint(surf, rect, hover):
            surf.blit(self.app.thumbs[loc], rect.topleft)
            pygame.draw.rect(surf, GOLD if hover else (90, 80, 60), rect, 3 if hover else 1)
            surf.blit(font(19, bold=True).render(loc, True, WHITE), (rect.x, rect.bottom + 6))
        return paint

    def witness_painter(self, wid):
        witness = self.case.witnesses[wid]

        def paint(surf, rect, hover):
            art.draw_portrait(surf, wid, rect, dim=not hover)
            draw_text(surf, witness.name, font(17, bold=True), art.WITNESS_COLOURS[wid], (rect.x, rect.bottom + 6))
            asked = len(witness.established)
            draw_text(surf, f"{asked}/{len(witness.questions)} questions", font(14, serif=False), MUTED,
                      (rect.x, rect.bottom + 30))
            if witness.caught:
                draw_text(surf, f"Caught lying: {witness.caught}", font(14, serif=False, bold=True), (220, 90, 80),
                          (rect.x, rect.bottom + 48))
        return paint

    def back(self):
        pass

    def draw(self, surf):
        surf.fill(INK)
        surf.blit(font(24, bold=True).render("SEARCH A ROOM", True, GOLD), (30, 70))
        surf.blit(font(24, bold=True).render("INTERVIEW A GUEST", True, GOLD), (690, 70))
        panel(surf, (690, 350, 565, 225))
        surf.blit(font(18, bold=True).render("Latest in your notebook", True, GOLD), (708, 362))
        y = 392
        for entry in self.case.notebook[-3:]:
            y = draw_text(surf, entry["text"], font(16), WHITE, (708, y), width=530, max_lines=2) + 6
        self.draw_buttons(surf)


# ---------------------------------------------------------------------------
# Searching rooms
# ---------------------------------------------------------------------------

class RoomScene(Scene):
    def __init__(self, app, location):
        super().__init__(app)
        self.location = location
        self.note = None             # text shown after clicking a locked clue
        self.spots = [(eid, pygame.Rect(r).move(0, TOP), label)
                      for eid, (room, r, label) in art.HOTSPOTS.items() if room == location]
        self.buttons = [Button((20, 660, 220, 42), "Back to the hall", self.back)]

    def click(self, pos):
        for eid, rect, _ in self.spots:
            if rect.collidepoint(pos):
                was_found = self.case.evidence[eid].found
                item = self.case.inspect(eid)
                if item is None:                   # still locked: describe it, find nothing
                    self.app.audio.play("page")
                    self.note = self.case.evidence[eid].locked_text
                    return
                self.note = None
                self.app.audio.play("page" if was_found else "clue")
                self.app.show_evidence(item)
                return

    def draw(self, surf):
        surf.fill(INK)
        surf.blit(self.app.room_images[self.location], (0, TOP))
        mouse = pygame.mouse.get_pos()
        for eid, rect, label in self.spots:
            if self.case.evidence[eid].found:
                pygame.draw.circle(surf, GOLD, (rect.right - 4, rect.y + 4), 9)
                surf.blit(font(12, serif=False, bold=True).render(eid[1:], True, INK), (rect.right - 11, rect.y - 3))
            if rect.collidepoint(mouse):
                pygame.draw.rect(surf, GOLD, rect.inflate(8, 8), 2, border_radius=4)
                tip = font(17, serif=False).render(label, True, WHITE)
                panel(surf, (mouse[0] + 14, mouse[1] - 30, tip.get_width() + 16, 28), alpha=220)
                surf.blit(tip, (mouse[0] + 22, mouse[1] - 26))
        panel(surf, (260, 646, 1000, 64), alpha=220)
        if self.note:
            draw_text(surf, self.note, font(17, italic=True), (230, 200, 150), (276, 654), width=970, max_lines=2)
        else:
            draw_text(surf, f"{self.location}: click anything that looks out of place.",
                      font(17, serif=False), WHITE, (276, 667))
        self.draw_buttons(surf)


def draw_evidence_card(surf, item):
    """The large pop-up card for one clue."""
    rect = pygame.Rect(200, 90, 880, 560)
    panel(surf, rect, colour=(30, 28, 26), alpha=250, border=GOLD)
    art.draw_icon(surf, item.evidence_id, (rect.x + 30, rect.y + 30, 170, 170))
    x, width = rect.x + 230, rect.w - 260
    y = draw_text(surf, f"{item.evidence_id}  {item.name}", font(26, bold=True), GOLD, (x, rect.y + 28), width=width)
    y = draw_text(surf, f"{item.location}  -  {item.category}", font(16, serif=False), MUTED, (x, y + 2))
    y = draw_text(surf, item.description, font(18), WHITE, (x, y + 12), width=width)
    y = max(y + 10, rect.y + 220)
    y = draw_text(surf, "Establishes", font(18, bold=True), GREEN, (rect.x + 30, y))
    for line in item.establishes:
        y = draw_text(surf, "-  " + line, font(17), WHITE, (rect.x + 40, y), width=rect.w - 80)
    y = draw_text(surf, "Does not establish", font(18, bold=True), RED, (rect.x + 30, y + 8))
    for line in item.does_not_establish:
        y = draw_text(surf, "-  " + line, font(17), MUTED, (rect.x + 40, y), width=rect.w - 80)
    hint = font(15, serif=False).render("Click anywhere to close", True, MUTED)
    surf.blit(hint, (rect.centerx - hint.get_width() // 2, rect.bottom - 28))


# ---------------------------------------------------------------------------
# Interviews
# ---------------------------------------------------------------------------

class InterviewScene(Scene):
    def __init__(self, app, wid):
        super().__init__(app)
        self.witness = self.case.witnesses[wid]
        self.colour = art.WITNESS_COLOURS[wid]
        self.question = None
        self.answer = ""
        self.shown = 0.0
        self.rebuild()

    def rebuild(self):
        """Questions can unlock as evidence is found, so rebuild the list each time."""
        w = self.witness
        self.buttons = [Button((30, 664, 330, 40), "End interview", self.back)]
        for i, q in enumerate(w.available_questions(self.case.found_evidence)):
            asked = q["id"] in w.established
            admitted = asked and w.established[q["id"]].get("admitted")
            label = q["player"] + ("   (admitted)" if admitted else "   (asked)" if asked else "")
            self.buttons.append(Button((390, 64 + i * 41, 860, 37), label, self.ask_fn(q),
                                       painter=self.question_painter(label, asked, bool(q.get("requires")))))

    def question_painter(self, label, asked, needs_evidence):
        def paint(surf, rect, hover):
            pygame.draw.rect(surf, (50, 44, 34) if hover else (28, 27, 31), rect, border_radius=4)
            pygame.draw.rect(surf, GOLD if hover else (60, 56, 50), rect, 1, border_radius=4)
            colour = MUTED if asked else WHITE
            right = rect.right - 12
            if needs_evidence and not asked:
                tag = font(13, serif=False, bold=True).render("EVIDENCE", True, INK)
                pygame.draw.rect(surf, GOLD, (right - tag.get_width() - 8, rect.y + 9, tag.get_width() + 8, 19), border_radius=3)
                surf.blit(tag, (right - tag.get_width() - 4, rect.y + 10))
                right -= tag.get_width() + 16
            draw_text(surf, label, font(16, serif=False), colour, (rect.x + 12, rect.y + 9), width=right - rect.x - 12,
                      max_lines=1)
        return paint

    def ask_fn(self, question):
        def ask():
            response = self.case.interview(self.witness.witness_id, question["id"])
            self.question, self.answer, self.shown = question, response["text"], 0.0
            self.last_tick = 0
            self.app.voice.say(self.answer, self.witness.witness_id)
            self.rebuild()
        return ask

    def click(self, pos):
        self.shown = len(self.answer)        # click to finish the typewriter

    def update(self, dt):
        self.shown = min(len(self.answer), self.shown + TYPE_SPEED * dt)
        if int(self.shown) >= getattr(self, "last_tick", 0) + 3:     # typewriter sound
            self.last_tick = int(self.shown)
            if self.answer[self.last_tick - 1:self.last_tick].strip():
                self.app.audio.tick()

    def draw(self, surf):
        surf.fill(INK)
        w = self.witness
        art.draw_portrait(surf, w.witness_id, (30, 64, 330, 400))
        y = draw_text(surf, w.name, font(26, bold=True), self.colour, (30, 474))
        y = draw_text(surf, w.role, font(16, serif=False), MUTED, (30, y), width=330)
        draw_text(surf, w.personality, font(16, italic=True), WHITE, (30, y + 6), width=330, max_lines=5)
        panel(surf, (390, 530, 860, 174))
        if self.question:
            y = draw_text(surf, "YOU:  " + self.question["player"], font(17, serif=False, bold=True), (138, 180, 248),
                          (408, 542), width=824, max_lines=2)
            name = w.name.split()[0].upper()
            draw_text(surf, f"{name}:  " + self.answer[:int(self.shown)], font(19), self.colour, (408, y + 8),
                      width=824, max_lines=5)
        else:
            draw_text(surf, "Choose a question. New questions appear when you find related evidence.",
                      font(18, italic=True), MUTED, (408, 548), width=824)
        self.draw_buttons(surf)


# ---------------------------------------------------------------------------
# Notebook and evidence board
# ---------------------------------------------------------------------------

class NotebookScene(Scene):
    def __init__(self, app):
        super().__init__(app)
        self.offset = 0
        app.audio.play("page")
        self.buttons = [Button((30, 664, 200, 40), "Close notebook", self.back)]

    def scroll(self, dy):
        self.offset = max(0, self.offset - dy * 40)

    def draw(self, surf):
        surf.fill(INK)
        page = pygame.Rect(140, 64, 1000, 590)
        pygame.draw.rect(surf, PAPER, page, border_radius=6)
        surf.blit(font(26, bold=True).render("DETECTIVE'S NOTEBOOK", True, (60, 40, 30)), (170, 76))
        styles = {"note": ((90, 80, 70), True), "evidence": ((130, 70, 20), False), "statement": ((20, 20, 24), False)}
        surf.set_clip(page.inflate(0, -60).move(0, 25))
        y = 120 - self.offset
        for i, entry in enumerate(self.case.notebook, 1):
            colour, italic = styles.get(entry["kind"], ((0, 0, 0), False))
            surf.blit(font(15, serif=False).render(str(i), True, (150, 130, 110)), (166, y + 2))
            y = draw_text(surf, entry["text"], font(18, italic=italic), colour, (200, y), width=910) + 8
        surf.set_clip(None)
        self.offset = min(self.offset, max(0, y + self.offset - 600))
        draw_text(surf, "Scroll with the mouse wheel.", font(15, serif=False), MUTED, (980, 674))
        self.draw_buttons(surf)


class BoardScene(Scene):
    def __init__(self, app):
        super().__init__(app)
        self.buttons = [Button((30, 664, 200, 40), "Back to the hall", self.back)]
        for i, eid in enumerate(self.case.evidence):
            rect = (60 + (i % 6) * 196, 76 + (i // 6) * 290, 180, 270)
            self.buttons.append(Button(rect, eid, self.open_fn(eid), painter=self.card_painter(eid)))

    def open_fn(self, eid):
        def open_card():
            if self.case.evidence[eid].found:
                self.app.show_evidence(self.case.evidence[eid])
        return open_card

    def card_painter(self, eid):
        item = self.case.evidence[eid]

        def paint(surf, rect, hover):
            if not item.found:
                pygame.draw.rect(surf, (70, 50, 34), rect, border_radius=4)
                q = font(60, bold=True).render("?", True, (110, 86, 60))
                surf.blit(q, (rect.centerx - q.get_width() // 2, rect.centery - 40))
                return
            pygame.draw.rect(surf, PAPER if not hover else (245, 235, 210), rect, border_radius=4)
            art.draw_icon(surf, eid, (rect.x + 15, rect.y + 22, 150, 120))
            pygame.draw.circle(surf, (190, 40, 40), (rect.centerx, rect.y + 10), 7)
            draw_text(surf, eid, font(16, serif=False, bold=True), (130, 70, 20), (rect.x + 12, rect.y + 150))
            draw_text(surf, item.name, font(16, bold=True), INK, (rect.x + 12, rect.y + 172), width=156, max_lines=3)
            draw_text(surf, item.location, font(13, serif=False), (90, 80, 70), (rect.x + 12, rect.bottom - 24))
        return paint

    def draw(self, surf):
        surf.fill((92, 64, 40))
        for i in range(400):                         # cork texture
            pygame.draw.circle(surf, (110, 78, 50), ((i * 97) % W, TOP + (i * 53) % (H - TOP)), 2)
        found = len(self.case.found_evidence)
        draw_text(surf, f"EVIDENCE BOARD   {found} of {len(self.case.evidence)} found. Click a card to read it.",
                  font(18, bold=True), PAPER, (260, 674))
        self.draw_buttons(surf)


# ---------------------------------------------------------------------------
# Contradictions
# ---------------------------------------------------------------------------

class ContradictionScene(Scene):
    def __init__(self, app):
        super().__init__(app)
        self.statements = [n for n in self.case.notebook if n["kind"] == "statement" and not n.get("admitted")]
        self.chosen_statement = None
        self.cited = set()
        self.offset = 0
        self.result = ("Pick a statement on the left, then the evidence that proves it false.", MUTED)
        self.rebuild()

    def rebuild(self):
        self.buttons = [Button((30, 664, 200, 40), "Back to the hall", self.back),
                        Button((900, 600, 350, 48), "Present evidence", self.present,
                               enabled=self.chosen_statement is not None and bool(self.cited))]
        for i, n in enumerate(self.statements):
            y = 100 + i * 66 - self.offset
            if 90 <= y <= 560:
                self.buttons.append(Button((30, y, 600, 60), n["text"], self.pick_fn(n),
                                           painter=self.statement_painter(n)))
        for i, eid in enumerate(sorted(self.case.found_evidence)):
            rect = (660 + (i % 2) * 300, 100 + (i // 2) * 46, 290, 40)
            self.buttons.append(Button(rect, eid, self.toggle_fn(eid), painter=self.chip_painter(eid)))

    def statement_painter(self, note):
        def paint(surf, rect, hover):
            chosen = note is self.chosen_statement
            pygame.draw.rect(surf, (60, 50, 30) if chosen else (30, 29, 33), rect, border_radius=4)
            pygame.draw.rect(surf, GOLD if chosen or hover else (60, 56, 50), rect, 1, border_radius=4)
            draw_text(surf, note["text"], font(15), WHITE, (rect.x + 10, rect.y + 6), width=rect.w - 20, max_lines=2)
        return paint

    def chip_painter(self, eid):
        def paint(surf, rect, hover):
            on = eid in self.cited
            pygame.draw.rect(surf, GOLD if on else (30, 29, 33), rect, border_radius=4)
            pygame.draw.rect(surf, GOLD, rect, 1, border_radius=4)
            art.draw_icon(surf, eid, (rect.x + 4, rect.y + 4, 32, 32))
            draw_text(surf, f"{eid} {self.case.evidence[eid].name}", font(14, serif=False), INK if on else WHITE,
                      (rect.x + 44, rect.y + 11), width=rect.w - 50, max_lines=1)
        return paint

    def pick_fn(self, note):
        def pick():
            self.chosen_statement = note
            self.rebuild()
        return pick

    def toggle_fn(self, eid):
        def toggle():
            self.cited ^= {eid}
            self.rebuild()
        return toggle

    def scroll(self, dy):
        self.offset = max(0, min(self.offset - dy * 40, max(0, len(self.statements) * 66 - 460)))
        self.rebuild()

    def present(self):
        result = self.case.check_contradiction(self.chosen_statement["question"], sorted(self.cited))
        if result is None:
            self.app.audio.play("wrong")
            self.result = ("That evidence doesn't contradict this statement.", RED)
            return
        admission = self.case.press(result)
        if admission is None:
            self.result = (f"You already proved this. {result['inference']}", GREEN)
            return
        witness = self.case.witnesses[result["witness"]]
        self.app.audio.play("sting", 0.8)
        self.app.voice.say(admission, witness.witness_id)
        self.result = (f"Contradiction confirmed: {result['inference']}\n\n"
                       f"{witness.name.split()[0].upper()}:  {admission}", GREEN)

    def draw(self, surf):
        surf.fill(INK)
        surf.blit(font(22, bold=True).render("STATEMENTS YOU HEARD", True, GOLD), (30, 62))
        surf.blit(font(22, bold=True).render("EVIDENCE TO PRESENT", True, GOLD), (660, 62))
        if not self.statements:
            draw_text(surf, "You haven't taken any statements yet. Interview someone first.", font(18, italic=True),
                      MUTED, (30, 110), width=580)
        panel(surf, (660, 390, 590, 200))
        draw_text(surf, self.result[0], font(17), self.result[1], (676, 402), width=560, max_lines=8)
        draw_text(surf, f"Contradictions confirmed: {len(self.case.confirmed)} of {len(case_data.CONTRADICTIONS)}",
                  font(16, serif=False), MUTED, (660, 664))
        self.draw_buttons(surf)


# ---------------------------------------------------------------------------
# Confrontation
# ---------------------------------------------------------------------------

class ConfrontScene(Scene):
    def __init__(self, app):
        super().__init__(app)
        self.target = None
        self.lines = []           # dialogue still to play: (speaker, text)
        self.spoken = []
        self.buttons = [Button((30, 664, 200, 40), "Back to the hall", self.back)]
        for i, wid in enumerate(self.case.witnesses):
            rect = (30 + i * 150, 110, 135, 180)
            self.buttons.append(Button(rect, wid, self.choose_fn(wid),
                                       painter=lambda s, r, h, wid=wid: art.draw_portrait(s, wid, r, dim=not h and wid != self.target)))

    def choose_fn(self, wid):
        def choose():
            self.target, self.spoken = wid, []
            if wid == case_data.SOLUTION["murderer"] and self.case.can_confront():
                self.lines = list(self.case.witnesses[wid].final_confrontation)
                self.click(None)
        return choose

    def click(self, pos):
        if self.lines:
            self.spoken.append(self.lines.pop(0))
            speaker, text = self.spoken[-1]
            self.app.voice.say(text, "player" if speaker == "player" else self.target)
            if not self.lines and not self.app.confessed:
                self.app.audio.play("sting", 0.8)
                self.app.confessed = True
                self.case.notebook.append({"kind": "note", "text": "Daniel Cross confessed to the attack on Arthur."})

    def draw(self, surf):
        surf.fill(INK)
        surf.blit(font(24, bold=True).render("WHO DO YOU CONFRONT?", True, GOLD), (30, 66))
        panel(surf, (650, 66, 600, 580))
        if self.target is not None:
            art.draw_portrait(surf, self.target, (180, 320, 260, 320))
        if self.target is None:
            draw_text(surf, "A confrontation needs a case: opportunity, motive and proof they hid something, "
                            "and you must have heard their denials first.", font(18), MUTED, (670, 84), width=560)
        elif self.spoken:
            self.draw_dialogue(surf)
        elif self.target != case_data.SOLUTION["murderer"]:
            name = self.case.witnesses[self.target].name
            draw_text(surf, f"{name} holds your gaze. Nothing you have found breaks their story.",
                      font(20), WHITE, (670, 84), width=560)
        else:
            self.draw_strength(surf)
        self.draw_buttons(surf)

    def draw_strength(self, surf):
        y = draw_text(surf, "Daniel listens politely and waits. Your case is not strong enough yet.",
                      font(20), WHITE, (670, 84), width=560) + 16
        checks = [(f"{group.capitalize()}", met) for group, met in self.case.case_strength().items()]
        heard = all(self.case.heard_statement(q) for q in case_data.CONFRONTATION_REQUIRED_QUESTIONS)
        checks.append(("Heard his denials (last conversation, the frame)", heard))
        for label, met in checks:
            colour = GREEN if met else RED
            pygame.draw.circle(surf, colour, (684, y + 11), 7, 0 if met else 2)
            y = draw_text(surf, label, font(19), colour, (700, y)) + 8

    def draw_dialogue(self, surf):
        y = 80
        colour = art.WITNESS_COLOURS[self.target]
        for speaker, text in self.spoken[-4:]:
            who, c = ("YOU", (138, 180, 248)) if speaker == "player" else ("DANIEL", colour)
            y = draw_text(surf, f"{who}:  {text}", font(18), c, (670, y), width=560) + 12
        tip = "Click to continue." if self.lines else "He has confessed. Make your final accusation from the hall."
        draw_text(surf, tip, font(16, serif=False, italic=True), GOLD, (670, 610), width=560)


# ---------------------------------------------------------------------------
# Final accusation, report and endings
# ---------------------------------------------------------------------------

class AccuseScene(Scene):
    QUESTIONS = ["Who killed Arthur Whitmore?", "Why?", "What really happened in 1998?",
                 "Put the events in order: click them from earliest to latest."]

    def __init__(self, app):
        super().__init__(app)
        self.step = 0
        self.answers = {}
        self.events = list(case_data.RECONSTRUCTION_EVENTS)
        self.case.rng.shuffle(self.events)
        self.order = []
        self.event_text = {e["event_id"]: e["text"] for e in case_data.TRUE_TIMELINE}
        self.rebuild()

    def rebuild(self):
        back_label = "Not yet" if self.step == 0 else "Previous step"
        self.buttons = [Button((30, 664, 200, 40), back_label, self.previous)]
        if self.step == 0:
            for i, wid in enumerate(self.case.witnesses):
                self.buttons.append(Button((130 + i * 270, 150, 210, 280), wid, self.answer_fn("murderer", wid),
                                           painter=self.suspect_painter(wid)))
        elif self.step in (1, 2):
            key, options = (("motive", case_data.MOTIVE_OPTIONS) if self.step == 1
                            else ("history", case_data.HISTORY_OPTIONS))
            for i, (oid, text) in enumerate(options.items()):
                self.buttons.append(Button((130, 140 + i * 110, 1020, 96), text, self.answer_fn(key, oid),
                                           size=19, align="left"))
        else:
            for i, eid in enumerate(self.events):
                self.buttons.append(Button((130, 140 + i * 100, 1020, 86), eid, self.order_fn(eid),
                                           painter=self.event_painter(eid)))
            self.buttons.append(Button((700, 664, 200, 40), "Reset order", self.reset))
            self.buttons.append(Button((920, 664, 330, 40), "Submit my reconstruction", self.submit,
                                       enabled=len(self.order) == len(self.events)))

    def suspect_painter(self, wid):
        def paint(surf, rect, hover):
            art.draw_portrait(surf, wid, rect, dim=not hover)
            draw_text(surf, self.case.witnesses[wid].name, font(19, bold=True), art.WITNESS_COLOURS[wid],
                      (rect.x, rect.bottom + 8))
        return paint

    def event_painter(self, eid):
        def paint(surf, rect, hover):
            placed = eid in self.order
            pygame.draw.rect(surf, (50, 44, 34) if hover or placed else (30, 29, 33), rect, border_radius=4)
            pygame.draw.rect(surf, GOLD if placed else (80, 74, 60), rect, 1, border_radius=4)
            if placed:
                pygame.draw.circle(surf, GOLD, (rect.x + 40, rect.centery), 22)
                num = font(24, bold=True).render(str(self.order.index(eid) + 1), True, INK)
                surf.blit(num, (rect.x + 40 - num.get_width() // 2, rect.centery - num.get_height() // 2))
            draw_text(surf, self.event_text[eid], font(20), WHITE, (rect.x + 80, rect.centery - 13), width=rect.w - 100)
        return paint

    def answer_fn(self, key, value):
        def answer():
            self.answers[key] = value
            self.step += 1
            self.rebuild()
        return answer

    def order_fn(self, eid):
        def place():
            if eid not in self.order:
                self.order.append(eid)
                self.rebuild()
        return place

    def reset(self):
        self.order = []
        self.rebuild()

    def previous(self):
        if self.step == 0:
            self.back()
        else:
            self.step -= 1
            self.order = []
            self.rebuild()

    def submit(self):
        submission = dict(self.answers, timeline=list(self.order))
        report = scoring.evaluate(submission, self.case)
        self.app.go(ReportScene(self.app, report, submission["murderer"]))

    def draw(self, surf):
        surf.fill(INK)
        surf.blit(font(16, serif=False).render(f"FINAL ACCUSATION  -  step {self.step + 1} of 4", True, MUTED), (130, 66))
        surf.blit(font(30, bold=True).render(self.QUESTIONS[self.step], True, GOLD), (130, 90))
        self.draw_buttons(surf)


class ReportScene(Scene):
    show_bar = False

    def __init__(self, app, report, murderer):
        super().__init__(app)
        self.report = report
        self.correct = murderer == case_data.SOLUTION["murderer"]
        nxt = (lambda: app.go(EpilogueScene(app))) if self.correct else (lambda: app.go(WrongEndingScene(app)))
        self.buttons = [Button((980, 650, 260, 48), "Continue", nxt, size=22)]

    def back(self):
        pass

    def draw(self, surf):
        surf.fill(INK)
        surf.blit(font(40, bold=True).render("FINAL REPORT", True, GOLD), (60, 40))
        y = 120
        for category, pts in self.report["points"].items():
            weight = case_data.SCORING[category]
            surf.blit(font(20).render(category.capitalize(), True, WHITE), (60, y))
            pygame.draw.rect(surf, (50, 48, 44), (200, y + 4, 300, 20))
            pygame.draw.rect(surf, GOLD, (200, y + 4, int(300 * pts / weight), 20))
            surf.blit(font(18, serif=False).render(f"{pts} / {weight}", True, WHITE), (515, y + 2))
            y += 46
        total = font(56, bold=True).render(f"{self.report['total']} / {self.report['max']}", True, GOLD)
        surf.blit(total, (60, y + 20))
        verdict = "You named the right person." if self.correct else "You named the wrong person."
        draw_text(surf, verdict, font(22, italic=True), GREEN if self.correct else RED, (60, y + 100))
        panel(surf, (640, 110, 600, 520))
        fy = 126
        for line in self.report["feedback"]:
            colour = GREEN if line.startswith("Supported") else MUTED
            fy = draw_text(surf, line, font(16), colour, (656, fy), width=568) + 6
        self.draw_buttons(surf)


class EpilogueScene(Scene):
    show_bar = False
    LINE_SECONDS = 2.8

    def __init__(self, app):
        super().__init__(app)
        self.lines = case_data.EPILOGUE
        self.count = 1
        self.timer = 0.0
        app.audio.stop_music()
        app.voice.say(self.lines[0], "narrator")

    def back(self):
        pass

    def click(self, pos):
        if self.count < len(self.lines):
            self.count += 1
            self.app.voice.say(self.lines[self.count - 1], "narrator")
            if self.count == len(self.lines):
                self.app.audio.play("sting")
        self.timer = 0.0

    def update(self, dt):
        self.timer += dt
        if self.timer > self.LINE_SECONDS and self.count < len(self.lines):
            self.click(None)
        if self.count == len(self.lines) and not self.buttons:
            self.buttons = [Button((420, 660, 200, 44), "Play again", self.app.new_game),
                            Button((660, 660, 200, 44), "Quit", self.app.quit)]

    def draw(self, surf):
        surf.fill((6, 4, 6))
        art.draw_portrait(surf, "detective", (60, 160, 260, 340))
        y = 70
        for i, line in enumerate(self.lines[:self.count]):
            newest = i == self.count - 1
            alpha = min(1.0, self.timer / 1.2) if newest else 1.0
            colour = tuple(int(c * alpha) for c in ((210, 60, 60) if line.startswith("Case 001") else (215, 210, 205)))
            y = draw_text(surf, line, font(21, italic=True), colour, (380, y), width=840) + 10
        self.draw_buttons(surf)


class WrongEndingScene(Scene):
    show_bar = False

    def __init__(self, app):
        super().__init__(app)
        self.buttons = [Button((420, 520, 200, 44), "Play again", app.new_game),
                        Button((660, 520, 200, 44), "Quit", app.quit)]

    def back(self):
        pass

    def draw(self, surf):
        surf.fill((8, 8, 12))
        draw_text(surf, "The wrong person is arrested.", font(40, bold=True), RED, (300, 260))
        draw_text(surf, "The real story stays buried. The storm passes, and so does your chance.",
                  font(22, italic=True), MUTED, (300, 330), width=700)
        self.draw_buttons(surf)


# ---------------------------------------------------------------------------
# The application
# ---------------------------------------------------------------------------

class App:
    def __init__(self, seed=None, headless=False):
        pygame.mixer.pre_init(22050, -16, 2, 512)
        pygame.init()
        # SCALED keeps the 1280x720 layout but lets the window be resized
        # (and fit small laptop screens); F11 toggles full screen.
        flags = pygame.HIDDEN if headless else pygame.SCALED | pygame.RESIZABLE
        self.screen = pygame.display.set_mode((W, H), flags)
        pygame.display.set_caption("The Last Photograph")
        self.room_images = {loc: art.room_surface(loc) for loc in case_data.LOCATIONS}
        self.thumbs = {loc: pygame.transform.smoothscale(img, (300, 150)) for loc, img in self.room_images.items()}
        self.audio = audio.Audio()
        Button.sound = self.audio
        self.voice = voice.Voice()
        self.thunder_in = 25.0
        self.seed = seed
        self.running = True
        self.new_game()

    def new_game(self):
        self.case = Case(case_data, seed=self.seed)
        self.confessed = False
        self.popup = None            # Evidence shown as a card on top of the scene
        self.audio.start_ambience()
        self.go(TitleScene(self))

    def go(self, scene):
        self.scene = scene

    def show_evidence(self, item):
        self.popup = item

    def quit(self):
        self.running = False

    def draw_bar(self, surf):
        pygame.draw.rect(surf, (10, 10, 12), (0, 0, W, TOP))
        pygame.draw.line(surf, (70, 60, 40), (0, TOP - 1), (W, TOP - 1))
        surf.blit(font(22, bold=True).render("THE LAST PHOTOGRAPH", True, GOLD), (20, 12))
        surf.blit(font(16, italic=True).render(self.case.info["subtitle"], True, MUTED), (310, 17))
        keys = (f"M sound {'on' if self.audio.enabled else 'off'}   "
                f"V voice {'on' if self.voice.enabled and self.voice.available else 'off'}   F11 full screen")
        surf.blit(font(13, serif=False).render(keys, True, (100, 96, 90)), (560, 19))
        statements = sum(len(w.established) for w in self.case.witnesses.values())
        status = (f"Clues {len(self.case.found_evidence)}/{len(self.case.evidence)}    "
                  f"Statements {statements}    Contradictions {len(self.case.confirmed)}")
        img = font(16, serif=False).render(status, True, WHITE)
        surf.blit(img, (W - img.get_width() - 20, 16))

    def handle(self, event):
        if event.type == pygame.QUIT:
            self.quit()
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
            pygame.display.toggle_fullscreen()
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_m:
            self.audio.toggle()
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_v:
            self.voice.toggle()
        elif self.popup is not None:
            if event.type in (pygame.MOUSEBUTTONDOWN, pygame.KEYDOWN):
                self.popup = None
        else:
            self.scene.handle(event)

    def render(self):
        scene = self.scene
        scene.draw(self.screen)
        if scene.show_bar:
            self.draw_bar(self.screen)
        if self.popup is not None:
            veil = pygame.Surface((W, H), pygame.SRCALPHA)
            veil.fill((0, 0, 0, 160))
            self.screen.blit(veil, (0, 0))
            draw_evidence_card(self.screen, self.popup)

    def run(self):
        clock = pygame.time.Clock()
        while self.running:
            dt = clock.tick(60) / 1000
            for event in pygame.event.get():
                self.handle(event)
            self.scene.update(dt)
            self.thunder_in -= dt
            if self.thunder_in <= 0:                       # distant thunder now and then
                self.audio.play("thunder", 0.5)
                self.thunder_in = self.audio.rng.uniform(40, 90)
            self.render()
            pygame.display.flip()
        pygame.quit()


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else None
    App(seed=seed).run()


if __name__ == "__main__":
    main()
