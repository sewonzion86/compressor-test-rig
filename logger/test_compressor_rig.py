from pathlib import Path

import numpy as np

import compressor_rig as rig


def test_a_steady_pressure_has_no_scatter():
    t = np.arange(0, 5, 0.02)
    assert np.allclose(rig.rolling_std(t, np.full_like(t, 1200.0), 0.5), 0)


def test_scatter_of_a_sine_wave():
    t = np.arange(0, 5, 0.02)
    sd = rig.rolling_std(t, 600 * np.sin(2 * np.pi * 6 * t), 0.5)
    assert abs(sd[100:].mean() - 600 / np.sqrt(2)) < 15


def test_simulated_surge_is_flagged_after_22_seconds_and_not_before():
    _, t, _, gauge = rig.simulate()
    flag = rig.rolling_std(t, gauge, rig.WINDOW_S) > rig.THRESHOLD_PA
    assert not flag[t < 22].any()
    assert 22.0 < t[flag.argmax()] < 22.3


def test_real_bench_log_has_the_reported_noise_and_rate():
    log = np.genfromtxt(Path(__file__).resolve().parents[1] / "bench" / "bench_log.csv", delimiter=",", names=True)
    assert len(log) == 399
    assert abs(1 / np.diff(log["t_s"]).mean() - 49.7) < 0.1
    assert abs(log["gauge_pa"].std(ddof=1) - 2.44) < 0.01
    assert not (rig.rolling_std(log["t_s"], log["gauge_pa"], rig.WINDOW_S) > rig.THRESHOLD_PA).any()
