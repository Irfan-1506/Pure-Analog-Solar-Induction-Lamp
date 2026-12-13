# Pure-Analog (Zero-IC) Solar Induction Street Lamp — KiCad 10 PCB & FreeCAD 1.1 Enclosure

A **100% discrete, zero-IC** open-hardware solar induction street lamp built exclusively from **transistors, MOSFETs, Zener & Schottky diodes, resistors, capacitors, inductors, a passive `RE200B` pyroelectric sensor, a `PT334-6B` IR phototransistor, and a mechanical 3-position mode switch** — with **zero integrated circuits anywhere on the board**, engineered as a **1:1 drop-in fit** for the included **FreeCAD 1.1 weather-resistant outer shell** with an integrated sidewall mounting handle and J-hook.

---

## System Overview

| Feature | Specification (0 ICs Total) |
| --- | --- |
| **Board Architecture** | Single 2-layer FR-4 PCB (`100 × 60 × 1.6 mm`), 4× M3 mounting holes, 84 discrete parts, **0 ICs** |
| **Discrete Solar Charger** | `AO3401A` P-MOSFET pass + `BZX84C3V6` (3.6 V Zener) + 3× BJTs → **4.21 V float**, **0.62 A current limit** |
| **Battery & Discrete BMS** | 1S 18650 Li-ion (3.7 V, 3000 mAh) + `2 A` PTC polyfuse + `BZX84C2V4` + 2× NPN **3.05 V Schmitt UVLO** (0.25 V hys) |
| **Dusk-to-Dawn Sensing** | `100 kΩ / 68 kΩ` divider upstream of `SS34` + `MMBT3904` clamp (**1.61 V** daytime cutoff, `0 µA` night drain) |
| **Motion Detection (PIR)** | Passive `RE200B` dual-element PIR + **72.8 dB 2-stage BJT bandpass amp** (`0.32–15.9 Hz`) + **28.1 s RC soft-fade timer** |
| **Optical Remote Trigger** | `PT334-6B` phototransistor + **`1 mH / 18 nF` (37.5 kHz) LC resonant tank** + `MMBT3904` envelope trigger |
| **Mode Control & LED Driver** | Mechanical SP3T slide switch (Modes 1/2/3) + dual `AO3400A` MOSFETs + 12× 2835 white LEDs (`6.8 Ω` ballasts, ~3.8 W) |
| **Nighttime Idle Current** | **`~109 µA` (`0.11 mA`)** — 3.4× lower standby drain than an MCU + active IR receiver design |
| **Outer Shell (FreeCAD 1.1)** | `108 × 68 × 39.5 mm` clamshell (sequential PCB → 18650 → Solar stack) + sidewall handle, J-hook & keyhole |
| **Verification** | KiCad 10.0.6 **0 ERC electrical errors**, **0 DRC errors**, **0 unconnected nets**; FreeCAD **watertight B-Rep solids** |

---

## Visual Documentation

### 1. Zero-IC Analog Schematic (4 Functional Subsystems)
![Pure-Analog KiCad Schematic](docs/images/analog_schematic.png)

### 2. Routed 2-Layer FR-4 PCB (Annotated Subsystems)
![Annotated Pure-Analog PCB Layout](docs/images/analog_pcb_layout.png)

*Native KiCad 10 copper & silkscreen layer export:*

![KiCad Native PCB Layers](docs/images/analog_pcb_kicad_layers.png)

### 3. FreeCAD 1.1 Outer Shell Enclosure & Exploded Stack-Up
![FreeCAD Enclosure Views](docs/images/enclosure_views_annotated.png)

---

## Electrical & Discrete Circuit Calculations

### 1. Discrete 4.21 V Float / 0.62 A Current-Limited Solar Charger
Replaces a charger IC using `D1` (`SS34`), `Q1` (`AO3401A` P-MOSFET), `DZ1` (`BZX84C3V6`), `R32` (`1.0 Ω` 1206), and three SOT-23 BJTs (`Q2 = MMBT3904`, `Q3 = Q4 = MMBT3906`):

* **Float Voltage Clamp (`DZ1` + `Q2` + `Q3`):**
  $$V_{\text{float}} = V_{Z1} + V_{BE,Q2} = 3.60\text{ V} + 0.61\text{ V} = \mathbf{4.21\text{ V}}$$
  When $V_{\text{BAT}} \ge 4.21\text{ V}$, `Q2` conducts and drives `Q3` (`MMBT3906`), pulling `Q1`'s gate toward `VSOLAR` to smoothly taper charging current to zero.
* **Current Limiter (`R32 = 1.0 Ω` + `Q4 = MMBT3906`):**
  $$I_{\text{CHG,max}} = \frac{V_{BE,Q4}}{R_{32}} = \frac{0.62\text{ V}}{1.0\ \Omega} = \mathbf{0.62\text{ A}}, \qquad P_{R32,\max} = (0.62)^2 \times 1.0 = \mathbf{0.38\text{ W}}$$
  With the built-in `100 × 60 mm` (`~1 W`, `180 mA`) panel, `R32` drops only `0.18 V` (`0.032 W`).

### 2. Discrete 3.05 V Schmitt UVLO & 2 A PTC Protection
Replaces a BMS IC using `F1` (`2 A` 1206 PTC polyfuse) + 2-transistor Schmitt trigger (`DZ2 = BZX84C2V4`, `R4 = 47 kΩ`, `Q5`/`Q6 = MMBT3904`, `R5 = R6 = 220 kΩ`):

$$V_{\text{cutoff}} = V_{Z2} + V_{BE,Q5} = 2.40\text{ V} + 0.65\text{ V} = \mathbf{3.05\text{ V}}$$

* Positive feedback via `R6` (`220 kΩ`) provides **~0.25 V hysteresis**: once cut off at `3.05 V`, `Q6` holds `NIGHT_EN` low until solar charging raises $V_{\text{BAT}} \ge \mathbf{3.30\text{ V}}$.
* UVLO quiescent current: $\approx \mathbf{44\ \mu\text{A}}$ active, $< 15\ \mu\text{A}$ once cut off.

### 3. Discrete Dusk-to-Dawn Detector (`R7 = 100 kΩ`, `R8 = 68 kΩ`, `C3 = 10 µF`, `Q7 = MMBT3904`)
Tapped upstream of `D1` (`SS34`) to sense true open-circuit/operating solar voltage:

$$V_{\text{day,on}} = V_{BE,Q7} \times \frac{R_7 + R_8}{R_8} = 0.65\text{ V} \times \frac{168\text{ k}\Omega}{68\text{ k}\Omega} = \mathbf{1.61\text{ V}}$$

* Anti-flicker time constant: $\tau = (R_7 \parallel R_8) C_3 = 40.5\text{ k}\Omega \times 10\ \mu\text{F} \approx \mathbf{0.4\text{ s}}$.
* Nighttime divider drain: **`0 µA`** ($V_{\text{SOLAR,RAW}} = 0\text{ V}$).

### 4. Passive `RE200B` PIR + 72.8 dB 2-Stage BJT Amplifier + 28.1 s Soft-Fade Timer
* **Supply RC Isolation (`R10 = 1 kΩ`, `C4 = 47 µF`):** $f_c = \frac{1}{2\pi \cdot 1\text{ k}\Omega \cdot 47\ \mu\text{F}} = \mathbf{3.4\text{ Hz}}$ (suppresses battery sag when LEDs switch on).
* **2-Stage Common-Emitter Amplifier (`Q8`, `Q9 = MMBT3904`):**
  * Stage 1 ($I_{C1} \approx 15\ \mu\text{A}$, $R_{C1} = 100\text{ k}\Omega$): $A_{v1} \approx 58\text{ V/V}$ (35 dB).
  * Stage 2 ($I_{C2} \approx 20\ \mu\text{A}$, $R_{C2} = 100\text{ k}\Omega$): $A_{v2} \approx 75\text{ V/V}$ (37 dB).
  * **Total Gain:** $A_{v,\text{tot}} \approx \mathbf{4350\text{ V/V}}$ (**72.8 dB**), turning a `0.5 mV` human motion signal into a `~2.1 V` trigger pulse.
  * **Bandpass Response:** $f_L \approx \mathbf{0.32\text{ Hz}}$ (`C5 = 10 µF`) to $f_H \approx \mathbf{15.9\text{ Hz}}$ (`C6/C8 = 100 nF`).
* **Monostable Hold Timer (`Q10 = MMBT3906`, `D2 = 1N4148`, `C10 = 47 µF`, `R33 = 560 kΩ`, `Q11 = AO3400A`):**
  $$t_{\text{hold}} = R_{33} C_{10} \ln\!\left(\frac{V_{\text{peak}}}{V_{\text{GS(th)}}}\right) = (560\text{ k}\Omega)(47\ \mu\text{F}) \ln\!\left(\frac{3.2\text{ V}}{1.1\text{ V}}\right) = 26.3\text{ s} \times 1.07 \approx \mathbf{28.1\text{ seconds}}$$
  As `C10` decays through `Q11`'s linear threshold region, the LEDs **soft-fade** smoothly back to dim/off.

### 5. Discrete 38 kHz LC Optical Remote Trigger (`Q15 = PT334-6B`, `L1 = 1 mH`, `C11 = 18 nF`, `Q12 = MMBT3904`)
$$f_0 = \frac{1}{2\pi\sqrt{L_1 C_{11}}} = \frac{1}{2\pi\sqrt{1.0\text{ mH} \times 18\text{ nF}}} = \mathbf{37.5\text{ kHz}}$$
Any 38 kHz remote button press excites the LC tank, turns on `Q12`, and pulls `AMP2_C` low through `D3` (`1N4148`), triggering the 28-second full-brightness timer.

### 6. LED Array, Charging Time & Battery Runtime (3000 mAh / 11.1 Wh 18650)
* **12× 2835 White LEDs (`R20`–`R31 = 6.8 Ω` 0805):** $I_{\text{branch}} = \frac{3.70 - 3.05 - 0.03}{6.8} \approx \mathbf{91\text{ mA/LED}}$, $P_{\text{ballast}} = \mathbf{0.056\text{ W}}$, $I_{\text{full}} \approx \mathbf{1.09\text{ A}}$ (~3.7–4.0 W).
* **Nighttime Standby Drain:** `UVLO` (`44 µA`) + `RE200B` (`20 µA`) + `Q8/Q9` (`35 µA`) + pull-ups (`10 µA`) = **`~109 µA` (`0.11 mA`)**.
* **Charging Time (3000 mAh cell, linear pass charger $\eta \approx 68\text{–}74\%$):**
  * **Built-in 100 × 60 mm (~1.0 W, 180 mA) panel:** $\frac{3.0\text{ Ah}}{0.18\text{ A}} \times 1.15 \approx \mathbf{19\text{ peak sun hours}}$ (~4 sunny days full 0 → 100%; harvests ~`0.7–0.9 Ah/day`, sustaining Mode 2 year-round!).
  * **External 5 W / 6 V panel (`0.62 A` limit):** $\frac{3.0\text{ Ah}}{0.62\text{ A}} \times 1.15 \approx \mathbf{5.6\text{ peak sun hours}}$ (~1 sunny day).

| `SW1` Mode Position | Active Path | Current at 3.7 V | Autonomy on 1 Full Charge (2.85 Ah Usable) |
| --- | --- | --- | --- |
| **Mode 1 (Dim + Motion Full)** | `Q13` + `R34 = 3.9 Ω` dim; `Q11` full 28 s on PIR/IR | `~145 mA` dim / `~1.05 A` full | **~1.7 nights** (30 triggers/night) |
| **Mode 2 (Off + Motion Full)** | `Q13` open; `Q11` full 28 s on PIR/IR only | `0.11 mA` idle / `~1.05 A` full | **~11 nights** (~340 full triggers) |
| **Mode 3 (Constant ~35% All-Night)** | `Q13` + `R35 = 1.2 Ω` enabled by `NIGHT_EN` | `~360 mA` constant | **~7.9 hours** |

---

## Mechanical CAD & Structural Calculations (FreeCAD 1.1)

This pure-analog PCB shares the exact **`100 × 60 mm`** outline, M3 mounting holes `(5, 5), (95, 5), (5, 55), (95, 55)`, and front-bezel cutout coordinates of our FreeCAD outer shell:

| Stack Layer (Front → Rear) | Z Range (mm) | Thickness | Function |
| --- | --- | --- | --- |
| **Front Bezel Wall** | `0.0 → 2.5` | `2.5 mm` | Exposes ONLY LEDs (`80×24 mm`), `RE200B` PIR (`Ø12/23 mm`), `PT334-6B` IR (`8×7 mm`), `SW1` (`Ø6.5 mm`) |
| **PCB Bay + Weather Lip** | `2.5 → 12.0` | `9.5 mm` | `1.6 mm` FR-4 PCB + `7.9 mm` component clearance + `1.4 mm` tongue-and-groove lip |
| **Internal Partition** | `12.0 → 14.0` | `2.0 mm` | Separates PCB bottom copper from 18650 cell + `16 × 6 mm` wire slot |
| **1S 18650 Battery Bay** | `14.0 → 35.0` | `21.0 mm` | Molded Ø18.8 mm cradle saddles + end stops |
| **Rear Backing + Solar Pocket** | `35.0 → 39.5` | `4.5 mm` | `2.0 mm` backing + `100.5 × 60.5 × 2.5 mm` recessed solar pocket + wire slot |

* **B-Rep Shell Volumes & Mass:** `Front_Shell = 20.35 cm³` + `Rear_Body_With_Handle = 71.76 cm³` (`92.11 cm³` total → `~70 g` printed PETG/ASA; total assembled lamp mass **`~178 g`**, static weight $F_g = 1.75\text{ N}$).
* **Sidewall Handle & J-Hook Bending Stress ($F_{\text{design}} = 10.0\text{ N}$ wind/shock load):**
  * Bridge handle arms ($b = 20\text{ mm}$, $h = 10\text{ mm}$, $L = 36\text{ mm}$): $\sigma_{\text{handle}} = \frac{360}{333.3} = \mathbf{1.08\text{ MPa}}$.
  * Sidewall J-hook spine ($b = 16\text{ mm}$, $h = 6\text{ mm}$, $L = 14\text{ mm}$): $\sigma_{\text{hook}} = \frac{140}{96.0} = \mathbf{1.46\text{ MPa}}$.
  * Minimum safety factor vs. conservative 3D-printed PETG/ASA inter-layer strength (`20 MPa`): **$\text{SF}_{\min} \approx \mathbf{13.7\times}$**.

---

## Repository Structure

```text
Pure-Analog-Solar-Induction-Lamp/
├── README.md
├── solar_street_lamp_analog.kicad_pro
├── solar_street_lamp_analog.kicad_sch
├── solar_street_lamp_analog.kicad_pcb
├── AnalogLamp.kicad_sym
├── sym-lib-table
├── solar_street_lamp_analog.net
├── solar_street_lamp_analog.csv
├── solar_street_lamp_analog.pdf
├── solar_street_lamp_analog_pcb.pdf
├── solar_street_lamp_analog_production.zip
├── enclosure/
│   ├── build_enclosure.py
│   ├── solar_street_lamp_enclosure.FCStd
│   ├── solar_street_lamp_enclosure.step
│   ├── front_shell.stl
│   ├── rear_body_with_handle.stl
│   └── enclosure_preview.png
└── docs/images/
    ├── analog_schematic.png
    ├── analog_pcb_layout.png
    ├── analog_pcb_kicad_layers.png
    └── enclosure_views_annotated.png
```
