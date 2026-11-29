# Indoor Drone State Estimation under Degraded Sensing

Master's thesis project comparing three state estimators for an indoor quadcopter flying without GNSS:

- **EKF3**, ArduPilot's extended Kalman filter, used as the fixed baseline
- **UKF**, a 15-state unscented Kalman filter written for this project
- **FGO**, online factor-graph optimisation: a GTSAM fixed-lag smoother

All three use the same sensor suite: IMU, a downward optical-flow camera and a downward LiDAR. Some experiments add a
forward camera (corridor vanishing-point heading) or AprilTags. The emphasis is on **robustness under degraded
sensing**: textured, blank (feature-poor) and transition floors in a 20 m × 160 m simulated corridor, plus closed-loop
flights in which each estimator flies the vehicle.

![Without a heading source every estimator drifts into the wall; with the forward-camera heading all three stay on the
centreline](docs/thesis/figures_thesis/F2_heading_stops_sideways_drift.png)

*Without a heading source every estimator drifts sideways into the corridor wall (dashed). With the forward-camera
heading they stay on the true path (solid).*

## Key findings

The authoritative statements are in [`docs/thesis/headline_claims_before_after.md`](docs/thesis/headline_claims_before_after.md),
with values in [`docs/thesis/numbers.md`](docs/thesis/numbers.md). A few results after the final re-runs:

- **Camera heading:** a corridor vanishing-point heading from the forward camera is valid on 9/9 line-textured-wall flights.
- **Heading fusion (line-textured walls, textured floor, offline replays):** fusing that heading cuts position error
  from about 4 m to 0.13–0.14 m (UKF) and 0.06 m (FGO). On plain walls the benefit depends on the assumed initial-yaw
  uncertainty.
- **Standard sensors, textured floor:** the earlier claim that EKF3 beats the FGO was **withdrawn**. The replacement
  verdict is "no ordering claimed": a paired-test mean difference of −0.02 m, 95 % CI [−0.99, +0.95].
- **Blank floor:** without usable flow no estimator bounds position, and the heading does not fix this.
- **Loop closure:** with an AprilTag map, loop closure keeps the FGO's live error bounded. All pre-registered loop-closure
  hypotheses pass 3/3.

Each claim's caveats and its status (HOLDS / CHANGED / WITHDRAWN) are listed in the claims table.

## Repository layout

```
├── bridges/        ROS 2 ↔ MAVLink/Gazebo bridges (IMU, flow, LiDAR, attitude, EKF pose, ground truth, heading, tags)
├── params/         ArduPilot .parm files (GNSS-denied baseline, no-compass comparison config, closed-loop variants)
├── scripts/        Trial harness: run_trial.sh, run_resumable_batch.sh, fly_trial.py, start_sim.sh, record/evaluate
│   └── analysis/   Early flow-characterisation scripts
├── src/
│   ├── estimators/         UKF (ukf_core.py), shared measurement models, FGO (fgo/, GTSAM) and its C++ port (fgo_cpp/)
│   ├── optical_flow_node/  Shi-Tomasi + Lucas-Kanade + RANSAC flow tracker (ROS 2 package)
│   ├── optical_flow_interfaces/  OpticalFlow.msg
│   ├── forward_camera/     Vanishing-point heading and yaw-rate measurement
│   └── tags/               AprilTag measurement
├── sim/            Vendored Gazebo Harmonic worlds and models (corridor worlds, forward-camera drone)
├── eval/           Evaluation and figure scripts; eval/results/ holds the frozen numeric outputs
├── batches/        Batch configurations and job lists, exactly as flown
├── realflight/     Real-flight tooling: mocap safety watcher, SITL bench, flight-controller params
├── tools/          Experiment launchers, checksum/edit guards, tests
├── plots/          Diagnostic and supervisor-meeting figures
├── docs/           Thesis writing pack, figures, tables, pre-registrations, handovers (see docs/README.md)
├── requirements/   Python venv requirements (ArduPilot, evo)
├── METHODOLOGY.md  Full methodology log: every finding, ruling and correction, in order
├── FGO_DESIGN.md   Factor-graph design record
├── PROGRESS.md     Session-by-session progress log
└── CLAUDE.md       Detailed engineering notes (sensor setup, frame conventions, known issues)
```

Architecture overview: [`docs/thesis/figures_thesis/methods_architecture.png`](docs/thesis/figures_thesis/methods_architecture.png).

## Software stack

| Component | Version / detail |
|---|---|
| OS | Ubuntu 24.04 |
| Simulator | Gazebo Harmonic (`gz` CLI) |
| Autopilot | ArduPilot SITL, ArduCopter, pinned at `7bac20cbcc` |
| Middleware | ROS 2 Jazzy, `ros_gz_bridge` |
| Vision | OpenCV (Python) |
| FGO | GTSAM 4.2.1 (separate venv, numpy 1.26) |
| Evaluation | `evo` (ATE / RPE) |

## Running

The scripts expect the workspace at `~/thesis_ws`, ArduPilot at `~/ardupilot` and `ardupilot_gazebo` at
`~/ardupilot_gazebo`. Trial data goes to `~/thesis_data/` (not in this repository, because the bags are large).

```bash
# Build the ROS 2 packages
source /opt/ros/jazzy/setup.bash
colcon build --packages-select optical_flow_interfaces optical_flow_node --symlink-install

# Fly one trial (Gazebo + SITL + bridges + recording, fully scripted)
./scripts/run_trial.sh --world corridor_textured --velocity 0.5 --altitude 2.0 --duration 300 --trial-name demo

# Fly a dataset (resumable; run inside tmux)
./scripts/run_resumable_batch.sh batches/rerun_main.conf my_batch

# Replay the estimators offline on a recorded trial
python3 src/estimators/ukf_replay.py demo
~/venv-fgo/bin/python src/estimators/fgo/fgo_replay.py demo

# Three-way evaluation (cruise-window ATE)
python3 eval/three_way_eval.py demo
```

Manual, terminal-by-terminal launch instructions are in `CLAUDE.md` ("Launch Sequence").

## Notes on history and provenance

- **The tag `thesis-final`** marks the last commit before the reorganisation, with the original root layout. Outputs
  that had never been committed (the writing pack, the `eval/results_pre_*` snapshots and others) were added in the
  next commit, `e4b9aad`. Of the 138 commit SHAs cited in `numbers.md`, `METHODOLOGY.md`, the decision log and the
  writing pack, 137 are on `main`. The other, `b7a3aca`, is kept by the tag `cited-b7a3aca-attribution-study`.
- **Frozen records keep their original paths.** On 2026-11-29 the root-level bridges, `.parm` files and harness
  scripts moved into `bridges/`, `params/` and `scripts/`. Code references were updated without changing any line
  numbers, so `file:line` citations still resolve. Frozen records were deliberately left as written: `batches/*.conf`,
  `eval/results*/`, `METHODOLOGY.md`, the handovers and the writing pack. They describe what actually ran, so they use
  the old paths:

  | old path | new path |
  |---|---|
  | `*_bridge.py`, `ground_truth_pub.py` | `bridges/` |
  | `*.parm` | `params/` |
  | `run_trial.sh`, `run_resumable_batch.sh`, `run_batch_trials.sh`, `record_trial.sh`, `evaluate_trial.sh`, `start_sim.sh`, `stop_sim.sh`, `fly_trial.py`, `fly_forward.py` | `scripts/` |
  | `analyse_derotation.py`, `analyse_flow_sweep.py`, `dump_flow.py` | `scripts/analysis/` |
  | `requirements-*-venv.txt` | `requirements/*-venv.txt` |
  | `param_audit_migration_2026-07-22.txt` | `docs/` |

- Prose follows Australian English.
