#!/usr/bin/env python3
"""Attribution study scorer (ruling 2026-10-10 item 12). DIAGNOSTIC; reads scratch replay outputs, writes one JSON.

For every corridor run (bag x estimator x arm) and every cell (corrections applied: none / A only / B only / both):
  * evo -a (cruise): eval/three_way_eval.py's own cruise_window (from the trial's ukf/ground_truth.tum), crop and
    evo_ape_a, applied to the scratch TUM and its own ground_truth.tum (three_way_eval --est cannot read outside the
    trial directory). Also the failure metrics (displacement ratio).
  * heading arms: yaw error max / RMS over the whole cruise, headings fused / valid, correct headings rejected and
    lockout episodes (eval/f1_eval.py's definitions, copied here because f1_eval runs on import), bgz mean.
  * the same metrics for the STORED final output (trial dir) and the ARCHIVED pre-final output
    (~/thesis_data/pre_final_trials), plus byte-identity: cell "both" vs stored final, cell "none" vs archive.
Experiment O: eval/o_score.py --est-root <cell root> per cell (venv-tags), FGO hindsight / live indoor RMSE.
Attribution per metric (two corrections A, B; N = none, a = A only, b = B only, T = both):
  dA = mean of (a - N) and (T - b); dB likewise; interaction I = T - a - b + N; shares dA/(T-N), dB/(T-N) (sum to 1).
Usage (venv-ardupilot): score.py <scratch> --json OUT"""
import argparse, filecmp, json, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); EV = os.path.dirname(HERE)
sys.path.insert(0, EV); sys.path.insert(0, os.path.join(EV, "..", "src", "estimators"))
from three_way_eval import cruise_window, crop, evo_ape_a, failure_metrics, write_tum
from cruise_window import cruise_bounds
from measurement_models import forward_events
import tempfile

TD = os.path.expanduser("~/thesis_data/trials"); ARCH = os.path.expanduser("~/thesis_data/pre_final_trials")
wrap = lambda a: (a + np.pi) % (2 * np.pi) - np.pi
UKF_CELLS = ("U_none", "U_derot", "U_jitter", "U_both")      # corrections APPLIED (A = derotation, B = jitter)
FGO_CELLS = ("F_none", "F_noise", "F_cap", "F_both")         # (A = noise, B = yaw-cap gate)
RUNS = ([(t, "ukf", "ukf") for t in ("dsn_tex_r1", "dsn_tex_r2", "dsn_tex_r3")]
        + [("fwdc_tex_r1", "ukf_heading", "ukf"), ("fwdc_tex_r1", "ukf_baseline", "ukf")]
        + [(t, "fgo", "fgo") for t in ("dsn_tex_r1", "dsn_tex_r2", "dsn_tex_r3", "dsn_tex_r6")]
        + [("fwdc_tex_r1", "fgo_heading", "fgo"), ("fwdc_tex_r1", "fgo_baseline", "fgo"),
           ("fwdplainc_tex_r1", "fgo_heading", "fgo"), ("fwdplainc_trans_r1", "fgo_heading", "fgo")])


def tum_quat_yaw(d):
    qx, qy, qz, qw = d[:, 4], d[:, 5], d[:, 6], d[:, 7]
    return np.unwrap(np.arctan2(2 * (qw * qz + qx * qy), 1 - 2 * (qy * qy + qz * qz)))


def heading_metrics(tr, d, est, w):
    """f1_eval definitions (yaw_err, accept_hard, counts) on the whole cruise window w = (c0, c1)."""
    g = np.load(f"{TD}/{tr}/fwd_meas/gt_eval_only.npz")["g"]           # t, x(E), y(N), unwrapped ENU yaw
    c0, c1 = cruise_bounds(g[:, 0], g[:, 1], g[:, 2])
    sel = lambda t: (t >= c0) & (t <= c1)
    a = np.loadtxt(f"{d}/{est}_traj.tum"); t = a[:, 0]; yaw = tum_quat_yaw(a); m = sel(t)
    e = np.degrees(wrap(yaw[m] - (np.interp(t[m], g[:, 0], g[:, 3]) - np.pi / 2)))
    out = {"yaw_rms_deg": float(np.sqrt(np.mean(e ** 2))), "yaw_max_deg": float(np.abs(e).max())}
    ev = forward_events(tr, "heading"); H = np.array([(tt, dd[0]) for tt, _, dd in ev if dd[0] is not None])
    z = np.load(f"{d}/timing_and_fwd.npz")
    if est == "ukf":
        L = z["nis_psi"]; tt, ok = L[:, 0], L[:, 2] > 0.5; lo, hi = -0.002, 0.002
    else:
        L = z["fwd_log"]; L = L[L[:, 1] == 0]; tt, ok = L[:, 0], L[:, 3] > 0.5; lo, hi = -1e-6, 0.0334
    acc = np.zeros(len(H), bool); j = np.searchsorted(tt, H[:, 0] + lo)
    for i, k in enumerate(j):
        if k < len(tt) and tt[k] - H[i, 0] <= hi:
            acc[i] = ok[k]
    mm = sel(H[:, 0]); psi_true = np.interp(H[:, 0], g[:, 0], g[:, 3]) - np.pi / 2
    err = np.degrees(np.abs(wrap(H[:, 1] - psi_true))); correct = mm & (err <= 1.0); rej_c = correct & ~acc
    ci = np.where(correct)[0]; lock = 0; start = None
    for a_, i in enumerate(ci):
        if rej_c[i]:
            start = H[i, 0] if start is None else start
            if H[i, 0] - start >= 3.0 and (a_ + 1 == len(ci) or not rej_c[ci[a_ + 1]]):
                lock += 1
        else:
            start = None
    fs = json.load(open(f"{d}/fwd_stats.json"))["counts"]
    out.update({"headings_fused": fs["psi_fused"], "headings_valid": fs["psi_valid"],
                "correct_rejected": int(rej_c.sum()), "lockout_episodes": lock})
    return out


def metrics_txt(d):
    try:
        return {k: float(v) for k, v in (ln.strip().split("=") for ln in open(f"{d}/metrics.txt") if "=" in ln)}
    except OSError:
        return {}


def score_dir(tr, sub, est, d, tmp):
    if not os.path.exists(f"{d}/{est}_traj.tum"):
        return None
    t0, t1 = cruise_window(tr)
    ref, e = np.loadtxt(f"{d}/ground_truth.tum"), np.loadtxt(f"{d}/{est}_traj.tum")
    rc, ec = f"{tmp}/ref.tum", f"{tmp}/est.tum"
    write_tum(rc, crop(ref, t0, t1)); write_tum(ec, crop(e, t0, t1))
    mt = metrics_txt(d)
    r = {"evo_a_cruise": evo_ape_a(rc, ec), "disp_ratio": failure_metrics(ref, e, t0, t1)["disp_ratio"],
         "bgz_mean_dpm": mt.get("bgz_mean"), "yaw_drift_dpm": mt.get("yaw_drift"),
         "yaw_fire": mt.get("yaw_fire"), "yaw_check": mt.get("yaw_check")}
    if sub.endswith("heading"):
        r.update(heading_metrics(tr, d, est, (t0, t1)))
    return r


def same(d1, d2, est):
    """Byte identity of the deterministic outputs (timing_and_fwd.npz holds wall-clock times; FGO metrics.txt has
    step_* timing lines, compared without them)."""
    res = {}
    for f in (f"{est}_traj.tum", "ground_truth.tum", "bgz_series.txt", "fwd_stats.json"):
        if os.path.exists(f"{d1}/{f}") or os.path.exists(f"{d2}/{f}"):
            res[f] = os.path.exists(f"{d1}/{f}") and os.path.exists(f"{d2}/{f}") and filecmp.cmp(f"{d1}/{f}", f"{d2}/{f}", shallow=False)
    strip = lambda p: [l for l in open(p) if not l.startswith("step_")] if os.path.exists(p) else None
    res["metrics.txt(no timing)"] = strip(f"{d1}/metrics.txt") is not None and strip(f"{d1}/metrics.txt") == strip(f"{d2}/metrics.txt")
    return res


def attribution(N, a, b, T):
    if None in (N, a, b, T):
        return None
    dA, dB = ((a - N) + (T - b)) / 2, ((b - N) + (T - a)) / 2; tot = T - N
    return {"total": tot, "dA": dA, "dB": dB, "A_alone": a - N, "B_alone": b - N, "interaction": T - a - b + N,
            "share_A": dA / tot if abs(tot) > 1e-12 else None, "share_B": dB / tot if abs(tot) > 1e-12 else None}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("scratch"); ap.add_argument("--json", required=True)
    ap.add_argument("--skip-o", action="store_true"); a = ap.parse_args()
    S = a.scratch; out = {"corridor": {}, "O": {}}
    with tempfile.TemporaryDirectory() as tmp:
        for tr, sub, est in RUNS:
            cells = UKF_CELLS if est == "ukf" else FGO_CELLS
            key = f"{tr}/{sub}"; r = {"cells": {}}
            for c in cells:
                r["cells"][c] = score_dir(tr, sub, est, f"{S}/out/{c}/{tr}/{sub}", tmp)
            r["stored_final"] = score_dir(tr, sub, est, f"{TD}/{tr}/{sub}", tmp)
            r["archived_pre_final"] = score_dir(tr, sub, est, f"{ARCH}/{tr}/{sub}", tmp)
            r["identity_both_vs_stored_final"] = same(f"{S}/out/{cells[3]}/{tr}/{sub}", f"{TD}/{tr}/{sub}", est)
            r["identity_none_vs_archived_pre_final"] = same(f"{S}/out/{cells[0]}/{tr}/{sub}", f"{ARCH}/{tr}/{sub}", est)
            v = {c: r["cells"][c] for c in cells}
            r["attribution"] = {m: attribution(*(None if v[c] is None else v[c].get(m) for c in cells))
                                for m in ("evo_a_cruise", "yaw_max_deg", "yaw_rms_deg", "bgz_mean_dpm", "headings_fused")
                                if all(v[c] is not None and v[c].get(m) is not None for c in cells)}
            out["corridor"][key] = r
            print(key, {c: (None if v[c] is None else round(v[c]["evo_a_cruise"], 3)) for c in cells},
                  "final", None if r["stored_final"] is None else round(r["stored_final"]["evo_a_cruise"], 3),
                  "pre", None if r["archived_pre_final"] is None else round(r["archived_pre_final"]["evo_a_cruise"], 3),
                  "id_both", all(r["identity_both_vs_stored_final"].values()),
                  "id_none", all(r["identity_none_vs_archived_pre_final"].values()), flush=True)
    if not a.skip_o:
        PY = os.path.expanduser("~/venv-tags/bin/python")
        for tr in ("O_r1", "O_r2", "O_r3b"):
            o = {"cells": {}}
            for c in FGO_CELLS:
                j = f"{S}/oscore/{c}_{tr}.json"; os.makedirs(os.path.dirname(j), exist_ok=True)
                subprocess.run([PY, f"{EV}/o_score.py", tr, "--est-root", f"{S}/out/{c}", "--json", j], check=True,
                               capture_output=True)
                tk = json.load(open(j))["tracks"]
                o["cells"][c] = {"fgo_batch_indoor_rmse": tk["FGO hindsight (whole-flight batch)"]["indoor_rmse_m"],
                                 "fgo_live_indoor_rmse": tk["FGO live"]["indoor_rmse_m"]}
            for nm, root in (("stored_final", TD), ("archived_pre_final", ARCH)):
                d = f"{root}/{tr}/room_fgo"
                o[f"identity_{'both' if nm == 'stored_final' else 'none'}_vs_{nm}"] = {
                    f: filecmp.cmp(f"{S}/out/{'F_both' if nm == 'stored_final' else 'F_none'}/{tr}/room_fgo/{f}", f"{d}/{f}", shallow=False)
                    for f in ("fgo_live.tum", "fgo_batch.tum")}
            o["attribution"] = {m: attribution(*(o["cells"][c][m] for c in FGO_CELLS))
                                for m in ("fgo_batch_indoor_rmse", "fgo_live_indoor_rmse")}
            out["O"][tr] = o
            print(tr, {c: round(o["cells"][c]["fgo_batch_indoor_rmse"], 3) for c in FGO_CELLS},
                  o["identity_both_vs_stored_final"], o["identity_none_vs_archived_pre_final"], flush=True)
    os.makedirs(os.path.dirname(os.path.abspath(a.json)), exist_ok=True)
    json.dump(out, open(a.json, "w"), indent=1)
    print("[out]", a.json)


if __name__ == "__main__":
    main()
