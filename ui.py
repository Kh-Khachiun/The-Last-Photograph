import sys
import time

from rich.align import Align
from rich.console import Console
from rich.panel import Panel
from rich.rule import Rule
from rich.table import Table
from rich.text import Text
from rich.theme import Theme

THEME = Theme({
    "title": "bold #d4af37",
    "muted": "grey50",
    "player": "bold #8ab4f8",
    "evidence": "bold #e0a050",
    "danger": "bold #c0392b",
    "note": "italic #a0a0a0",
})

# One accent colour per witness so the player can tell voices apart.
WITNESS_COLOURS = {
    "victoria": "#c9a0dc",
    "daniel": "#7fb3a0",
    "thomas": "#e8c070",
    "eleanor": "#d98c8c",
}

console = Console(theme=THEME, highlight=False)
TYPE_DELAY = 0.012  # seconds per character; set to 0 to disable the effect


def typewriter(text, style=None, delay=None):
    """Print text one character at a time (skipped when output isn't a terminal)."""
    delay = TYPE_DELAY if delay is None else delay
    if delay <= 0 or not sys.stdout.isatty():
        console.print(text, style=style)
        return
    for ch in text:
        console.print(ch, style=style, end="")
        time.sleep(delay)
    console.print()


def title_screen(info):
    title = Text("THE LAST PHOTOGRAPH", style="title", justify="center")
    sub = Text(f"{info['subtitle']}\n{info['setting']}  ·  {info['date']}", style="muted", justify="center")
    console.print()
    console.print(Panel(Align.center(Text.assemble(title, "\n\n", sub)),
                        border_style="#d4af37", padding=(1, 4)))
    console.print()
    typewriter(info["intro"], style="white")
    console.print()


def section(label):
    console.print(Rule(Text(label, style="title"), style="grey35"))


def menu(title, options):
    """options: list of (key, label). Prints a menu table."""
    table = Table.grid(padding=(0, 2))
    table.add_column(style="evidence", justify="right")
    table.add_column()
    for key, label in options:
        table.add_row(f"[{key}]", label)
    console.print(Panel(table, title=Text(title, style="title"), border_style="grey35",
                        expand=False, padding=(0, 2)))


def ask(prompt="›"):
    return console.input(f"[player]{prompt}[/player] ").strip()


def witness_card(witness):
    colour = WITNESS_COLOURS.get(witness.witness_id, "white")
    body = Text.assemble(
        (witness.role + "\n", "muted"),
        (witness.personality, "italic"),
    )
    console.print(Panel(body, title=Text(witness.name, style=f"bold {colour}"),
                        border_style=colour, expand=False, padding=(0, 2)))


def dialogue(witness, question, response):
    colour = WITNESS_COLOURS.get(witness.witness_id, "white")
    console.print()
    console.print(Text("YOU  ", style="player") + Text(question["player"], style="player"))
    console.print()
    console.print(Text(witness.name.split()[0].upper() + "  ", style=f"bold {colour}"), end="")
    typewriter(response["text"], style=colour)
    console.print()


def confrontation(witness, lines):
    """lines: list of ("player" | "witness", text) pairs."""
    colour = WITNESS_COLOURS.get(witness.witness_id, "white")
    section(f"Confronting {witness.name}")
    for speaker, text in lines:
        if speaker == "player":
            console.print(Text("YOU  ", style="player") + Text(text, style="player"))
        else:
            console.print(Text(witness.name.split()[0].upper() + "  ", style=f"bold {colour}"), end="")
            typewriter(text, style=colour)
        console.print()


def score_report(report):
    table = Table(title=Text("FINAL REPORT", style="title"), border_style="grey35")
    table.add_column("Category")
    table.add_column("Points", justify="right", style="evidence")
    for category, pts in report["points"].items():
        table.add_row(category.capitalize(), str(pts))
    table.add_row(Text("Total", style="bold"), Text(f"{report['total']} / {report['max']}", style="bold"))
    console.print(table)
    for line in report["feedback"]:
        console.print(f"  {line}", style="white" if line.startswith("Supported") else "muted")


def evidence_found(items):
    if not items:
        console.print("[muted]You search carefully, but find nothing new.[/muted]")
        return
    for e in items:
        body = Text(e.description + "\n\n", style="white")
        body.append("Establishes\n", style="bold")
        for line in e.establishes:
            body.append(f"  • {line}\n", style="white")
        body.append("Does not establish\n", style="bold muted")
        for line in e.does_not_establish:
            body.append(f"  • {line}\n", style="muted")
        console.print(Panel(body, title=Text(f"🔎 {e.evidence_id}  {e.name}", style="evidence"),
                            border_style="#e0a050", padding=(0, 2)))


def evidence_board(case):
    table = Table(title=Text("EVIDENCE BOARD", style="title"), border_style="grey35",
                  header_style="bold", show_lines=False)
    table.add_column("ID", style="evidence")
    table.add_column("Item")
    table.add_column("Location", style="muted")
    table.add_column("Category", style="muted")
    for e in case.evidence.values():
        if e.found:
            table.add_row(e.evidence_id, e.name, e.location, e.category)
        else:
            table.add_row("??", Text("— not yet found —", style="grey30"), "", "")
    console.print(table)


def notebook(case):
    table = Table(title=Text("DETECTIVE'S NOTEBOOK", style="title"), border_style="grey35",
                  show_header=False, expand=True)
    table.add_column("#", style="muted", width=3, justify="right")
    table.add_column("Entry")
    styles = {"note": "note", "evidence": "evidence", "statement": "white"}
    for i, entry in enumerate(case.notebook, 1):
        table.add_row(str(i), Text(entry["text"], style=styles.get(entry["kind"], "white")))
    console.print(table)


def info(message):
    console.print(f"[muted]{message}[/muted]")


def warn(message):
    console.print(f"[danger]{message}[/danger]")


def epilogue(lines):
    console.print()
    console.print(Rule(style="#c0392b"))
    for line in lines:
        typewriter(line, style="#d0d0d0", delay=TYPE_DELAY * 3)
        time.sleep(0.6 if sys.stdout.isatty() else 0)
    console.print(Rule(style="#c0392b"))
