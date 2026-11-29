#!/usr/bin/env bash
# H S2/S3 SITL ground tests (docs/h_backends_tag_input.md section 5): UKF then FGO flying on the wall tag; anchor + 60 s hold.
set -u; cd "$(dirname "$0")/.."; source tools/flight_lock.sh
P="$PWD/batches/expH/wtest_profile.json"
for est in ${GT_ESTS:-UKF FGO}; do
  name="H_gt_$(echo $est | tr A-Z a-z)"
  [ -f "$HOME/thesis_data/closed_loop/$name/result.txt" ] && { echo "$name exists, skipping"; continue; }
  flight_lock_acquire "$name" || { echo "no flight lock; stopping"; exit 1; }
  if [ "$est" = UKF ]; then H=1 UKF=1 HPROFILE="$P" sim/tools/closed_loop_run.sh room_wall_tag "$name"
  else H=1 FGO=1 HPROFILE="$P" sim/tools/closed_loop_run.sh room_wall_tag "$name"; fi
  flight_lock_release
  cat "$HOME/thesis_data/closed_loop/$name/result.txt"
done
echo "ground tests done"
