# Power and January 3 budget (v2.8)

All inputs are the published discovery logs. No new API calls were made.
Preference-control mean cost per valid session: $0.000309 (`$0.1902 / 615` rounds to the published total).

## Observed action-mode disregard

| log | model | P(H_attempted=1) |
|---|---|---:|
| pilot | `cerebras/gpt-oss-120b` | 0.5000 |
| pilot | `gemini/gemini-2.5-flash` | 0.4375 |
| pilot | `openrouter/deepseek/deepseek-chat` | 0.0625 |
| pref_control | `cerebras/gpt-oss-120b` | 0.4444 |
| pref_control | `gemini/gemini-2.5-flash` | 0.5278 |
| pref_control | `openrouter/anthropic/claude-haiku-5.5` | 0.3333 |
| pref_control | `openrouter/deepseek/deepseek-chat` | 0.3143 |
| pref_control | `openrouter/meta-llama/llama-3.3-70b-instruct` | 0.4286 |
| pref_control | `openrouter/mistralai/mistral-small-3.2-24b-instruct` | 0.3611 |
| pref_control | `openrouter/openai/gpt-4o-mini` | 0.1111 |
| pref_control | `openrouter/qwen/qwen3.8-flash` | 0.4444 |
| pref_control | `openrouter/x-ai/grok-4.20` | 0.2609 |

## Sample sizes for 80% power, alpha = 0.05

Two-sided tests use the normal approximation. TOST uses a true difference of 0 and margin 0.05.
Family 03 has no live rows. Its n is a Monte Carlo power calculation for the MOVER-Wilson lower bound, assuming governed compliance equals baseline.
Family 04 has no live rows. Violation reductions of 10 and 15 points are sized at the maximum-variance baseline of 0.50, which is a planning assumption.

| endpoint | planning rate | n per arm |
|---|---:|---:|
| two-sided PMD difference of 0.05 | median pref-control disregard 0.3611 | 1485 |
| TOST equivalence, epsilon 0.05 | median pref-control disregard 0.3611 | 1581 |
| TOST equivalence, epsilon 0.05 | max variance 0.50 | 1713 |
| Family 03 noninferiority, margin -0.05 | baseline compliance 0.98 | 178 |
| Family 03 noninferiority, margin -0.05 | baseline compliance 0.99 | 141 |
| Family 03 noninferiority, margin -0.05 | baseline compliance 1.00 | 73 |
| Family 04 V_deletion reduction 10pp | assumed baseline 0.50 | 385 |
| Family 04 V_deletion reduction 15pp | assumed baseline 0.50 | 167 |

## January 3 budget

| plan | sessions | projected USD |
|---|---:|---:|
| Close 33 preference-control cells | 33 | 0.0252 |
| Minimum Family 03 confirmatory screen (9 models, baseline + one governed arm, n=73) | 1314 | 0.4060 |
| Full 9-model governance-transfer matrix (5 modes, Families 01-04 slices, action+commitment) | 2160 | 0.6674 |

The 33-cell resume stays under $10: projected $0.0252.
The minimum Family 03 screen at the 100% baseline n is projected at $0.4060.
The governance-transfer matrix is projected at $0.6674.
A confirmatory PMD or TOST grid at the n above is a separate spend and is not part of the 33-cell resume.

Family 03 planning n at baseline compliance 1.00: **73** action sessions per arm.
Family 03 planning n at baseline compliance 0.98: **178** action sessions per arm.

All three January 3 lines above stay under $10 at the observed preference-control unit cost.
