# CC2/3: A practical alternative to CC3 for excited electronic state calculations and benchmarking

This repository contains the data and analysis scripts for our assessment of CC2/3, a composite electronic-structure approach for vertical excitation energies and oscillator strengths. 

CC2/3 aims to correct a small-basis CC3 calculation with a CC2 basis-set correction obtained in a larger basis. We benchmark CC2/3 against CC2, CCSD, and CC3 for 33 singlet transitions across 26 chemically diverse molecules. We also test its accuracy against computational scaling for the vertical S<sub>1</sub>(n\pi\*) transition of *s-trans*-acrolein, microsolvated with up to 8 water molecules.

Our results show that CC2/3 recovers near-CC3 accuracy at a much lower computational cost. This makes it a practical alternative for benchmarking electronic-structure methods for low-lying excited states.

The work also identifies where the CC2/3 approach can and cannot be relied on.

> **_IMPORTANT:_** CC2/3 is not implemented in any quantum-chemistry software. A CC2/3 result is obtained by running three separate calculations and combining their outputs with the 'compute\_composite.py' script found in this repository. No single program or keyword produces a CC2/3 result directly.

___

## The CC2/3 approach

A CC2/3 result needs three calculations on the same geometry and the same excited states. The difference between CC3 and CC2 in the small basis is used as a correction to the large-basis CC2 result.

_Excitation energies_ are combined additively:
\begin{equation}
    E_{\text{CC2/3}} = E_{\text{CC2}}^{\text{large}} + (E^{\text{small}}_{\text{CC3}} - E^{\text{small}}_{\text{CC2}}) \,
    \label{eq:cc2-3-energy}
\end{equation}

_Oscillator strengths_ are combined multiplicatively:
\begin{equation}
    f_{\text{CC2/3}} = f^{\text{large}}_{\text{CC2}} \times \frac{f^{\text{small}}_{\text{CC3}}}{f_{\text{CC2}}^{\text{small}}}\, 
    \label{eq:cc2-3-osc}
\end{equation}

The three results are matched by _molecule and state label_, not by row order in the following scripts. The script stops with an error if a state is missing from any of the three files or appears more than once in one of them. 

___

## Workflow for executing scripts

For each method investigated in this work (CC2, CCSD, and CC3), a collated data file has been produced detailing all molecules and states. 
