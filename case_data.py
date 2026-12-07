"""
Times are stored as minutes after midnight (21:05 -> 1265) so they can be
compared and shifted with arithmetic. Use a helper to print them as "9:05 PM".

Each question has:
    id         unique string, e.g. "DAN_Q5"
    kind       "background" | "timeline" | "subject" | "confrontation"
    topic      short tag the testimony engine can match against a witness's
               concealed / sensitive topics
    player     what the detective says
    answer     the witness's base (written) account
    requires   evidence IDs that must ALL be found before the question appears
    time_fact  optional: the true time (in minutes) this answer is about.
               The engine can distort it based on memory_accuracy.

Each witness has:
    memory_accuracy  0.0-1.0. Low = may misreport times / details.
    conceals         topics the witness deliberately hides until confronted
    sensitive        topics that make the witness defensive / evasive
"""


def t(hour, minute):
    """Convert a 24-hour clock time to minutes after midnight."""
    return hour * 60 + minute


CASE_INFO = {
    "case_id": "001",
    "title": "The Last Photograph",
    "subtitle": "Case 001: The Whitmore Estate",
    "setting": "Whitmore Estate, northern England",
    "date": "October 24, 2026",
    "victim": "Arthur Whitmore, 67",
    # TWIST: the player character. Name is a placeholder; it must match the
    # signature on E12 so an attentive player can connect them on a replay.
    "detective": "Detective Inspector R. Marsh",
    "intro": (
        "Arthur Whitmore, a wealthy art collector, invited four guests to his "
        "isolated estate for a private announcement. He claimed to have found a "
        "photograph connected to the 1998 disappearance of photojournalist "
        "Edmund Vale. Before he could reveal it, Arthur was found dead in his "
        "study. The photograph is missing.\n\n"
        "Every witness is hiding something. Your job is to tell a lie from a "
        "mistaken memory."
    ),
}

LOCATIONS = ["Study", "Photography room", "Library", "Archive room"]

# ---------------------------------------------------------------------------
# GROUND TRUTH (what actually happened). The player never sees this directly.
# ---------------------------------------------------------------------------

TRUE_TIMELINE = [
    {"time": t(19, 30), "event_id": "ARRIVE",      "actor": None,       "text": "All four guests arrive at Whitmore Estate."},
    {"time": t(20, 0),  "event_id": "ANNOUNCE",    "actor": "Arthur",   "text": "Arthur announces he will reveal an important photograph later that evening."},
    {"time": t(20, 20), "event_id": "VIC_ARGUE",   "actor": "victoria", "text": "Victoria argues with Arthur in the study."},
    {"time": t(20, 35), "event_id": "ELE_ASK",     "actor": "eleanor",  "text": "Eleanor privately asks Arthur whether he intends to reveal the truth about 1998."},
    {"time": t(20, 50), "event_id": "THO_PHOTO",   "actor": "thomas",   "text": "Thomas enters the photography room to examine Edmund's old negatives."},
    {"time": t(21, 5),  "event_id": "DAN_ENTER",   "actor": "daniel",   "text": "Daniel enters the study with documents."},
    {"time": t(21, 18), "event_id": "MURDER",      "actor": "daniel",   "text": "Daniel kills Arthur with the bronze bookend."},
    {"time": t(21, 22), "event_id": "DAN_TAKE",    "actor": "daniel",   "text": "Daniel removes the photograph and envelope from the study."},
    {"time": t(21, 30), "event_id": "DAN_RETURN",  "actor": "daniel",   "text": "Daniel returns to the library."},
    {"time": t(21, 45), "event_id": "VIC_ASKS",    "actor": "victoria", "text": "Victoria asks where Arthur is."},
    {"time": t(22, 5),  "event_id": "BODY_FOUND",  "actor": "eleanor",  "text": "Eleanor discovers Arthur's body in the study."},
    {"time": t(22, 12), "event_id": "AUTHORITIES", "actor": None,       "text": "The authorities are contacted."},
    {"time": t(22, 45), "event_id": "POLICE",      "actor": None,       "text": "Police arrive at the estate."},
]

# The events the player must put in order in the final reconstruction.
# ---------------------------------------------------------------------------
# THE TWIST (revealed only in the epilogue, after scoring)
# The detective was DC R. Marsh in 1998, paid by Richard Whitmore to close
# Edmund's case as "theft and flight". Daniel's blow did not kill Arthur.
# Marsh "confirmed" the death, sealed the study, and finished it later.
# ---------------------------------------------------------------------------

HIDDEN_TIMELINE = [
    {"time": t(22, 47), "event_id": "DET_CONFIRM", "actor": "detective", "text": "The detective examines Arthur alone and declares him dead. The study is sealed; the ambulance is delayed by the storm."},
    {"time": t(3, 40),  "event_id": "DET_RETURN",  "actor": "detective", "text": "After Daniel's arrest, the detective returns to the sealed study. Arthur is breathing."},
    {"time": t(3, 44),  "event_id": "DET_KILL",    "actor": "detective", "text": "Arthur recognises the detective. The detective kills him."},
]

# Shown in the notebook from the very start. Reads as routine on a first play.
OPENING_NOTEBOOK = [
    "10:47 PM - Victim examined personally. Confirmed deceased.",
    "10:49 PM - Study sealed on my order. No one enters without me.",
    "10:52 PM - Ambulance delayed by the storm. Not required.",
]

EPILOGUE = [
    "Daniel Cross is led out in handcuffs. The storm has not let up.",
    "The house is quiet. You tell the constable at the door to take a break.",
    "You let yourself back into the study. You haven't looked at the body since you sealed the room.",
    "His chest is moving.",
    "Arthur Whitmore opens his eyes and looks at you for a long moment.",
    "\"Marsh,\" he whispers. \"You closed it. In ninety-eight. You signed it.\"",
    "The photograph was never going to ruin only Daniel.",
    "You pick up a cushion from the chair.",
    "...",
    "Time of death, the report will say, was 9:18 PM.",
    "Case 001: Closed.",
]

RECONSTRUCTION_EVENTS = ["DAN_ENTER", "MURDER", "DAN_TAKE", "DAN_RETURN"]

SOLUTION = {
    "murderer": "daniel",
    "motive": "M_FRAUD",
    "history": "H_ELEANOR_HELPED",
}

# Multiple-choice options for the final submission.
MOTIVE_OPTIONS = {
    "M_FRAUD":    "To stop Arthur exposing his fraudulent transactions and their link to his father's 1998 role.",
    "M_FAMILY":   "To protect the Whitmore family name and the planned art donation.",
    "M_REVENGE":  "Revenge for what happened to Edmund Vale.",
    "M_SILENCE":  "To keep her own role in Edmund's escape secret.",
}

HISTORY_OPTIONS = {
    "H_ELEANOR_HELPED": "Eleanor helped Edmund leave the estate; the official story that he stole photographs and fled was false. The photograph links the escape to the old trafficking records.",
    "H_EDMUND_THIEF":   "Edmund really did steal photographs and flee the estate alone.",
    "H_EDMUND_KILLED":  "Edmund was killed at the estate in 1998 and the photograph proves it.",
    "H_ARTHUR_HELPED":  "Arthur secretly helped Edmund escape to expose his own father.",
}

SCORING = {
    "murderer": 30,
    "motive": 20,
    "timeline": 25,
    "history": 15,
    "evidence": 10,
}

# ---------------------------------------------------------------------------
# EVIDENCE
# requires    = evidence ids and/or question ids (statements heard) that must
#               come first, so clues are found in a chain, not all at once.
#               (Added 2026-11-30 by Claude at Khachiun's request.)
# locked_text = what the player sees when clicking a clue that is still locked.
# ---------------------------------------------------------------------------

EVIDENCE = {
    "E01": {
        "name": "Bronze bookend with blood traces",
        "location": "Study",
        "description": "A heavy bronze bookend lies beside the desk. A small amount of blood is visible on one edge.",
        "establishes": [
            "Arthur suffered a serious head injury.",
            "The bookend is consistent with the object that caused it.",
            "It was likely moved or handled during the incident.",
        ],
        "does_not_establish": [
            "It does not identify the killer by itself.",
            "It does not prove who touched it last; it belonged in the study.",
        ],
        "category": "murder",
    },
    "E02": {
        "name": "Empty photograph frame",
        "location": "Study",
        "description": "A framed photograph is missing from the desk. The frame remains in place.",
        "establishes": [
            "A photograph was removed from the frame.",
            "The missing object was likely important to Arthur's announcement.",
        ],
        "does_not_establish": [
            "It does not establish who removed it.",
            "It does not prove it was removed during the murder rather than earlier.",
        ],
        "category": "concealment",
    },
    "E03": {
        "name": "Disturbed dust beneath the frame",
        "location": "Study",
        "description": "A clean rectangular outline is visible in the dust on the desk. The surrounding surface has not been cleaned.",
        "establishes": [
            "The framed photograph was removed recently.",
            "The frame was likely lifted from its usual position.",
        ],
        "does_not_establish": [
            "It does not identify who removed it.",
            "It does not establish the exact time of removal.",
        ],
        "category": "concealment",
    },
    "E04": {
        "name": "Torn correspondence envelope",
        "location": "Study",
        "description": (
            "A damaged envelope, partly concealed near the fireplace, holds fragments of "
            "correspondence about Edmund Vale. Readable fragments: \"the original negatives\", "
            "\"Peter Cross\", \"the photograph must be shown\", \"before the announcement\", "
            "\"...and the officer who closed it\"."
        ),
        "establishes": [
            "Arthur was preparing to reveal information connected to Edmund.",
            "Peter Cross was relevant to the historical investigation.",
            "The photograph was connected to a wider set of documents.",
        ],
        "does_not_establish": [
            "It does not prove Peter committed a crime without supporting evidence.",
            "It does not identify Daniel as the murderer.",
        ],
        "category": "motive",
    },
    "E05": {
        "name": "Original photographic negatives",
        "location": "Photography room",
        "description": (
            "Original negatives and contact sheets from Edmund's 1998 investigation. One image "
            "shows Eleanor helping Edmund leave the estate. A shipping crate appears in the "
            "background; its inventory code matches a record in Eleanor's ledger."
        ),
        "establishes": [
            "Edmund did not disappear without assistance.",
            "Eleanor was involved in helping him leave.",
            "The photograph connects the disappearance to the old collection records.",
        ],
        "does_not_establish": [
            "It does not reveal where Edmund went afterward.",
            "It does not prove he remained alive.",
            "It does not identify the 2026 murderer.",
        ],
        "category": "history",
        "requires": ['E04'],
        "locked_text": "Strips of old negatives cover the light table. Hundreds of them. You'd need to know what you were looking for.",
    },
    "E06": {
        "name": "Daniel's appointment notes",
        "location": "Library",
        "description": "A handwritten schedule shows a private meeting between Daniel and Arthur at 9:05 PM, marked \"documents — private\".",
        "establishes": [
            "Daniel had a reason to enter the study shortly before the murder.",
            "The meeting was not a routine public conversation.",
        ],
        "does_not_establish": [
            "It does not prove the meeting became violent.",
            "It does not prove Daniel stayed in the study until the murder.",
        ],
        "category": "opportunity",
        "requires": ['DAN_Q4'],
        "locked_text": 'Loose notes on a side table. Nothing ties them to anyone yet.',
    },
    "E07": {
        "name": "Thomas's camera records",
        "location": "Photography room",
        "description": (
            "Thomas's camera holds timestamped images placing him in the photography room around "
            "8:50 PM and again later. It does not record every minute of his movements."
        ),
        "establishes": [
            "Thomas was examining the collection.",
            "His stated activity in the photography room is partly supported.",
        ],
        "does_not_establish": [
            "It does not prove Thomas never left the room.",
            "It does not fully eliminate him as a suspect.",
        ],
        "category": "alibi",
    },
    "E08": {
        "name": "Eleanor's archive ledger",
        "location": "Archive room",
        "description": (
            "A 1998 inventory ledger recording the movement of paintings and shipping crates. One "
            "entry has the same crate code seen in the negatives. A handwritten note references Peter Cross."
        ),
        "establishes": [
            "Peter Cross was involved in the collection's recordkeeping.",
            "The old inventory system contained suspicious discrepancies.",
            "Eleanor had access to the records and could have helped Edmund.",
        ],
        "does_not_establish": [
            "It does not prove Eleanor took part in the trafficking.",
            "It does not establish that every discrepancy was fraudulent.",
        ],
        "category": "motive",
        "requires": ['E05'],
        "locked_text": "A thick inventory ledger full of crate codes. Without a code to look up, it's just numbers.",
    },
    "E09": {
        "name": "Daniel's transaction records",
        "location": "Library",
        "description": (
            "A folder of recent private transaction notes. Several entries use provenance "
            "references resembling the old Whitmore inventory system and link Daniel to private buyers."
        ),
        "establishes": [
            "Daniel had a financial motive to prevent Arthur's announcement.",
            "Daniel was involved in suspicious modern transactions.",
        ],
        "does_not_establish": [
            "It does not independently prove murder.",
            "It does not prove Daniel personally forged every document.",
        ],
        "category": "motive",
        "requires": ['E06'],
        "locked_text": "A leather folder of someone's private papers. You have no reason to open it yet.",
    },
    "E10": {
        "name": "Trace evidence on the frame and desk",
        "location": "Study",
        "description": "A partial handling trace on the photograph frame and nearby desk, consistent with Daniel having handled the frame.",
        "establishes": [
            "Daniel handled an object connected to the missing photograph.",
            "His claim that he never touched the frame is unreliable.",
        ],
        "does_not_establish": [
            "It does not prove he killed Arthur.",
            "Daniel's job gave him legitimate access to the study.",
        ],
        "category": "concealment",
        "requires": ['E02'],
        "locked_text": "Scuffs and smudges all over the desk. Until you know what was taken from it, you can't tell which marks matter.",
    },
    # TWIST CLUE: means nothing on a first play; the signature matches the
    # player's own name (CASE_INFO["detective"]).
    "E12": {
        "name": "1998 police case file",
        "location": "Archive room",
        "description": (
            "A thin police file on Edmund Vale's disappearance, filed among the estate's papers. "
            "Conclusion: \"Theft of property and voluntary flight. No further action.\" "
            "Signed: DC R. Marsh. The estate paid for a 'private security review' the same week."
        ),
        "establishes": [
            "The 1998 investigation was closed quickly.",
            "The Whitmore family had a relationship with the investigating officer.",
        ],
        "does_not_establish": ["It does not connect anyone to Arthur's death in 2026."],
        "category": "history",
        "requires": ['E04'],
        "locked_text": 'Boxes of old estate paperwork. Nothing points you to any of it yet.',
    },
    # Fills the Thomas Q4 design gap ("Thomas's letter"), written from the
    # Story Bible. Placeholder label removed 2026-11-30 for the final build.
    "E11": {
        "name": "Edmund's letter to his family",
        "location": "Photography room",
        "description": (
            "A worn letter among Thomas's things, written by Edmund Vale to his family. It says he "
            "has found something dangerous at Whitmore Estate."
        ),
        "establishes": ["Thomas has a personal connection to Edmund Vale."],
        "does_not_establish": ["It does not connect Thomas to Arthur's death."],
        "category": "identity",
        "requires": ['THO_Q2'],
        "locked_text": "A worn travel bag. Going through a guest's things needs a reason. Talk to its owner first.",
    },
}

# Evidence-to-Solution Matrix: conclusion -> evidence needed to support it.
CONCLUSIONS = {
    "photo_removed_recently":   {"text": "The photograph was removed recently.",                   "requires": ["E02", "E03"]},
    "photo_linked_to_edmund":   {"text": "The photograph was connected to Edmund.",               "requires": ["E04", "E05"]},
    "eleanor_helped_edmund":    {"text": "Eleanor helped Edmund leave.",                          "requires": ["E05", "E08"]},
    "peter_in_old_operation":   {"text": "Peter Cross was connected to the old operation.",       "requires": ["E04", "E08"]},
    "daniel_had_motive":        {"text": "Daniel had a reason to silence Arthur.",                "requires": ["E06", "E09"]},
    "daniel_handled_frame":     {"text": "Daniel handled the missing photograph's frame.",       "requires": ["E10"]},
    "daniel_had_opportunity":   {"text": "Daniel had an opportunity to kill Arthur.",             "requires": ["E06"]},
    "daniel_most_likely":       {"text": "Daniel is the most likely murderer.",                   "requires": ["E01", "E06", "E09", "E10"]},
}

# Final confrontation: every group must be satisfied.
# Each group is a list of alternatives; each alternative is a list of evidence IDs
# that must all be found. e.g. motive needs E09 AND (E04 OR E08).
CONFRONTATION_REQUIREMENTS = {
    "opportunity": [["E06"]],
    "motive":      [["E09", "E04"], ["E09", "E08"]],
    "concealment": [["E02", "E03", "E10"]],
}
# Also required: the player has heard Daniel's denial (DAN_Q4 and DAN_Q7).
CONFRONTATION_REQUIRED_QUESTIONS = ["DAN_Q4", "DAN_Q7"]

# ---------------------------------------------------------------------------
# WITNESSES
# ---------------------------------------------------------------------------

WITNESSES = {
    "victoria": {
        "name": "Victoria Whitmore",
        "age": 35,
        "role": "Art historian; Arthur's daughter",
        "personality": "Controlled, proud, defensive, precise about details that make her look credible.",
        "memory_accuracy": 0.9,
        "conceals": ["questionable_sale", "study_visit"],
        "sensitive": ["argument", "family_reputation"],
        "is_murderer": False,
        "questions": [
            {"id": "VIC_Q1", "kind": "background", "topic": "invitation", "requires": [],
             "player": "Why did your father invite you?",
             "answer": "He said he had found something connected to the old collection. He was being unusually dramatic about it. I assumed it was another attempt to control the family's reputation."},
            {"id": "VIC_Q2", "kind": "background", "topic": "family_reputation", "requires": [],
             "player": "Were you close to Arthur?",
             "answer": "Not particularly. We understood each other professionally, sometimes. Personally? No. He had a habit of deciding what everyone else was allowed to know."},
            {"id": "VIC_Q3", "kind": "timeline", "topic": "argument", "requires": [], "time_fact": t(20, 20),
             "player": "I heard you argued with Arthur around 8:20 PM. What happened?",
             "answer": "We disagreed about the collection. He wanted to make a public statement. I told him that he was going to damage more than his own reputation."},
            {"id": "VIC_Q4", "kind": "timeline", "topic": "study_visit", "requires": [],
             "player": "Did you go into Arthur's study that evening?",
             "answer": "Yes. Briefly. I wanted to see what documents he was preparing. I did not take anything."},
            {"id": "VIC_Q5", "kind": "subject", "topic": "desk_contents", "requires": [],
             "player": "What was on his desk?",
             "answer": "Several folders. A framed photograph. An envelope. I did not read everything."},
            {"id": "VIC_Q6", "kind": "subject", "topic": "photograph", "requires": ["E02"],
             "player": "Did you handle the framed photograph?",
             "answer": "No. I looked at it, but I didn't remove it."},
            {"id": "VIC_Q7", "kind": "confrontation", "topic": "questionable_sale", "requires": ["E09"],
             "player": "You seemed worried about his announcement. Why?",
             "answer": "Because the collection is not as clean as the public believes. Some transactions were poorly documented. I helped arrange one sale. I did not know the full history at the time."},
            {"id": "VIC_Q8", "kind": "confrontation", "topic": "accusation", "requires": [],
             "player": "You had an argument with him, and you had a reason to stop the announcement.",
             "answer": "I had a reason to be angry with him. That is not the same as killing him. I left the study long before he was found."},
        ],
    },
    "daniel": {
        "name": "Daniel Cross",
        "age": 42,
        "role": "Arthur's personal assistant (12 years)",
        "personality": "Calm, methodical, polite, careful with language. Answers technically while avoiding the point.",
        "memory_accuracy": 0.95,  # his memory is fine; his errors are deliberate
        "conceals": ["private_meeting", "frame", "transactions", "father", "murder"],
        "sensitive": ["photograph", "father", "transactions"],
        "is_murderer": True,
        "questions": [
            {"id": "DAN_Q1", "kind": "background", "topic": "employment", "requires": [],
             "player": "How long were you employed by Mr. Whitmore?",
             "answer": "Twelve years. I managed his appointments, correspondence, and much of the administrative work connected to the collection."},
            {"id": "DAN_Q2", "kind": "background", "topic": "invitation", "requires": [],
             "player": "Why did Arthur want you here?",
             "answer": "He needed assistance organizing some documents. I assumed it was related to the announcement."},
            {"id": "DAN_Q3", "kind": "subject", "topic": "photograph", "requires": [],
             "player": "What did you know about the photograph?",
             "answer": "Very little. Mr. Whitmore was private about these matters. I knew he had been reviewing old records, but he did not explain what he intended to show."},
            {"id": "DAN_Q4", "kind": "timeline", "topic": "private_meeting", "requires": [],
             "player": "When was your last conversation with him?",
             "answer": "Earlier in the evening. I delivered some paperwork. I returned to the library afterward."},
            {"id": "DAN_Q5", "kind": "confrontation", "topic": "private_meeting", "requires": ["E06"], "time_fact": t(21, 5),
             "player": "Arthur's appointment notes show a private meeting with you at 9:05 PM.",
             "answer": "Yes. I had forgotten the exact time. We discussed some administrative matters. The conversation was brief."},
            {"id": "DAN_Q6", "kind": "subject", "topic": "private_meeting", "requires": ["E06"],
             "player": "What did you bring him?",
             "answer": "Routine collection records. Nothing unusual."},
            {"id": "DAN_Q7", "kind": "subject", "topic": "frame", "requires": [],
             "player": "Did you touch the framed photograph on Arthur's desk?",
             "answer": "No. I had no reason to handle it."},
            {"id": "DAN_Q8", "kind": "confrontation", "topic": "father", "requires": ["E08"],
             "player": "Peter Cross appears in the 1998 inventory records. What was his involvement?",
             "answer": "My father worked in administration. He was responsible for paperwork, not the movement of paintings. I don't see why his name is relevant."},
            {"id": "DAN_Q9", "kind": "confrontation", "topic": "transactions", "requires": ["E09"],
             "player": "These records connect you to private transactions using questionable provenance references.",
             "answer": "Those documents are being taken out of context. Private art transactions are complicated. Mr. Whitmore understood that."},
            {"id": "DAN_Q10", "kind": "confrontation", "topic": "frame", "requires": ["E10"],
             "player": "You said you never handled the frame. The evidence indicates that you did.",
             "answer": "I worked in that study for twelve years. My fingerprints could be anywhere. That proves nothing."},
            {"id": "DAN_Q11", "kind": "confrontation", "topic": "transactions", "requires": ["E06", "E09", "E08"],
             "player": "Arthur had discovered your transactions. He was going to reveal them alongside the old records.",
             "answer": "He was threatening to destroy my career over documents he barely understood."},
        ],
        # Unlocked only when CONFRONTATION_REQUIREMENTS are met.
        "final_confrontation": [
            ("player", "You entered the study at 9:05 PM. You had a reason to silence Arthur. You handled the photograph frame, then claimed you had not. The photograph disappeared during the same period."),
            ("witness", "You have a collection of coincidences. Nothing more."),
            ("player", "The records connect your father to the original operation. Your transactions reuse the same false provenance references. Arthur had discovered the connection. You removed the photograph because it could expose you."),
            ("witness", "You don't understand what that photograph would have done."),
            ("player", "Then tell me."),
            ("witness", "He was going to put everything on me. My father had built that system. Arthur helped him maintain it. And now Arthur wanted to pretend he was the one who had finally found the courage to tell the truth."),
            ("player", "So you killed him."),
            ("witness", "I wanted him to stop. I didn't intend for it to happen like that."),
        ],
    },
    "thomas": {
        "name": "Thomas Reed",
        "age": 31,
        "role": "Freelance photographer",
        "personality": "Curious, observant, impulsive, emotionally invested. Notices visual details but jumps to conclusions.",
        "memory_accuracy": 0.6,  # 'may misremember the exact time he saw someone'
        "conceals": ["identity"],
        "sensitive": ["edmund", "photograph"],
        "is_murderer": False,
        "questions": [
            {"id": "THO_Q1", "kind": "background", "topic": "invitation", "requires": [],
             "player": "What brought you to Whitmore Estate?",
             "answer": "I was hired to photograph parts of the collection. Arthur wanted a record of some of the older pieces."},
            {"id": "THO_Q2", "kind": "background", "topic": "identity", "requires": [],
             "player": "Did you know Edmund Vale?",
             "answer": "Only through his work. I know his photographs."},
            {"id": "THO_Q3", "kind": "subject", "topic": "negatives", "requires": [],
             "player": "Why were you examining Edmund's photographs?",
             "answer": "Because they were important photographs. I wanted to understand how he documented the collection."},
            {"id": "THO_Q4", "kind": "confrontation", "topic": "identity", "requires": ["E11"],
             "player": "Your mother's letter mentions Edmund. Why did you hide this?",
             "answer": "Because I knew what would happen if I told Arthur. He would have thrown me out before I could see anything."},
            {"id": "THO_Q5", "kind": "subject", "topic": "edmund", "requires": ["E11"],
             "player": "What do you know about your father's disappearance?",
             "answer": "Not much. I was three. My mother kept one letter from him. He wrote that he had found something dangerous at Whitmore Estate. After that, nothing."},
            {"id": "THO_Q6", "kind": "subject", "topic": "photograph", "requires": ["E02"],
             "player": "Would you have taken the photograph if you had found it?",
             "answer": "I wanted to see it. I wanted to know whether it showed my father. But I didn't take anything from Arthur's study."},
            {"id": "THO_Q7", "kind": "timeline", "topic": "whereabouts", "requires": [], "time_fact": t(21, 15),
             "player": "Where were you when Arthur was killed?",
             "answer": "I was around the photography room. I was looking at the negatives. I remember hearing someone moving in the hallway, but I didn't see their face clearly."},
            {"id": "THO_Q8", "kind": "timeline", "topic": "hallway", "requires": [], "time_fact": t(21, 22),
             "player": "Can you identify the person?",
             "answer": "Not with certainty. I remember someone carrying papers. I thought it was Daniel, but I was distracted."},
            {"id": "THO_Q9", "kind": "subject", "topic": "negatives", "requires": ["E05"],
             "player": "Did you find anything important in the old photographs?",
             "answer": "One of the images looked like my father. I couldn't be certain from the negative alone. There was another person with him."},
            # Fills the E07 design gap. Dialogue DRAFTED BY CLAUDE (2026-11-26).
            # TODO (Khachiun): rewrite this line in your own voice. See AI_USE.md.
            {"id": "THO_Q10", "kind": "subject", "topic": "whereabouts", "requires": ["E07"], "time_fact": t(21, 22),
             "player": "Your camera puts you in the photography room at 8:50 and again later. Where were you in between?",
             "answer": "I stepped out once, only into the hallway. That's when I saw someone carrying papers toward the library. I wasn't watching the clock."},
        ],
    },
    "eleanor": {
        "name": "Eleanor Shaw",
        "age": 64,
        "role": "Retired archivist (worked at the estate in 1998)",
        "personality": "Patient, reserved, observant, careful. Remembers history well but avoids her own involvement.",
        "memory_accuracy": 0.85,
        "conceals": ["escape", "ledger"],
        "sensitive": ["edmund", "1998"],
        "is_murderer": False,
        "questions": [
            {"id": "ELE_Q1", "kind": "background", "topic": "invitation", "requires": [],
             "player": "Why did you accept Arthur's invitation?",
             "answer": "He said he had found something from the old archive. I wanted to know what he intended to do with it."},
            {"id": "ELE_Q2", "kind": "background", "topic": "edmund", "requires": [],
             "player": "You worked here in 1998. Did you know Edmund?",
             "answer": "Yes. He was a photographer. He spent a great deal of time documenting the collection."},
            {"id": "ELE_Q3", "kind": "subject", "topic": "1998", "requires": [],
             "player": "What do you remember about the night Edmund disappeared?",
             "answer": "There was a great deal of confusion. Mr. Whitmore's father was furious. Documents went missing. People were told not to discuss the matter."},
            {"id": "ELE_Q4", "kind": "subject", "topic": "1998", "requires": [],
             "player": "The official story says Edmund stole photographs and fled. Is that true?",
             "answer": "That was the story the family wanted people to believe."},
            {"id": "ELE_Q5", "kind": "confrontation", "topic": "escape", "requires": ["E05"],
             "player": "This negative shows you helping Edmund leave the estate.",
             "answer": "Then Arthur finally found it."},
            {"id": "ELE_Q6", "kind": "subject", "topic": "escape", "requires": ["E05"],
             "player": "Why did you help Edmund leave?",
             "answer": "Because he had discovered what Richard Whitmore was doing. He had evidence. I knew what would happen if Richard found it."},
            {"id": "ELE_Q7", "kind": "confrontation", "topic": "ledger", "requires": ["E08"],
             "player": "The inventory ledger contains Peter Cross's name. What was his role?",
             "answer": "He handled the records. He knew which paintings had been moved and which documents needed to be changed. Richard gave the orders, but Peter made the paperwork appear legitimate."},
            {"id": "ELE_Q8", "kind": "subject", "topic": "escape", "requires": ["E05"],
             "player": "Do you know where Edmund went?",
             "answer": "No. He planned to leave and contact people he trusted. I helped him get out of the estate. I never saw him again."},
            {"id": "ELE_Q9", "kind": "subject", "topic": "escape", "requires": ["E05"],
             "player": "Why did you never tell anyone?",
             "answer": "I was afraid. Richard was powerful, and I had helped Edmund. I thought that if I spoke, I would be accused of helping him steal the collection. I told myself that keeping quiet was the safest way to protect the truth."},
            {"id": "ELE_Q10", "kind": "subject", "topic": "arthur_intent", "requires": [],
             "player": "What did Arthur want from you tonight?",
             "answer": "He wanted to know whether I would confirm what the photograph showed. He wanted to reveal part of the truth, but I don't think he intended to admit everything he had done."},
            # TWIST CLUE: always available, easy to skip.
            {"id": "ELE_Q11", "kind": "background", "topic": "detective", "requires": [],
             "player": "You keep looking at me. Is something wrong?",
             "answer": "Forgive me. You remind me of someone. A young officer came to the estate after Edmund disappeared. Asked very few questions. Left very quickly."},
        ],
    },
}

# Witness Contradiction Matrix: the pairs the player can flag as contradictions.
# admission = what the witness says once the lie is proven (pressure feature,
# DRAFTED BY CLAUDE 2026-11-30).
# TODO (Khachiun): rewrite the five admission lines below, and Daniel's
# final_confrontation lines and THO_Q10, in your own voice.
# statement = question ID whose answer is the false/incomplete claim.
CONTRADICTIONS = [
    {"id": "C_VIC_STUDY",   "witness": "victoria", "statement": "VIC_Q4",  "evidence": ["E02"],
     "inference": "She concealed the details of her visit, not the murder.",
     "admission": "Fine. I went in to find the sale papers with my name on them. The photograph was still in its frame when I left. I didn't want anyone to know I had been looking."},
    {"id": "C_DAN_MEETING", "witness": "daniel",   "statement": "DAN_Q4",  "evidence": ["E06"],
     "inference": "His timeline is incomplete.",
     "admission": "Yes. I met him at 9:05. He asked me to bring the transaction files. I left it out because I knew how it would look."},
    {"id": "C_DAN_FRAME",   "witness": "daniel",   "statement": "DAN_Q7",  "evidence": ["E10"],
     "inference": "He is concealing his actions in the study.",
     "admission": "I picked the frame up. He pushed it across the desk at me and asked if I recognised the crate. I put it down again. That is all."},
    {"id": "C_THO_EDMUND",  "witness": "thomas",   "statement": "THO_Q2",  "evidence": ["E11", "E05"],
     "inference": "He concealed his identity to gain access.",
     "admission": "Edmund Vale was my father. I took this job so I could get into the house. I wanted to see that photograph before Arthur could twist it."},
    {"id": "C_ELE_EDMUND",  "witness": "eleanor",  "statement": "ELE_Q3",  "evidence": ["E05", "E08"],
     "inference": "She concealed her role in the escape.",
     "admission": "I was there that night. I walked Edmund to the service gate with his negatives hidden in a crate. I have told the confusion story for twenty-eight years."},
]
