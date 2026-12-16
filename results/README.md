# UPropBench benchmark results

| Run | Raw-answer file | Responses | Summary |
| --- | --- | ---: | --- |
| Original frozen run | `frozen_raw_answers.jsonl` | 900 | `frozen_summary.json` |
| Balanced follow-up | `balanced_raw_answers.jsonl` | 720 | `balanced_paired_results.json` |
| Two-model extension | `b2_raw_answers.jsonl` | 600 | `b2_summary.json` |

The raw-answer files contain model-generated text, including invalid,
truncated, and refused responses where present. The scored rows and summaries
document the evaluation. See the [task and prompt license](../LICENSE-DATA.md)
for its scope.
