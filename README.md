<div align="center">

# Effect of a donor impurity on the optoelectronic properties of a linear quantum dot chain

### How a single donor rewrites the spectrum of a quantum dot chain

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![COMSOL](https://img.shields.io/badge/COMSOL-6.3%20%2F%206.4-FF6F00)](https://www.comsol.com/)
[![NumPy](https://img.shields.io/badge/NumPy-SciPy-013243?logo=numpy&logoColor=white)](https://numpy.org/)
[![License: MIT](https://img.shields.io/badge/Code-MIT-green.svg)](LICENSE)
[![Figures: CC BY 4.0](https://img.shields.io/badge/Figures-CC%20BY%204.0-lightgrey.svg)](figures/LICENSE)
[![Thesis](https://img.shields.io/badge/Thesis-Laureate%205.0-blueviolet)](https://github.com/danielparra2)

**BSc Physics thesis · Universidad Industrial de Santander (UIS) · 2026**

<br>
<img src="figures/animations/donor_acceptor_battle.gif" alt="Cartoon: a crystal monster and a devil pull the electron between the fifth dot and the rest of the chain" width="58%">
<br>
<sub><b>Donor or acceptor?</b> The fifth dot fights for the electron.</sub>

</div>

---

## 1. Motivation

A quantum dot is a nanostructure that confines a charge carrier in all three spatial dimensions. In a chain of five laterally coupled GaAs/AlGaAs dots, an electron can tunnel between them through thin AlGaAs barriers. The central question of this thesis is:

> *What additional effect does a donor impurity have on the chain spectrum, and which interaction dominates — quantum confinement or the Coulomb potential of the impurity?*

<p align="center">
  <img src="figures/animations/wavefunction_localization.gif" alt="Wavefunction probability density moving along the quantum dot chain as the impurity scans the chain axis" width="80%">
</p>

<p align="center">
  <sub><b>Localization.</b> The probability density follows the impurity as it moves along the chain axis (uniform chain, d = 0 nm).</sub>
</p>

<details>
<summary><b>Easter egg: Michin, the quantum cat</b> (click)</summary>
<p align="center">
  <img src="figures/animations/quantum_cat.gif" alt="Cat-shaped wavefunction eigenmode" width="46%"><br>
  <sub>An electron could be confined in any geometry — including a cat. The real cat is named Michin.</sub>
</p>
</details>

---

## 2. The system

<p align="center">
  <img src="figures/schematic.png" alt="Schematic of the five-dot chain and its confinement potential profile" width="90%">
</p>

Five circular GaAs dots of radius R = 30 nm embedded in an Al<sub>0.3</sub>Ga<sub>0.7</sub>As matrix. A donor impurity sits at position x<sub>i</sub> along the chain axis. The parameter d is the inter-dot gap (d = 0 → touching dots, d = 10 nm → 10 nm gap). The in-plane Hamiltonian in the effective-mass approximation is:

<p align="center">
  <img src="figures/hamiltonian.png" alt="Effective-mass Hamiltonian of the five-dot chain" width="95%">
</p>

**Material and numerical parameters**

| Parameter | Value | Description |
|---|---|---|
| m* | 0.067 m₀ | Effective mass in GaAs |
| εᵣ | 12.9 | Relative permittivity in GaAs |
| x_Al | 0.3 | Al mole fraction |
| ΔEc | 213.84 meV | Conduction-band offset |
| a* | 10.19 nm | Effective Bohr radius |
| Ry* | 5.478 meV | Effective Rydberg |

Solved with 2D finite elements, quadratic Lagrange elements on an unstructured triangular mesh with geometric refinement towards the donor. Generalized eigenvalue problem `K u = E M u`, shift-invert solver. Validation against the exact 2D donor: **≤ 0.008 meV**. The same problem was independently cross-checked with a from-scratch FEM code: [`2d-hydrogen-atom-hydrogenic-impurity`](https://github.com/danielparra2/2d-hydrogen-atom-hydrogenic-impurity).

The physics, method and defense notes are in the thesis repository linked below.

---

## 3. Uniform chain — impurity position

The uniform chain (all five dots of radius R = 30 nm, equal gaps d) is scanned with the impurity at position x<sub>i</sub> along the chain axis.

<p align="center">
  <img src="figures/generated/fig09_uniform_impurity_position.png" alt="Energy of the first ten states versus impurity position for d = -10, 0 and 10 nm, with the ground-state inset" width="90%">
</p>

<p align="center">
  <sub><b>Energy vs impurity position.</b> First ten eigenvalues vs x<sub>i</sub> for d = −10, 0 and 10 nm. The ground state is pinned near <b>−21.41 meV</b>, close to the isolated 2D donor (−21.90 meV): <b>Coulomb wins over confinement</b>. Inset <b>a<sub>1</sub>)</b> resolves the sub-meV oscillations; the red dots mark x<sub>i</sub> = −110, 0 and 25 nm.</sub>
</p>

---

## 4. Non-uniform chain — fifth-dot radius

The first four dots keep R = 30 nm; the fifth dot has radius R<sub>5</sub>, which scans from 10 to 60 nm. No impurity is present.

<p align="center">
  <img src="figures/generated/fig15_nonuniform_R5_no_impurity.png" alt="Energy versus R5 with orbital insets at R5 = 10, 35 and 50 nm" width="90%">
</p>

<p align="center">
  <sub><b>Non-uniform chain, no impurity.</b> Two features dominate: sub-band formation and the avoided crossing at R<sub>5</sub> ≈ 35 nm (Von Neumann–Wigner). At R<sub>5</sub> = 30 nm the fifth level joins the first sub-band. For R<sub>5</sub> &lt; 30 nm QD5 acts as a donor; for R<sub>5</sub> &gt; 30 nm it acts as an acceptor.</sub>
</p>

<p align="center">
  <img src="figures/animations/nonuniform_chain.gif" alt="Animation of the wavefunction evolution as R5 changes" width="72%">
</p>

---

## 5. Uniform chain — electric field

An electric field F is applied along the chain axis. The ground state changes character at an anticrossing (localization transition).

<p align="center">
  <img src="figures/animations/field_battery_devil.gif" alt="A battery applies an electric field and a cartoon devil drags the electron across the chain" width="62%">
</p>

<p align="center">
  <sub><b>The thesis in one loop.</b> The battery applies the field; the devil drags the electron across the chain; the induced dipole flips. The curves behind the cartoon are the real simulation.</sub>
</p>

<p align="center">
  <img src="figures/generated/fig11_uniform_dipole.png" alt="Induced dipole versus electric field for the uniform chain, three panels for d = -10, 0 and 10 nm" width="90%">
</p>

<p align="center">
  <sub><b>Induced dipole vs electric field (uniform chain).</b> The plateaus are <b>p<sub>1</sub> = −9.89, −12.00, −15.00</b> and <b>p<sub>2</sub> = 10.42, 12.53, 15.30</b> (a.u.) for d = −10, 0, 10 nm. The critical field is <b>inversely proportional to d</b>: 1.2 → 1.0 → 0.8 kV/cm. The lower panels show the electron before and after the field-induced localization transition.</sub>
</p>

---

## 6. Reproducing the thesis figures

Everything is generated from **one CSV** and **one script**:

```bash
pip install -r requirements.txt
python make_figures.py
```

The outputs are written to `figures/generated/` with the thesis figure numbers.

| Thesis figure | Output | Chain |
|---|---|---|
| 9 | `fig09_uniform_impurity_position.png` | uniform |
| 10 | `fig10_uniform_electric_field.png` | uniform |
| 11 | `fig11_uniform_dipole.png` | uniform |
| 13 | `fig13_nonuniform_impurity_R5-10.png` | non-uniform |
| 14 | `fig14_nonuniform_impurity_R5-50.png` | non-uniform |
| 15 | `fig15_nonuniform_R5_no_impurity.png` | non-uniform |
| 16 | `fig16_nonuniform_R5_xi0.png` | non-uniform |
| 17 | `fig17_nonuniform_R5_xiR5.png` | non-uniform |
| 18a | `fig18a_nonuniform_field_R5-10.png` | non-uniform |
| 18b | `fig18b_nonuniform_field_R5-50.png` | non-uniform |
| 19a | `fig19a_nonuniform_dipole_R5-10.png` | non-uniform |
| 19b | `fig19b_nonuniform_dipole_R5-50.png` | non-uniform |

---

## 7. Full manuscript

<p align="center">
  <a href="https://github.com/danielparra2/Tesis-Pregrado-UIS-Puntos-Cuanticos">
    <img src="figures/cover.png" alt="Cover of the laureate thesis" width="45%">
  </a>
</p>

<p align="center">
  <sub><b>Laureate thesis (UIS, 2026).</b> Click the cover to open the full manuscript.</sub>
</p>

The complete manuscript (derivations, numerical method, extended results) is in [`Tesis-Pregrado-UIS-Puntos-Cuanticos`](https://github.com/danielparra2/Tesis-Pregrado-UIS-Puntos-Cuanticos).

---

## 8. Data, code and contact

- **Data:** `data/eigenvalues.csv` — one row per eigenvalue, 27 exports, 153,575 rows.
- **Reproduction:** `make_figures.py` reads that single CSV and rebuilds figures 9–19.
- **Related code:** the 2D hydrogenic-impurity companion implementation is in [`2d-hydrogen-atom-hydrogenic-impurity`](https://github.com/danielparra2/2d-hydrogen-atom-hydrogenic-impurity).
- **Requests:** the original exports, the simulation files, the thesis source and the full analysis are available on request at [sasukeda25@gmail.com](mailto:sasukeda25@gmail.com).

The eigenvalue data were obtained with COMSOL Multiphysics 6.3/6.4.

---

## 9. Citation and license

If you use this material, please cite it via [`CITATION.cff`](CITATION.cff).

- **Code:** MIT — see [`LICENSE`](LICENSE).
- **Original figures and animations:** CC BY 4.0 — see [`figures/LICENSE`](figures/LICENSE).
- Third-party cartoon stills used as analogies in the defense are included for context only and are not covered by the CC BY license.

<div align="center">

**Built with Python (NumPy, pandas, Matplotlib).**
**Author:** [Daniel Parra Parra](https://github.com/danielparra2) · sasukeda25@gmail.com

</div>
