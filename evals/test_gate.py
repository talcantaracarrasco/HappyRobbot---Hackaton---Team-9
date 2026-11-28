"""Checks for evals/gate.py. Run: python3 evals/test_gate.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gate import compare, group_of, parse_weights  # noqa: E402


def test_group_of():
    assert group_of("P-011") == "P"
    assert group_of("BW-003") == "BW"
    assert group_of("H-021") == "H"


def test_clear_win_is_likely_better():
    control = {"P-001": [0, 500, 0, 500, 0, 500], "BW-001": [0, 0, 500, 0]}
    candidate = {"P-001": [500, 500, 500], "BW-001": [500, 500, 500]}
    res = compare(control, candidate, {"P": 1, "BW": 1}, boot=500)
    assert res["P"]["change"] > 0 and res["BW"]["change"] > 0
    assert res["weighted"]["p_better"] > 0.9


def test_no_change_is_a_coin_flip():
    runs = {"P-001": [0, 500, 0, 500], "P-002": [300, 300, 0, 300]}
    res = compare(runs, runs, {"P": 1}, boot=500)
    assert res["P"]["change"] == 0
    assert 0.2 < res["P"]["p_better"] < 0.8


def test_weights_only_use_present_groups():
    control = {"P-001": [100, 100], "BW-001": [100, 100]}
    candidate = {"P-001": [50, 50], "BW-001": [200, 200]}
    res = compare(control, candidate, {"P": 1, "BW": 3, "H": 5}, boot=200)
    # (1 * -50 % + 3 * +100 %) / 4 = +62.5 %; H has no shared tests, so its weight is ignored
    assert abs(res["weighted"]["change"] - 0.625) < 1e-9


def test_parse_weights():
    assert parse_weights("P=1, bw=2,H=0.5") == {"P": 1.0, "BW": 2.0, "H": 0.5}


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
