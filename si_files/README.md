# Supporting information for "CC2/3: A practical alternative to CC3 for excited electronic state calculations and benchmarking"

This folder contains the supporting files for the manuscript *CC2/3: A practical alternative to CC3 for excited electronic state calculations and benchmarking* by Jasmine Bone, Andrew J. Orr-Ewing, Basile F. E. Curchod and Daniel Hollas.

It includes the molecular geometries, template input files for each type of calculation, collated excitation energies, oscillator strengths and wall times, and the Python scripts used to compute CC2/3 values and plot the figures in the main manuscript.

## The CC2/3 composite scheme

CC2/3 corrects a CC3 calculation in a small basis set with the difference between CC2 with a large and small basis set. For excitation energies:

```math
E_{\text{CC2/3}} = E^{\text{small}}_{\text{CC3}} + \left(E^{\text{large}}_{\text{CC2}} - E^{\text{small}}_{\text{CC2}}\right)
```

For oscillator strengths the correction is multiplicative:

```math
f_{\text{CC2/3}} = f^{\text{small}}_{\text{CC3}} \times \frac{f^{\text{large}}_{\text{CC2}}}{f_{\text{CC2}}^{\text{small}}}
```

In the benchmark sets, the large basis is aug-cc-pVTZ and the small basis is def2-SVPD. In the scalability study (acrolein–water clusters), the large basis is aug-cc-pVDZ and the small basis is def2-SVP. The wall time of a CC2/3 calculation is the sum of the wall times of its three component calculations.

NOTE: All of the calculations in this work were conducted within the EOM-CC framework as implemented in eT version 2.0.0.

## Abbreviations used in file names

| Abbreviation | Meaning |
|---|---|
| `avtz` | aug-cc-pVTZ |
| `avdz` | aug-cc-pVDZ |
| `svpd` | def2-SVPD |
| `svp`  | def2-SVP |
| `cc2_3` | CC2/3 composite values |
| `eom`, `lr` | equation-of-motion and linear-response formulations |


## `geometries/`

Cartesian coordinates in Å in standard `.xyz` format. The comment line of each file records where the structure came from.

- `<molecule>_questdb.xyz`: structures taken from the QUEST database, optimised at the CC3/aug-cc-pVTZ level.
- `methyl_hydroperoxide.xyz`: optimised at the CC3/aug-cc-pVTZ level with eT for this work.
- `acrolein_<n>_water.xyz` (n = 0–8): acrolein surrounded by n water molecules, used in the scalability study. Generated with VMD from the structure in [doi:10.1021/acs.jpclett.7b02500](https://doi.org/10.1021/acs.jpclett.7b02500).


### Running the scripts

Each script declares its Python version and dependencies (numpy, pandas and, for plotting, matplotlib) in an inline metadata block, so it can be run with [uv](https://docs.astral.sh/uv/):

```
uv run scripts/compute_composite.py
```

or with any Python ≥ 3.10 environment where those packages are installed.


## Citation

If you use this data or the CC2/3 approach, please cite the paper above. <!-- TODO: add BibTeX entry once published -->
