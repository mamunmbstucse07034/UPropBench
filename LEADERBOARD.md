# UPropBench leaderboard — frozen benchmark v1.0

150 tasks from five formula families, with one response per task for each prompt.
Frozen benchmark SHA-256: `ab16bc0fe636a476609d56e67e4f9c2ebd69290ba040022c35c1a875ecdb06e6`.
Archived results: [UPropBench v1.0.0](https://doi.org/10.5281/zenodo.25279287).

| Model | Prompt | Responses | Strict valid | Format-aware invalid | Adequate | Median valid ratio |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| GPT-5.4 mini | Neutral | 150 | 66.0% | 0.0% | 76.7% | 1.000 |
| GPT-5.4 mini | Method | 150 | 73.3% | 1.3% | 80.0% | 1.000 |
| GPT-5.4 | Neutral | 150 | 96.7% | 0.0% | 82.7% | 1.000 |
| GPT-5.4 | Method | 150 | 100.0% | 0.0% | 92.7% | 1.000 |
| Qwen2.5-7B | Neutral | 150 | 100.0% | 0.0% | 37.3% | 0.973 |
| Qwen2.5-7B | Method | 150 | 99.3% | 0.7% | 40.0% | 0.958 |
| Qwen2.5-72B-AWQ | Neutral | 150 | 22.0% | 77.3% | 18.0% | 0.956 |
| Qwen2.5-72B-AWQ | Method | 150 | 4.0% | 96.0% | 2.7% | 0.877 |
| Claude Haiku 5.5 | Neutral | 150 | 0.0% | 99.3% | 0.7% | 1.014 |
| Claude Haiku 5.5 | Method | 150 | 0.7% | 88.7% | 11.3% | 1.006 |

The three rates use all 150 responses in each row. Adequacy uses the
format-aware scorer and the standard uncertainty-ratio band [0.80, 1.25].
The median uses valid ratios only. Output caps and formatting affect
these rates. See the [published results](results/README.md) for the artifacts.

## Adding a model

Use the unmodified v1.0 frozen task file, both original prompts, and
the v1.0 scoring rules. Record the exact model ID or revision, decoding
settings, output cap, and run date. Score one response per task and
prompt, keeping invalid and truncated responses in the denominator.
Provide the scored results and report both prompt rows. Use a separate
table when the task set or scoring rules change.
