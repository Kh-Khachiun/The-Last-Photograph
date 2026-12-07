import case_data
import scoring_mine as scoring   
import ui
from models import Case


def choose(title, options):
    
    keys = {k for k, _ in options}
    while True:
        ui.menu(title, options)
        answer = ui.ask().lower()
        if answer in keys:
            return answer
        ui.warn(f"'{answer}' isn't an option. Try again.")


def search(case):
    opts = [(str(i), loc) for i, loc in enumerate(case.locations, 1)] + [("b", "Back")]
    pick = choose("Where do you search?", opts)
    if pick == "b":
        return
    location = case.locations[int(pick) - 1]
    ui.section(location)
    ui.evidence_found(case.search_location(location))


def interview(case):
    wids = list(case.witnesses)
    opts = [(str(i), case.witnesses[w].name) for i, w in enumerate(wids, 1)] + [("b", "Back")]
    pick = choose("Who do you want to speak to?", opts)
    if pick == "b":
        return
    witness = case.witnesses[wids[int(pick) - 1]]
    ui.section("Interview")
    ui.witness_card(witness)
    while True:
        questions = witness.available_questions(case.found_evidence)
        opts = []
        for i, q in enumerate(questions, 1):
            asked = "  ✓" if q["id"] in witness.established else ""
            opts.append((str(i), q["player"] + asked))
        opts.append(("b", "End interview"))
        pick = choose(f"Question {witness.name.split()[0]}", opts)
        if pick == "b":
            return
        question = questions[int(pick) - 1]
        response = case.interview(witness.witness_id, question["id"])
        ui.dialogue(witness, question, response)


def flag_contradiction(case):
    """Player picks a statement they heard, then cites evidence against it."""
    statements = [n for n in case.notebook if n["kind"] == "statement" and not n.get("admitted")]
    if not statements:
        ui.warn("You haven't taken any statements yet.")
        return
    opts = [(str(i), n["text"][:70]) for i, n in enumerate(statements, 1)] + [("b", "Back")]
    pick = choose("Which statement is wrong?", opts)
    if pick == "b":
        return
    statement = statements[int(pick) - 1]
    found = sorted(case.found_evidence)
    if not found:
        ui.warn("You have no evidence to cite yet.")
        return
    ui.info("Evidence you have: " + ", ".join(found))
    typed = ui.ask("Cite evidence IDs (e.g. E05,E11) ›")
    evidence_ids = [e.strip().upper() for e in typed.split(",") if e.strip()]
    try:
        result = case.check_contradiction(statement["question"], evidence_ids)
    except ValueError as err:
        ui.warn(str(err))
        return
    if result is None:
        ui.warn("That evidence doesn't contradict this statement.")
        return
    ui.info(f"Contradiction confirmed: {result['inference']}")
    admission = case.press(result)          # pressure: the witness admits it
    if admission:
        ui.dialogue(case.witnesses[result["witness"]], {"player": "Explain this."}, {"text": admission})


def confront(case):
    """The final confrontation with Daniel, once the case is strong enough."""
    if not case.can_confront():
        ui.warn("You don't have enough yet. You need opportunity, motive and "
                "concealment, and you need to have heard Daniel's denials.")
        return
    ui.confrontation(case.witnesses["daniel"], case.witnesses["daniel"].final_confrontation)


def ask_timeline(case):
    """Show the reconstruction events shuffled; player types the order, e.g. 3,1,2,4."""
    events = {e["event_id"]: e["text"] for e in case.data.TRUE_TIMELINE}
    shuffled = list(case.data.RECONSTRUCTION_EVENTS)
    case.rng.shuffle(shuffled)
    ui.section("Put these events in order")
    for i, event_id in enumerate(shuffled, 1):
        ui.info(f"  {i}. {events[event_id]}")
    while True:
        typed = ui.ask("Order, earliest first (e.g. 3,1,2,4) ›")
        try:
            picks = [int(x) for x in typed.split(",")]
            order = [shuffled[p - 1] for p in picks if p >= 1]
            scoring.score_timeline(order, case.data.RECONSTRUCTION_EVENTS)  # validates
            return order
        except (ValueError, IndexError):
            ui.warn(f"Type each number 1-{len(shuffled)} exactly once, separated by commas.")


def submit_reconstruction(case):
    """Final submission. Returns True if the game should end."""
    ui.section("Final reconstruction")
    wids = list(case.witnesses)
    opts = [(str(i), case.witnesses[w].name) for i, w in enumerate(wids, 1)] + [("b", "Not yet")]
    pick = choose("Who killed Arthur Whitmore?", opts)
    if pick == "b":
        return False
    murderer = wids[int(pick) - 1]
    motive_ids = list(case.data.MOTIVE_OPTIONS)
    pick = choose("Why?", [(str(i), case.data.MOTIVE_OPTIONS[m]) for i, m in enumerate(motive_ids, 1)])
    motive = motive_ids[int(pick) - 1]
    history_ids = list(case.data.HISTORY_OPTIONS)
    pick = choose("What really happened in 1998?",
                  [(str(i), case.data.HISTORY_OPTIONS[h]) for i, h in enumerate(history_ids, 1)])
    history = history_ids[int(pick) - 1]
    timeline = ask_timeline(case)
    report = scoring.evaluate({"murderer": murderer, "motive": motive,
                               "history": history, "timeline": timeline}, case)
    ui.score_report(report)
    if murderer == case.data.SOLUTION["murderer"]:
        ui.epilogue(case.data.EPILOGUE)      # the twist, only after a correct arrest
    else:
        ui.info("The wrong person is arrested. The real story stays buried.")
    return True


def main():
    case = Case(case_data, seed=None)
    ui.title_screen(case.info)
    while True:
        pick = choose("Investigation", [
            ("1", "Search a location"),
            ("2", "Interview a witness"),
            ("3", "Review notebook"),
            ("4", "Evidence board"),
            ("5", "Flag a contradiction"),
            ("6", "Confront a suspect"),
            ("7", "Submit final reconstruction"),
            ("0", "Quit"),
        ])
        if pick == "1":
            search(case)
        elif pick == "2":
            interview(case)
        elif pick == "3":
            ui.notebook(case)
        elif pick == "4":
            ui.evidence_board(case)
        elif pick == "5":
            flag_contradiction(case)
        elif pick == "6":
            confront(case)
        elif pick == "7":
            if submit_reconstruction(case):
                return
        elif pick == "0":
            ui.info("You close the notebook.")
            return


if __name__ == "__main__":
    main()
