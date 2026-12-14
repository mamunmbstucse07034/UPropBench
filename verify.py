import json
import math

from prop_lib import FAM, candidates, make_tasks, mc_check

RULES = {
    "L": "linear_sum",
    "M": "largest_only",
    "Q": "rel_quadrature_no_exponent",
    "S": "rel_linear_no_exponent",
}


def verify_table1():
    tasks = make_tasks(seed=2026, per_family=200)
    rows = []

    for family in FAM:
        group = [task for task in tasks if task["family"] == family]
        assert len(group) == 200, family

        max_error = max(
            abs(mc_check(task, n=100_000, seed=0) / task["u_gum"] - 1)
            for task in group[:50]
        )
        if max_error >= 0.03:
            raise RuntimeError(f"Monte Carlo deviation at least 3%: {family}")

        rule_values = [candidates(task) for task in group]
        overlap = {}
        adequate = {}

        for short, rule in RULES.items():
            ratios = [
                values[rule] / task["u_gum"]
                for task, values in zip(group, rule_values)
            ]
            overlap[short] = 100 * sum(
                abs(math.log(ratio)) <= 0.08 for ratio in ratios
            ) / len(ratios)
            adequate[short] = 100 * sum(
                0.80 <= ratio <= 1.25 for ratio in ratios
            ) / len(ratios)

        rows.append({
            "family": family,
            "max_mc_pct": 100 * max_error,
            "overlap_pct": overlap,
            "adequacy_pct": adequate,
        })

    return rows


if __name__ == "__main__":
    print(json.dumps(verify_table1(), indent=2))
