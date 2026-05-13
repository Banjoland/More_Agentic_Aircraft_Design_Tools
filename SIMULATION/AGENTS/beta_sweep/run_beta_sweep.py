"""
VSPAERO VLM beta (sideslip) sweep simulation — directional and lateral stability.

Loads the most recent MODEL_*.vsp3 from AIRCRAFT/ (or the path given as --model),
runs a VLM beta sweep via the OpenVSP Python API at a fixed alpha, and writes
results to SIMULATION/results/<model_stem>_beta_sweep.json.

Computes lateral-directional stability derivatives via linear regression:
  CY_beta  — side-force derivative
  Cl_beta  — rolling-moment derivative / dihedral effect (negative = stable)
  Cn_beta  — yawing-moment derivative (positive = directionally stable)

Prints a JSON summary to stdout between BEGIN_JSON / END_JSON sentinels.

Run via openvsp-python:
    openvsp-python run_beta_sweep.py
    openvsp-python run_beta_sweep.py --model path/to/MODEL_xx.vsp3
    openvsp-python run_beta_sweep.py --spec path/to/aircraft_spec.json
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
parser = argparse.ArgumentParser(description="VSPAERO VLM beta sweep")
parser.add_argument("model", nargs="?", help="Path to .vsp3 model (default: latest in AIRCRAFT/)")
parser.add_argument("--spec",        help="Path to aircraft_spec.json")
parser.add_argument("--alpha-fixed", type=float, default=4.0,  help="Fixed alpha for sweep (deg)")
parser.add_argument("--beta-start",  type=float, default=-15.0)
parser.add_argument("--beta-end",    type=float, default=15.0)
parser.add_argument("--beta-npts",   type=int,   default=11)
parser.add_argument("--mach",        type=float, default=0.15)
args = parser.parse_args()

# ── Load aircraft spec ─────────────────────────────────────────────────────────
spec = AircraftSpec(args.spec)
if spec:
    print(f"Spec: {spec.source}", file=sys.stderr)
else:
    print("WARN: no aircraft_spec.json found; reference geometry from companion JSON only", file=sys.stderr)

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
ALPHA_FIXED = args.alpha_fixed
BETA_START  = args.beta_start
BETA_END    = args.beta_end
BETA_NPTS   = args.beta_npts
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
    # ── 1. Compute degenerate geometry ──────────────────────────────────────
    # Symmetry=0 required: mirror plane zeroes out all antisymmetric loads.
    vsp.SetAnalysisInputDefaults("VSPAEROComputeGeometry")
    vsp.SetIntAnalysisInput("VSPAEROComputeGeometry", "GeomSet",     [vsp.SET_NONE], 0)
    vsp.SetIntAnalysisInput("VSPAEROComputeGeometry", "ThinGeomSet", [vsp.SET_ALL],  0)
    vsp.SetIntAnalysisInput("VSPAEROComputeGeometry", "Symmetry",    [0],            0)
    vsp.ExecAnalysis("VSPAEROComputeGeometry")

    # ── 2. Beta sweep at fixed alpha ─────────────────────────────────────────
    vsp.SetAnalysisInputDefaults("VSPAEROSweep")
    vsp.SetIntAnalysisInput("VSPAEROSweep", "GeomSet",     [vsp.SET_NONE], 0)
    vsp.SetIntAnalysisInput("VSPAEROSweep", "ThinGeomSet", [vsp.SET_ALL],  0)
    vsp.SetIntAnalysisInput("VSPAEROSweep", "RefFlag",     [1],            0)
    vsp.SetIntAnalysisInput("VSPAEROSweep", "Symmetry",    [0],            0)
    vsp.SetIntAnalysisInput("VSPAEROSweep", "WakeNumIter", [3],            0)

    if X_CG is not None:
        vsp.SetDoubleAnalysisInput("VSPAEROSweep", "X_cg", [X_CG], 0)
    vsp.SetDoubleAnalysisInput("VSPAEROSweep", "Y_cg", [0.0], 0)
    vsp.SetDoubleAnalysisInput("VSPAEROSweep", "Z_cg", [0.0], 0)

    if wing_ids:
        vsp.SetStringAnalysisInput("VSPAEROSweep", "WingID", wing_ids, 0)

    vsp.SetDoubleAnalysisInput("VSPAEROSweep", "AlphaStart", [ALPHA_FIXED], 0)
    vsp.SetDoubleAnalysisInput("VSPAEROSweep", "AlphaEnd",   [ALPHA_FIXED], 0)
    vsp.SetIntAnalysisInput(   "VSPAEROSweep", "AlphaNpts",  [1],           0)

    vsp.SetDoubleAnalysisInput("VSPAEROSweep", "BetaStart", [BETA_START], 0)
    vsp.SetDoubleAnalysisInput("VSPAEROSweep", "BetaEnd",   [BETA_END],   0)
    vsp.SetIntAnalysisInput(   "VSPAEROSweep", "BetaNpts",  [BETA_NPTS],  0)

    vsp.SetDoubleAnalysisInput("VSPAEROSweep", "MachStart", [MACH], 0)
    vsp.SetDoubleAnalysisInput("VSPAEROSweep", "MachEnd",   [MACH], 0)
    vsp.SetIntAnalysisInput(   "VSPAEROSweep", "MachNpts",  [1],    0)

    rid = vsp.ExecAnalysis("VSPAEROSweep")

finally:
    os.chdir(_orig_dir)

# ── 3. Extract beta sweep results ──────────────────────────────────────────────
rid_vec = vsp.GetStringResults(rid, "ResultsVec")

if not rid_vec:
    print("ERROR: VSPAEROSweep returned no results", file=sys.stderr)
    sys.exit(1)

CY_KEYS  = ["CYtot", "CY"]
CLR_KEYS = ["CMxtot", "Cmxtot", "Cltot", "Cl"]
CN_KEYS  = ["CMztot", "Cmztot", "Cntot", "Cn"]


def _get_double_defensive(sub_rid, key_candidates, fallback=None):
    for k in key_candidates:
        vec = vsp.GetDoubleResults(sub_rid, k)
        if vec:
            return list(vec)
    return fallback


betas, CYs, Cls, Cns, CLs = [], [], [], [], []

polar_found = False
for sub in rid_vec:
    try:
        rname = vsp.GetResultsName(sub)
    except Exception:
        rname = ""
    if "Polar" not in rname:
        continue

    beta_vec = vsp.GetDoubleResults(sub, "Beta")
    cl_vec   = vsp.GetDoubleResults(sub, "CLtot")
    if not beta_vec or not cl_vec:
        continue

    cy_vec  = _get_double_defensive(sub, CY_KEYS,  fallback=[0.0] * len(beta_vec))
    clr_vec = _get_double_defensive(sub, CLR_KEYS, fallback=[0.0] * len(beta_vec))
    cn_vec  = _get_double_defensive(sub, CN_KEYS,  fallback=[0.0] * len(beta_vec))

    n = len(beta_vec)

    def _pad(v, n):
        return list(v) + [0.0] * (n - len(v)) if len(v) < n else list(v)[:n]

    cy_vec  = _pad(cy_vec,  n)
    clr_vec = _pad(clr_vec, n)
    cn_vec  = _pad(cn_vec,  n)
    cl_vec  = _pad(list(cl_vec), n)

    for j in range(n):
        betas.append(round(beta_vec[j], 3))
        CYs.append(round(cy_vec[j],    6))
        Cls.append(round(clr_vec[j],   6))
        Cns.append(round(cn_vec[j],    6))
        CLs.append(round(cl_vec[j],    6))

    polar_found = True
    print(f"INFO: extracted {n} beta points from VSPAERO_Polar sub-result", file=sys.stderr)
    break

if not polar_found:
    print("INFO: VSPAERO_Polar not found; falling back to per-history sub-results", file=sys.stderr)
    n_pts = min(len(rid_vec), BETA_NPTS)
    for i in range(n_pts):
        sub      = rid_vec[i]
        beta_vec = vsp.GetDoubleResults(sub, "Beta")
        cl_vec   = vsp.GetDoubleResults(sub, "CLtot")

        if not beta_vec or not cl_vec:
            continue

        b_val  = beta_vec[-1]
        cl_val = cl_vec[-1]
        cy_v   = _get_double_defensive(sub, CY_KEYS,  fallback=[0.0])
        clr_v  = _get_double_defensive(sub, CLR_KEYS, fallback=[0.0])
        cn_v   = _get_double_defensive(sub, CN_KEYS,  fallback=[0.0])

        cy_val  = cy_v[-1]  if cy_v  else 0.0
        clr_val = clr_v[-1] if clr_v else 0.0
        cn_val  = cn_v[-1]  if cn_v  else 0.0

        if cl_val == 0.0 and cy_val == 0.0 and clr_val == 0.0 and cn_val == 0.0:
            continue

        betas.append(round(b_val,  3))
        CYs.append(round(cy_val,   6))
        Cls.append(round(clr_val,  6))
        Cns.append(round(cn_val,   6))
        CLs.append(round(cl_val,   6))

# ── 4. Detect sweep failure ────────────────────────────────────────────────────
beta_sweep_failed = len(betas) < 2

if beta_sweep_failed:
    print(
        f"ERROR: beta sweep returned only {len(betas)} valid data point(s). "
        "All derivatives set to 0.0.",
        file=sys.stderr,
    )

# ── 5. Stability derivatives ───────────────────────────────────────────────────
def _linfit(xs, ys):
    n   = len(xs)
    xm  = sum(xs) / n
    ym  = sum(ys) / n
    Sxx = sum((x - xm) ** 2 for x in xs)
    Sxy = sum((xs[i] - xm) * (ys[i] - ym) for i in range(n))
    slope = Sxy / Sxx if Sxx != 0 else 0.0
    return slope, ym - slope * xm


if not beta_sweep_failed:
    betas_rad = [math.radians(b) for b in betas]
    CY_beta, _ = _linfit(betas_rad, CYs)
    Cl_beta, _ = _linfit(betas_rad, Cls)
    Cn_beta, _ = _linfit(betas_rad, Cns)
else:
    CY_beta = Cl_beta = Cn_beta = 0.0

# ── 6. Write results ───────────────────────────────────────────────────────────
sweep_table = [
    {"beta_deg": betas[i], "CY": CYs[i], "Cl": Cls[i], "Cn": Cns[i], "CL_lift": CLs[i]}
    for i in range(len(betas))
]

results = {
    "model":               model_path.name,
    "analysis":            "VSPAEROSweep_VLM_beta",
    "alpha_fixed_deg":     ALPHA_FIXED,
    "mach":                MACH,
    "beta_range_deg":      [BETA_START, BETA_END],
    "beta_npts_requested": BETA_NPTS,
    "beta_npts_obtained":  len(betas),
    "reference": {
        "mtow_kg":        spec.mtow_kg,
        "wing_area_m2":   WING_AREA,
        "wing_span_m":    WING_SPAN,
        "wing_mac_m":     WING_MAC,
        "x_cg_m":         X_CG,
        "engine_power_w": spec.engine_power_w,
    },
    "sweep_table":         sweep_table,
    "CY_beta":    round(CY_beta, 5),
    "Cl_beta":    round(Cl_beta, 5),
    "Cn_beta":    round(Cn_beta, 5),
    "directionally_stable": Cn_beta > 0,
    "dihedral_effect":      Cl_beta < 0,
    "Cn_beta_sign": "positive (stable)" if Cn_beta > 0 else "negative (UNSTABLE)",
    "Cl_beta_sign": "negative (stable dihedral)" if Cl_beta < 0 else "positive (adverse/no dihedral)",
    "beta_sweep_failed": beta_sweep_failed,
}

out_file = RESULTS_DIR / f"{model_path.stem}_beta_sweep.json"
out_file.write_text(json.dumps(results, indent=2))

print(f"RESULTS_FILE:{out_file}")
print("BEGIN_JSON")
print(json.dumps(results, indent=2))
print("END_JSON")
