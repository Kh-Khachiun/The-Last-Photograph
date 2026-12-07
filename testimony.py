"""
testimony.py — the testimony engine (the computational core).

Idea : take a witness's base answer and transform it
using the witness's attributes:
    - memory_accuracy -> may report a time slightly wrong (honest mistake)
    - conceals        -> deliberately deflects until the right evidence is found
    - sensitive       -> answer gets a defensive / evasive framing

Keep mistakes (memory) and lies (concealment) as SEPARATE rules: that
distinction is the whole theme of the game.

Walkthrough of how one answer is built (build_response):
    1. LIE RULE      is_concealing()       -> is the witness hiding this topic?
    2. MISTAKE RULE  distort_time()        -> if the question is about a time,
                                              how well do they remember it?
    3. TONE RULE     apply_defensiveness() -> does the topic make them defensive?
    The result is a dict so the game can later explain WHY an answer was off.
"""

# Biggest time error (in minutes) for a witness with memory_accuracy = 0.0.
# memory 0.6 -> up to 20 min off, memory 0.95 -> up to about 2 min off.
MAX_TIME_ERROR = 50

# Openers a witness uses when a question touches a sensitive topic.
DEFENSIVE_OPENERS = [
    "Why does that matter?",
    "I don't see what that has to do with anything.",
    "If you must know...",
    "I've already told you what I know.",
]


def format_time(minutes):
    """1265 -> '9:05 PM'."""
    minutes = minutes % (24 * 60)          # wrap past midnight, e.g. 1450 -> 12:10 AM
    hour, minute = divmod(minutes, 60)
    suffix = "AM" if hour < 12 else "PM"
    hour = hour % 12
    if hour == 0:                          # 0:xx and 12:xx both show as 12
        hour = 12
    return f"{hour}:{minute:02d} {suffix}"


def distort_time(true_minutes, memory_accuracy, rng, error_scale=1.0):
    """
    MISTAKE RULE (honest error, not a lie).

    Return a remembered time. Perfect memory returns the true time;
    lower accuracy allows a bigger random offset.

    error_scale reduces the maximum error for witnesses who have
    previously been caught lying.
    """
    if not 0.0 <= memory_accuracy <= 1.0:
        raise ValueError(f"memory_accuracy must be 0-1, got {memory_accuracy}")
    if not 0.0 <= error_scale <= 1.0:
        raise ValueError(f"error_scale must be 0-1, got {error_scale}")

    max_error = round((1 - memory_accuracy) * MAX_TIME_ERROR * error_scale)

    if max_error == 0:
        return true_minutes

    offset = rng.randint(-max_error, max_error)
    remembered = true_minutes + offset

    # People remember "about 9:10", not "9:13".
    return round(remembered / 5) * 5


def is_concealing(witness, question, found_evidence):
    """
    LIE RULE (deliberate, not a mistake).

    True if this question touches a concealed topic the player can't yet prove.
    "Proof" for a topic = the evidence that unlocks this witness's
    confrontation question(s) on that topic. Until the player has ALL of the
    evidence for at least one of them, the witness keeps the cover story.
    """
    topic = question["topic"]
    if topic not in witness.conceals:
        return False
    for q in witness.questions:
        if q["kind"] == "confrontation" and q["topic"] == topic and q.get("requires"):
            if all(e in found_evidence for e in q["requires"]):
                return False               # the player can prove it
    return True


def apply_defensiveness(text, witness, question, rng):
    """
    TONE RULE: if the topic is sensitive for this witness, put an evasive
    opener in front of the answer. Otherwise return the text unchanged.
    """
    if question["topic"] not in witness.sensitive:
        return text
    opener = rng.choice(DEFENSIVE_OPENERS)
    return f"{opener} {text}"


def build_response(witness, question, found_evidence, rng):
    """
    Combine the rules above into the final answer.
    Returns a dict, not just text, so the notebook can record why:
        {"text": ..., "distorted": bool, "concealed": bool, "time": int or None}
    """
    text = question["answer"]              # the written base line

    # 1. Lie rule. The written base line for a concealed topic IS the cover
    #    story, so the text stays the same; we only record that it is a lie.
    #    Once the player has proof, the witness counts the topic as revealed.
    concealed = is_concealing(witness, question, found_evidence)
    if not concealed and question["topic"] in witness.conceals:
        witness.revealed.add(question["topic"])

    # 2. Mistake rule. Only questions with a time_fact are about a time.
    remembered = None
    distorted = False
    if "time_fact" in question:
        # Witnesses who have been caught lying become more careful.
        error_scale = 0.5 if witness.caught > 0 else 1.0

        remembered = distort_time(
            question["time_fact"],
            witness.memory_accuracy,
            rng,
            error_scale
        )

        distorted = remembered != question["time_fact"]
        text = f"{text} It must have been around {format_time(remembered)}."

    # 3. Tone rule.
    text = apply_defensiveness(text, witness, question, rng)

    return {"text": text, "distorted": distorted, "concealed": concealed,
            "time": remembered}
