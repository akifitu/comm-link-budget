# Communication Link Budget Calculator

An RF **link budget analysis tool** for defense communication systems. Computes received power, SNR, Eb/N0, and link margin using the Friis transmission equation with ITU-R atmospheric models.

## Features

- Full Friis-equation link budget (EIRP, FSPL, noise floor, SNR, margin)
- Eb/N0 calculation from SNR + bandwidth-to-rate ratio
- Receiver noise figure → system noise temperature conversion
- 4 predefined defense scenarios (UAV datalink, SATCOM, tactical radio, radar)
- **Distance and frequency sweep** plots with max-range annotation
- Clean tabular report output

## Architecture

```
src/
├── link_budget.py   # Core calculator (Transmitter, Receiver, Path, Result)
├── scenarios.py     # Predefined defense comm scenarios
├── sweep.py         # Parameter sweep + matplotlib plots
└── main.py          # CLI runner for all scenarios
tests/
└── test_link_budget.py
reports/             # Generated plots land here
```

## Quick Start

```bash
pip install -r requirements.txt
cd src
python main.py          # Print all scenario budgets
python sweep.py         # Generate margin-vs-distance/frequency plots
```

## Example Output

```
>>> Ground → UAV C-band Datalink (50 km)
==========================================================
              LINK BUDGET REPORT
==========================================================
Parameter                            Value  Unit
----------------------------------------------------------
  Transmit Power                     10.00  dBW
  TX Antenna Gain                    28.00  dBi
  EIRP                               37.00  dBW
  Free Space Path Loss              -120.5  dB
  Received Signal Power             -78.52  dBW
  SNR (achieved)                     24.38  dB
  Required SNR                       15.00  dB
  Link Margin                         9.38  dB
==========================================================
  Link Status                          PASS ✓
```

## Defense Scenarios

| Scenario | Frequency | Distance | Status |
|----------|-----------|----------|--------|
| Ground → UAV Datalink | C-band 5.4 GHz | 50 km | PASS |
| SATCOM Ka-band Uplink | Ka 30 GHz | 35,786 km (GEO) | varies |
| Tactical VHF Radio | VHF 150 MHz | 10 km | PASS |
| S-band Radar Link | S-band 3 GHz | 100 km | PASS |

## Theory

```
Link Budget (dB):
  Pr = Pt + Gt + Gr - FSPL - Latm - Lrain - Lother

Free Space Path Loss:
  FSPL = 20·log₁₀(4π·d/λ)

Noise Power Floor:
  N = k·T·B  →  N(dBW) = 10·log₁₀(kTB)

Link Margin:
  M = SNR_achieved - SNR_required
```

## Running Tests

```bash
pytest tests/ -v
```
