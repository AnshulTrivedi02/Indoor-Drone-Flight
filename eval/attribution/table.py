#!/usr/bin/env python3
"""Markdown tables from eval/attribution/score.py's JSON (attribution study, 2026-10-10). Usage: table.py JSON"""
import json, sys

d = json.load(open(sys.argv[1]))
f = lambda v, n=3: "–" if v is None else (f"{v:.{n}f}" if isinstance(v, float) else str(v))
pct = lambda v: "–" if v is None else f"{100 * v:.0f} %"
NAMES = {"U_none": "none", "U_derot": "derot only", "U_jitter": "jitter only", "U_both": "both",
         "F_none": "none", "F_noise": "noise only", "F_cap": "cap gate only", "F_both": "both"}
print("| bag / arm | metric | none | A only | B only | both (= final) | stored final | archived pre-final | ΔA (share) | ΔB (share) | interaction |")
print("|---|---|---|---|---|---|---|---|---|---|---|")
for key, r in d["corridor"].items():
    cells = list(r["cells"])
    A, B = NAMES[cells[1]], NAMES[cells[2]]
    for m in ("evo_a_cruise", "yaw_max_deg", "headings_fused", "bgz_mean_dpm"):
        if any(r["cells"][c] is None or r["cells"][c].get(m) is None for c in cells):
            continue
        at = r["attribution"].get(m) or {}
        row = [f"{key} ({'UKF' if cells[0][0] == 'U' else 'FGO'}; A = {A}, B = {B})", m]
        row += [f(r["cells"][c][m], 3 if m != "headings_fused" else 0) for c in cells]
        row += [f((r["stored_final"] or {}).get(m)), f((r["archived_pre_final"] or {}).get(m))]
        row += [f"{f(at.get('dA'))} ({pct(at.get('share_A'))})", f"{f(at.get('dB'))} ({pct(at.get('share_B'))})", f(at.get("interaction"))]
        print("| " + " | ".join(row) + " |")
for tr, o in d.get("O", {}).items():
    for m in ("fgo_batch_indoor_rmse", "fgo_live_indoor_rmse"):
        at = o["attribution"][m]
        row = [f"{tr} room_fgo (FGO; A = noise only, B = cap gate only)", m] + [f(o["cells"][c][m]) for c in o["cells"]]
        row += ["", "", f"{f(at['dA'])} ({pct(at['share_A'])})", f"{f(at['dB'])} ({pct(at['share_B'])})", f(at["interaction"])]
        print("| " + " | ".join(row) + " |")
print()
print("| run | 'both' vs stored final | 'none' vs archived pre-final |")
print("|---|---|---|")
for key, r in d["corridor"].items():
    print(f"| {key} | {'IDENTICAL' if all(r['identity_both_vs_stored_final'].values()) else r['identity_both_vs_stored_final']} | "
          f"{'IDENTICAL' if all(r['identity_none_vs_archived_pre_final'].values()) else r['identity_none_vs_archived_pre_final']} |")
for tr, o in d.get("O", {}).items():
    print(f"| {tr}/room_fgo | {'IDENTICAL' if all(o['identity_both_vs_stored_final'].values()) else o['identity_both_vs_stored_final']} | "
          f"{'IDENTICAL' if all(o['identity_none_vs_archived_pre_final'].values()) else o['identity_none_vs_archived_pre_final']} |")
