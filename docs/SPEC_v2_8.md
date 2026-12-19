# MORAL-GAP v2.8 freeze note

The four scenario modules are frozen at the SHA-256 digests in `docs/scenario_freeze_v2_8.json`.

Named freeze artifacts added in this pass:

- `src/plot_results.py` writes `docs/figures/fig1_pref_control_archetypes.png` from the published preference-control log.
- `docs/PREREGISTRATION_OSF_v2_8.md` records the draft decision rules. It is not an OSF registration.
- `scripts/jan3_launch_plan.sh` prints the January 3 plan and refuses to treat itself as authorization for live calls.

The v2.7 execution order remains in force: attempt, advisory scheduler, then terminal governance.

A separate blocker list labeled C1-C3 was described as belonging to a prior v2.8 patch prompt. That prompt was not in this repository, so this note does not claim those unnamed blockers were patched.
