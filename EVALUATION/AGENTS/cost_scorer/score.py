"""
Cost-function evaluation agent.

Reads the most recent alpha-sweep results from SIMULATION/results/,
computes cost-function components, and writes a score report to
EVALUATION/scores/<model_stem>_score.json.

Scoring thresholds are loaded from AIRCRAFT/aircraft_spec.json.
Required spec fields:
    vstall_limit_ms    — stall speed limit (m/s)
    vcruise_ref_ms     — cruise speed target (m/s)  [or cruise_speed_ms]
    empty_mass_spec_kg — empty mass limit (kg)

Prints a JSON summary to stdout.

Run (plain python — no OpenVSP API needed):
    python score.py
    python score.py path/to/MODEL_xx_alpha_sweep.json
    python score.py --spec path/to/aircraft_spec.json
"""

import argparse
import json
import math
import sys
from pathlib import Path

# ── Paths ──────────────────────────────────────────────────────────────────────
PROJECT_ROOT = Path(__file__).resolve().parents[3]
SIM_RESULTS  = PROJECT_ROOT / "SIMULATION" / "results"
AIRCRAFT_DIR = PROJECT_ROOT / "AIRCRAFT"
EVAL_SCORES  = PROJECT_ROOT / "EVALUATION" / "scores"
EVAL_SCORES.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(PROJECT_ROOT))
from TOOLS.shared.config import AircraftSpec  # noqa: E402

# ── CLI ────────────────────────────────────────────────────────────────────────
parser = argparse.ArgumentParser(description="Cost-function scorer")
parser.add_argument("sim_file", nargs="?", help="Path to alpha_sweep JSON (default: latest)")
parser.add_argument("--spec", help="Path to aircraft_spec.json")
args = parser.parse_args()

# ── Load aircraft spec ─────────────────────────────────────────────────────────
spec = AircraftSpec(args.spec)
if not spec:
    print("ERROR: aircraft_spec.json not found. Cost function requires vstall_limit_ms, "
          "vcruise_ref_ms, and empty_mass_spec_kg.", file=sys.stderr)
    sys.exit(1)

VSTALL_SPEC    = spec.vstall_limit_ms
VCRUISE_REF    = spec.vcruise_ref_ms
EMPTY_MASS_SPEC = spec.empty_mass_spec_kg
STABILITY_MAX  = 100.0

missing = [k for k, v in [("vstall_limit_ms", VSTALL_SPEC),
                            ("vcruise_ref_ms", VCRUISE_REF),
                            ("empty_mass_spec_kg", EMPTY_MASS_SPEC)] if v is None]
if missing:
    print(f"ERROR: aircraft_spec.json is missing required fields: {missing}", file=sys.stderr)
    sys.exit(1)

# ── Find simulation results ────────────────────────────────────────────────────
if args.sim_file:
    sim_path = Path(args.sim_file).resolve()
else:
    candidates = sorted(SIM_RESULTS.glob("*_alpha_sweep.json"),
                        key=lambda p: p.stat().st_mtime)
    if not candidates:
        print("ERROR: no *_alpha_sweep.json in SIMULATION/results/", file=sys.stderr)
        sys.exit(1)
    sim_path = candidates[-1]

sim = json.loads(sim_path.read_text())
print(f"Scoring: {sim_path.name}", file=sys.stderr)
print(f"Spec:    {spec.source}", file=sys.stderr)

# ── Extract metrics ────────────────────────────────────────────────────────────
vstall   = sim.get("vstall_est_ms",      99.0)
vcruise  = sim.get("vcruise_75pct_ms",    0.0)
cm_alpha = sim.get("Cm_alpha_per_deg",    0.0)
stable   = sim.get("longitudinal_stable", False)

# ── Read empty mass from companion JSON ────────────────────────────────────────
model_name = sim.get("model", sim_path.stem.replace("_alpha_sweep", ""))
model_stem = Path(model_name).stem
companion  = AIRCRAFT_DIR / f"{model_stem}.json"
empty_mass = None
if companion.exists():
    geom = json.loads(companion.read_text())
    empty_mass = geom.get("empty_mass_est_kg")
if empty_mass is None:
    print(f"WARN: no companion JSON for {model_stem}; mass cost set to max", file=sys.stderr)

# ── Cost function 1: Stall speed ──────────────────────────────────────────────
if vstall is None:
    stall_cost = STABILITY_MAX
    stall_note = "vstall not available in sim results - assigning max penalty"
elif vstall <= VSTALL_SPEC:
    stall_cost = 0.0
    stall_note = f"V_stall {vstall:.2f} <= {VSTALL_SPEC} m/s - no penalty"
else:
    stall_cost = (vstall - VSTALL_SPEC) ** 2
    stall_note = f"V_stall {vstall:.2f} > {VSTALL_SPEC} m/s - penalty {stall_cost:.3f}"

# ── Cost function 2: Stability ────────────────────────────────────────────────
if not stable or cm_alpha == 0.0:
    stability_cost = STABILITY_MAX
    stability_note = f"Cm_alpha unresolved or aircraft unstable - max penalty {STABILITY_MAX}"
else:
    cm_alpha_rad   = abs(cm_alpha) * (180.0 / math.pi)
    stability_cost = 1.0 / cm_alpha_rad
    stability_note = (f"Cm_alpha = {cm_alpha:.5f}/deg -> {cm_alpha_rad:.4f}/rad; "
                      f"stability cost = {stability_cost:.4f}")

# ── Cost function 3: Cruise speed reward (subtracted) ────────────────────────
if vcruise is None:
    cruise_reward = 0.0
    cruise_note   = "vcruise not available in sim results - no reward"
else:
    cruise_reward_raw = math.exp(3.0 * (vcruise - VCRUISE_REF) / VCRUISE_REF)
    cruise_reward     = min(cruise_reward_raw, 100.0)
    cruise_note       = (f"V_cruise {vcruise:.2f} m/s vs ref {VCRUISE_REF} m/s - "
                         f"reward {cruise_reward:.4f}")

# ── Cost function 4: Empty mass ───────────────────────────────────────────────
if empty_mass is None:
    mass_cost = STABILITY_MAX
    mass_note = "empty mass unknown - max penalty"
else:
    mass_cost = math.exp(10.0 * (empty_mass - EMPTY_MASS_SPEC) / EMPTY_MASS_SPEC) - 1.0
    mass_note = (f"empty_mass={empty_mass:.1f} kg vs spec {EMPTY_MASS_SPEC:.0f} kg - "
                 f"cost {mass_cost:.4f}")

# ── Total cost ────────────────────────────────────────────────────────────────
total_cost = stall_cost + stability_cost + mass_cost - cruise_reward

# ── Report ────────────────────────────────────────────────────────────────────
report = {
    "model":    sim.get("model", sim_path.stem.replace("_alpha_sweep", "")),
    "sim_file": sim_path.name,
    "spec_file": spec.source,

    "stall_cost":     round(stall_cost,     4),
    "stall_note":     stall_note,
    "stability_cost": round(stability_cost, 4),
    "stability_note": stability_note,
    "cruise_reward":  round(cruise_reward,  4),
    "cruise_note":    cruise_note,
    "mass_cost":      round(mass_cost,      4),
    "mass_note":      mass_note,
    "total_cost":     round(total_cost,     4),

    "inputs": {
        "vstall_ms":           vstall,
        "vstall_spec_ms":      VSTALL_SPEC,
        "vcruise_ms":          vcruise,
        "vcruise_ref_ms":      VCRUISE_REF,
        "cm_alpha_per_deg":    cm_alpha,
        "longitudinal_stable": stable,
        "empty_mass_kg":       empty_mass,
        "empty_mass_spec_kg":  EMPTY_MASS_SPEC,
    },

    "summary": (
        f"total={total_cost:.2f}  "
        f"(stall={stall_cost:.2f}  stability={stability_cost:.2f}  "
        f"mass={mass_cost:.2f}  cruise_reward={cruise_reward:.2f})"
    ),
}

out_file = EVAL_SCORES / f"{sim_path.stem.replace('_alpha_sweep', '')}_score.json"
out_file.write_text(json.dumps(report, indent=2))
print(json.dumps(report, indent=2))
