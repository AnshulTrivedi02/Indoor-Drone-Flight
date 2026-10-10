#!/usr/bin/env python3
"""Attribution study (ruling 2026-10-10 item 12): write the job list for eval/run_jobs_resumable.sh.

Each estimator runs with its two corrections in all four combinations. Cells are named by the corrections APPLIED,
which is the complement of the ATTRIB_* toggles SET (the toggles revert a correction):
  UKF  U_none (both reverted) | U_derot (derotation fix only) | U_jitter (jitter fix only) | U_both (= default code)
  FGO  F_none (both reverted) | F_noise (noise fix only)      | F_cap (yaw-cap gate only)  | F_both (= default code)
Every output goes to <scratch>/out/<cell>/<trial>/... (UKF_OUT_ROOT / FGO_OUT_ROOT); packed bags are read from scratch
copies (UKF_BAG_ROOT / FGO_BAG_ROOT). Inputs other than the bag come read-only from the trial directory.
Usage: make_jobs.py <worktree> <scratch> > jobs.txt"""
import sys

W, S = sys.argv[1], sys.argv[2]
ENV = "OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1"
UKF_CELLS = {"U_none": "ATTRIB_UKF_RAW_DEROT=1 ATTRIB_UKF_OLD_JITTER=1", "U_derot": "ATTRIB_UKF_OLD_JITTER=1",
             "U_jitter": "ATTRIB_UKF_RAW_DEROT=1", "U_both": ""}
FGO_CELLS = {"F_none": "ATTRIB_FGO_OLD_BINIT=1 ATTRIB_FGO_UNGATED_CAP=1", "F_noise": "ATTRIB_FGO_UNGATED_CAP=1",
             "F_cap": "ATTRIB_FGO_OLD_BINIT=1", "F_both": ""}
PY_UKF, PY_FGO = "/home/makerspace/venv-evo/bin/python", "/home/makerspace/venv-fgo/bin/python"
PACKED = "UKF_BAG_ROOT={S}/bags FGO_BAG_ROOT={S}/bags".format(S=S)

# (job tag, estimator, script args, packed bag?) -- the same argument forms as the final re-run's job lines:
#   dsn: eval/run_set_eval.sh (ukf_replay.py T; fgo_replay.py T 0.25); fwd arms: batches/phase4_replays.jobs;
#   O: batches/final_rerun/room_O.jobs (room_fgo_replay.py T --gnss). O runs first (longest).
RUNS = [(f"fgoO__{t}", "fgo", f"src/estimators/fgo/room_fgo_replay.py {t} --gnss", False) for t in ("O_r1", "O_r2", "O_r3b")]
RUNS += [(f"fgo__{t}__heading", "fgo", f"src/estimators/fgo/fgo_replay.py {t} 0.25 2 heading", True)
         for t in ("fwdplainc_tex_r1", "fwdplainc_trans_r1", "fwdc_tex_r1")]
RUNS += [("fgo__fwdc_tex_r1__baseline", "fgo", "src/estimators/fgo/fgo_replay.py fwdc_tex_r1 0.25 2 baseline", True)]
RUNS += [(f"fgo__{t}", "fgo", f"src/estimators/fgo/fgo_replay.py {t} 0.25", True)
         for t in ("dsn_tex_r1", "dsn_tex_r2", "dsn_tex_r3", "dsn_tex_r6")]
RUNS += [(f"ukf__{t}", "ukf", f"src/estimators/ukf_replay.py {t}", True) for t in ("dsn_tex_r1", "dsn_tex_r2", "dsn_tex_r3")]
RUNS += [(f"ukf__fwdc_tex_r1__{a}", "ukf", f"src/estimators/ukf_replay.py fwdc_tex_r1 {a}", True) for a in ("heading", "baseline")]

for tag, est, args, packed in RUNS:
    cells, py, root = (UKF_CELLS, PY_UKF, "UKF_OUT_ROOT") if est == "ukf" else (FGO_CELLS, PY_FGO, "FGO_OUT_ROOT")
    for cell, tog in cells.items():
        env = " ".join(x for x in (ENV, tog, f"{root}={S}/out/{cell}", PACKED if packed else "") if x)
        print(f"{cell}__{tag} cd {W} && env {env} nice -n 10 {py} {args}")
