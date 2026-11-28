# Figure and animation index

Relationship between the files in `figures/`, the result they show and the code
or source they come from.

## Thesis assets (`figures/thesis/`)

These are the final figures used in the README; they come from the thesis
manuscript and are kept as static assets.

| File | Content |
|---|---|
| `chain_schematic.png` | Five-dot chain, radii, impurity and potential profile (thesis, p. 25) |
| `hamiltonian.png` | Effective-mass Hamiltonian, compiled from the exact thesis equation |
| `EvsXiUniforme.png` | Energy vs impurity position for the uniform chain, with inset `a1` |
| `Momentos_dipolares_uniforme.png` | Induced dipole vs electric field, with the orbital insets |
| `EvsR5_noImpureza_orbitales.png` | Energy vs `R5` with orbital insets at the avoided crossings |
| `cover.png` | Cover of the laureate thesis (UIS, 2026) |

## Generated analysis figures (`figures/generated/`)

These are regenerated from `data/eigenvalues.csv` by `scripts/make_figures.py`.
They use the same data as the thesis figures but a simpler plotting style.

| File | Result |
|---|---|
| `EvsXiUniforme.png` | Energy vs impurity position, uniform chain |
| `EvsxiR5.png` | Energy vs impurity position, non-uniform chain (`R5 = 10` and `50 nm`) |
| `EvsR5_noImpureza.png` | Energy vs `R5`, no impurity |
| `EvsR5xi_0.png` | Energy vs `R5`, impurity at `x_i = 0` |
| `EvsF_uniforme.png` | Energy vs electric field, uniform chain |

## Static schematics

| File | Content |
|---|---|
| `symmetry_s_p.png` | s-type (no node) vs p-type (one node) orbitals |
| `impurity_atom.png` | Donor impurity and electron (thesis schematic) |
| `malla_dominio.png` | Multiscale mesh and Dirichlet boundary, from `scripts/malla_dominio.py` |

## Animations

| File | What it shows |
|---|---|
| `animations/field_battery_devil.gif` | Battery + field + devil pulling the electron: the induced dipole flips |
| `animations/field_quantified.gif` | Same, with the numerical plateau `p_1 = -15.00` |
| `animations/wavefunction_localization.gif` | Probability density following the impurity |
| `animations/wavefunction_r50.gif` | Wavefunction at `R5 = 50 nm` |
| `animations/nonuniform_chain.gif` | Wavefunction evolution as `R5` changes |
| `animations/donor_acceptor_battle.gif` | Fifth dot as donor or acceptor (cartoon) |
| `animations/magician.gif` | Magnifying-glass analogy (cartoon) |
| `animations/quantum_cat.gif` | Easter egg: cat-shaped eigenmode |
| `analogies/tasmanian_devil.jpg` | Dimensionality analogy |
| `analogies/dimensionality.jpg` | 3D → 2D → 1D → 0D blocks |

## Where the analysis lives

| File | Content |
|---|---|
| `qdchain/` | `data.py` (load and select), `physics.py` (`fit_two_lines`, dipole), `plots.py` (figures) |
| `scripts/make_figures.py` | Regenerates the five analysis figures and prints the dipole summary |
| `notebooks/analysis.ipynb` | The three effects of the thesis, step by step |
