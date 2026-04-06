"""
RF Communication Link Budget Calculator.

Implements the Friis transmission equation and ITU-R atmospheric models
to compute received power, SNR, Eb/N0, and link margin.

Key equation (dB form):
    Pr = Pt + Gt + Gr - FSPL - Latm - Lother
"""

import math
from dataclasses import dataclass, field


# ─────────────────────────────────────────────
# Physical constants
# ─────────────────────────────────────────────
SPEED_OF_LIGHT = 2.998e8        # m/s
BOLTZMANN_K    = 1.3806e-23     # J/K
STANDARD_TEMP  = 290.0          # K (ITU reference temperature)


# ─────────────────────────────────────────────
# Data models
# ─────────────────────────────────────────────

@dataclass
class Transmitter:
    power_dbw: float          # Transmit power (dBW)
    gain_dbi: float           # Antenna gain (dBi)
    losses_db: float = 0.0    # Feed/cable losses (dB)

    @property
    def eirp_dbw(self) -> float:
        return self.power_dbw + self.gain_dbi - self.losses_db


@dataclass
class Receiver:
    gain_dbi: float           # Antenna gain (dBi)
    noise_figure_db: float    # Noise figure (dB)
    bandwidth_hz: float       # Noise bandwidth (Hz)
    losses_db: float = 0.0    # Feed/pointing losses (dB)
    system_temp_k: float | None = None   # Override system noise temp

    @property
    def noise_temp_k(self) -> float:
        if self.system_temp_k is not None:
            return self.system_temp_k
        nf_linear = 10 ** (self.noise_figure_db / 10)
        return STANDARD_TEMP * (nf_linear - 1)

    @property
    def noise_power_dbw(self) -> float:
        """Thermal noise floor: N = k * T * B"""
        n_watts = BOLTZMANN_K * self.noise_temp_k * self.bandwidth_hz
        return 10 * math.log10(n_watts)

    @property
    def g_over_t_db(self) -> float:
        """Figure of merit G/T (dB/K)"""
        return self.gain_dbi - 10 * math.log10(self.noise_temp_k)


@dataclass
class PropagationPath:
    frequency_hz: float       # Carrier frequency (Hz)
    distance_m: float         # Link distance (m)
    rain_attenuation_db: float = 0.0
    atmospheric_absorption_db: float = 0.0
    multipath_margin_db: float = 0.0

    @property
    def wavelength(self) -> float:
        return SPEED_OF_LIGHT / self.frequency_hz

    @property
    def free_space_path_loss_db(self) -> float:
        """FSPL = 20·log10(4πd/λ)"""
        return 20 * math.log10(4 * math.pi * self.distance_m / self.wavelength)

    @property
    def total_path_loss_db(self) -> float:
        return (self.free_space_path_loss_db
                + self.rain_attenuation_db
                + self.atmospheric_absorption_db
                + self.multipath_margin_db)


@dataclass
class LinkRequirements:
    required_snr_db: float            # Minimum required SNR
    data_rate_bps: float | None = None
    modulation: str = "BPSK"
    required_eb_n0_db: float | None = None   # If None, derived from SNR + BW
    margin_required_db: float = 3.0   # Design margin


# ─────────────────────────────────────────────
# Calculator
# ─────────────────────────────────────────────

@dataclass
class LinkBudgetResult:
    eirp_dbw: float
    fspl_db: float
    total_path_loss_db: float
    received_power_dbw: float
    noise_power_dbw: float
    snr_db: float
    link_margin_db: float
    passes: bool
    eb_n0_db: float | None = None
    budget_table: list[tuple[str, float, str]] = field(default_factory=list)

    def print_table(self) -> None:
        print("\n" + "=" * 58)
        print(f"{'LINK BUDGET REPORT':^58}")
        print("=" * 58)
        print(f"{'Parameter':<35} {'Value':>10}  {'Unit':<10}")
        print("-" * 58)
        for name, value, unit in self.budget_table:
            print(f"  {name:<33} {value:>10.2f}  {unit}")
        print("=" * 58)
        status = "PASS ✓" if self.passes else "FAIL ✗"
        print(f"  {'Link Status':<33} {status:>10}")
        print("=" * 58)


def calculate_link_budget(
    tx: Transmitter,
    rx: Receiver,
    path: PropagationPath,
    req: LinkRequirements,
) -> LinkBudgetResult:
    """Compute full RF link budget."""

    eirp       = tx.eirp_dbw
    fspl       = path.free_space_path_loss_db
    total_loss = path.total_path_loss_db
    rx_gain    = rx.gain_dbi - rx.losses_db

    received_power = eirp - total_loss + rx_gain
    noise_power    = rx.noise_power_dbw
    snr            = received_power - noise_power
    link_margin    = snr - req.required_snr_db

    # Eb/N0 if data rate provided
    eb_n0 = None
    if req.data_rate_bps:
        bandwidth_to_rate = 10 * math.log10(rx.bandwidth_hz / req.data_rate_bps)
        eb_n0 = snr - bandwidth_to_rate

    budget_table = [
        ("Transmit Power",            tx.power_dbw,                "dBW"),
        ("TX Antenna Gain",           tx.gain_dbi,                 "dBi"),
        ("TX Feed Losses",            -tx.losses_db,               "dB"),
        ("EIRP",                      eirp,                        "dBW"),
        ("",                          0,                           ""),
        ("Frequency",                 path.frequency_hz / 1e9,     "GHz"),
        ("Distance",                  path.distance_m / 1e3,       "km"),
        ("Free Space Path Loss",      -fspl,                       "dB"),
        ("Rain Attenuation",          -path.rain_attenuation_db,   "dB"),
        ("Atmospheric Absorption",    -path.atmospheric_absorption_db, "dB"),
        ("Total Path Loss",           -total_loss,                 "dB"),
        ("",                          0,                           ""),
        ("RX Antenna Gain",           rx.gain_dbi,                 "dBi"),
        ("RX Feed/Pointing Losses",   -rx.losses_db,               "dB"),
        ("Received Signal Power",     received_power,              "dBW"),
        ("",                          0,                           ""),
        ("Noise Figure",              rx.noise_figure_db,          "dB"),
        ("System Noise Temp",         rx.noise_temp_k,             "K"),
        ("Noise Bandwidth",           rx.bandwidth_hz / 1e3,       "kHz"),
        ("Noise Power Floor",         noise_power,                 "dBW"),
        ("",                          0,                           ""),
        ("SNR (achieved)",            snr,                         "dB"),
        ("Required SNR",              req.required_snr_db,         "dB"),
        ("Link Margin",               link_margin,                 "dB"),
    ]

    if eb_n0 is not None:
        budget_table.append(("Eb/N0 (achieved)", eb_n0, "dB"))
        if req.required_eb_n0_db:
            budget_table.append(("Required Eb/N0", req.required_eb_n0_db, "dB"))

    return LinkBudgetResult(
        eirp_dbw=eirp,
        fspl_db=fspl,
        total_path_loss_db=total_loss,
        received_power_dbw=received_power,
        noise_power_dbw=noise_power,
        snr_db=snr,
        link_margin_db=link_margin,
        passes=link_margin >= req.margin_required_db,
        eb_n0_db=eb_n0,
        budget_table=budget_table,
    )
