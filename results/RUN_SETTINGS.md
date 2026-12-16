# UPropBench run settings

These settings describe the original frozen benchmark, the paired balanced
follow-up, and the two-model extension. See [results](README.md) for the outputs.

| Run | Model ID | Revision or returned model | Backend | Explicit settings |
| --- | --- | --- | --- | --- |
| Original and balanced | `gpt-5.4-mini-2026-03-17` | Dated model ID | openai | `max_completion_tokens=128`, `reasoning_effort=none` |
| Original and balanced | `gpt-5.4-2026-03-05` | Dated model ID | openai | `max_completion_tokens=128`, `reasoning_effort=none` |
| Original and balanced | `Qwen/Qwen2.5-7B-Instruct` | `a09a35458c702b33eeacc393d103063234e8bc28` | transformers | `do_sample=False`, `max_new_tokens=128`, `dtype=bfloat16` |
| Two-model extension | `Qwen/Qwen2.5-72B-Instruct-AWQ` | `698703eae6604af048a3d2f509995dc302088217` | vLLM | `temperature=0.0`, `max_tokens=128`, `quantization=awq`, `dtype=float16`, `tensor_parallel_size=2`, `max_model_len=1024` |
| Two-model extension | `claude-haiku-5-5` | `claude-haiku-5-5` | Anthropic Messages API (`2026-10-21`) | `max_tokens=512`, `thinking=disabled` |

All runs used one response per task, prompt, and model in each condition.
The table lists explicitly recorded settings. The output limits differ
across models, so format and truncation rates reflect these configurations.
