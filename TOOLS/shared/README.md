# TOOLS/shared

Shared configuration utilities used by all tools in this project.

## config.py

Provides two things:

### Tool path resolution

```python
from TOOLS.shared.config import get_openvsp_launcher, get_xflr5_exe

launcher = get_openvsp_launcher()  # Path to openvsp-python.cmd
xflr5    = get_xflr5_exe()         # Path to xflr5.exe, or None
```

Tool paths are resolved in order:
1. Environment variable (`OPENVSP_LAUNCHER`, `XFLR5_EXE`)
2. `tools_config.json` at the project root

### Aircraft specification

```python
from TOOLS.shared.config import AircraftSpec

spec = AircraftSpec()              # auto-detect AIRCRAFT/aircraft_spec.json
spec = AircraftSpec("my_spec.json")
spec = AircraftSpec.from_json(path)

spec.mtow_kg           # float or None
spec.vstall_limit_ms   # float or None
spec.engine_power_w    # float or None (converts hp -> W if needed)
spec.cruise_speed_ms   # float or None
spec.vcruise_ref_ms    # float or None
spec.empty_mass_spec_kg
spec.x_cg_m
spec.wing_area_m2
spec.wing_span_m
spec.wing_mac_m
spec.RHO_SL            # 1.225 kg/m³ (class constant)
spec.G                 # 9.81 m/s²  (class constant)
```

Spec file is resolved in order:
1. Path passed to constructor
2. `AIRCRAFT_SPEC` environment variable
3. `AIRCRAFT/aircraft_spec.json` in the project root

All properties return `None` if the field is not present — tools must handle this gracefully.

## Usage in scripts run via openvsp-python

Add this before importing from TOOLS.shared:

```python
PROJECT_ROOT = Path(__file__).resolve().parents[N]  # N levels up to project root
sys.path.insert(0, str(PROJECT_ROOT))
from TOOLS.shared.config import AircraftSpec, get_openvsp_launcher
```

## tools_config.json

Located at the project root. Contains paths to external executables:

```json
{
  "openvsp_launcher": "C:\\path\\to\\openvsp-python.cmd",
  "xflr5_exe": "C:\\path\\to\\xflr5.exe"
}
```

Override at runtime with environment variables instead of editing this file.
