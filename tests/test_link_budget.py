"""Unit tests for link budget calculator."""

import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import pytest
from link_budget import (
    Transmitter, Receiver, PropagationPath, LinkRequirements,
    calculate_link_budget, BOLTZMANN_K, STANDARD_TEMP
)


def test_eirp():
    tx = Transmitter(power_dbw=10.0, gain_dbi=20.0, losses_db=1.0)
    assert tx.eirp_dbw == pytest.approx(29.0)


def test_fspl_known_value():
    # At 1 GHz, 1 km: FSPL = 20*log10(4π*1000/0.2998) ≈ 92.4 dB
    path = PropagationPath(frequency_hz=1e9, distance_m=1000)
    assert path.free_space_path_loss_db == pytest.approx(92.4, abs=0.3)


def test_noise_power():
    rx = Receiver(gain_dbi=0, noise_figure_db=0, bandwidth_hz=1e6)
    # N = kTB = 1.38e-23 * 290 * 1e6
    expected_dbw = 10 * math.log10(BOLTZMANN_K * STANDARD_TEMP * 1e6)
    assert rx.noise_power_dbw == pytest.approx(expected_dbw, abs=0.1)


def test_link_passes():
    tx   = Transmitter(power_dbw=20.0, gain_dbi=30.0)
    rx   = Receiver(gain_dbi=10.0, noise_figure_db=5.0, bandwidth_hz=1e6)
    path = PropagationPath(frequency_hz=3e9, distance_m=10_000)
    req  = LinkRequirements(required_snr_db=10.0, margin_required_db=3.0)
    result = calculate_link_budget(tx, rx, path, req)
    assert result.passes


def test_link_fails_at_extreme_range():
    tx   = Transmitter(power_dbw=0.0, gain_dbi=0.0)
    rx   = Receiver(gain_dbi=0.0, noise_figure_db=10.0, bandwidth_hz=1e6)
    path = PropagationPath(frequency_hz=30e9, distance_m=1_000_000)
    req  = LinkRequirements(required_snr_db=20.0, margin_required_db=3.0)
    result = calculate_link_budget(tx, rx, path, req)
    assert not result.passes


def test_margin_increases_with_tx_power():
    base_tx = Transmitter(power_dbw=10.0, gain_dbi=20.0)
    high_tx = Transmitter(power_dbw=20.0, gain_dbi=20.0)
    rx   = Receiver(gain_dbi=10.0, noise_figure_db=5.0, bandwidth_hz=1e6)
    path = PropagationPath(frequency_hz=5e9, distance_m=50_000)
    req  = LinkRequirements(required_snr_db=10.0)
    r1 = calculate_link_budget(base_tx, rx, path, req)
    r2 = calculate_link_budget(high_tx, rx, path, req)
    assert r2.link_margin_db > r1.link_margin_db


def test_all_scenarios_run():
    from scenarios import ALL_SCENARIOS
    for fn in ALL_SCENARIOS:
        name, result = fn()
        assert result.snr_db is not None
        assert isinstance(result.passes, bool)
