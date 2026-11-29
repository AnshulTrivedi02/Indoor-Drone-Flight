# Thesis writing pack

Copies (not the originals) of the files needed to write the thesis, taken from `docs/thesis/` on branch `fwd-camera` at commit `251ef7f` (2026-11-12), with subfolders preserved. Every copy was verified byte-identical to its committed version when the pack was built. This folder is not committed; the originals stay authoritative.

## The rule

**Numbers come only from the four Numbers files** (`numbers.md`, `tier1/numbers_tier1.md`, `ablation/ablation_numbers.md`, `raw_corridor/raw_corridor_numbers.md`). Every other file here explains, shows or words things; none of them is a source for a number. The overview PDFs are context only. Labels marked "(provisional)" are final once the chapter plan is locked.

## Methods

| file | what it is for |
|---|---|
| `methodology_factsheets/README.md` | Index of the fact sheets: rules, bullet counts, the numbers not in the numbers files, the main superseded items and conflicts |
| `methodology_factsheets/3.1_approach_fairness.md` | §3.1 facts: approach and fairness principles (sources cited per bullet) |
| `methodology_factsheets/3.2_simulation.md` | §3.2 facts: simulation environment, worlds, sensors |
| `methodology_factsheets/3.3_estimators.md` | §3.3 facts: EKF3, UKF and FGO configuration, including the extension variants |
| `methodology_factsheets/3.4_run_modes.md` | §3.4 facts: how the estimators were run (offline replay, closed loop, map-supplied replay) |
| `methodology_factsheets/3.5_experiments.md` | §3.5 facts: Experiments 1-5 and 5S, hypotheses, rules, datasets; includes why H1.1 uses flights 4-10 and the descriptive 1A values use flights 1-9 |
| `methodology_factsheets/3.6_metrics_statistics.md` | §3.6 facts: metrics and statistics, including why the fitted (SE(3)) cruise ATE is registered and what it can hide |
| `methodology_factsheets/3.7_verification.md` | §3.7 facts: verification process, checksum guard, exact cross-checks |
| `methodology_factsheets/3.8_closed_loop_safety.md` | §3.8 facts: closed-loop safety framework |
| `methodology_factsheets/3.9_extension_experiments.md` | §3.9 facts: extension experiments E2-E6 and the exploratory attribution ablation |
| `thesis_vocabulary.md` | Names and labels to use: experiment names, hypothesis labels, label kinds (H, C, X, V) |
| `methodology_definitions_draft.md` | Draft definitions of the terms used in the methods |
| `units.md` | Units per quantity (m position error, mm Experiment 5 hold quantities, ms compute, s timeline) |
| `tables/methods_estimator_design.md` | Methods table: estimator design side by side |
| `tables/methods_experiment_matrix.md` | Methods table: which experiment uses which datasets, estimators and conditions |
| `tables/methods_noise_exceptions.md` | Methods table: where noise settings deliberately differ from EKF3's |
| `tables/methods_noise_parity.md` | Methods table: noise parity between the estimators |

## Numbers (the only sources for numbers)

| file | what it is for |
|---|---|
| `numbers.md` | Main experiments 1-5 and 5S (content-frozen; corrections only as errata) |
| `tier1/numbers_tier1.md` | Extension experiments E2-E6 (pre-registered) |
| `ablation/ablation_numbers.md` | The exploratory attribution ablation |
| `raw_corridor/raw_corridor_numbers.md` | Raw world-frame corridor errors for every Experiment 1 flight and arm (DESCRIPTIVE, nothing fitted), beside the registered fitted values |

## Results

| file | what it is for |
|---|---|
| `tables/T1_scorecard.md` | Table 7.1: scorecard of every experiment and estimator (with descriptive raw rows for 1A and 1B) |
| `tables/T2_accuracy_heading.md` | Table 4.1: position error without and with the camera heading (with descriptive raw columns) |
| `tables/T3_blank_floor.md` | Table 4.2: blank floor, position error after the loss of flow aiding |
| `tables/T4_closed_loop.md` | Table 4.3: closed loop at half real time, each estimator flying the vehicle |
| `tables/T5_H_tag_loss_drift.md` | Table 6.1: Experiment 5 (tag hold), drift while the wall tag is hidden |
| `tables/T6_O_indoor_rmse.md` | Table 5.1: Experiment 4 (outdoor-indoor), indoor horizontal RMSE |
| `tables/T7_failure_behaviour.md` | Table 7.2: failure behaviour (blank-floor validity, the Experiment 4 return jump, 5S safety tests) |
| `tables/T8_hindsight_ratio.md` | Table 5.2: hindsight (FGO whole-flight batch against the smoothed UKF) |
| `tables/T9_1A_fitted_vs_raw.md` | Table 4.4 (provisional): Experiment 1A flights 1-9, fitted cruise ATE (registered) beside raw RMS and end-of-cruise error (descriptive); companion to Figures 4.1c and 4.1d |
| `tables/R1_hypothesis_scorecard.md` | Results-chapter table: every hypothesis with its registered rule and result |
| `tables/R2_corrections_by_discovery.md` | Results-chapter table: the corrections, in the order they were found |
| `tables/R4_information_vs_estimator.md` | Table 7.5: information against estimator (with a descriptive raw column for Experiment 1) |
| `tables/TA_verdicts.md` | Table A.4: appendix verdict table, one row per hypothesis or check (every verdict lives here, not on figures) |
| `figures_thesis/methods_architecture.pdf` | Figure 3.1: system architecture (sensors, bridges, the three estimators) |
| `figures_thesis/F2_heading_stops_sideways_drift.pdf` | Figure 4.1: closed-loop corridor paths without and with the camera heading |
| `figures_thesis/F9_heading_error_closed_loop.pdf` | Figure 4.1b (provisional): heading error over time on the same closed-loop flights |
| `figures_thesis/R5_drift_unaligned.pdf` | Figure 4.1c (provisional): single-flight (flight 3) raw drift and its along-track and sideways components |
| `figures_thesis/R6_drift_9flights.pdf` | Figure 4.1d (provisional): Experiment 1A raw drift paths, flights 1-9, three estimators |
| `figures_thesis/R3_trajectory_overlay.pdf` | Figure 4.2: fitted paths, top-down, without and with the camera heading |
| `figures_thesis/F5_T_tags_known_positions.pdf` | Figure 5.1: Experiment 2 (known tags), live and hindsight error against the number of tags |
| `figures_thesis/F7_L_loop_closure.pdf` | Figure 5.2: Experiment 3 (loop closure), per-lap error with and without re-identification |
| `figures_thesis/F6_O_outdoor_indoor.pdf` | Figure 5.3: Experiment 4 (outdoor-indoor), error over time |
| `figures_thesis/A1_closed_loop_builds.pdf` | Table A.1: closed-loop builds and every flown flight |
| `figures_thesis/A2_H_and_safety_p1.pdf`, `_p2.pdf`, `_p3.pdf` | Table A.2: Experiment 5 hold sets and the 5S safety tests (one table over three pages; one caption, `captions/A2.md`) |
| `figures_thesis/A3_F1_cost_ablations_p1.pdf`, `_p2.pdf` | Table A.3: robust-weighting test (H1.4), Experiment 3 compute cost, build ablations (one table over two pages; one caption, `captions/A3.md`) |
| `figures_thesis/captions/*.md` | 12 draft captions, one per figure or appendix table (15 PDFs: A2 and A3 are multi-page tables sharing one caption each). Each says what is shown, raw or fitted, line styles and key numbers, and ends with its Table A.4 verdict pointer (no verdict wording in captions) |
| `figures_thesis/thesis_figures_combined.pdf` | All figures and tables above in one PDF, each with its caption |
| `tier1/e2_results.md` | E2 results (loop closure with fewer tags): verdicts as worded, reading, limitations |
| `tier1/e3_results.md` | E3 results (wrong tag IDs) |
| `tier1/e4_results.md` | E4 results (FGO window sweep, compute and accuracy) |
| `tier1/e5_results.md` | E5 results (UKF with landmark states) |
| `tier1/e6_results.md` | E6 results (map reuse) |

## Discussion and limitations

| file | what it is for |
|---|---|
| `limitations.md` | The ruled limitations, in thesis wording (items 1-5) |
| `discussion_material.md` | Ruled discussion paragraph(s), currently the ablation paragraph (§1) |

## Pre-registrations (quote rules from these)

| file | what it is for |
|---|---|
| `tier1/preregistration.md` | Pre-registration of extension experiments E2-E5, with dated amendments |
| `tier1/e6_preregistration.md` | Pre-registration of E6 (map reuse) |
| `ablation/preregistration.md` | Pre-registration of the exploratory attribution ablation |

## Overview (context only, not a number source)

| file | what it is for |
|---|---|
| `summary/summary_plots.pdf` | One plain-language page per experiment with its metric, pass rule and result |
| `summary/results_walkthrough.pdf` | The standalone walkthrough for the supervisor: every flight, raw first, with the registered wording |

## new_2026-11-11/ (added 2026-11-11; post-lock additions, each copied from its committed version and byte-checked)

New pre-registration and numbers files carry distinct names here (the originals share names such as `preregistration.md`):

| writing_pack file | original (committed) |
|---|---|
| `new_2026-11-11/extras_preregistration.md` | `docs/thesis/closed_loop_extras/preregistration.md` |
| `new_2026-11-11/refly_preregistration.md` | `docs/thesis/refly_priors/preregistration.md` (incl. AMENDMENTS 1 and 2; re-copied 2026-11-12) |
| `new_2026-11-11/numbers_refly.md` | `docs/thesis/refly_priors/numbers_refly.md` (added 2026-11-12) |
| `new_2026-11-11/ekf3_heading_preregistration.md` | `docs/thesis/ekf3_heading_replay/preregistration.md` |
| `new_2026-11-11/numbers_extras.md` | `docs/thesis/closed_loop_extras/numbers_extras.md` |
| `new_2026-11-11/numbers_cl_heading_perflight.md` | `docs/thesis/numbers_cl_heading_perflight.md` (added 2026-11-12) |

| `new_2026-11-11/numbers_ekf3_heading.md` | `docs/thesis/ekf3_heading_replay/numbers_ekf3_heading.md` (added 2026-11-12) |
| `new_2026-11-11/ekf3_heading_results.md` | `docs/thesis/ekf3_heading_replay/results.md` (added 2026-11-12) |
| `new_2026-11-11/numbers_fgo_gate_count.md` | `docs/thesis/diagnostics/numbers_fgo_gate_count.md` (added 2026-11-12; DIAGNOSTIC) |
| `new_2026-11-11/digest_2026-11-12.md` | `docs/thesis/tier1/digest_2026-11-12_regeneration.md` (added 2026-11-12) |
| `new_2026-11-11/fgo_gate_count_results.md` | `docs/thesis/diagnostics/fgo_gate_count_results.md` (added 2026-11-12; DIAGNOSTIC; see its §6a correction) |

