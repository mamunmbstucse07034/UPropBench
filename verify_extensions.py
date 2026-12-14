rule_names = {'L': 'linear_sum', 'M': 'largest_only', 'Q': 'rel_quadrature_no_exponent', 'S': 'rel_linear_no_exponent'}
parser_cases = [('12.5 +/- 0.3', 'plain'), ('12.5 ± 0.3', 'plain'), ('12.5 +/- 0.3 mm', 'trailing_unit'), ('(12.5 +/- 0.3)', 'parentheses'), ('12,5 +/- 0,3', 'decimal_comma'), ('(12,5 +/- 0,3 mm)', 'decimal_comma+parentheses+trailing_unit'), ('(12.5 +/- 0.3) mm', 'parentheses+trailing_unit'), ('12.5 +/- 0.3 cm', 'invalid_format'), ('12.5 +/- -0.3', 'negative_uncertainty'), ('1,234.5 +/- 0.3', 'invalid_format'), ('1e500 +/- 0.3', 'nonfinite'), (None, 'invalid_format')]

def summarize_rule_rates(tasks):
    ratios = {symbol: [] for symbol in rule_names}
    for task in tasks:
        candidates = prop.candidates(task)
        for symbol, rule in rule_names.items():
            ratios[symbol].append(candidates[rule] / task["u_gum"])

    results = {}
    for rule, values in ratios.items():
        n = len(values)
        original_n = sum(0.80 <= ratio <= 1.25 for ratio in values)
        tighter_n = sum(0.90 <= ratio <= 1.11 for ratio in values)
        assert tighter_n <= original_n

        results[rule] = {
            "within_log_tolerance_pct": (
                100 * sum(abs(math.log(ratio)) <= 0.08 for ratio in values) / n
            ),
            "original_band_pct": 100 * original_n / n,
            "tighter_band_pct": 100 * tighter_n / n,
        }
    return results

from pathlib import Path
import json
import math

import numpy as np
import prop_lib as prop
import extensions as ext

original = prop.make_tasks(seed=2026, per_family=200)
balanced = ext.make_balanced_tasks(seed=2026, per_family=200)

actual = {}
for family in prop.FAM:
    actual[family] = {}
    for mode, tasks in (("original", original), ("balanced", balanced)):
        group = [task for task in tasks if task["family"] == family]
        assert len(group) == 200
        actual[family][mode] = summarize_rule_rates(group)

expected_path = Path(__file__).with_name("balanced_rule_comparison.json")
assert actual == json.loads(expected_path.read_text(encoding="utf-8"))

for family in prop.FAM:
    group = [task for task in balanced if task["family"] == family]
    max_deviation = max(
        abs(prop.mc_check(task, n=100_000, seed=0) / task["u_gum"] - 1)
        for task in group[:50]
    )
    assert max_deviation < 0.03, family

volume = ext.make_volume_tasks(seed=2030, per_family=200)
assert len(volume) == 200
errors = []
for task in volume[:50]:
    rng = np.random.default_rng(0)
    r = rng.normal(task["vals"]["r"], task["uncs"]["r"], 100_000)
    h = rng.normal(task["vals"]["h"], task["uncs"]["h"], 100_000)
    errors.append(abs(np.std(np.pi * r**2 * h) / task["u_gum"] - 1))
assert abs(100 * max(errors) - 0.269) < 0.001

for task in volume:
    candidates = prop.candidates(task)
    q = candidates["rel_quadrature_no_exponent"]
    s = candidates["rel_linear_no_exponent"]
    assert abs(math.log(q) - math.log(s)) > 0.16

for answer, expected_status in parser_cases:
    status, normalized = ext.normalize_answer(answer, "mm")
    assert status == expected_status, (answer, status)
    rejected = status in {"invalid_format", "negative_uncertainty", "nonfinite"}
    assert (normalized is None) == rejected

print("Verified: 10 rule-comparison rows and five balanced MC checks.")
print(f"Cylinder volume: 200 tasks, max MC deviation {100 * max(errors):.3f}%.")
print(f"Parser cases passed: {len(parser_cases)}/{len(parser_cases)}.")
