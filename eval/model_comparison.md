# Model comparison on frozen evidence

Idea: *A social app that helps adult indoor climbers in Pittsburgh find compatible climbing partners based on gym, availability, experience and discipline.*

Same web evidence for every model (cached), lessons off, agentic layer on, second judge: qwen2.5:14b-instruct.
Apple M5 laptop GPU (24 GB). Scored with the current rules (`scripts/compare_models.py --summarize`).

| Model | Size | Answered | Usable (independent) findings | Off-topic cited | Direct competitors | Verdict | Calls | Tokens | Minutes | First-try JSON |
|---|---|---|---|---|---|---|---|---|---|---|
| qwen2.5:7b-instruct | 7 B | 4 of 12 | 4 (4) | 0 | ClimbMate | validate first | 32 | 33949 | 4.9 | 1.0 |
| qwen2.5:14b-instruct | 14 B | 2 of 12 | 2 (2) | 0 | Gora, Climbing Buddy | validate first | 35 | 39232 | 10.3 | 0.97 |

One run per model; the 7B answer rate varied from 0 to 4 of 12 across runs, so differences of one or two questions
are within noise. Run more models on a bigger machine: `scripts/compare_models.py --models all --pull`.
