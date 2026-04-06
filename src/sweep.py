"""
Parameter sweep: plot link margin vs distance / frequency / power.
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from link_budget import Transmitter, Receiver, PropagationPath, LinkRequirements, calculate_link_budget


def sweep_distance(
    tx: Transmitter,
    rx: Receiver,
    req: LinkRequirements,
    frequency_hz: float,
    distances_km: np.ndarray | None = None,
    save_path: str | None = None,
) -> None:
    if distances_km is None:
        distances_km = np.linspace(1, 500, 200)

    margins = []
    for d in distances_km:
        path = PropagationPath(frequency_hz=frequency_hz, distance_m=d * 1e3)
        result = calculate_link_budget(tx, rx, path, req)
        margins.append(result.link_margin_db)

    margins = np.array(margins)

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(distances_km, margins, "b-", linewidth=2)
    ax.axhline(req.margin_required_db, color="r", linestyle="--",
               label=f"Required margin ({req.margin_required_db} dB)")
    ax.axhline(0, color="k", linestyle=":", linewidth=0.8)
    ax.fill_between(distances_km, margins, req.margin_required_db,
                    where=(margins >= req.margin_required_db),
                    alpha=0.15, color="green", label="Adequate margin")
    ax.fill_between(distances_km, margins, req.margin_required_db,
                    where=(margins < req.margin_required_db),
                    alpha=0.15, color="red", label="Insufficient margin")

    # Max range
    crossings = np.where(np.diff(np.sign(margins - req.margin_required_db)))[0]
    if len(crossings):
        max_range = distances_km[crossings[-1]]
        ax.axvline(max_range, color="orange", linestyle="-.",
                   label=f"Max range ≈ {max_range:.0f} km")

    ax.set_xlabel("Distance (km)", fontsize=11)
    ax.set_ylabel("Link Margin (dB)", fontsize=11)
    ax.set_title(f"Link Margin vs Distance  |  f = {frequency_hz/1e9:.1f} GHz", fontsize=12)
    ax.legend(fontsize=9)
    ax.grid(True, alpha=0.3)
    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches="tight")
        print(f"Saved: {save_path}")
    else:
        plt.show()


def sweep_frequency(
    tx: Transmitter,
    rx: Receiver,
    req: LinkRequirements,
    distance_m: float = 50_000,
    freqs_ghz: np.ndarray | None = None,
    save_path: str | None = None,
) -> None:
    if freqs_ghz is None:
        freqs_ghz = np.linspace(0.1, 30, 200)

    margins = []
    for f in freqs_ghz:
        path = PropagationPath(frequency_hz=f * 1e9, distance_m=distance_m)
        result = calculate_link_budget(tx, rx, path, req)
        margins.append(result.link_margin_db)

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(freqs_ghz, margins, "m-", linewidth=2)
    ax.axhline(req.margin_required_db, color="r", linestyle="--",
               label=f"Required margin ({req.margin_required_db} dB)")
    ax.set_xlabel("Frequency (GHz)", fontsize=11)
    ax.set_ylabel("Link Margin (dB)", fontsize=11)
    ax.set_title(f"Link Margin vs Frequency  |  d = {distance_m/1e3:.0f} km", fontsize=12)
    ax.legend(fontsize=9)
    ax.grid(True, alpha=0.3)
    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches="tight")
    else:
        plt.show()


if __name__ == "__main__":
    tx  = Transmitter(power_dbw=10.0, gain_dbi=28.0, losses_db=1.0)
    rx  = Receiver(gain_dbi=5.0, noise_figure_db=3.5, bandwidth_hz=5e6, losses_db=0.5)
    req = LinkRequirements(required_snr_db=15.0, margin_required_db=3.0)

    sweep_distance(tx, rx, req, frequency_hz=5.4e9,
                   save_path="reports/margin_vs_distance.png")
    sweep_frequency(tx, rx, req, distance_m=50_000,
                    save_path="reports/margin_vs_frequency.png")
