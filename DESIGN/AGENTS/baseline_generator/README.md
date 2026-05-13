# Agent: baseline_generator

## Role
Creates or modifies a parametric OpenVSP aircraft model by editing `generate.py` and running it via the OpenVSP Python launcher.

## Skill: generate_model

### When to use
When asked to create a new aircraft model — either a fresh baseline or a modified version of an existing design.

### Steps
1. Read the parameter values in the `P` dict at the top of `generate.py`.
2. Apply the requested change (one parameter change per iteration).
3. Run `generate.py` via the OpenVSP launcher:
   ```
   "C:\Users\asgin\OneDrive\Documents\ENGINEERING\AERO\OpenVSP-3.49.0-win64\openvsp-python.cmd" generate.py
   ```
   Run this from the `DESIGN/AGENTS/baseline_generator/` directory.
4. Capture stdout. Parse the JSON between `{` and `}` — it contains the model summary.
5. Confirm the model file was written to `AIRCRAFT/MODEL_<timestamp>.vsp3`.
6. Report back: model filename, wing_area_m2, vstall_est_ms, wingspan_m, and any constraint violations.

### Outputs
- `AIRCRAFT/MODEL_<timestamp>.vsp3` — the new model file
- `AIRCRAFT/MODEL_<timestamp>.json` — companion metadata for simulation/evaluation tools
- JSON summary on stdout with: model_file, configuration, wing_area_m2, aspect_ratio, pod/boom geometry, vstall_est_ms, wingspan_m, mass estimate, vstall_margin_ok, wingspan_ok

### Test
To verify the tool works:
```
python TEST/run_test.py
```
Expected: PASS, model file created in AIRCRAFT/, vstall_margin_ok and wingspan_ok both true.
