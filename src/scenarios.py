"""
Predefined link budget scenarios for defense communication systems.
"""

from link_budget import Transmitter, Receiver, PropagationPath, LinkRequirements, calculate_link_budget


def scenario_ground_to_uav():
    """C-band datalink from ground station to UAV at 50 km."""
    tx  = Transmitter(power_dbw=10.0, gain_dbi=28.0, losses_db=1.0)   # 10W dish
    rx  = Receiver(gain_dbi=5.0, noise_figure_db=3.5, bandwidth_hz=5e6, losses_db=0.5)
    path = PropagationPath(frequency_hz=5.4e9, distance_m=50_000,
                           atmospheric_absorption_db=0.3)
    req  = LinkRequirements(required_snr_db=15.0, data_rate_bps=2e6,
                            modulation="QPSK", margin_required_db=3.0)
    return "Ground → UAV C-band Datalink (50 km)", calculate_link_budget(tx, rx, path, req)


def scenario_satcom():
    """Ka-band SATCOM uplink (GEO orbit, ~35,786 km)."""
    tx  = Transmitter(power_dbw=13.0, gain_dbi=42.0, losses_db=2.0)   # 1.2m dish, 20W
    rx  = Receiver(gain_dbi=30.0, noise_figure_db=2.0, bandwidth_hz=500e3,
                   system_temp_k=120.0)
    path = PropagationPath(frequency_hz=30e9, distance_m=35_786e3,
                           rain_attenuation_db=4.0, atmospheric_absorption_db=0.5)
    req  = LinkRequirements(required_snr_db=10.0, data_rate_bps=256e3,
                            modulation="BPSK", margin_required_db=3.0)
    return "SATCOM Ka-band Uplink (GEO 35,786 km)", calculate_link_budget(tx, rx, path, req)


def scenario_tactical_radio():
    """VHF tactical radio link, dismounted soldier at 10 km."""
    tx  = Transmitter(power_dbw=4.0, gain_dbi=2.0, losses_db=0.5)    # 2.5W handheld
    rx  = Receiver(gain_dbi=2.0, noise_figure_db=8.0, bandwidth_hz=25e3, losses_db=0.5)
    path = PropagationPath(frequency_hz=150e6, distance_m=10_000,
                           multipath_margin_db=6.0)
    req  = LinkRequirements(required_snr_db=12.0, data_rate_bps=9600,
                            modulation="FM", margin_required_db=5.0)
    return "Tactical VHF Radio (10 km)", calculate_link_budget(tx, rx, path, req)


def scenario_radar_jammer_assessment():
    """S-band radar uplink affected by electronic jamming assessment."""
    tx  = Transmitter(power_dbw=20.0, gain_dbi=35.0, losses_db=1.5)  # 100W radar
    rx  = Receiver(gain_dbi=35.0, noise_figure_db=4.0, bandwidth_hz=1e6, losses_db=1.0)
    path = PropagationPath(frequency_hz=3.0e9, distance_m=100_000,
                           rain_attenuation_db=1.0, atmospheric_absorption_db=0.2)
    req  = LinkRequirements(required_snr_db=20.0, margin_required_db=6.0)
    return "S-band Radar Link (100 km)", calculate_link_budget(tx, rx, path, req)


ALL_SCENARIOS = [
    scenario_ground_to_uav,
    scenario_satcom,
    scenario_tactical_radio,
    scenario_radar_jammer_assessment,
]
