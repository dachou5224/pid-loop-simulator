"""核心仿真与指标函数的单元测试"""
import numpy as np
import pytest
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from pid_simulator import simulate_pid, calc_performance


def test_simulate_pid_returns_expected_keys():
    r = simulate_pid(
        kc=1.0,
        ti=5.0,
        td=0.0,
        mode="PI",
        proc_gain=1.0,
        lag=20.0,
        delay=2.0,
        sp_profile="阶跃 Step",
        sp_initial=0.0,
        sp_final=50.0,
        sp_change_at=10.0,
        sim_time=120.0,
        dt=1.0,
        noise_std=0.0,
        mv_min=0.0,
        mv_max=100.0,
    )
    assert set(r.keys()) == {"t", "sp", "mv", "pv", "err"}
    assert len(r["t"]) == len(r["pv"]) == len(r["mv"])


def test_pi_tracks_setpoint_trend():
    r = simulate_pid(
        kc=2.0,
        ti=8.0,
        td=0.0,
        mode="PI",
        proc_gain=1.0,
        lag=25.0,
        delay=1.0,
        sp_profile="阶跃 Step",
        sp_initial=0.0,
        sp_final=40.0,
        sp_change_at=5.0,
        sim_time=400.0,
        dt=1.0,
        noise_std=0.0,
        mv_min=-200.0,
        mv_max=200.0,
    )
    pv_end = r["pv"][-1]
    assert abs(pv_end - 40.0) < 5.0


def test_calc_performance_finite():
    r = simulate_pid(
        1.0,
        5.0,
        0.0,
        "PI",
        1.0,
        30.0,
        0.0,
        "阶跃 Step",
        0.0,
        50.0,
        10.0,
        200.0,
        1.0,
        0.0,
        0.0,
        100.0,
    )
    iae, ov, st = calc_performance(r["t"], r["sp"], r["pv"], 1.0, 50.0)
    assert np.isfinite(iae) and np.isfinite(ov) and np.isfinite(st)
