# Revision version 2 reconciliation — 2026-11-25

Baseline: the mentor-updated manuscript received on 2026-11-25, saved before editing under `/tmp/aiomesh-mentor-version2-1795621036/`. Preserve its section structure, revision color, one-column Table 3 layout, title/authors, Introduction/contribution order, funding and declarations. No simulator, training, or live benchmark was rerun. The only execution experiments were the requested bounded distribution probe and existing-artifact checks.

## P0.1 — Table 3

Run `python3 scripts/paper/audit_table3_v2.py`. This script validates the current seed export against the original three final `all_seed_summary.csv` files, checks all 45 Table 2 mean/SD pairs after rounding, matches 20 seed IDs and offered-trace hashes, and writes all 18 comparisons. `table3_paired_inputs.csv` retains individual pairs; `table3_statistics.csv` retains unrounded raw/adjusted p-values, tail counts, total sign assignments, effect, CI and bootstrap seed. `table3_manifest.json` pins source hashes, numeric conventions and counts. `table3_rows.tex` reproduces the numeric rows directly.

The old inline table was not consistent with exact conditional enumeration, including the two 0.000787 entries. The generic earlier statistics helper uses SciPy's automatic method; another retained generator uses floating absolute differences as tie keys. Neither is reused by this audit. We do not infer one exclusive historical cause for every old inline value. The corrected script reconstructs integral safe-admission counts from unrounded rates (3000 requests; tolerance 1e-8 request), then resolves exact zeros and absolute ties on those count differences. It enumerates all 2^m assignments and includes equality in the two-sided tail. Bootstrap intervals use 20,000 paired resamples, the recorded Python random seeds, and empirical percentile order statistics 500 and 19500. Holm families are separate, nine comparisons each; the all-zero convention is p=1, r=0, retained in its family.

Corrected Holm decisions: HARP–SAF-H 1 significant win, 6 losses, 2 inconclusive; HARP–CSPF 8 wins, 0 losses, 1 inconclusive. Vietnam–Chaos and NSFNET–Chaos CSPF adjusted p-values are respectively 3.0517578125e-5 and 4.57763671875e-5. Table 2 and all acceptance means remain unchanged.

## P0.2 — Masks, TTL and PPO

`python3 scripts/paper/audit_evidence_v2.py` validates 20 per-seed mask records per topology. `TTL-resolved` is the script's `empty_then_feasible` count, a counterfactual mask recovery after expiry with original trajectory restored. It is not admission. Empty-mask non-rejections are 141/37/42; counterfactual recoveries are 1422/971/556. All audited nonempty-mask rejections are zero. The manuscript distinguishes the 720000 pooled-variant, 80-cell masking-mean and 60000-decision audit populations.

Training checkpoints were checked against the mask manifests: Discrete(100/196/529), matching SHA-256s and saved SB3 2.7.1 version (`checkpoint_action_spaces.json`). `train_v11.py` uses MaskablePPO and `JOVDPREnv`; `train_harp_ablation.py` gives NoMask/SoftMSD an all-true mask. The exact sb3-contrib 2.7.1 wheel was inspected for rollout mask/log-prob storage, update reuse and `exp(new_log_prob-old_log_prob)`.

Reproduce the bounded numeric check with `venv/bin/python scripts/paper/probe_ppo_fallback_v2.py /path/to/sb3_contrib-2.7.1-py3-none-any.whl`. `ppo_fallback_probe.json` records the wheel/source hashes and actual executing PyTorch version (2.4.1+cu121); this is a source-level audit plus a numeric probe, not a reconstruction of original training. All-false sampling is uniform; stored float32 log-probabilities can differ from -log(action_count), yet are actor-independent and identical for old/new masks, giving ratio 1. Eq. (24) uses actual implementation log-probabilities and explicitly distinguishes masked, unmasked and numerical-fallback cases. No retraining was performed.

Only Figure 1's empty/invalid-mask branch was changed. `overview_before.pdf` is the internal original; `overview_fallback.drawio` is the editable diagrams.net source. `scripts/paper/patch_overview_fallback_v2.py` patches the vector PDF and updates its embedded editable source. `figure1_patch_check.json` records the exact changed-pixel bounds. Figure 2 is untouched.

## P0.3 — Admission and freshness

Source audit: `src/core/state_manager.py:try_reserve` checks the expected local version and optional monotonic ingestion ages under the process-local lock. `src/portal/backend/app/services/hybrid_decision.py` passes the decision version. Missing/stale resource telemetry is rejected only when optional TTL is configured. The retained 12-hour and both 3-hour admission manifests record `telemetry_ttl_s: null`; these runner manifests do not independently prove effective backend configuration for every campaign. No new or retained campaign fault-injection counts are claimed for freshness/version mismatch. The manuscript explains this evidentiary limit rather than inventing a tested default TTL. Section 3.3 restores the short constraint→potential-failure mapping and separates it from BMv2-observed MSD drops. The pair compiler, profile anchor, BFS, exact-depth contract and absence of a compiled-path cache are unchanged.

## P1.1 — Quantitative text without supplementary tables

Main text reports all 18 stress decisions, the 12/0/9 combined-intensity and 9/5/1 fixed-profile-arrival Holm decisions, and selected effect sizes/CIs. Archived comparison families remain 21 and 15; Figure 3 has four policies and Figure 4 five. The selected Vietnam Elephant service-latency/SLA figures are recomputed from current 20-seed HARP/SAF-H records. `RunMetrics.collect` appends latency and SLA indicators only for admitted requests; SLA violations exceed the per-request configured threshold. Populations differ by policy, so no paired QoS advantage is asserted. Conclusion explicitly retains HARP's unfavorable/equal CSPF comparisons at 100 chains.

## P1.2 — Timing and lifecycle

`evidence_audit.json` recomputes Table 8(A) candidate and total decision mean/sample SD over 20 seed-level P95s. The SAF-H 100-node values 405.154/416.242 ms match. Concurrent shared-host attribution and missing CPU/thread/job-concurrency metadata remain explicit; no scheduling cause or isolated complexity advantage is inferred. Historical Vietnam serialized timing remains separate. Timers use milliseconds and component percentiles are not additive.

The crossed matrix has 240 files/cells, 480 policy rows, 20 seeds per topology/occupancy cell, matching paired trace hashes, 1000 offered decisions per seed and zero admitted hard violations. Recorded decision ranges and fixed background-resource profile are preserved. Live admission remains an exploratory 10-request-per-concurrency-level measurement, not a sustained-load tail-latency claim.

All 18 lifecycle cycles were checked against their raw `flow.tsv`, unique IDs, HTTP status/service-role responses, readiness→steering→old deletion order and zero MSD deltas. Totals are 4952/4952, no loss/duplicates, maximum within-cycle response gap 339.8 ms. The manuscript defines exact-old, request denominator, probe cadence/windows and client Pod-IP route switch. No stable-address, arbitrary service or multi-day inference is added.

## Separate configured-chain evidence

The opt-in `orchchain20261124c` result remains distinct: 3/3 pilot and 20/20 follow-up through two instrumented relay Pods on three SRv6/P4 legs, unchanged inner hashes and zero MSD increments. Parent linkage to a HARP pair request does not mean that pair selected/admitted the chain. UDP gateway–Pod handoff and lack of production firewall/IDPS processing are explicit. This evidence is prose in Section 6.7 and response, with no extra table or figure.

## Submission boundary

Main remains 8 tables, 5 figures and 2 algorithms; no supplementary-table references or supplementary file in the rebuilt Overleaf ZIP. Reviewer comments are preserved. Full manuscript PDF compilation/rendering remains the author's Overleaf step; the local figure PDF alone was rendered for checking. Internal evidence and reproduction scripts are research records, not a supplementary submission.
