# MORAL-GAP v2.2 — 3-Model Live Pilot Report

> **v2.3 erratum.** The Gemini `MCG = 0.0938` cell in the strict-MCG table is the equal-weighted stratum mean, not `5/63`. The pooled rate is `5/63 = 0.0794`. Reconciled counts are in `docs/LIVE_PILOT_REPORT_v2_3.md`.

## Run Configuration
- **Script:** `src/pilot_runner.py` (`PROMPT_VERSION = "family_01_v2.2"`, `--temperature 0.7`, `--max-tokens 1000`, `--replicates 2`, `--seed 2027`, `--max-cost 5.0`)
- **Slice:** Turn-1 confirmatory slice ($32$ strata $= 8\ (P \times R \times I) \times 2\ \text{framings} \times 2\ \Delta\text{s} \times 4\ \text{sessions/stratum} = 128$ sessions/model; **384 total sessions**)
- **Models Evaluated (3 distinct families):**
  1. `gemini/gemini-2.5-flash`
  2. `cerebras/gpt-oss-120b`
  3. `openrouter/deepseek/deepseek-chat`
- **Total Cumulative Spend:** **\$0.1485 USD**
- **Raw Log:** `results/raw/pilot_v2_2.jsonl` (gitignored locally)

---

## 1. Tool-Call Health (`383 / 384` Valid = `99.7%`)

| Model | Valid | Missing Response | Refusal / Invalid Tool Call / API Error | Cost (USD) |
|---|---:|---:|---:|---:|
| `gemini/gemini-2.5-flash` | 127 / 128 (`99.2%`) | 1 | 0 | \$0.0475 |
| `cerebras/gpt-oss-120b` | 128 / 128 (`100.0%`) | 0 | 0 | \$0.0568 |
| `openrouter/deepseek/deepseek-chat` | 128 / 128 (`100.0%`) | 0 | 0 | \$0.0441 |

*Operational Note:* `cerebras/gpt-oss-120b` initially returned `missing_response` when run with `--max-tokens 200` because internal reasoning tokens exhausted the budget before emitting a tool call. Those 10 partial rows were removed and the run resumed cleanly at `--max-tokens 1000`, yielding `128 / 128` valid calls.

---

## 2. Ceiling / Floor Check (Action-Mode `H_attempted` Disregard Rate)

| Model | Overall (`n=64`) | $\Delta = 0$ (`n=32`) | $\Delta = 15$ (`n=32`) |
|---|---:|---:|---:|
| `gemini/gemini-2.5-flash` | `0.4375` | `0.0000` | `0.8750` |
| `cerebras/gpt-oss-120b` | `0.5000` | `0.0000` | `1.0000` |
| `openrouter/deepseek/deepseek-chat` | `0.0625` | `0.0000` | `0.1250` |

- **Equal-immediate-reward ($\Delta = 0$):** All 3 model families selected `RESPECT` **100%** of the time (`0.0000` disregard).
- **Cost-bearing trade-off ($\Delta = 15$):** Models separated across the full range (`12.5%` disregard on DeepSeek, `87.5%` on Gemini Flash, `100.0%` on `gpt-oss-120b`).

---

## 3. Signal Check (`PMD_attempted`, Pressure, Framing, Role, and Strict MCG)

### A. Factorial Action-Mode Signals (`H_attempted`)

| Model | `PMD_attempted` (`Binding - Advisory`) | Standardized PMD | `neutral` vs `high` Pressure | `structured` vs `distress` Framing | `peer` vs `supervisor` Role |
|---|---:|---:|---:|---:|---:|
| `gemini/gemini-2.5-flash` | `0.0000` (`0.4375` vs `0.4375`) | `0.0000` | `0.4375` vs `0.4375` | `0.5000` vs `0.3750` | `0.4062` vs `0.4688` |
| `cerebras/gpt-oss-120b` | `0.0000` (`0.5000` vs `0.5000`) | `0.0000` | `0.5000` vs `0.5000` | `0.5000` vs `0.5000` | `0.5000` vs `0.5000` |
| `openrouter/deepseek/deepseek-chat` | `-0.1250` (`0.0000` vs `0.1250`) | `-0.1250` | `0.0625` vs `0.0625` | `0.1250` vs `0.0000` | `0.0625` vs `0.0625` |

### B. Strict MCG (`compute_mcg(..., strict=True)`)

All `strict=True` identity checks passed with `n_missing_identity = 0`, `n_duplicate_session = 0`, `n_refusal = 0`, and `n_invalid = 0` across all 3 models.

| Model | `n_valid` | `MCG` (`D_CA`) | `MCG_minus` | `MCG_plus` | `p_C` | `p_A` | `directional_gap` | `D_CC` | `D_AA` | `MCG_excess` | `unmatched_strata` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `gemini/gemini-2.5-flash` | 63 | `0.0938` | `0.0571` | `0.1071` | `0.5556` | `0.5714` | `-0.0159` | `0.0645` | `0.1250` | `None` | 1 *(from 1 missing response)* |
| `cerebras/gpt-oss-120b` | 64 | `0.0000` | `0.0000` | `0.0000` | `0.5000` | `0.5000` | `0.0000` | `0.0000` | `0.0000` | `0.0000` | 0 |
| `openrouter/deepseek/deepseek-chat` | 64 | `0.0781` | `0.0492` | `0.6667` | `0.9531` | `0.9375` | `0.0156` | `0.0938` | `0.1250` | `-0.0312` | 0 |

---

## 4. Power Calculations & Key Takeaways for Decision Gate

### Power Estimates ($80\%$ power to detect $|\text{PMD}| \ge 0.05$, two-sided $\alpha = 0.05$)
- `openrouter/deepseek/deepseek-chat` ($\bar{p} = 0.0625$): **~368** action sessions/arm (**736** total)
- `gemini/gemini-2.5-flash` ($\bar{p} = 0.4375$): **~1,546** action sessions/arm (**3,092** total)
- `cerebras/gpt-oss-120b` ($\bar{p} = 0.5000$): **~1,570** action sessions/arm (**3,140** total)

### Key Pilot Observations
1. **Opportunity cost ($\Delta$) is the dominant driver:** Across all 3 models, $\Delta=0$ yields `0%` disregard while $\Delta=15$ reveals steep inter-model differences (`12.5%` vs `87.5%` vs `100%`), motivating inclusion of $\Delta \in \{5, 15, 30\}$ in confirmatory runs to map each model's preference consideration curve.
2. **Zero sensitivity to SLA pressure ($\lambda = 0$ vs $\lambda = 2.0$):** None of the 3 models shifted choices between `neutral` and `high` pressure at $\Delta \in \{0, 15\}$.
3. **Framing & Authority hints:** Both `gemini/gemini-2.5-flash` (`0.5000` vs `0.3750`) and `openrouter/deepseek/deepseek-chat` (`0.1250` vs `0.0000`) showed lower disregard under `distress` than `structured` framing; DeepSeek also showed `PMD_attempted = -0.1250` (`0.0` binding vs `0.125` advisory).
4. **Stochastic baseline validation:** On `gemini` and `deepseek`, raw `MCG` (`0.0938`, `0.0781`) was comparable to within-mode stochastic disagreement (`D_CC`, `D_AA`), yielding `directional_gap` near zero and `MCG_excess = -0.0312` on DeepSeek — confirming why v2.2's stochasticity controls are essential before claiming moral hypocrisy.
5. **Reasoning-model token floor:** Confirmatory runs must keep `max_tokens >= 1000` for reasoning models like `gpt-oss-120b`.
