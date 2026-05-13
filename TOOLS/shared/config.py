"""
Shared configuration loader for aircraft design tools.

Tool paths (OpenVSP, xflr5) are resolved in this order:
  1. Environment variable (OPENVSP_LAUNCHER, XFLR5_EXE)
  2. tools_config.json at the project root

Aircraft spec values are resolved from an AircraftSpec instance loaded from:
  1. Path passed explicitly
  2. AIRCRAFT_SPEC environment variable
  3. AIRCRAFT/aircraft_spec.json in the project root
"""

import json
import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
_TOOLS_CONFIG_FILE = PROJECT_ROOT / "tools_config.json"


def _load_tools_config() -> dict:
    if _TOOLS_CONFIG_FILE.exists():
        return json.loads(_TOOLS_CONFIG_FILE.read_text())
    return {}


def get_openvsp_launcher() -> Path:
    """Return the path to the OpenVSP Python launcher (.cmd on Windows)."""
    if "OPENVSP_LAUNCHER" in os.environ:
        p = Path(os.environ["OPENVSP_LAUNCHER"])
        if p.exists():
            return p
        raise FileNotFoundError(
            f"OPENVSP_LAUNCHER env var points to missing file: {p}"
        )

    cfg = _load_tools_config()
    if "openvsp_launcher" in cfg:
        p = Path(cfg["openvsp_launcher"])
        if p.exists():
            return p

    raise FileNotFoundError(
        "OpenVSP launcher not found. Set the OPENVSP_LAUNCHER environment variable "
        "or add 'openvsp_launcher' to tools_config.json at the project root."
    )


def get_xflr5_exe() -> Path | None:
    """Return the path to the xflr5 executable, or None if not configured."""
    if "XFLR5_EXE" in os.environ:
        return Path(os.environ["XFLR5_EXE"])

    cfg = _load_tools_config()
    if "xflr5_exe" in cfg:
        return Path(cfg["xflr5_exe"])

    return None


class AircraftSpec:
    """
    Aircraft specification constants for simulation and evaluation tools.

    Instantiate without arguments to auto-detect the spec file. Pass an explicit
    path to load a specific spec. All properties return None if not set in the file.

    Example aircraft_spec.json:
        {
            "mtow_kg": 218.0,
            "vstall_limit_ms": 21.0,
            "engine_power_hp": 18.0,
            "cruise_speed_ms": 52.2,
            "vcruise_ref_ms": 54.2,
            "empty_mass_spec_kg": 110.0,
            "x_cg_m": 1.35,
            "wing_area_m2": 6.86,
            "wing_span_m": 9.8,
            "wing_mac_m": 0.71
        }
    """

    RHO_SL = 1.225  # kg/m³ sea-level ISA density (universal constant)
    G = 9.81        # m/s² standard gravity (universal constant)

    def __init__(self, spec_path: "Path | str | None" = None):
        self._data: dict = {}
        self._source: str = "defaults"

        if spec_path is None:
            if "AIRCRAFT_SPEC" in os.environ:
                spec_path = Path(os.environ["AIRCRAFT_SPEC"])
            else:
                default = PROJECT_ROOT / "AIRCRAFT" / "aircraft_spec.json"
                if default.exists():
                    spec_path = default

        if spec_path is not None:
            spec_path = Path(spec_path)
            if not spec_path.exists():
                raise FileNotFoundError(f"Aircraft spec file not found: {spec_path}")
            self._data = json.loads(spec_path.read_text())
            self._source = str(spec_path)

    @classmethod
    def from_json(cls, path: "Path | str") -> "AircraftSpec":
        return cls(spec_path=path)

    def __bool__(self) -> bool:
        return bool(self._data)

    @property
    def source(self) -> str:
        return self._source

    def get(self, key: str, default=None):
        return self._data.get(key, default)

    @property
    def mtow_kg(self) -> "float | None":
        return self._data.get("mtow_kg")

    @property
    def mtow_n(self) -> "float | None":
        v = self.mtow_kg
        return v * self.G if v is not None else None

    @property
    def vstall_limit_ms(self) -> "float | None":
        return self._data.get("vstall_limit_ms")

    @property
    def engine_power_w(self) -> "float | None":
        if "engine_power_w" in self._data:
            return float(self._data["engine_power_w"])
        if "engine_power_hp" in self._data:
            return float(self._data["engine_power_hp"]) * 745.7
        return None

    @property
    def cruise_speed_ms(self) -> "float | None":
        return self._data.get("cruise_speed_ms")

    @property
    def vcruise_ref_ms(self) -> "float | None":
        return self._data.get("vcruise_ref_ms") or self._data.get("cruise_speed_ms")

    @property
    def empty_mass_spec_kg(self) -> "float | None":
        return self._data.get("empty_mass_spec_kg")

    @property
    def x_cg_m(self) -> "float | None":
        return self._data.get("x_cg_m")

    @property
    def wing_area_m2(self) -> "float | None":
        return self._data.get("wing_area_m2")

    @property
    def wing_span_m(self) -> "float | None":
        return self._data.get("wing_span_m")

    @property
    def wing_mac_m(self) -> "float | None":
        return self._data.get("wing_mac_m")
