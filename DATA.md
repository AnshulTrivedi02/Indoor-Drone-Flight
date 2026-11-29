# Data

The flight data behind this thesis is not in the repository: the ROS 2 bags alone are about 150 GB. This page describes
what the data is, how big each part is, how it is archived, and the checksum files kept here.

All sizes are decimal (1 GB = 10^9 bytes), measured on 29 Nov 2026.

## What the data is

The data lives in one folder, `thesis_data/`, in four parts.

| Part | Uncompressed | Files | Contents |
|---|---|---|---|
| `trials/` | 151.8 GB | 9,863 | One folder per flight (312 folders), simulated with the harness in `scripts/` |
| `tier1/` | 0.4 GB | 1,757 | Outputs of the pre-registered extension experiments (Experiments 2 to 6; see `docs/thesis/tier1/`) |
| `batches/` | 0.02 GB | 4,007 | State and logs of the resumable batch runner (`trials.log`, `STATUS`), one folder per batch |
| other | 27.0 GB | 18,278 | Diagnostic and validation runs, snapshots of earlier trial sets kept before each re-run (`trials_pre_rerun`, `pre_final_trials`, `pre_final2_trials`, `pre_d15_trials`), the EKF3 heading Replay outputs, the real-flight bench runs (`wbench`), firmware builds and SITL parameter backups |
| **Total** | **179.2 GB** | | |

### A trial folder

Each `trials/<name>/` folder holds one flight:

- `bag/`: the ROS 2 bag, either SQLite (`.db3`) or zstd-compressed (`.zst`). It records ground truth, the IMU, optical
  flow, LiDAR range, attitude rates, the EKF pose and the clock (sim time).
- `ardupilot.bin`: the ArduPilot dataflash log, which is the source of EKF3's own estimate (`XKF1`).
- `metadata.yaml`: world, speed, altitude, duration, the `thesis_ws` git commit and host.
- `run_trial.log` and `logs/`: harness and per-process logs.
- `imu_gaps.json`: the IMU gap check, run before any replay.
- Estimator outputs written by the offline replays and evaluation: `ekf3/`, `ukf/`, `fgo/` and variants.

Folders ending in `_ABORTED` or `_IMUGAP` are flights the harness or the IMU gap check set aside. They are kept
for the record and are not used in any result.

### Trial names

The prefix gives the dataset or experiment. The main ones:

| Prefix | Dataset |
|---|---|
| `dsn_` | Standard sensors, no compass, corridor worlds (Experiment 1A) |
| `fwdc_`, `fwdplainc_`, `p1c_` | Forward camera with a ceiling, line-textured or plain walls (Experiment 1B) |
| `cl_` | Closed-loop flights, where each estimator flies the vehicle (Experiment 1C) |
| `T_` | AprilTag room flights (Experiments 2 and 3) |
| `O_` | Outdoor to indoor (Experiment 4) |
| `H_` | Tag hold and safety tests (Experiment 5) |
| `E6M_` | Map-reuse mapping flights (Experiment 6) |
| `ds_`, `fwd_` | Earlier datasets kept for reference (compass active, or forward camera without a ceiling); superseded |

The rest are development, validation and diagnostic flights (for example `sweep_`, `stage_`, `corridor_`, `gt_`,
`tag_`, `ukf_`, `fgo_`).

## Archive layout

The data is packed as three tar archives compressed with zstd at level 9:

| Archive | Size | Holds (paths inside the archive) |
|---|---|---|
| `thesis_data_trials.tar.zst` | 70.9 GB | `trials/` |
| `thesis_data_tier1_batches.tar.zst` | 0.16 GB | `tier1/`, `batches/` |
| `thesis_data_other.tar.zst` | 17.4 GB | every other top-level entry of `thesis_data/` |

Paths inside each archive are relative to `thesis_data/` (for example `trials/dsn_tex_r1/bag/`). The scripts expect
the folder at `~/thesis_data`. The compressed total is 88.4 GB. The trials archive compresses less than the others
because about a third of its bag data (35 % by size) was already zstd-compressed when recorded.

## Checksum files

[`data/checksums/`](data/checksums/) holds one SHA-256 file per archive, in `sha256sum` format:

| File | SHA-256 |
|---|---|
| `thesis_data_trials.tar.zst.sha256` | `835b1027ee916910760ebb78296dcb865122045a7c53be33a53437f479b264f1` |
| `thesis_data_tier1_batches.tar.zst.sha256` | `3f94bda4f672ff14978d6f834a39b5e6e2e4c4afffef83197492f242bee82a33` |
| `thesis_data_other.tar.zst.sha256` | `9247a5f04cf85c928f4cc6ef691f9ff052c27e9a1fac81065a925401de8c738b` |

To check an archive, run `sha256sum -c <file>.sha256` in the folder that holds both. Each archive was also checked
against its source when it was made: the file count inside it matches the source folder. One trial (`dsn_tex_r1`) was
extracted, matched its original byte for byte, and gave identical evaluation results.
