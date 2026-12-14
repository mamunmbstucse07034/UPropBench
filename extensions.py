import math
import random
import prop_lib as prop

def make_balanced_task(task, rng):
    if len(task["terms"]) == 1:
        return task

    vals = task["vals"]
    gradients = {
        key: task["terms"][key] / task["uncs"][key]
        for key in vals
    }

    # Keep the target near the original uncertainty scale where possible.
    # Cap the target so the +/-20% jitter respects a 4% pre-rounding limit.
    target = min(
        task["u_gum"] / math.sqrt(len(vals)),
        min(0.04 * vals[key] * gradients[key] / 1.2 for key in vals),
    )
    uncs = {
        key: prop.sig2(target * rng.uniform(0.8, 1.2) / gradients[key])
        for key in vals
    }
    terms = {key: gradients[key] * uncs[key] for key in vals}

    fmt = {key: f"{value:g}" for key, value in vals.items()}
    fmt.update({f"u{key}": f"{value:g}" for key, value in uncs.items()})

    return {
        **task,
        "text": prop.FAM[task["family"]][0].format(**fmt),
        "uncs": uncs,
        "terms": terms,
        "u_gum": math.sqrt(sum(term ** 2 for term in terms.values())),
        "rel_max": max(uncs[key] / vals[key] for key in vals),
    }

# CELL 18: Test whether cylinder volume separates Q and S

from types import FunctionType

volume_name = "cylinder_volume"
volume_family = (
    "A cylinder has radius {r} +/- {ur} cm and height {h} +/- {uh} cm. "
    "What is its volume in cm^3? Use pi = 3.14159265.",
    {"r": (2, 30, (0.005, 0.03)), "h": (2, 20, (0.005, 0.03))},
    lambda r, h: math.pi * r**2 * h,
    lambda r, h: {"r": 2 * math.pi * r * h, "h": math.pi * r**2},
)

# Reuse the supplied generator with a separate family configuration.
make_volume_tasks = FunctionType(
    prop.make_tasks.__code__,
    {**prop.make_tasks.__globals__, "FAM": {volume_name: volume_family}},
    "make_volume_tasks",
)

# CELL 19: Test a format-aware parser and replay the rejected pilot answers

import re

NUMBER = (
    r"[+-]?(?:[0-9]+(?:\.[0-9]*|,[0-9]+)?|[.,][0-9]+)"
    r"(?:[eE][+-]?[0-9]+)?"
)
ANSWER_PAIR = re.compile(rf"({NUMBER})\s*(?:\+/-|±|\+-)\s*({NUMBER})")


def normalize_answer(answer, expected_unit):
    if not isinstance(answer, str):
        return "invalid_format", None

    text = answer.strip()
    changes = []
    suffix = re.compile(rf"\s+{re.escape(expected_unit)}$")

    text, removed = suffix.subn("", text)
    if removed:
        changes.append("trailing_unit")

    if text.startswith("(") and text.endswith(")"):
        text = text[1:-1].strip()
        changes.append("parentheses")
        if not removed:
            text, removed = suffix.subn("", text)
            if removed:
                changes.append("trailing_unit")

    match = ANSWER_PAIR.fullmatch(text)
    if match is None:
        return "invalid_format", None

    tokens = match.groups()
    if any("," in token for token in tokens):
        changes.append("decimal_comma")
    value, uncertainty = (float(token.replace(",", ".")) for token in tokens)

    if not (math.isfinite(value) and math.isfinite(uncertainty)):
        return "nonfinite", None
    if uncertainty < 0:
        return "negative_uncertainty", None

    status = "+".join(sorted(changes)) if changes else "plain"
    return status, f"{value:.17g} +/- {uncertainty:.17g}"



EXPECTED_UNITS = {'product': 'cm^2', 'quotient': 'm/s', 'power2': 'cm^2', 'sum': 'mm', 'composite': 'g/cm^3', 'cylinder_volume': 'cm^3'}


def make_balanced_tasks(seed, per_family=8, balance_seed=2029):
    rng = random.Random(balance_seed)
    return [
        make_balanced_task(task, rng)
        for task in prop.make_tasks(seed, per_family=per_family)
    ]


def score_formatted(task, answer):
    status, normalized = normalize_answer(
        answer, EXPECTED_UNITS[task["family"]]
    )
    return {"parse_status": status, **prop.score(task, normalized)}
