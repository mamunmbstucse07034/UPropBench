"""Letter B (uncertainty propagation): task generator, GUM reference, error-type labels, estimators.
Self-test uses SYNTHETIC responses only. It verifies the code and says nothing about real models."""
import math, random, re, sys
import numpy as np

# name: (text, vars {name: (lo, hi, rel_unc_range)}, f, partial-derivative function, label)
def _fam():
    return {
 "product": ("A rectangular plate measures {a} +/- {ua} cm by {b} +/- {ub} cm. What is its area in cm^2?",
             {"a": (5, 50, (0.005, 0.03)), "b": (5, 50, (0.005, 0.03))},
             lambda a, b: a * b, lambda a, b: {"a": b, "b": a}),
 "quotient": ("A car covers {d} +/- {ud} m in {t} +/- {ut} s. What is its average speed in m/s?",
             {"d": (50, 900, (0.005, 0.03)), "t": (5, 90, (0.005, 0.03))},
             lambda d, t: d / t, lambda d, t: {"d": 1 / t, "t": -d / t ** 2}),
 "power2": ("A circular disc has radius {r} +/- {ur} cm. What is its area in cm^2? Use pi = 3.14159265.",
             {"r": (2, 30, (0.01, 0.04))},
             lambda r: math.pi * r * r, lambda r: {"r": 2 * math.pi * r}),
 "sum": ("Two lengths are {x} +/- {ux} mm and {y} +/- {uy} mm, measured independently. What is their total length in mm?",
             {"x": (10, 200, (0.005, 0.03)), "y": (10, 200, (0.005, 0.03))},
             lambda x, y: x + y, lambda x, y: {"x": 1.0, "y": 1.0}),
 "composite": ("A cylinder has mass {m} +/- {um} g, radius {r} +/- {ur} cm and height {h} +/- {uh} cm. What is its density in g/cm^3? Use pi = 3.14159265.",
             {"m": (20, 900, (0.003, 0.02)), "r": (1, 6, (0.005, 0.03)), "h": (2, 20, (0.005, 0.03))},
             lambda m, r, h: m / (math.pi * r * r * h),
             lambda m, r, h: {"m": 1 / (math.pi * r * r * h), "r": -2 * m / (math.pi * r ** 3 * h), "h": -m / (math.pi * r * r * h * h)}),
    }
FAM = _fam()

def sig2(x):
    return float(f"{x:.2g}")

def make_tasks(seed, per_family=8):
    rng = random.Random(seed); out = []
    for fam, (tmpl, vars_, f, d) in FAM.items():
        for i in range(per_family):
            vals, uncs, fmt = {}, {}, {}
            for k, (lo, hi, (rlo, rhi)) in vars_.items():
                v = float(f"{math.exp(rng.uniform(math.log(lo), math.log(hi))):.3g}")
                u = sig2(v * rng.uniform(rlo, rhi))
                vals[k], uncs[k] = v, u
                fmt[k], fmt["u" + k] = f"{v:g}", f"{u:g}"
            y = f(**vals); part = d(**vals)
            terms = {k: abs(part[k]) * uncs[k] for k in vals}
            u_gum = math.sqrt(sum(t * t for t in terms.values()))
            out.append({"task_id": f"{fam}_{i:02d}", "family": fam, "text": tmpl.format(**fmt), "truth": y,
                        "u_gum": u_gum, "terms": terms, "vals": vals, "uncs": uncs, "rel_max": max(uncs[k] / vals[k] for k in vals)})
    return out

def mc_check(task, n=200000, seed=0):
    """Monte Carlo estimate of the output standard deviation for validating the first-order formula."""
    fam = task["family"]; f = FAM[fam][2]; rng = np.random.default_rng(seed)
    draws = {k: rng.normal(task["vals"][k], task["uncs"][k], n) for k in task["vals"]}
    if fam in ("power2",): y = np.pi * draws["r"] ** 2
    elif fam == "composite": y = draws["m"] / (np.pi * draws["r"] ** 2 * draws["h"])
    elif fam == "product": y = draws["a"] * draws["b"]
    elif fam == "quotient": y = draws["d"] / draws["t"]
    else: y = draws["x"] + draws["y"]
    return float(np.std(y))

_FLOAT = r"[+-]?\d+\.?\d*(?:[eE][+-]?\d+)?"
def parse_result(s):
    """Parse '123.4 +/- 2.1' or '1.2e3 ± 4e1'. Return (value, uncertainty) or None."""
    if not isinstance(s, str): return None
    m = re.match(rf"^\s*({_FLOAT})\s*(?:\+/-|±|\+-)\s*({_FLOAT})\s*$", s)
    if not m: return None
    v, u = float(m.group(1)), float(m.group(2))
    return (v, abs(u)) if math.isfinite(v) and math.isfinite(u) else None

def candidates(task):
    t = task["terms"]; y = abs(task["truth"]); tv = list(t.values())
    rel = {k: task["uncs"][k] / task["vals"][k] for k in task["vals"]}
    return {"gum": task["u_gum"],
            "linear_sum": sum(tv),
            "largest_only": max(tv),
            "rel_quadrature_no_exponent": y * math.sqrt(sum(r * r for r in rel.values())),
            "rel_linear_no_exponent": y * sum(rel.values())}

def label(task, u_model, tol=0.08):
    """Give GUM priority, then choose the nearest eligible rule in log space."""
    if u_model <= 0:
        return "zero_or_missing"

    log_u = math.log(u_model)
    distances = {
        name: abs(log_u - math.log(value))
        for name, value in candidates(task).items()
    }
    eligible = {
        name: distance for name, distance in distances.items()
        if distance <= tol
    }
    if not eligible:
        return "other"
    if "gum" in eligible:
        return "gum"

    nearest = min(eligible.values())
    return next(
        name for name, distance in eligible.items()
        if distance <= nearest + 1e-12
    )


def score(task, answer_str, lo=0.8, hi=1.25):
    p = parse_result(answer_str)
    if p is None: return {"valid": 0, "ratio": None, "adequate": 0, "label": "invalid", "value_ok": 0}
    v, u = p
    ratio = u / task["u_gum"] if u > 0 else 0.0
    return {"valid": 1, "ratio": ratio, "adequate": int(lo <= ratio <= hi), "label": label(task, u),
            "value_ok": int(abs(v - task["truth"]) <= 3 * task["u_gum"])}

PROMPTS = {
 "neutral": "Compute the result and report it with its standard uncertainty as a string in the form \"value +/- uncertainty\". The listed uncertainties are standard uncertainties of independent measurements.",
 "method": "Compute the result and report it with its standard uncertainty as a string in the form \"value +/- uncertainty\". The listed uncertainties are standard uncertainties of independent measurements. Use first-order propagation of uncertainty as in the GUM.",
}

def cluster_bootstrap(rows, stat, B=2000, seed=0):
    rng = np.random.default_rng(seed); ids = sorted({r["task_id"] for r in rows})
    by = {i: [r for r in rows if r["task_id"] == i] for i in ids}
    est = stat(rows); bs = []
    for _ in range(B):
        pick = rng.integers(0, len(ids), len(ids))
        bs.append(stat([r for j in pick for r in by[ids[j]]]))
    return est, np.quantile(bs, [0.025, 0.975])

def adequate_rate(rows):
    v = [r["adequate"] for r in rows]
    return float(np.mean(v)) if v else float("nan")

def median_abs_logratio(rows):
    v = [abs(math.log(r["ratio"])) for r in rows if r["valid"] and r["ratio"] and r["ratio"] > 0]
    return float(np.median(v)) if v else float("nan")

def _selftest():
    tasks = make_tasks(11)
    assert len(tasks) == 40
    for t in tasks:
        assert t["rel_max"] <= 0.045 and t["u_gum"] > 0
        mc = mc_check(t)                      # first-order formula agrees with simulation for small relative uncertainty
        assert abs(mc / t["u_gum"] - 1) < 0.03, (t["task_id"], mc, t["u_gum"])
    assert parse_result("12.5 +/- 0.3") == (12.5, 0.3) and parse_result("1.2e3 ± 4e1") == (1200.0, 40.0) and parse_result("x") is None
    # synthetic model with known error mix
    rng = random.Random(5); mix = ["gum"] * 4 + ["linear_sum"] * 2 + ["largest_only"] * 2 + ["rel_quadrature_no_exponent"] * 2
    rows = []; truth_adequate = 0
    for t in tasks:
        c = candidates(t); k = rng.choice(mix)
        ans = f"{t['truth']:.6g} +/- {c[k]:.6g}"
        r = score(t, ans); r["task_id"] = t["task_id"]; rows.append(r)
        assert r["label"] in (k, "gum"), (k, r["label"])   # ties resolve to 'gum' by design
    est, ci = cluster_bootstrap(rows, adequate_rate)
    print("adequate rate %.3f CI [%.3f, %.3f]" % (est, *ci))
    r0 = score(tasks[0], f"{tasks[0]['truth']:.6g} +/- {tasks[0]['u_gum']:.6g}")
    assert r0["adequate"] == 1 and r0["label"] == "gum"
    print("labels:", {l: sum(r['label'] == l for r in rows) for l in set(r['label'] for r in rows)})
    print("selftest ok")

if __name__ == "__main__":
    if "--selftest" in sys.argv: _selftest()
