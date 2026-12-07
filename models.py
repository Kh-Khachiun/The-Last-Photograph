import random
import re

import testimony

EVIDENCE_ID_PATTERN = re.compile(r"^E\d{2}$")


class Evidence:
    def __init__(self, evidence_id, name, location, description,
                 establishes, does_not_establish, category, requires=(), locked_text=""):
        if not EVIDENCE_ID_PATTERN.match(evidence_id):
            raise ValueError(f"Bad evidence id: {evidence_id!r} (expected e.g. 'E01')")
        self.evidence_id = evidence_id
        self.name = name
        self.location = location
        self.description = description
        self.establishes = list(establishes)
        self.does_not_establish = list(does_not_establish)
        self.category = category
        self.requires = list(requires)      # evidence ids / question ids needed first
        self.locked_text = locked_text
        self.found = False

    def discover(self):
        """Mark the clue as found. Returns True if it was newly found."""
        if self.found:
            return False
        self.found = True
        return True

    def __str__(self):
        return f"{self.evidence_id} - {self.name} ({self.location})"


class Witness:
    """A character the player can interview."""

    def __init__(self, witness_id, name, role, personality,
                 memory_accuracy, conceals, sensitive, questions,
                 final_confrontation=None):
        if not 0.0 <= memory_accuracy <= 1.0:
            raise ValueError(f"{name}: memory_accuracy must be 0-1, got {memory_accuracy}")
        self.witness_id = witness_id
        self.name = name
        self.role = role
        self.personality = personality
        self.memory_accuracy = memory_accuracy
        self.conceals = set(conceals)
        self.sensitive = set(sensitive)
        self.questions = list(questions)
        self.questions_by_id = {q["id"]: q for q in self.questions}
        if len(self.questions_by_id) != len(self.questions):
            raise ValueError(f"{name}: duplicate question ids")
        self.final_confrontation = final_confrontation or []
        self.established = {}   # question_id -> response dict already given
        self.revealed = set()   # topics the witness has admitted to
        self.caught = 0         # how many of their lies have been proven

    def is_unlocked(self, question, found_evidence):
        return all(e in found_evidence for e in question.get("requires", []))

    def available_questions(self, found_evidence):
        """Questions whose `requires` are all in found_evidence."""
        return [q for q in self.questions if self.is_unlocked(q, found_evidence)]

    def answer_question(self, question_id, found_evidence, rng):
        """
        Return a response dict: {"text", "distorted", "concealed"}.
        Same question twice -> same stored answer (design rule).
        """
        if question_id not in self.questions_by_id:
            raise KeyError(f"{self.name} has no question {question_id!r}")
        question = self.questions_by_id[question_id]
        if not self.is_unlocked(question, found_evidence):
            raise ValueError(f"{question_id} is locked: needs {question['requires']}")
        if question_id in self.established:
            return self.established[question_id]

        response = testimony.build_response(self, question, found_evidence, rng)

        self.established[question_id] = response
        return response


    def admit(self, question_id, admission):
        """
        PRESSURE RULE (added 2026-11-30, written by Claude): once a lie is
        proven, the stored cover story is replaced by an admission. Asking
        the question again now returns the truth. Returns the new response.
        """
        if question_id not in self.questions_by_id:
            raise KeyError(f"{self.name} has no question {question_id!r}")
        topic = self.questions_by_id[question_id]["topic"]
        self.revealed.add(topic)
        self.caught += 1
        response = {"text": admission, "distorted": False, "concealed": False,
                    "time": None, "admitted": True}
        self.established[question_id] = response
        return response


class Case:
    def __init__(self, case_data, seed=None):
        self.data = case_data
        self.info = case_data.CASE_INFO
        self.rng = random.Random(seed)
        self.evidence = {
            eid: Evidence(eid, **fields) for eid, fields in case_data.EVIDENCE.items()
        }
        self.witnesses = {}
        for wid, w in case_data.WITNESSES.items():
            self.witnesses[wid] = Witness(
                wid, w["name"], w["role"], w["personality"], w["memory_accuracy"],
                w["conceals"], w["sensitive"], w["questions"],
                w.get("final_confrontation"),
            )
        self.locations = list(case_data.LOCATIONS)
        self.confirmed = set()   # ids of contradictions the player has proven
        # Notebook entries: dicts with "kind" ("note" | "statement" | "evidence").
        self.notebook = [{"kind": "note", "text": line} for line in case_data.OPENING_NOTEBOOK]
        self._check_references()

    def _check_references(self):
        """Fail fast if case data points at evidence or questions that don't exist."""
        for w in self.witnesses.values():
            for q in w.questions:
                for e in q.get("requires", []):
                    if e not in self.evidence:
                        raise ValueError(f"{q['id']} requires unknown evidence {e}")
        all_questions = {q["id"] for w in self.witnesses.values() for q in w.questions}
        for e in self.evidence.values():
            for r in e.requires:
                if r not in self.evidence and r not in all_questions:
                    raise ValueError(f"{e.evidence_id} requires unknown item {r!r}")
        for loc in {e.location for e in self.evidence.values()}:
            if loc not in self.locations:
                raise ValueError(f"Evidence location {loc!r} is not in LOCATIONS")

    @property
    def found_evidence(self):
        return {eid for eid, e in self.evidence.items() if e.found}

    def can_find(self, evidence_id):
        """
        CLUE CHAIN (added 2026-11-30, written by Claude): a clue can only be
        found once everything in its `requires` is done: each entry is either
        an evidence id that must be found or a question id that must be heard.
        """
        found = self.found_evidence
        return all(r in found or self.heard_statement(r) for r in self.evidence[evidence_id].requires)

    def search_location(self, location):
        """Discover every clue in a location that can be found now; return the new ones."""
        if location not in self.locations:
            raise ValueError(f"Unknown location: {location!r}")
        new = []
        progress = True
        while progress:                     # one clue can unlock another in the same room
            progress = False
            for e in self.evidence.values():
                if e.location == location and not e.found and self.can_find(e.evidence_id):
                    e.discover()
                    new.append(e)
                    progress = True
        for e in new:
            self.notebook.append({"kind": "evidence", "text": f"Found {e}"})
        return new

    def inspect(self, evidence_id):
        
        if evidence_id not in self.evidence:
            raise KeyError(f"Unknown evidence: {evidence_id!r}")
        item = self.evidence[evidence_id]
        if not item.found and not self.can_find(evidence_id):
            return None
        if item.discover():
            self.notebook.append({"kind": "evidence", "text": f"Found {item}"})
        return item

    def case_strength(self):
        """Which confrontation groups (opportunity, motive, concealment) are met."""
        found = self.found_evidence
        return {group: any(all(e in found for e in alt) for alt in alternatives)
                for group, alternatives in self.data.CONFRONTATION_REQUIREMENTS.items()}

    def interview(self, witness_id, question_id):
        """Ask a question, log the answer to the notebook, return the response dict."""
        if witness_id not in self.witnesses:
            raise KeyError(f"Unknown witness: {witness_id!r}")
        witness = self.witnesses[witness_id]
        first_time = question_id not in witness.established
        response = witness.answer_question(question_id, self.found_evidence, self.rng)
        if first_time:
            self.notebook.append({
                "kind": "statement", "witness": witness_id, "question": question_id,
                "text": f"{witness.name}: \"{response['text']}\"",
            })
        return response

    # ------------------------------------------------------------------
    # Reasoning checks (written by Claude 2026-11-26, see AI_USE.md).
    # ------------------------------------------------------------------

    def heard_statement(self, statement_id):
        """True if any witness has already answered this question."""
        return any(statement_id in w.established for w in self.witnesses.values())

    def check_contradiction(self, statement_id, evidence_ids):
        
        # Defensive check: the player can only cite evidence that exists.
        for e in evidence_ids:
            if e not in self.evidence:
                raise ValueError(f"Unknown evidence id: {e!r}")
        # Rule 1: you can't call out a statement you never heard.
        if not self.heard_statement(statement_id):
            return None
        cited = set(evidence_ids)
        for entry in self.data.CONTRADICTIONS:
            if entry["statement"] != statement_id:
                continue
            needed = set(entry["evidence"])
            # Rule 2: the player must cite ALL the evidence for this
            # contradiction (extra items are allowed) ...
            # Rule 3: ... and must actually have found every one of them.
            if needed <= cited and needed <= self.found_evidence:
                return entry
        return None

    def press(self, contradiction):
        
        if contradiction["id"] in self.confirmed:
            return None
        self.confirmed.add(contradiction["id"])
        witness = self.witnesses[contradiction["witness"]]
        admission = contradiction.get("admission")
        self.notebook.append({"kind": "note",
                              "text": f"Contradiction ({contradiction['id']}): {contradiction['inference']}"})
        if admission:
            witness.admit(contradiction["statement"], admission)
            self.notebook.append({"kind": "statement", "witness": witness.witness_id,
                                  "question": contradiction["statement"], "admitted": True,
                                  "text": f"{witness.name} (admits): \"{admission}\""})
        return admission

    def can_confront(self):
        """True if CONFRONTATION_REQUIREMENTS and CONFRONTATION_REQUIRED_QUESTIONS are met."""
        found = self.found_evidence
        # Each group (opportunity, motive, concealment) is a list of
        # alternatives; a group is met if ANY alternative is fully found.
        for alternatives in self.data.CONFRONTATION_REQUIREMENTS.values():
            if not any(all(e in found for e in alt) for alt in alternatives):
                return False
        # The player must also have heard the denials they are challenging.
        return all(self.heard_statement(q) for q in self.data.CONFRONTATION_REQUIRED_QUESTIONS)
