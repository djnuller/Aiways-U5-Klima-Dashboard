"""Pure schedule functions. All times are local to Home Assistant."""
import re
from datetime import timedelta, timezone

DEFAULT = [0, 22, 5, 0, 0] + ["007:00"] * 7


def valid(p):
    if not isinstance(p, list) or len(p) != 12:
        return False
    if not all(type(x) is int and lo <= x <= hi for x, (lo, hi) in
               zip(p[:5], [(0, 1), (16, 32), (1, 10), (0, 3), (0, 3)])):
        return False
    if not all(isinstance(d, str) and re.fullmatch(r"[01](?:[01]\d|2[0-3]):[0-5]\d", d) for d in p[5:]):
        return False
    return not p[0] or bool(p[3] and p[4] and any(d.startswith("1") for d in p[5:]))


def due(p, now, last):
    if not valid(p) or not p[0] or now.second not in (0, 30):
        return None
    target = (now.astimezone(timezone.utc) + timedelta(seconds=now.second)).astimezone(now.tzinfo)
    slot = target.strftime("%Y-%m-%d %H:%M")
    if slot == last or p[5 + target.weekday()] != "1" + slot[-5:]:
        return None
    return slot


def payload(p, entry):
    if not valid(p) or not p[0] or not entry:
        raise ValueError("Invalid active plan")
    return dict(config_entry_id=entry, temperature=p[1], minutes=p[2],
                seat_level=p[3], seat_driver=bool(p[4] & 1), seat_passenger=bool(p[4] & 2))
