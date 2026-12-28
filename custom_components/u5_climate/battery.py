"""Battery alert thresholds and recipient discovery."""
from math import isfinite

DEFAULTS = {"critical": 12.2, "warning": 12.5, "recovery": 12.6}


def recipients(services):
    return ["off"] + sorted(k for k in services.get("notify", {}) if k.startswith("mobile_app_"))


def next_level(raw, old, limits):
    try:
        volts = float(str(raw).replace(",", "."))
    except ValueError:
        return None
    if not isfinite(volts) or volts < 0:
        return None
    if volts < limits["critical"]:
        level = "critical"
    elif volts < limits["warning"] and old == "normal":
        level = "warning"
    elif volts > limits["recovery"]:
        level = "normal"
    else:
        level = old
    return (level, volts) if level != old else None
