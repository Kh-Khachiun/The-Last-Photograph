
from itertools import combinations


def score_murderer(choice, solution):
    """Return 1.0 if choice equals solution["murderer"], else 0.0."""
    if choice == solution["murderer"]:
        return 1.0
    return 0.0


def score_motive(choice, solution):
    """Return 1.0 if choice equals solution["motive"], else 0.0."""
    if choice == solution["motive"]:
        return 1.0
    return 0.0


def score_history(choice, solution):
    """Return 1.0 if choice equals solution["history"], else 0.0."""
    if choice == solution["history"]:
        return 1.0
    return 0.0


def score_timeline(player_order, correct_order):
    """
    Partial credit by PAIRS.
    Return right_pairs / total_pairs.

    Raise ValueError if player_order has repeated events
    or does not contain exactly the same events.
    """
    if len(player_order) != len(set(player_order)):
        raise ValueError("Player order contains repeated events")

    if len(player_order) != len(correct_order) or set(player_order) != set(correct_order):
        raise ValueError("Player order must contain exactly the correct events")

    total_pairs = 0
    right_pairs = 0

    for event_a, event_b in combinations(correct_order, 2):
        total_pairs += 1

        if player_order.index(event_a) < player_order.index(event_b):
            right_pairs += 1

    if total_pairs == 0:
        return 1.0

    return right_pairs / total_pairs


def supported_conclusions(found_evidence, conclusions):
    """
    Return two lists: supported and unsupported conclusion IDs.
    """
    supported = []
    unsupported = []

    found_evidence = set(found_evidence)

    for cid, conclusion in conclusions.items():
        required = conclusion["requires"]

        if all(evidence in found_evidence for evidence in required):
            supported.append(cid)
        else:
            unsupported.append(cid)

    return supported, unsupported


def score_evidence(found_evidence, conclusions):
    """Fraction of conclusions that are supported (0.0 to 1.0)."""
    supported, unsupported = supported_conclusions(found_evidence, conclusions)

    total = len(supported) + len(unsupported)

    if total == 0:
        return 1.0

    return len(supported) / total


def evaluate(submission, case):
    """
    Evaluate the player's submission and return points, total, max, feedback.
    """
    required_keys = ["murderer", "motive", "history", "timeline"]

    for key in required_keys:
        if key not in submission:
            raise ValueError("Missing submission key: " + key)

    solution = case.data.SOLUTION
    scoring = case.data.SCORING
    conclusions = case.data.CONCLUSIONS

    points = {}
    feedback = []

    points["murderer"] = round(
        score_murderer(submission["murderer"], solution) * scoring["murderer"]
    )

    points["motive"] = round(
        score_motive(submission["motive"], solution) * scoring["motive"]
    )

    points["history"] = round(
        score_history(submission["history"], solution) * scoring["history"]
    )

    points["timeline"] = round(
        score_timeline(submission["timeline"], case.data.RECONSTRUCTION_EVENTS) * scoring["timeline"]
    )

    points["evidence"] = round(
        score_evidence(case.found_evidence, conclusions) * scoring["evidence"]
    )

    supported, unsupported = supported_conclusions(
        case.found_evidence, conclusions
    )

    for cid in supported:
        feedback.append("Supported: " + conclusions[cid]["text"])

    for cid in unsupported:
        missing = [
            evidence
            for evidence in conclusions[cid]["requires"]
            if evidence not in case.found_evidence
        ]

        feedback.append(
            "Not proven: " + conclusions[cid]["text"]
            + " (missing " + ", ".join(missing) + ")"
        )

    total = sum(points.values())
    maximum = sum(scoring.values())

    return {
        "points": points,
        "total": total,
        "max": maximum,
        "feedback": feedback
    }
