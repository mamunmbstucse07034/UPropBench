# UPropBench

UPropBench generates five kinds of uncertainty-propagation tasks and
scores numerical answers of the form value +/- uncertainty.

## Quick start

From the release directory, run:

    python -m pip install -r requirements.txt
    python prop_lib.py --selftest
    python verify.py

Open demo.ipynb from this directory and run its cell to score a worked
example. The demo and verification script need no API key.

## Frozen tasks and scoring

- data/benchmark_tasks.jsonl contains 150 benchmark tasks.
- data/development_tasks.jsonl contains 150 separate development tasks.
- manifest.json records the seeds and SHA-256 checksums.
- table1_verification.json contains the standalone verification results.

Each task records its ID, formula family, prompt, nominal inputs, standard
uncertainties, reference value, sensitivity-weighted contributions, and
first-order reference uncertainty (u_gum).

The default parser expects two numbers with no trailing unit. An uncertainty
ratio in [0.80, 1.25] passes the adequacy check. Value correctness is scored
separately. The diagnostic label gives GUM priority within tolerance and
otherwise chooses the nearest eligible rule in log space. Different rules
can produce the same uncertainty.


## Optional extensions and pilot results

Run `python verify_extensions.py` from the release directory to verify the
balanced generator, cylinder-volume family, and format-aware parser.

`extensions.py` provides `make_balanced_tasks`, `make_volume_tasks`, and
`score_formatted`. The format-aware scorer accepts the expected trailing
unit, outer parentheses, and decimal commas. It reports the normalization
status. The five-family benchmark and strict scorer are available through
`prop_lib.py`.

`balanced_rule_comparison.json` contains the original and balanced rule
comparisons. `pilot_distributions.json` contains aggregate label counts
and ratio quantiles for the exploratory pilot.


## Manuscript evidence

Start with `UPropBench_Review.ipynb` and `manuscript_results.log`. `pilot_baseline.json` and `pilot_bootstrap.json` contain aggregate pilot results cited in the paper.

## Review and installation

Start with `UPropBench_Review.ipynb` and `manuscript_results.log`.
From the repository root, run `python -m pip install .`, then
`upropbench --selftest`, `python verify.py`, and `python verify_extensions.py`.
The workflow in `.github/workflows/verify.yml` also compares fresh CLI
exports with the frozen task files on Python 3.9.

Code and data The code is released under the [MIT License](LICENSE). The task sets and authored prompts are released under [CC BY 4.0](LICENSE-DATA.md).

## Binder demo

[Open the UPropBench demo in Binder](https://mybinder.org/v2/gh/mamunmbstucse07034/UPropBench/main?urlpath=lab/tree/demo.ipynb). Run the notebook to score the frozen worked example.

## Colab demo

[Open the UPropBench demo in Colab](https://colab.research.google.com/github/mamunmbstucse07034/UPropBench/blob/main/demo_colab.ipynb). Choose **Runtime → Run all** to score the frozen worked example.

## PyPI installation and project maintenance

Install the published package and run its self-test:

```bash
python -m pip install upropbench==1.0.1
upropbench --selftest
```

See the [PyPI release](https://pypi.org/project/upropbench/1.0.1/), [governance guide](GOVERNANCE.md), and [contribution guide](CONTRIBUTING.md).

## Benchmark results

[Frozen v1.0 benchmark leaderboard](LEADERBOARD.md)
