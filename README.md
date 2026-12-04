# CC2/3: A practical alternative to CC3 for excited electronic state calculations and benchmarking

This repository contains the data and analysis scripts for our assessment of CC2/3, a composite electronic-structure approach for vertical excitation energies and oscillator strengths. 

CC2/3 corrects a small-basis CC3 calculation with a CC2 basis-set correction obtained in a larger basis. We benchmark CC2/3 against CC2, CCSD, and CC3 for 33 singlet transitions across 26 chemically diverse molecules. We also test its accuracy against computational scaling for the vertical S<sub>1</sub>(nπ\*) transition of *s-trans*-acrolein, microsolvated with up to 8 water molecules.

Our results show that CC2/3 recovers near-CC3 accuracy at a much lower computational cost. This makes it a practical alternative for benchmarking electronic-structure methods for low-lying excited states. The work also identifies where the CC2/3 approach can and cannot be relied on.

> [!IMPORTANT]
> CC2/3 is not implemented in any quantum-chemistry software. A CC2/3 result is obtained by running three separate calculations and combining their outputs with the `compute_composite.py` script found in this repository. No single program or keyword produces a CC2/3 result directly.

**Paper:** J. Bone, A. J. Orr-Ewing, B. F. E. Curchod, and D. Hollas, *CC2/3: A practical alternative to CC3 for excited electronic state calculations and benchmarking*. <!-- TODO: add journal, year and DOI once published -->

---

## The CC2/3 approach

A CC2/3 result needs three calculations on the same geometry and the same excited states:

1. CC2 in a large basis set
2. CC2 in a small basis set
3. CC3 in a small basis set

The difference between CC2 with a large and small basis is used to correct the small-basis CC3 result.

Excitation energies are calculated as:

```math
E_{\text{CC2/3}} = E^{\text{small}}_{\text{CC3}} + \left(E^{\text{large}}_{\text{CC2}} - E^{\text{small}}_{\text{CC2}}\right)
```

Oscillator strengths are calculated as:

```math
f_{\text{CC2/3}} = f^{\text{small}}_{\text{CC3}} \times \frac{f^{\text{large}}_{\text{CC2}}}{f_{\text{CC2}}^{\text{small}}}
```

In the valence benchmark set, the large basis is aug-cc-pVTZ and the small basis is def2-SVPD. In the wall time scalability benchmark, they are aug-cc-pVDZ and def2-SVP. The cost of a CC2/3 calculation is the sum of the wall times of its three component calculations. 

`compute_composite.py` matches the three sets of results by molecule and state label, not by row order. It stops with an error if a state is missing from any of the three files or appears more than once in one of them. 

Everything was calculated within the EOM-CC framework as implemented in [eT](https://etprogram.org) version 2.0.0.

---

## `data/`: the benchmark set

Each molecule folder contains the eT inputs and outputs for that molecule: CC2, CC3 and CCSD in aug-cc-pVTZ, and CC2 and CC3 in def2-SVPD. Not every molecule has every calculation. The Rydberg-state molecules (acetone, ammonia, carbonic acid) have no CCSD calculation.

| File | Contents |
|---|---|
| `raw_data/all_<method>_<basis>_data.out` | Excitation energies and oscillator strengths collated from all molecule folders, one file per method and basis set |
| `all_<method>_<basis>_data_degen_corrected.out` | The same data after `degeneracy_correction.py` has been applied |
| `cc2_3_composite.out` | CC2/3 results written by `compute_composite.py` |

| Script | What it does |
|---|---|
| `degeneracy_correction.py` | Corrects the collated data for degenerate states and writes the `*_degen_corrected.out`
| `compute_composite.py` | Combines CC2/aug-cc-pVTZ, CC3/def2-SVPD and CC2/def2-SVPD into CC2/3 excitation energies and oscillator strengths (`cc2_3_composite.out`) |
| `valence_boxplot.py` | Box plots of the errors in excitation energy and oscillator strength against CC3/aug-cc-pVTZ |
| `absolute_deviation_oscillator.py` | Oscillator strength deviations for the SI |
| `cc3_histogram.py` | Distribution of raw CC3 results for the SI |
| `lr_v_eom_oscillator.py` | Compares EOM and LR oscillator strengths for select molecules |

---

## `wall_time_benchmark/`: the scalability study

This folder tests the accuracy and cost of CC2/3 for the S<sub>1</sub>(nπ\*) state of *s-trans*-acrolein with 0–8 explicit water molecules.

| Path | Contents |
|---|---|
| `hf_orbital_files/` | Hartree–Fock outputs in each basis, used to identify the orbitals for the excited-state guesses |
| `all_<method>_<basis>_data.out` | Excitation energy, oscillator strength, number of basis functions and wall time for each cluster size |
| `cc2_3_basis_set_test/` | CC2/3 for acrolein with no water, in STO-3G, def2-SV, def2-SV(P), def2-SVP and def2-SVPD, to test the choice of small basis |
| `cc2_basis_set_data.out`, `cc3_basis_set_data.out`, `cc2_large_basis_data.out`, `cc3_reference.out` | Collated results of the small-basis test |

| Script | What it does |
|---|---|
| `data_extraction.sh` | Extracts energies, oscillator strengths and wall times from the eT outputs into the `all_*_data.out` files |
| `scalability_plot.py` | Computes CC2/3 for each cluster size, then plots excitation energy and oscillator strength against the number of waters, and wall time against the number of basis functions with power-law fits |
| `small_basis_effect.py` | Compares the cost and accuracy of CC2/3 built with different small basis sets |

---

## Running the scripts

Each Python script declares its dependencies (numpy, pandas and, for plotting, matplotlib) in an inline metadata block, so it can be run with [uv](https://docs.astral.sh/uv/) without setting up an environment:

```bash
uv run data/compute_composite.py
```

Any Python ≥ 3.10 environment with those packages installed also works. Each script reads its input files from its own folder. The exception is `small_basis_effect.py`, which saves its figure to `wall_time_benchmark/` relative to the current directory, so run it from the repository root.

### Computing CC2/3 for your own system

1. Run CC2 in a large basis, and CC2 and CC3 in a small basis, on the same geometry and for the same states. The templates in `si_files/template_input_files/` can be used as a starting point.
2. Collect the results into three whitespace-separated files with the columns `MOLECULE STATE ENERGY(eV) OSCILLATOR`. Make sure the state labels refer to the same physical states in all three files. States can reorder between basis sets, so check the character of each state.
3. Name the files as `compute_composite.py` expects (or edit the `load()` function), then run the script. The results are written to `cc2_3_composite.out`.

---

## Citation

If you use this data or the CC2/3 approach, please cite the paper above. <!-- TODO: add BibTex entry once published --> 
