"""
VSPAERO VLM alpha sweep simulation.

Loads the most recent MODEL_*.vsp3 from AIRCRAFT/ (or the path given as --model),
runs a VLM alpha sweep via the OpenVSP Python API, and writes results to
SIMULATION/results/<model_stem>_alpha_sweep.json.

Aircraft constants (MTOW, stall limit, engine power, etc.) are loaded from
AIRCRAFT/aircraft_spec.json. Geometry fallbacks are read from the companion
.json file written by baseline_generator. Simulation parameters can be
overridden via command-line flags.

Prints a JSON summary to stdout between BEGIN_JSON / END_JSON sentinels.

Run via openvsp-python:
    openvsp-python run_sweep.py
    openvsp-python run_sweep.py --model path/to/MODEL_xx.vsp3
    openvsp-python run_sweep.py --spec path/to/aircraft_spec.json
"""

import argparse
import json
import math
import os
import sys
from pathlib import Path

import openvsp as vsp

# ── Paths ──────────────────────────────────────────────────────────────────────
PROJECT_ROOT = Path(__file__).resolve().parents[3]
AIRCRAFT_DIR = PROJECT_ROOT / "AIRCRAFT"
SIM_DIR      = PROJECT_ROOT / "SIMULATION"
RESULTS_DIR  = SIM_DIR / "results"
RUNS_DIR     = SIM_DIR / "runs"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)
RUNS_DIR.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(PROJECT_ROOT))
from TOOLS.shared.config import AircraftSpec  # noqa: E402

# ── CLI ────────────────────────────────────────────────────────────────────────
parser = argparse.ArgumentParser(description="VSPAERO VLM alpha sweep")
parser.add_argument("model", nargs="?", help="Path to .vsp3 model (default: latest in AIRCRAFT/)")
parser.add_argument("--spec", help="Path to aircraft_spec.json")
parser.add_argument("--alpha-start", type=float, default=-4.0)
parser.add_argument("--alpha-end",   type=float, default=16.0)
parser.add_argument("--alpha-npts",  type=int,   default=11)
parser.add_argument("--mach",        type=float, default=0.15)
args = parser.parse_args()

# ── Load aircraft spec ─────────────────────────────────────────────────────────
spec = AircraftSpec(args.spec)
if spec:
    print(f"Spec: {spec.source}", file=sys.stderr)
else:
    print("WARN: no aircraft_spec.json found; physics calculations disabled", file=sys.stderr)

RHO_SL = AircraftSpec.RHO_SL

# ── Find model ─────────────────────────────────────────────────────────────────
if args.model:
    model_path = Path(args.model).resolve()
else:
    candidates = sorted(AIRCRAFT_DIR.glob("MODEL_*.vsp3"),
                        key=lambda p: p.stat().st_mtime)
    if not candidates:
        print("ERROR: no MODEL_*.vsp3 found in AIRCRAFT/", file=sys.stderr)
        sys.exit(1)
    model_path = candidates[-1]

print(f"Model: {model_path.name}", file=sys.stderr)

# ── Read geometry metadata from companion JSON ─────────────────────────────────
# Companion JSON (written by baseline_generator) takes precedence over spec fallbacks.
WING_AREA = spec.wing_area_m2
WING_SPAN = spec.wing_span_m
WING_MAC  = spec.wing_mac_m
X_CG      = spec.x_cg_m

companion_path = model_path.with_suffix(".json")
if companion_path.exists():
    geom_meta = json.loads(companion_path.read_text())
    WING_AREA = float(geom_meta.get("wing_area_m2", WING_AREA or 0)) or WING_AREA
    WING_SPAN = float(geom_meta.get("wingspan_m",   WING_SPAN or 0)) or WING_SPAN
    WING_MAC  = float(geom_meta.get("wing_mac_m",   WING_MAC  or 0)) or WING_MAC
    X_CG      = float(geom_meta.get("x_cg_m", geom_meta.get("pilot_x_m", X_CG or 0))) or X_CG
else:
    print(f"WARN: no companion JSON for {model_path.name}", file=sys.stderr)

# ── Sweep parameters ───────────────────────────────────────────────────────────
ALPHA_START = args.alpha_start
ALPHA_END   = args.alpha_end
ALPHA_NPTS  = args.alpha_npts
MACH        = args.mach

# ── Load model ─────────────────────────────────────────────────────────────────
vsp.ClearVSPModel()
vsp.ReadVSPFile(str(model_path))
vsp.Update()

wing_ids = vsp.FindGeomsWithName("MainWing")
if not wing_ids:
    print("WARN: 'MainWing' not found; RefFlag will use defaults", file=sys.stderr)

_orig_dir = os.getcwd()
os.chdir(str(RUNS_DIR))

try:
    # ── 1. Compute degenerate geometry (VLM panels) ──────────────────────────
    vsp.SetAnalysisInputDefaults("VSPAEROComputeGeometry")
    vsp.SetIntAnalysisInput("VSPAEROComputeGeometry", "GeomSet",     [vsp.SET_NONE], 0)
    vsp.SetIntAnalysisInput("VSPAEROComputeGeometry", "ThinGeomSet", [vsp.SET_ALL],  0)
    vsp.SetIntAnalysisInput("VSPAEROComputeGeometry", "Symmetry",    [1],            0)
    vsp.ExecAnalysis("VSPAEROComputeGeometry")

    # ── 2. Alpha sweep ───────────────────────────────────────────────────────
    vsp.SetAnalysisInputDefaults("VSPAEROSweep")
    vsp.SetIntAnalysisInput("VSPAEROSweep", "GeomSet",     [vsp.SET_NONE], 0)
    vsp.SetIntAnalysisInput("VSPAEROSweep", "ThinGeomSet", [vsp.SET_ALL],  0)
    vsp.SetIntAnalysisInput("VSPAEROSweep", "RefFlag",     [1],            0)
    vsp.SetIntAnalysisInput("VSPAEROSweep", "Symmetry",    [1],            0)
    vsp.SetIntAnalysisInput("VSPAEROSweep", "WakeNumIter", [3],            0)

    if X_CG is not None:
        vsp.SetDoubleAnalysisInput("VSPAEROSweep", "X_cg", [X_CG], 0)
    vsp.SetDoubleAnalysisInput("VSPAEROSweep", "Y_cg", [0.0], 0)
    vsp.SetDoubleAnalysisInput("VSPAEROSweep", "Z_cg", [0.0], 0)

    if wing_ids:
        vsp.SetStringAnalysisInput("VSPAEROSweep", "WingID", wing_ids, 0)

    vsp.SetDoubleAnalysisInput("VSPAEROSweep", "AlphaStart", [ALPHA_START], 0)
    vsp.SetDoubleAnalysisInput("VSPAEROSweep", "AlphaEnd",   [ALPHA_END],   0)
    vsp.SetIntAnalysisInput(   "VSPAEROSweep", "AlphaNpts",  [ALPHA_NPTS],  0)
    vsp.SetDoubleAnalysisInput("VSPAEROSweep", "MachStart",  [MACH],        0)
    vsp.SetDoubleAnalysisInput("VSPAEROSweep", "MachEnd",    [MACH],        0)
    vsp.SetIntAnalysisInput(   "VSPAEROSweep", "MachNpts",   [1],           0)

    rid = vsp.ExecAnalysis("VSPAEROSweep")

finally:
    os.chdir(_orig_dir)

# ── 3. Extract polar ───────────────────────────────────────────────────────────
rid_vec = vsp.GetStringResults(rid, "ResultsVec")

if not rid_vec:
    print("ERROR: VSPAEROSweep returned no results", file=sys.stderr)
    sys.exit(1)

n_pts = min(len(rid_vec), ALPHA_NPTS)
CM_KEYS = ["CMytot", "CMy", "Cmy", "CMtot"]

alphas, CLs, CDs, CMs = [], [], [], []
for i in range(n_pts):
    a_vec  = vsp.GetDoubleResults(rid_vec[i], "Alpha")
    cl_vec = vsp.GetDoubleResults(rid_vec[i], "CLtot")
    cd_vec = vsp.GetDoubleResults(rid_vec[i], "CDtot")

    if not a_vec or not cl_vec:
        continue

    cd_val = cd_vec[-1] if cd_vec else 0.0
    if cd_val == 0.0 and cl_vec[-1] == 0.0:
        continue

    cm_val = 0.0
    for ck in CM_KEYS:
        cm_res = vsp.GetDoubleResults(rid_vec[i], ck)
        if cm_res:
            cm_val = cm_res[-1]
            break

    alphas.append(round(a_vec[-1],  3))
    CLs.append(   round(cl_vec[-1], 6))
    CDs.append(   round(cd_val,     6))
    CMs.append(   round(cm_val,     6))

if len(alphas) < 2:
    print(
        f"ERROR: VSPAEROSweep returned only {len(alphas)} valid polar point(s); "
        "cannot compute stability or performance derivatives",
        file=sys.stderr,
    )
    sys.exit(1)

# ── 4. Stability and performance derivatives ───────────────────────────────────
def _linfit(xs, ys):
    n   = len(xs)
    xm  = sum(xs) / n
    ym  = sum(ys) / n
    Sxx = sum((x - xm)**2 for x in xs)
    Sxy = sum((xs[i] - xm)*(ys[i] - ym) for i in range(n))
    slope = Sxy / Sxx if Sxx != 0 else 0.0
    return slope, ym - slope * xm

CL_alpha_per_deg, CL_0 = _linfit(alphas, CLs)
Cm_alpha_per_deg, Cm_0 = _linfit(alphas, CMs)

CL_max = max(CLs)

# Performance estimates — only possible when spec + geometry are available
vstall_est    = None
vcruise       = None
cl_cruise     = None
cd_cruise     = None
ld_cruise     = None
vstall_ok     = None

MTOW_N     = spec.mtow_n
P_ENGINE_W = spec.engine_power_w

if MTOW_N and WING_AREA:
    vstall_est = math.sqrt(2.0 * MTOW_N / (RHO_SL * WING_AREA * CL_max))
    if spec.vstall_limit_ms:
        vstall_ok = vstall_est < spec.vstall_limit_ms

    if P_ENGINE_W:
        def _interp_at_cl(cl_target, xs, ys):
            for i in range(len(xs)-1):
                if (xs[i] <= cl_target <= xs[i+1]) or (xs[i] >= cl_target >= xs[i+1]):
                    t = (cl_target - xs[i]) / (xs[i+1] - xs[i])
                    return ys[i] + t * (ys[i+1] - ys[i])
            return None

        P_avail = 0.75 * P_ENGINE_W
        v_lo, v_hi = 20.0, 120.0
        for _ in range(60):
            v_mid  = 0.5 * (v_lo + v_hi)
            cl_mid = 2.0 * MTOW_N / (RHO_SL * v_mid**2 * WING_AREA)
            cd_mid = _interp_at_cl(cl_mid, CLs, CDs) or CDs[-1]
            p_req  = 0.5 * RHO_SL * v_mid**3 * WING_AREA * cd_mid
            if p_req < P_avail:
                v_lo = v_mid
            else:
                v_hi = v_mid
            if v_hi - v_lo < 0.01:
                vcruise = v_mid
                break
        if vcruise is None:
            vcruise = 0.5 * (v_lo + v_hi)

        cl_cruise = 2.0 * MTOW_N / (RHO_SL * vcruise**2 * WING_AREA)
        cd_cruise = _interp_at_cl(cl_cruise, CLs, CDs) or CDs[len(CDs)//2]
        ld_cruise = cl_cruise / cd_cruise if cd_cruise else 0.0

# ── 5. Write results ───────────────────────────────────────────────────────────
polar = [{"alpha_deg": alphas[i], "CL": CLs[i], "CD": CDs[i], "CM": CMs[i],
          "LD": round(CLs[i]/CDs[i], 2) if CDs[i] > 0 else 0}
         for i in range(len(alphas))]

results = {
    "model":           model_path.name,
    "analysis":        "VSPAEROSweep_VLM",
    "mach":            MACH,
    "alpha_range_deg": [ALPHA_START, ALPHA_END],
    "reference": {
        "mtow_kg":        spec.mtow_kg,
        "wing_area_m2":   WING_AREA,
        "wing_span_m":    WING_SPAN,
        "wing_mac_m":     WING_MAC,
        "x_cg_m":         X_CG,
        "engine_power_w": spec.engine_power_w,
    },
    "polar":              polar,
    "CL_alpha_per_deg":   round(CL_alpha_per_deg, 5),
    "CL_0":               round(CL_0, 5),
    "Cm_alpha_per_deg":   round(Cm_alpha_per_deg, 5),
    "Cm_0":               round(Cm_0, 5),
    "CL_max_vlm":         round(CL_max, 4),
    "vstall_est_ms":      round(vstall_est, 2) if vstall_est is not None else None,
    "vstall_limit_ms":    spec.vstall_limit_ms,
    "vstall_ok":          vstall_ok,
    "vcruise_75pct_ms":   round(vcruise, 2) if vcruise is not None else None,
    "CL_cruise":          round(cl_cruise, 4) if cl_cruise is not None else None,
    "CD_cruise":          round(cd_cruise, 6) if cd_cruise is not None else None,
    "LD_cruise":          round(ld_cruise, 2) if ld_cruise is not None else None,
    "longitudinal_stable": Cm_alpha_per_deg < 0,
    "Cm_alpha_sign":       "negative (stable)" if Cm_alpha_per_deg < 0 else "positive (UNSTABLE)",
}

out_file = RESULTS_DIR / f"{model_path.stem}_alpha_sweep.json"
out_file.write_text(json.dumps(results, indent=2))

print(f"RESULTS_FILE:{out_file}")
print("BEGIN_JSON")
print(json.dumps(results, indent=2))
print("END_JSON")
